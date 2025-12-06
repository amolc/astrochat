# Ada Chatbot Performance Test Script

This script automates interaction with the Ada chatbot to test performance, measure response times, and generate comprehensive reports.

## Features

- **Automated Chatbot Interaction**: Uses Selenium WebDriver to interact with the Ada chatbot
- **Random Question Generation**: Includes 30+ health-related sample questions
- **Response Time Measurement**: Precisely measures chatbot response times
- **Comprehensive Reporting**: Generates JSON, CSV, and text reports
- **Error Handling**: Robust error handling and logging
- **Configurable Duration**: Default 5-minute test (customizable)

## Installation

1. Install required dependencies:
```bash
pip install -r requirements_test.txt
```

2. The script will automatically download and manage ChromeDriver

## Usage

### Basic Usage
```bash
python ada_chatbot_performance_test.py
```

### Customization
You can modify the test parameters in the `main()` function:
- `test_url`: Change the chatbot URL (default: https://ada.ivybears.ai/)
- `test_duration`: Change test duration in minutes (default: 5)

## Output Files

The script generates three types of reports with timestamps:

1. **JSON Report** (`ada_chatbot_test_results_YYYYMMDD_HHMMSS.json`)
   - Complete test data including statistics and detailed results
   - Machine-readable format for further analysis

2. **CSV Report** (`ada_chatbot_test_results_YYYYMMDD_HHMMSS.csv`)
   - Tabular data suitable for spreadsheet analysis
   - Columns: timestamp, question, response_time, response_received, error, response_text

3. **Text Report** (`ada_chatbot_performance_report_YYYYMMDD_HHMMSS.txt`)
   - Human-readable summary with statistics and analysis
   - Includes response time distribution and error analysis

## Test Metrics

The script measures and reports:

- **Total Questions Asked**: Number of questions sent during test
- **Success Rate**: Percentage of questions that received responses
- **Response Time Statistics**: Average, minimum, maximum, and median response times
- **Response Time Distribution**: Categorized as Fast (<2s), Medium (2-5s), Slow (≥5s)
- **Error Analysis**: Types and frequency of errors encountered

## Sample Questions

The script includes 30 health-related questions covering topics like:
- Vitamins and supplements
- Sleep and energy
- Skin and hair health
- Digestive health
- Mental wellness
- Women's health
- And more...

## Browser Behavior

- The script runs with a visible Chrome browser window (not headless)
- You can watch the automated interaction in real-time
- The script simulates human-like behavior with random wait times between questions

## Logging

- All activities are logged to `ada_chatbot_test.log`
- Console output shows real-time progress
- Detailed error information is captured for troubleshooting

## Interrupting the Test

- Press `Ctrl+C` to interrupt the test early
- The script will generate reports for any completed interactions
- Browser will be properly closed

## Troubleshooting

### Common Issues:

1. **ChromeDriver Issues**: The script automatically manages ChromeDriver, but ensure Chrome browser is installed
2. **Element Not Found**: The script uses multiple strategies to find chat elements
3. **Network Issues**: Ensure stable internet connection to https://ada.ivybears.ai/
4. **Timeout Issues**: Default timeout is 30 seconds per response; adjust if needed

### Browser Requirements:
- Google Chrome browser must be installed
- ChromeDriver is automatically managed by webdriver-manager

## Example Output

```
ADA CHATBOT PERFORMANCE TEST SUMMARY
============================================================
Test Duration: 5.0 minutes
Questions Asked: 15
Success Rate: 93.3%
Average Response Time: 2.45 seconds
============================================================
```

## Customizing Questions

To add your own questions, modify the `sample_questions` list in the `AdaChatbotTester` class:

```python
self.sample_questions = [
    "Your custom question 1",
    "Your custom question 2",
    # ... add more questions
]
```