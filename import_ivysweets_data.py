#!/usr/bin/env python
"""
IvySweets Data Import Script

A simple, flexible script to import IvySweets product data from text files
into the Qdrant vector database. This script can handle any number of files
in the data/ivysweets directory and is designed to be easily extensible.

Usage:
    python import_ivysweets_data.py [options]

Options:
    --clear-existing    Clear existing IvySweets data before importing
    --data-dir         Custom data directory (default: data/ivysweets)
    --verbose          Enable verbose logging
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Any

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')

try:
    import django
    django.setup()
    from chatbot.vector_service import vector_db
    from langchain.schema import Document
except ImportError as e:
    print(f"Error importing Django modules: {e}")
    print("Make sure you're running this from the project root directory.")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IvySweetsImporter:
    """Import IvySweets product data into the vector database"""
    
    def __init__(self, data_dir: str = None, verbose: bool = False):
        self.data_dir = data_dir or os.path.join(os.getcwd(), 'data', 'ivysweets')
        self.verbose = verbose
        
        if verbose:
            logging.getLogger().setLevel(logging.DEBUG)
        
        # Validate data directory
        if not os.path.exists(self.data_dir):
            raise FileNotFoundError(f"Data directory not found: {self.data_dir}")
    
    def get_text_files(self) -> List[str]:
        """Get all .txt files from the data directory"""
        text_files = []
        data_path = Path(self.data_dir)
        
        for file_path in data_path.glob('*.txt'):
            if file_path.is_file():
                text_files.append(str(file_path))
        
        return sorted(text_files)
    
    def load_file_content(self, file_path: str) -> Document:
        """Load content from a text file and create a Document"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read().strip()
            
            if not content:
                logger.warning(f"File is empty: {file_path}")
                return None
            
            # Create metadata
            file_name = os.path.basename(file_path)
            metadata = {
                'source': file_path,
                'file_type': 'txt',
                'file_name': file_name,
                'category': 'ivysweets_product',
                'data_source': 'ivysweets'
            }
            
            # Extract product name from filename (remove .txt extension)
            product_name = file_name.replace('.txt', '').replace('_', ' ').title()
            if product_name.lower() != 'catalog master':
                metadata['product_name'] = product_name
            
            # Create Document
            document = Document(
                page_content=content,
                metadata=metadata
            )
            
            logger.info(f"Loaded document: {file_name}")
            return document
            
        except Exception as e:
            logger.error(f"Error loading file {file_path}: {str(e)}")
            return None
    
    def clear_existing_data(self) -> bool:
        """Clear existing IvySweets data from the vector database"""
        try:
            # Note: This clears the entire collection. In a production environment,
            # you might want to implement selective deletion based on metadata
            logger.info("Clearing existing data from vector database...")
            success = vector_db.clear_collection()
            if success:
                logger.info("Successfully cleared existing data")
            else:
                logger.error("Failed to clear existing data")
            return success
        except Exception as e:
            logger.error(f"Error clearing existing data: {str(e)}")
            return False
    
    def import_files(self, clear_existing: bool = False) -> Dict[str, Any]:
        """Import all text files from the data directory"""
        results = {
            'success': False,
            'files_processed': 0,
            'files_failed': 0,
            'documents_added': 0,
            'errors': []
        }
        
        try:
            # Clear existing data if requested
            if clear_existing:
                if not self.clear_existing_data():
                    results['errors'].append("Failed to clear existing data")
                    return results
            
            # Get all text files
            text_files = self.get_text_files()
            
            if not text_files:
                logger.warning(f"No .txt files found in {self.data_dir}")
                results['errors'].append("No .txt files found")
                return results
            
            logger.info(f"Found {len(text_files)} text files to process")
            
            # Process each file
            documents = []
            for file_path in text_files:
                document = self.load_file_content(file_path)
                if document:
                    documents.append(document)
                    results['files_processed'] += 1
                else:
                    results['files_failed'] += 1
                    results['errors'].append(f"Failed to load: {os.path.basename(file_path)}")
            
            # Import documents to vector database
            if documents:
                logger.info(f"Importing {len(documents)} documents to vector database...")
                success = vector_db.add_documents(documents)
                
                if success:
                    results['documents_added'] = len(documents)
                    results['success'] = True
                    logger.info(f"Successfully imported {len(documents)} documents")
                else:
                    results['errors'].append("Failed to add documents to vector database")
                    logger.error("Failed to add documents to vector database")
            else:
                results['errors'].append("No valid documents to import")
                logger.warning("No valid documents to import")
            
        except Exception as e:
            error_msg = f"Import failed with error: {str(e)}"
            results['errors'].append(error_msg)
            logger.error(error_msg)
        
        return results
    
    def get_import_summary(self) -> Dict[str, Any]:
        """Get summary of what would be imported (dry run)"""
        try:
            text_files = self.get_text_files()
            summary = {
                'data_directory': self.data_dir,
                'total_files': len(text_files),
                'files': []
            }
            
            for file_path in text_files:
                file_info = {
                    'name': os.path.basename(file_path),
                    'path': file_path,
                    'size_bytes': os.path.getsize(file_path)
                }
                
                # Try to read first few lines for preview
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()[:3]
                        file_info['preview'] = ''.join(lines).strip()[:100] + '...'
                except:
                    file_info['preview'] = 'Unable to preview'
                
                summary['files'].append(file_info)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return {'error': str(e)}


def main():
    """Main function to run the import script"""
    parser = argparse.ArgumentParser(
        description='Import IvySweets product data into vector database'
    )
    parser.add_argument(
        '--clear-existing',
        action='store_true',
        help='Clear existing data before importing'
    )
    parser.add_argument(
        '--data-dir',
        type=str,
        help='Custom data directory path'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be imported without actually importing'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize importer
        importer = IvySweetsImporter(
            data_dir=args.data_dir,
            verbose=args.verbose
        )
        
        if args.dry_run:
            # Show summary without importing
            print("\n" + "="*60)
            print("DRY RUN - Import Summary")
            print("="*60)
            
            summary = importer.get_import_summary()
            if 'error' in summary:
                print(f"Error: {summary['error']}")
                return 1
            
            print(f"Data Directory: {summary['data_directory']}")
            print(f"Total Files: {summary['total_files']}")
            print("\nFiles to be imported:")
            
            for file_info in summary['files']:
                print(f"  - {file_info['name']} ({file_info['size_bytes']} bytes)")
                print(f"    Preview: {file_info['preview']}")
            
            print(f"\nTo import these files, run without --dry-run flag")
            return 0
        
        # Perform actual import
        print("\n" + "="*60)
        print("IvySweets Data Import")
        print("="*60)
        
        results = importer.import_files(clear_existing=args.clear_existing)
        
        # Print results
        print(f"\nImport Results:")
        print(f"  Success: {results['success']}")
        print(f"  Files Processed: {results['files_processed']}")
        print(f"  Files Failed: {results['files_failed']}")
        print(f"  Documents Added: {results['documents_added']}")
        
        if results['errors']:
            print(f"\nErrors:")
            for error in results['errors']:
                print(f"  - {error}")
        
        if results['success']:
            print(f"\n✓ Import completed successfully!")
            
            # Test search functionality
            print(f"\nTesting search functionality...")
            try:
                test_results = vector_db.search_similar_documents("protein boost energy", limit=3)
                if test_results:
                    print(f"✓ Search test successful - found {len(test_results)} results")
                    if args.verbose:
                        for i, result in enumerate(test_results, 1):
                            print(f"  {i}. {result.get('source', 'Unknown')} (score: {result.get('score', 0):.3f})")
                else:
                    print("⚠ Search test returned no results")
            except Exception as e:
                print(f"✗ Search test failed: {str(e)}")
            
            return 0
        else:
            print(f"\n✗ Import failed!")
            return 1
            
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        return 1


if __name__ == '__main__':
    sys.exit(main())