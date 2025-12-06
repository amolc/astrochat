#!/usr/bin/env python3
"""
IvyBears Product URL Checker
============================

This script checks all product URLs from the codebase to identify:
1. URLs that return 404 errors
2. URLs that show "Seite nicht gefunden" (Page not found in German)
3. URLs that redirect to different pages
4. URLs that are working correctly

It generates a detailed report with suggestions for fixing broken links.
"""

import requests
import re
import time
from urllib.parse import urlparse
from typing import List, Dict, Tuple
import os

class ProductURLChecker:
    def __init__(self, urls_file_path: str = "all_urls.txt"):
        self.urls_file_path = urls_file_path
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.results = {
            'working': [],
            'broken_404': [],
            'broken_not_found': [],
            'redirected': [],
            'error': []
        }
        
    def extract_urls_from_file(self) -> List[str]:
        """Extract all URLs from the all_urls.txt file"""
        urls = []
        
        if not os.path.exists(self.urls_file_path):
            print(f"❌ URLs file not found: {self.urls_file_path}")
            return urls
            
        with open(self.urls_file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            
        # Extract URLs using regex
        url_pattern = r'https://[^\s\n]+'
        found_urls = re.findall(url_pattern, content)
        
        # Remove duplicates and filter out non-product URLs
        unique_urls = list(set(found_urls))
        
        # Filter to only include product URLs (not just the main store)
        for url in unique_urls:
            if '/products/' in url or 'myshopify.com' in url:
                urls.append(url)
                
        return sorted(urls)
    
    def check_url(self, url: str) -> Dict[str, any]:
        """Check a single URL and return detailed status information"""
        result = {
            'url': url,
            'status': 'unknown',
            'status_code': None,
            'final_url': url,
            'response_time': None,
            'error_message': None,
            'contains_not_found': False
        }
        
        try:
            start_time = time.time()
            response = self.session.get(url, timeout=10, allow_redirects=True)
            result['response_time'] = round(time.time() - start_time, 2)
            result['status_code'] = response.status_code
            result['final_url'] = response.url
            
            # Check if URL was redirected
            if response.url != url:
                result['redirected'] = True
            
            if response.status_code == 200:
                # Check if the page contains "Seite nicht gefunden" or similar German 404 messages
                content = response.text.lower()
                not_found_indicators = [
                    'seite nicht gefunden',
                    'page not found',
                    '404',
                    'nicht gefunden',
                    'seite existiert nicht',
                    'diese seite wurde nicht gefunden'
                ]
                
                if any(indicator in content for indicator in not_found_indicators):
                    result['status'] = 'not_found_content'
                    result['contains_not_found'] = True
                else:
                    result['status'] = 'working'
                    
            elif response.status_code == 404:
                result['status'] = 'not_found_404'
            elif response.status_code in [301, 302, 303, 307, 308]:
                result['status'] = 'redirected'
            else:
                result['status'] = 'error'
                result['error_message'] = f"HTTP {response.status_code}"
                
        except requests.exceptions.Timeout:
            result['status'] = 'error'
            result['error_message'] = 'Timeout'
        except requests.exceptions.ConnectionError:
            result['status'] = 'error'
            result['error_message'] = 'Connection Error'
        except requests.exceptions.RequestException as e:
            result['status'] = 'error'
            result['error_message'] = str(e)
        except Exception as e:
            result['status'] = 'error'
            result['error_message'] = f"Unexpected error: {str(e)}"
            
        return result
    
    def check_all_urls(self, urls: List[str]) -> None:
        """Check all URLs and categorize results"""
        print(f"🔍 Checking {len(urls)} URLs...")
        print("=" * 60)
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] Checking: {url}")
            
            result = self.check_url(url)
            
            # Categorize results
            if result['status'] == 'working':
                self.results['working'].append(result)
                print(f"  ✅ Working ({result['status_code']}) - {result['response_time']}s")
            elif result['status'] == 'not_found_404':
                self.results['broken_404'].append(result)
                print(f"  ❌ 404 Not Found - {result['response_time']}s")
            elif result['status'] == 'not_found_content':
                self.results['broken_not_found'].append(result)
                print(f"  ⚠️  Contains 'Seite nicht gefunden' - {result['response_time']}s")
            elif result['status'] == 'redirected':
                self.results['redirected'].append(result)
                print(f"  🔄 Redirected to: {result['final_url']} - {result['response_time']}s")
            else:
                self.results['error'].append(result)
                print(f"  💥 Error: {result['error_message']}")
            
            # Small delay to be respectful to the server
            time.sleep(0.5)
        
        print("=" * 60)
    
    def generate_report(self) -> str:
        """Generate a detailed report of all URL check results"""
        total_urls = sum(len(category) for category in self.results.values())
        
        report = []
        report.append("🐻 IvyBears Product URL Check Report")
        report.append("=" * 50)
        report.append(f"Total URLs checked: {total_urls}")
        report.append(f"✅ Working: {len(self.results['working'])}")
        report.append(f"❌ 404 Errors: {len(self.results['broken_404'])}")
        report.append(f"⚠️  'Seite nicht gefunden': {len(self.results['broken_not_found'])}")
        report.append(f"🔄 Redirected: {len(self.results['redirected'])}")
        report.append(f"💥 Other Errors: {len(self.results['error'])}")
        report.append("")
        
        # Detailed breakdown
        if self.results['broken_404']:
            report.append("❌ URLs returning 404 errors:")
            report.append("-" * 30)
            for result in self.results['broken_404']:
                report.append(f"  • {result['url']}")
            report.append("")
        
        if self.results['broken_not_found']:
            report.append("⚠️  URLs with 'Seite nicht gefunden' content:")
            report.append("-" * 40)
            for result in self.results['broken_not_found']:
                report.append(f"  • {result['url']}")
                if result.get('redirected'):
                    report.append(f"    → Redirects to: {result['final_url']}")
            report.append("")
        
        if self.results['redirected']:
            report.append("🔄 Redirected URLs:")
            report.append("-" * 20)
            for result in self.results['redirected']:
                report.append(f"  • {result['url']}")
                report.append(f"    → {result['final_url']}")
            report.append("")
        
        if self.results['error']:
            report.append("💥 URLs with errors:")
            report.append("-" * 20)
            for result in self.results['error']:
                report.append(f"  • {result['url']} - {result['error_message']}")
            report.append("")
        
        # Suggestions
        report.append("🔧 Suggestions for fixing broken URLs:")
        report.append("-" * 35)
        
        broken_count = len(self.results['broken_404']) + len(self.results['broken_not_found'])
        if broken_count > 0:
            report.append("1. Check if products have been renamed or moved")
            report.append("2. Update product URLs in the following files:")
            report.append("   - chatbot/ada_product_recommendations.py")
            report.append("   - chatbot/product_recommendations.py")
            report.append("3. Consider implementing URL validation in the codebase")
            report.append("4. Set up automated URL monitoring")
        else:
            report.append("🎉 All URLs are working correctly!")
        
        return "\n".join(report)
    
    def save_report(self, filename: str = "url_check_report.txt") -> None:
        """Save the report to a file"""
        report = self.generate_report()
        with open(filename, 'w', encoding='utf-8') as file:
            file.write(report)
        print(f"📄 Report saved to: {filename}")
    
    def get_broken_urls_for_fixing(self) -> List[str]:
        """Return a list of broken URLs that need fixing"""
        broken_urls = []
        
        for result in self.results['broken_404']:
            broken_urls.append(result['url'])
        
        for result in self.results['broken_not_found']:
            broken_urls.append(result['url'])
            
        return broken_urls

def main():
    """Main function to run the URL checker"""
    print("🐻 IvyBears Product URL Checker")
    print("=" * 40)
    
    # Initialize checker
    checker = ProductURLChecker()
    
    # Extract URLs from file
    urls = checker.extract_urls_from_file()
    
    if not urls:
        print("❌ No URLs found to check!")
        return
    
    print(f"📋 Found {len(urls)} product URLs to check")
    print()
    
    # Check all URLs
    checker.check_all_urls(urls)
    
    # Generate and display report
    print("\n" + checker.generate_report())
    
    # Save report to file
    checker.save_report()
    
    # Show broken URLs that need fixing
    broken_urls = checker.get_broken_urls_for_fixing()
    if broken_urls:
        print(f"\n🔧 {len(broken_urls)} URLs need to be fixed in the codebase:")
        for url in broken_urls:
            print(f"  • {url}")

if __name__ == "__main__":
    main()