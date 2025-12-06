#!/usr/bin/env python3
"""
Frontend Security Scanner
Scans frontend files and web pages for exposed API keys, tokens, and sensitive information
"""

import os
import re
import json
import time
import requests
from datetime import datetime
from typing import List, Dict, Set, Tuple
from urllib.parse import urljoin, urlparse
from pathlib import Path

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Warning: Selenium not available. Install with: pip install selenium")

class SecurityScanner:
    def __init__(self, base_url: str = "http://localhost:6001", frontend_path: str = None):
        self.base_url = base_url
        self.frontend_path = frontend_path or "/Users/amolc/2025/ivybears-chatbot/frontend"
        self.findings = []
        self.scanned_urls = set()
        self.scanned_files = set()
        
        # Common patterns for sensitive data
        self.security_patterns = {
            'api_keys': [
                r'(?i)api[_-]?key["\s]*[:=]["\s]*([a-zA-Z0-9_\-]{20,})',
                r'(?i)apikey["\s]*[:=]["\s]*([a-zA-Z0-9_\-]{20,})',
                r'(?i)key["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-]{20,})["\']',
            ],
            'tokens': [
                r'(?i)token["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-\.]{20,})["\']',
                r'(?i)access[_-]?token["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-\.]{20,})["\']',
                r'(?i)auth[_-]?token["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-\.]{20,})["\']',
                r'(?i)bearer["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-\.]{20,})["\']',
            ],
            'secrets': [
                r'(?i)secret["\s]*[:=]["\s]*["\']([a-zA-Z0-9_\-]{20,})["\']',
                r'(?i)password["\s]*[:=]["\s]*["\']([^"\']{8,})["\']',
                r'(?i)passwd["\s]*[:=]["\s]*["\']([^"\']{8,})["\']',
            ],
            'google_api': [
                r'AIza[0-9A-Za-z\-_]{35}',  # Google API Key
                r'ya29\.[0-9A-Za-z\-_]+',   # Google OAuth2 Access Token
            ],
            'aws_keys': [
                r'AKIA[0-9A-Z]{16}',  # AWS Access Key ID
                r'(?i)aws[_-]?secret[_-]?access[_-]?key["\s]*[:=]["\s]*["\']([a-zA-Z0-9/+=]{40})["\']',
            ],
            'database_urls': [
                r'(?i)database[_-]?url["\s]*[:=]["\s]*["\']([^"\']+)["\']',
                r'(?i)db[_-]?url["\s]*[:=]["\s]*["\']([^"\']+)["\']',
                r'mongodb://[^"\s]+',
                r'mysql://[^"\s]+',
                r'postgresql://[^"\s]+',
            ],
            'private_keys': [
                r'-----BEGIN PRIVATE KEY-----',
                r'-----BEGIN RSA PRIVATE KEY-----',
                r'-----BEGIN OPENSSH PRIVATE KEY-----',
            ],
            'jwt_tokens': [
                r'eyJ[a-zA-Z0-9_\-]*\.eyJ[a-zA-Z0-9_\-]*\.[a-zA-Z0-9_\-]*',  # JWT Token
            ],
            'email_credentials': [
                r'(?i)smtp[_-]?password["\s]*[:=]["\s]*["\']([^"\']+)["\']',
                r'(?i)email[_-]?password["\s]*[:=]["\s]*["\']([^"\']+)["\']',
            ]
        }
        
        # File extensions to scan
        self.file_extensions = {'.js', '.html', '.css', '.json', '.env', '.config', '.txt', '.md'}
        
        # Sensitive file patterns
        self.sensitive_files = [
            r'\.env',
            r'config\.json',
            r'secrets\.json',
            r'\.aws/credentials',
            r'\.ssh/id_rsa',
            r'private.*\.key',
        ]

    def setup_selenium_driver(self):
        """Setup Chrome driver with security-focused options"""
        if not SELENIUM_AVAILABLE:
            return None
            
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=SecurityScanner/1.0')
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.set_page_load_timeout(30)
            return driver
        except Exception as e:
            print(f"Failed to setup Selenium driver: {e}")
            return None

    def scan_file_content(self, file_path: str, content: str) -> List[Dict]:
        """Scan file content for security vulnerabilities"""
        findings = []
        
        for category, patterns in self.security_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, content, re.MULTILINE | re.IGNORECASE)
                for match in matches:
                    # Get line number
                    line_num = content[:match.start()].count('\n') + 1
                    
                    # Extract the sensitive value (usually in group 1)
                    sensitive_value = match.group(1) if match.groups() else match.group(0)
                    
                    finding = {
                        'type': 'exposed_secret',
                        'category': category,
                        'file': file_path,
                        'line': line_num,
                        'pattern': pattern,
                        'value': sensitive_value[:50] + '...' if len(sensitive_value) > 50 else sensitive_value,
                        'full_match': match.group(0),
                        'severity': self.get_severity(category),
                        'timestamp': datetime.now().isoformat()
                    }
                    findings.append(finding)
        
        return findings

    def get_severity(self, category: str) -> str:
        """Determine severity based on category"""
        high_severity = ['api_keys', 'tokens', 'secrets', 'aws_keys', 'private_keys', 'database_urls']
        medium_severity = ['google_api', 'jwt_tokens', 'email_credentials']
        
        if category in high_severity:
            return 'HIGH'
        elif category in medium_severity:
            return 'MEDIUM'
        else:
            return 'LOW'

    def scan_filesystem(self) -> List[Dict]:
        """Scan local filesystem for sensitive files and content"""
        findings = []
        
        if not os.path.exists(self.frontend_path):
            print(f"Frontend path not found: {self.frontend_path}")
            return findings
        
        print(f"Scanning filesystem: {self.frontend_path}")
        
        for root, dirs, files in os.walk(self.frontend_path):
            # Skip common directories that shouldn't contain secrets
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '.qodo', '__pycache__'}]
            
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, self.frontend_path)
                
                # Check if file extension is in our scan list
                file_ext = Path(file).suffix.lower()
                if file_ext not in self.file_extensions:
                    continue
                
                # Check for sensitive filenames
                for sensitive_pattern in self.sensitive_files:
                    if re.search(sensitive_pattern, file, re.IGNORECASE):
                        findings.append({
                            'type': 'sensitive_file',
                            'category': 'sensitive_filename',
                            'file': relative_path,
                            'severity': 'HIGH',
                            'description': f'Potentially sensitive file: {file}',
                            'timestamp': datetime.now().isoformat()
                        })
                
                # Scan file content
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        file_findings = self.scan_file_content(relative_path, content)
                        findings.extend(file_findings)
                        
                    self.scanned_files.add(relative_path)
                except Exception as e:
                    print(f"Error reading file {relative_path}: {e}")
        
        return findings

    def scan_web_page(self, driver, url: str) -> List[Dict]:
        """Scan a web page for exposed secrets in source code"""
        findings = []
        
        if url in self.scanned_urls:
            return findings
        
        try:
            print(f"Scanning URL: {url}")
            driver.get(url)
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source
            page_source = driver.page_source
            
            # Scan page source for secrets
            page_findings = self.scan_file_content(url, page_source)
            findings.extend(page_findings)
            
            # Check for inline scripts
            scripts = driver.find_elements(By.TAG_NAME, "script")
            for i, script in enumerate(scripts):
                script_content = script.get_attribute('innerHTML')
                if script_content:
                    script_findings = self.scan_file_content(f"{url}#script-{i}", script_content)
                    findings.extend(script_findings)
            
            # Check for external JavaScript files
            script_srcs = driver.find_elements(By.XPATH, "//script[@src]")
            for script in script_srcs:
                src = script.get_attribute('src')
                if src and src.startswith(('http://', 'https://', '/')):
                    js_url = urljoin(url, src)
                    js_findings = self.scan_external_resource(js_url)
                    findings.extend(js_findings)
            
            # Check for CSS files
            css_links = driver.find_elements(By.XPATH, "//link[@rel='stylesheet']")
            for link in css_links:
                href = link.get_attribute('href')
                if href and href.startswith(('http://', 'https://', '/')):
                    css_url = urljoin(url, href)
                    css_findings = self.scan_external_resource(css_url)
                    findings.extend(css_findings)
            
            self.scanned_urls.add(url)
            
        except TimeoutException:
            print(f"Timeout loading {url}")
        except WebDriverException as e:
            print(f"WebDriver error for {url}: {e}")
        except Exception as e:
            print(f"Error scanning {url}: {e}")
        
        return findings

    def scan_external_resource(self, url: str) -> List[Dict]:
        """Scan external JavaScript/CSS files for secrets"""
        findings = []
        
        if url in self.scanned_urls:
            return findings
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                content = response.text
                resource_findings = self.scan_file_content(url, content)
                findings.extend(resource_findings)
                self.scanned_urls.add(url)
        except Exception as e:
            print(f"Error fetching {url}: {e}")
        
        return findings

    def discover_urls(self, driver, base_url: str) -> Set[str]:
        """Discover URLs to scan from the main page"""
        urls = {base_url}
        
        try:
            driver.get(base_url)
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Find all links
            links = driver.find_elements(By.TAG_NAME, "a")
            for link in links:
                href = link.get_attribute('href')
                if href and not href.startswith(('mailto:', 'tel:', 'javascript:')):
                    full_url = urljoin(base_url, href)
                    parsed = urlparse(full_url)
                    
                    # Only scan URLs from the same domain
                    if parsed.netloc == urlparse(base_url).netloc or not parsed.netloc:
                        urls.add(full_url)
            
        except Exception as e:
            print(f"Error discovering URLs: {e}")
        
        return urls

    def run_scan(self) -> Dict:
        """Run the complete security scan"""
        print("Starting Frontend Security Scan...")
        start_time = time.time()
        
        all_findings = []
        
        # 1. Scan filesystem
        print("\n=== Filesystem Scan ===")
        fs_findings = self.scan_filesystem()
        all_findings.extend(fs_findings)
        print(f"Found {len(fs_findings)} filesystem findings")
        
        # 2. Scan web pages (if Selenium is available)
        if SELENIUM_AVAILABLE:
            print("\n=== Web Page Scan ===")
            driver = self.setup_selenium_driver()
            
            if driver:
                try:
                    # Discover URLs to scan
                    urls_to_scan = self.discover_urls(driver, self.base_url)
                    print(f"Discovered {len(urls_to_scan)} URLs to scan")
                    
                    # Scan each URL
                    for url in urls_to_scan:
                        web_findings = self.scan_web_page(driver, url)
                        all_findings.extend(web_findings)
                    
                finally:
                    driver.quit()
            
            print(f"Found {len([f for f in all_findings if f.get('file', '').startswith('http')])} web findings")
        else:
            print("Skipping web scan - Selenium not available")
        
        # 3. Generate report
        end_time = time.time()
        scan_duration = end_time - start_time
        
        report = {
            'scan_info': {
                'timestamp': datetime.now().isoformat(),
                'duration_seconds': round(scan_duration, 2),
                'base_url': self.base_url,
                'frontend_path': self.frontend_path,
                'scanned_files_count': len(self.scanned_files),
                'scanned_urls_count': len(self.scanned_urls),
                'selenium_available': SELENIUM_AVAILABLE
            },
            'summary': {
                'total_findings': len(all_findings),
                'high_severity': len([f for f in all_findings if f.get('severity') == 'HIGH']),
                'medium_severity': len([f for f in all_findings if f.get('severity') == 'MEDIUM']),
                'low_severity': len([f for f in all_findings if f.get('severity') == 'LOW']),
            },
            'findings': all_findings,
            'recommendations': self.generate_recommendations(all_findings)
        }
        
        return report

    def generate_recommendations(self, findings: List[Dict]) -> List[str]:
        """Generate security recommendations based on findings"""
        recommendations = []
        
        categories_found = set(f.get('category', '') for f in findings)
        
        if 'api_keys' in categories_found:
            recommendations.append("Move API keys to environment variables or secure configuration files")
            recommendations.append("Use server-side proxy for API calls instead of exposing keys in frontend")
        
        if 'tokens' in categories_found:
            recommendations.append("Implement proper token management with short-lived tokens")
            recommendations.append("Store tokens securely using httpOnly cookies or secure storage")
        
        if 'secrets' in categories_found:
            recommendations.append("Remove hardcoded secrets from source code")
            recommendations.append("Use a secrets management service")
        
        if 'database_urls' in categories_found:
            recommendations.append("Never expose database connection strings in frontend code")
            recommendations.append("Use backend APIs for all database operations")
        
        if 'private_keys' in categories_found:
            recommendations.append("Remove private keys from source code immediately")
            recommendations.append("Regenerate compromised keys")
        
        # General recommendations
        recommendations.extend([
            "Implement Content Security Policy (CSP) headers",
            "Use HTTPS for all communications",
            "Regularly audit dependencies for vulnerabilities",
            "Implement proper error handling to avoid information disclosure",
            "Use environment-specific configuration files",
            "Add .env and config files to .gitignore"
        ])
        
        return list(set(recommendations))  # Remove duplicates

def main():
    """Main function to run the security scanner"""
    scanner = SecurityScanner(
        base_url="http://localhost:6001",
        frontend_path="/Users/amolc/2025/ivybears-chatbot/frontend"
    )
    
    # Run the scan
    report = scanner.run_scan()
    
    # Save report to file
    report_file = f"security_scan_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print summary
    print(f"\n{'='*60}")
    print("SECURITY SCAN COMPLETE")
    print(f"{'='*60}")
    print(f"Scan Duration: {report['scan_info']['duration_seconds']} seconds")
    print(f"Files Scanned: {report['scan_info']['scanned_files_count']}")
    print(f"URLs Scanned: {report['scan_info']['scanned_urls_count']}")
    print(f"\nFINDINGS SUMMARY:")
    print(f"  Total Findings: {report['summary']['total_findings']}")
    print(f"  High Severity: {report['summary']['high_severity']}")
    print(f"  Medium Severity: {report['summary']['medium_severity']}")
    print(f"  Low Severity: {report['summary']['low_severity']}")
    
    if report['summary']['total_findings'] > 0:
        print(f"\nTOP FINDINGS:")
        high_findings = [f for f in report['findings'] if f.get('severity') == 'HIGH'][:5]
        for i, finding in enumerate(high_findings, 1):
            print(f"  {i}. {finding.get('category', 'Unknown')} in {finding.get('file', 'Unknown')}")
            if 'value' in finding:
                print(f"     Value: {finding['value']}")
    
    print(f"\nDetailed report saved to: {report_file}")
    
    if report['summary']['high_severity'] > 0:
        print(f"\n⚠️  WARNING: {report['summary']['high_severity']} high-severity security issues found!")
        return 1
    else:
        print(f"\n✅ No high-severity security issues found.")
        return 0

if __name__ == "__main__":
    exit(main())