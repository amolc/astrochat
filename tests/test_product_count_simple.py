#!/usr/bin/env python3
"""
Simplified Selenium test to investigate the "How many products does Ivybears have?" question
and the old message issue.
"""

import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class TestIvybearsProductCountSimple(unittest.TestCase):
    
    def setUp(self):
        """Set up the test environment with headless mode"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in headless mode
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            # Use webdriver-manager to automatically download and manage ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            self.wait = WebDriverWait(self.driver, 20)
            print("✅ Chrome driver initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize Chrome driver: {e}")
            raise
        
    def test_product_count_investigation(self):
        """Investigate the product count question and old message issue"""
        print("=== Starting Product Count Investigation ===")
        
        try:
            # Navigate to the frontend
            frontend_path = "file:///Users/amolc/2025/ivybears-chatbot/frontend/ada/index.html"
            print(f"1. Navigating to: {frontend_path}")
            self.driver.get(frontend_path)
            time.sleep(5)  # Wait for page to load completely
            
            # Take initial screenshot
            self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/initial_state.png")
            print("2. Initial screenshot saved as: initial_state.png")
            
            # Check if we can find the AI chat interface
            print("3. Looking for AI chat interface...")
            
            # Try to find the "Click to play" button
            try:
                click_to_play = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "img[alt='Click to play']"))
                )
                print("   ✅ Found 'Click to play' button")
                
                # Take screenshot before clicking
                self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/before_click.png")
                
                # Click the button using JavaScript to avoid potential overlay issues
                self.driver.execute_script("arguments[0].click();", click_to_play)
                print("   ✅ Clicked 'Click to play' button")
                time.sleep(3)
                
                # Take screenshot after clicking
                self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/after_click.png")
                print("4. Screenshots saved for analysis")
                
            except Exception as e:
                print(f"   ❌ Could not find or click 'Click to play' button: {e}")
                
                # Try to find any suggestion boxes directly
                print("5. Trying to find suggestion boxes directly...")
                suggestions = self.driver.find_elements(By.CSS_SELECTOR, ".suggestions-text p")
                print(f"   Found {len(suggestions)} suggestion elements")
                
                for i, suggestion in enumerate(suggestions):
                    try:
                        text = suggestion.text
                        print(f"   Suggestion {i+1}: '{text}'")
                        
                        # Check if this is the product count question
                        if "How many products does Ivybears have" in text:
                            print(f"   ✅ FOUND THE PRODUCT COUNT QUESTION!")
                            
                            # Try to click it
                            try:
                                self.driver.execute_script("arguments[0].click();", suggestion)
                                print(f"   ✅ Clicked the product count suggestion")
                                time.sleep(3)
                                
                                # Wait for response and capture it
                                self.wait_for_response_and_analyze()
                                break
                            except Exception as click_error:
                                print(f"   ❌ Could not click suggestion: {click_error}")
                                
                    except Exception as text_error:
                        print(f"   ❌ Could not get text from suggestion {i+1}: {text_error}")
            
            # Alternative approach: Look for the chat input directly
            print("6. Looking for chat input as alternative...")
            try:
                chat_input = self.driver.find_element(By.CSS_SELECTOR, ".chatbot__textarea")
                print("   ✅ Found chat textarea")
                
                # Try to make it visible and interactable
                self.driver.execute_script("arguments[0].scrollIntoView(true);", chat_input)
                time.sleep(1)
                
                # Type the question
                question = "How many products does Ivybears have?"
                chat_input.send_keys(question)
                print(f"   ✅ Typed question: '{question}'")
                time.sleep(1)
                
                # Find and click send button
                send_button = self.driver.find_element(By.CSS_SELECTOR, "#send-btn")
                self.driver.execute_script("arguments[0].click();", send_button)
                print("   ✅ Clicked send button")
                time.sleep(3)
                
                self.wait_for_response_and_analyze()
                
            except Exception as chat_error:
                print(f"   ❌ Could not use chat input: {chat_error}")
            
            # Final screenshot
            self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/final_state.png")
            print("7. Final screenshot saved as: final_state.png")
            
            # Analyze page source for any hidden content
            print("8. Analyzing page source...")
            page_source = self.driver.page_source
            
            # Look for the old message content in the page source
            old_message_patterns = [
                "I have 10 fantastic IvyBears products",
                "IvyBears Product Overview",
                "Product Range:",
                "IvyBears Hair Vitamins",
                "IvyBears Skin Vitamins",
                "IvyBears Nail Vitamins",
                "100% vegan gummy bears",
                "Without artificial additives",
                "Laboratory tested quality",
                "Made in Germany"
            ]
            
            found_patterns = []
            for pattern in old_message_patterns:
                if pattern in page_source:
                    found_patterns.append(pattern)
            
            if found_patterns:
                print(f"   ⚠️  Found {len(found_patterns)} old message patterns in page source:")
                for pattern in found_patterns:
                    print(f"      - {pattern}")
            else:
                print("   ✅ No old message patterns found in page source")
            
            # Save analysis results
            with open("/Users/amolc/2025/ivybears-chatbot/tests/investigation_results.txt", "w") as f:
                f.write("=== Ivybears Product Count Investigation Results ===\n\n")
                f.write(f"Old message patterns found in page source: {len(found_patterns)}\n")
                for pattern in found_patterns:
                    f.write(f"  - {pattern}\n")
                f.write(f"\nTotal page source length: {len(page_source)} characters\n")
                
            print("9. Investigation results saved to: investigation_results.txt")
            
        except Exception as e:
            print(f"❌ ERROR during investigation: {e}")
            self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/error_state.png")
            print("Error screenshot saved as: error_state.png")
            raise
            
    def wait_for_response_and_analyze(self):
        """Wait for chatbot response and analyze it"""
        print("   Waiting for chatbot response...")
        time.sleep(5)
        
        # Take screenshot of response
        self.driver.save_screenshot("/Users/amolc/2025/ivybears-chatbot/tests/response_state.png")
        print("   Response screenshot saved as: response_state.png")
        
        # Look for chat messages
        try:
            chat_messages = self.driver.find_elements(By.CSS_SELECTOR, ".chatbot__chat")
            print(f"   Found {len(chat_messages)} total chat messages")
            
            incoming_messages = self.driver.find_elements(By.CSS_SELECTOR, ".chatbot__chat.incoming")
            print(f"   Found {len(incoming_messages)} incoming messages")
            
            if incoming_messages:
                last_message = incoming_messages[-1]
                try:
                    response_text = last_message.find_element(By.CSS_SELECTOR, "p").text
                    print(f"   Latest response: '{response_text[:100]}...'")
                    
                    # Check for old message content
                    old_indicators = [
                        "I have 10 fantastic IvyBears products",
                        "IvyBears Product Overview",
                        "Product Range:",
                        "100% vegan gummy bears"
                    ]
                    
                    found_old = False
                    for indicator in old_indicators:
                        if indicator in response_text:
                            print(f"   ❌ FOUND OLD MESSAGE INDICATOR: '{indicator}'")
                            found_old = True
                    
                    if not found_old:
                        print("   ✅ No old message indicators in response")
                        
                    # Save the response
                    with open("/Users/amolc/2025/ivybears-chatbot/tests/chatbot_response.txt", "w") as f:
                        f.write("=== Chatbot Response ===\n")
                        f.write(response_text)
                        f.write(f"\n\nContains old message indicators: {found_old}")
                    
                    print("   Response saved to: chatbot_response.txt")
                    
                except Exception as e:
                    print(f"   ❌ Could not extract response text: {e}")
            
        except Exception as e:
            print(f"   ❌ Could not find chat messages: {e}")
            
    def tearDown(self):
        """Clean up after the test"""
        print("\n=== Investigation completed, cleaning up ===")
        if self.driver:
            self.driver.quit()

if __name__ == "__main__":
    unittest.main()