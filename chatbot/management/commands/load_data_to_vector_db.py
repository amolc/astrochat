from django.core.management.base import BaseCommand
from django.conf import settings
import os
from chatbot.data_processor import DataProcessor
from chatbot.vector_service import vector_db

class Command(BaseCommand):
    help = 'Load all data from the data folder into the vector database'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--data-path',
            type=str,
            default=os.path.join(settings.BASE_DIR, 'data'),
            help='Path to the data directory (default: project_root/data)'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear existing data in the vector database before loading new data'
        )
        parser.add_argument(
            '--chunk-size',
            type=int,
            default=1000,
            help='Chunk size for text splitting (default: 1000)'
        )
        parser.add_argument(
            '--chunk-overlap',
            type=int,
            default=200,
            help='Chunk overlap for text splitting (default: 200)'
        )
    
    def handle(self, *args, **options):
        data_path = options['data_path']
        clear_existing = options['clear_existing']
        chunk_size = options['chunk_size']
        chunk_overlap = options['chunk_overlap']
        
        self.stdout.write(f"Loading data from: {data_path}")
        
        if not os.path.exists(data_path):
            self.stdout.write(
                self.style.ERROR(f"Data directory does not exist: {data_path}")
            )
            return
        
        try:
            # Initialize data processor
            processor = DataProcessor(data_path)
            
            # Clear existing data if requested
            if clear_existing:
                self.stdout.write("Clearing existing data from vector database...")
                vector_db.clear_collection()
                self.stdout.write(self.style.SUCCESS("Existing data cleared."))
            
            # Get collection info before loading
            initial_info = vector_db.get_collection_info()
            initial_count = initial_info.get('vectors_count', 0)
            
            self.stdout.write(f"Initial document count: {initial_count}")
            
            # Load data into vector database
            self.stdout.write("Loading documents into vector database...")
            
            # Get file statistics
            stats = processor.get_file_stats()
            self.stdout.write(f"Found {stats['total_files']} files:")
            for file_type, count in stats['file_types'].items():
                self.stdout.write(f"  - {file_type}: {count} files")
            
            # Process and load documents (limit to first 10 files for testing)
            success_count = 0
            error_count = 0
            all_files = list(processor.get_all_files())
            test_files = all_files[:10]  # Only process first 10 files for testing
            
            self.stdout.write(f"Processing {len(test_files)} files (limited for testing)...")
            
            for file_path in test_files:
                try:
                    self.stdout.write(f"Processing: {os.path.basename(file_path)}")
                    
                    # Load and process the document
                    documents = processor.process_file(file_path)
                    
                    if documents:
                        # Add to vector database
                        vector_db.add_documents(documents)
                        success_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(f"  ✓ Loaded {len(documents)} chunks")
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f"  ⚠ No content extracted from {file_path}")
                        )
                        
                except Exception as e:
                    error_count += 1
                    self.stdout.write(
                        self.style.ERROR(f"  ✗ Error processing {file_path}: {str(e)}")
                    )
            
            # Get final collection info
            final_info = vector_db.get_collection_info()
            final_count = final_info.get('vectors_count', 0) or 0
            initial_count = initial_count or 0
            added_count = final_count - initial_count
            
            # Summary
            self.stdout.write("\n" + "="*50)
            self.stdout.write("LOADING SUMMARY")
            self.stdout.write("="*50)
            self.stdout.write(f"Files processed successfully: {success_count}")
            self.stdout.write(f"Files with errors: {error_count}")
            self.stdout.write(f"Document chunks added: {added_count}")
            self.stdout.write(f"Total documents in database: {final_count}")
            
            if final_info.get('collection_size'):
                self.stdout.write(f"Collection size: {final_info['collection_size']} MB")
            
            if success_count > 0:
                self.stdout.write(
                    self.style.SUCCESS("\n✓ Data loading completed successfully!")
                )
            else:
                self.stdout.write(
                    self.style.WARNING("\n⚠ No files were processed successfully.")
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Fatal error during data loading: {str(e)}")
            )
            raise e
        
        # Test the vector database
        self.stdout.write("\nTesting vector database search...")
        try:
            test_results = vector_db.search_similar_documents("health fitness nutrition", limit=3)
            if test_results:
                self.stdout.write(
                    self.style.SUCCESS(f"✓ Search test successful - found {len(test_results)} results")
                )
            else:
                self.stdout.write(
                    self.style.WARNING("⚠ Search test returned no results")
                )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"✗ Search test failed: {str(e)}")
            )