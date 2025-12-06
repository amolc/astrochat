#!/usr/bin/env python3
"""
Utility script to import training data into the ada_knowledgebase collection.
Supports various file formats and can process the IvyBears training data.
"""

import os
import sys
import django
from datetime import datetime
import json

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from chatbot.vector_service import vector_db

def import_text_file(file_path, source_name=None, category="training_data"):
    """Import content from a text file into the knowledgebase"""
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return False
    
    if source_name is None:
        source_name = os.path.basename(file_path)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read().strip()
        
        if not content:
            print(f"Warning: File is empty: {file_path}")
            return False
        
        # Split content into individual questions/entries if it's a list
        entries = []
        if '\n' in content:
            # Handle line-by-line format (each line is a separate entry)
            entries = [line.strip() for line in content.split('\n') if line.strip()]
        else:
            # Single large content block
            entries = [content]
        
        success_count = 0
        for i, entry in enumerate(entries):
            if len(entry) < 10:  # Skip very short entries
                continue
                
            success = vector_db.add_ada_knowledge(
                content=entry,
                source=source_name,
                category=category,
                metadata={
                    "file_path": file_path,
                    "entry_index": i,
                    "total_entries": len(entries),
                    "import_date": datetime.now().isoformat()
                }
            )
            if success:
                success_count += 1
        
        print(f"✓ Successfully imported {success_count}/{len(entries)} entries from {source_name}")
        return True
        
    except Exception as e:
        print(f"Error importing file {file_path}: {str(e)}")
        return False

def import_json_file(file_path, source_name=None, category="training_data"):
    """Import content from a JSON file into the knowledgebase"""
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return False
    
    if source_name is None:
        source_name = os.path.basename(file_path)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        success_count = 0
        
        if isinstance(data, list):
            # Handle list of entries
            for i, item in enumerate(data):
                if isinstance(item, dict):
                    content = item.get('content', '') or item.get('text', '') or item.get('question', '')
                    source = item.get('source', source_name)
                    item_category = item.get('category', category)
                else:
                    content = str(item)
                    source = source_name
                    item_category = category
                
                if content and len(content) > 10:
                    success = vector_db.add_ada_knowledge(
                        content=content,
                        source=source,
                        category=item_category,
                        metadata={
                            "file_path": file_path,
                            "entry_index": i,
                            "original_format": "json",
                            "import_date": datetime.now().isoformat()
                        }
                    )
                    if success:
                        success_count += 1
        
        elif isinstance(data, dict):
            # Handle single object or nested structure
            for key, value in data.items():
                if isinstance(value, str) and len(value) > 10:
                    success = vector_db.add_ada_knowledge(
                        content=value,
                        source=f"{source_name}_{key}",
                        category=category,
                        metadata={
                            "file_path": file_path,
                            "dict_key": key,
                            "original_format": "json",
                            "import_date": datetime.now().isoformat()
                        }
                    )
                    if success:
                        success_count += 1
        
        print(f"✓ Successfully imported {success_count} entries from {source_name}")
        return True
        
    except Exception as e:
        print(f"Error importing JSON file {file_path}: {str(e)}")
        return False

def import_directory(directory_path, recursive=True, file_extensions=None):
    """Import all supported files from a directory"""
    if not os.path.exists(directory_path):
        print(f"Error: Directory not found: {directory_path}")
        return False
    
    if file_extensions is None:
        file_extensions = ['.txt', '.json', '.md']
    
    imported_files = 0
    total_entries = 0
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if any(file.lower().endswith(ext) for ext in file_extensions):
                file_path = os.path.join(root, file)
                
                # Determine category based on directory structure
                relative_path = os.path.relpath(file_path, directory_path)
                category = os.path.dirname(relative_path).replace(os.sep, '_') or 'training_data'
                
                print(f"Processing: {relative_path}")
                
                if file.lower().endswith('.json'):
                    success = import_json_file(file_path, category=category)
                else:
                    success = import_text_file(file_path, category=category)
                
                if success:
                    imported_files += 1
        
        if not recursive:
            break  # Only process the top-level directory
    
    print(f"\n✓ Processed {imported_files} files from {directory_path}")
    return True

def main():
    """Main function to handle command line arguments"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Import training data into Ada Knowledgebase')
    parser.add_argument('path', help='Path to file or directory to import')
    parser.add_argument('--source', help='Source name for the data (default: filename)')
    parser.add_argument('--category', default='training_data', help='Category for the data')
    parser.add_argument('--recursive', action='store_true', help='Process directories recursively')
    parser.add_argument('--extensions', nargs='+', default=['.txt', '.json', '.md'], 
                         help='File extensions to process (default: .txt .json .md)')
    parser.add_argument('--info', action='store_true', help='Show knowledgebase info and exit')
    
    args = parser.parse_args()
    
    if args.info:
        info = vector_db.get_ada_knowledgebase_info()
        print("=== Ada Knowledgebase Info ===")
        if info:
            print(f"Collection: {info['name']}")
            print(f"Vector size: {info['vector_size']}")
            print(f"Total points: {info['points_count']}")
            print(f"Indexed vectors: {info['indexed_vectors_count']}")
        else:
            print("Collection not found or error retrieving info")
        return
    
    if not os.path.exists(args.path):
        print(f"Error: Path not found: {args.path}")
        return 1
    
    print(f"=== Importing Training Data ===")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Path: {args.path}")
    print(f"Source: {args.source or 'auto-detect'}")
    print(f"Category: {args.category}")
    print()
    
    if os.path.isfile(args.path):
        # Single file import
        if args.path.lower().endswith('.json'):
            success = import_json_file(args.path, args.source, args.category)
        else:
            success = import_text_file(args.path, args.source, args.category)
    else:
        # Directory import
        success = import_directory(args.path, args.recursive, args.extensions)
    
    # Show final info
    print("\n=== Import Complete ===")
    info = vector_db.get_ada_knowledgebase_info()
    if info:
        print(f"Final collection stats:")
        print(f"  Total points: {info['points_count']}")
        print(f"  Indexed vectors: {info['indexed_vectors_count']}")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())