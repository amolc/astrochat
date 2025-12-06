#!/usr/bin/env python3
"""
Django management command to test footer text storage and retrieval
"""

from django.core.management.base import BaseCommand
from chatbot.product_service import product_service
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test footer text storage and retrieval functionality'

    def add_arguments(self, parser):
        parser.add_argument(
            '--language',
            type=str,
            default='en-US',
            help='Language to test (default: en-US)'
        )
        parser.add_argument(
            '--store',
            action='store_true',
            help='Store footer texts before testing retrieval'
        )
        parser.add_argument(
            '--all-languages',
            action='store_true',
            help='Test all supported languages'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== Testing Footer Text Functionality ==='))
        
        language = options['language']
        store_first = options['store']
        test_all = options['all_languages']
        
        # Supported languages for testing
        test_languages = [
            'en-US', 'en', 'de', 'fr', 'es', 'it', 'pt', 'nl', 'sv', 'da', 'no',
            'hi', 'mr', 'bn'
        ]
        
        if test_all:
            languages_to_test = test_languages
        else:
            languages_to_test = [language]
        
        try:
            # Ensure collection exists
            self.stdout.write('Ensuring products collection exists...')
            collection_created = product_service.ensure_products_collection_exists()
            if collection_created:
                self.stdout.write(self.style.SUCCESS('✓ Products collection created'))
            else:
                self.stdout.write(self.style.SUCCESS('✓ Products collection already exists'))
            
            # Store footer texts if requested
            if store_first:
                self.stdout.write(f'\nStoring footer texts...')
                for lang in languages_to_test:
                    self.stdout.write(f'  Storing footer texts for {lang}...')
                    success = product_service.store_footer_texts(lang)
                    if success:
                        self.stdout.write(self.style.SUCCESS(f'    ✓ Stored footer texts for {lang}'))
                    else:
                        self.stdout.write(self.style.ERROR(f'    ✗ Failed to store footer texts for {lang}'))
            
            # Test retrieval
            self.stdout.write(f'\nTesting footer text retrieval...')
            for lang in languages_to_test:
                self.stdout.write(f'  Testing retrieval for {lang}...')
                footer_texts = product_service.get_footer_texts(lang)
                
                if footer_texts:
                    self.stdout.write(self.style.SUCCESS(f'    ✓ Retrieved footer texts for {lang}'))
                    self.stdout.write(f'    Type: {footer_texts.get("type", "N/A")}')
                    self.stdout.write(f'    Language: {footer_texts.get("language", "N/A")}')
                    self.stdout.write(f'    Header: {footer_texts.get("header_text", "N/A")[:50]}...')
                    self.stdout.write(f'    Products header: {footer_texts.get("all_products_header", "N/A")}')
                    self.stdout.write(f'    Visit store: {footer_texts.get("visit_store", "N/A")[:50]}...')
                    self.stdout.write('')
                else:
                    self.stdout.write(self.style.WARNING(f'    ⚠ No footer texts found for {lang}'))
                    
                    # Try to get manual translations as fallback
                    self.stdout.write(f'    Trying manual translations...')
                    try:
                        manual_footer = product_service._get_header_footer_text(lang)
                        self.stdout.write(self.style.SUCCESS(f'    ✓ Manual translations available for {lang}'))
                        self.stdout.write(f'    Header: {manual_footer.get("header", "N/A")[:50]}...')
                        self.stdout.write(f'    Products header: {manual_footer.get("all_products_header", "N/A")}')
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f'    ✗ No manual translations for {lang}: {e}'))
            
            # Test the direct method
            self.stdout.write(f'\nTesting direct _get_header_footer_text method...')
            for lang in languages_to_test:
                try:
                    header_footer = product_service._get_header_footer_text(lang)
                    self.stdout.write(self.style.SUCCESS(f'  ✓ Direct method works for {lang}'))
                    self.stdout.write(f'    Header: {header_footer["header"][:50]}...')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  ✗ Direct method failed for {lang}: {e}'))
            
            self.stdout.write(self.style.SUCCESS('\n=== Test completed ==='))
            
        except Exception as e:
            logger.error(f'Error testing footer texts: {e}', exc_info=True)
            self.stdout.write(self.style.ERROR(f'Error: {e}'))
            
        # Provide recommendations
        self.stdout.write('\n=== Recommendations ===')
        self.stdout.write('If footer texts are not being retrieved from vector DB:')
        self.stdout.write('1. Run with --store flag to store footer texts first')
        self.stdout.write('2. Check vector database connectivity')
        self.stdout.write('3. Verify the collection exists and is accessible')
        self.stdout.write('4. Consider using direct _get_header_footer_text() method as fallback')