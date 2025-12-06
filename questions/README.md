# IvyBears File Upload Script

This directory contains a command-line interface for uploading files to the IvyBears chatbot system, similar to the web interface functionality.

## Files

- `upload_files.sh` - Main shell script for file uploads
- `process_upload.py` - Python helper script that handles the actual processing
- `ivybears_faq_questions.txt` - Sample FAQ questions file

## Usage

### Basic Usage

```bash
# Upload a specific file (auto-detect processing type)
./data/upload_files.sh data/ivybears_faq_questions.txt

# Upload with explicit processing type
./data/upload_files.sh data/questions.json json
./data/upload_files.sh data/questions.txt text
```

### Wildcard Patterns

```bash
# Process all .txt files in current directory
./data/upload_files.sh "*.txt"

# Process all .json files in a specific directory
./data/upload_files.sh "data/*.json"

# Process all supported files
./data/upload_files.sh "*.{txt,json,csv}"
```

### Help

```bash
./data/upload_files.sh --help
```

## Supported File Types

- `.txt` - Text files with questions (one per line or separated by blank lines)
- `.json` - JSON files with structured question data
- `.csv` - CSV files with question data (processing not yet implemented)

## Processing Types

- `text` - For plain text files containing questions
- `json` - For JSON files with structured question/answer data
- `csv` - For CSV files (not yet implemented)

If no processing type is specified, the script will auto-detect based on the file extension.

## How It Works

1. **File Validation**: The script validates that files exist and have supported extensions
2. **File Processing**: Files are copied to the upload queue directory with safe filenames
3. **Task Creation**: A `FileUploadTask` record is created in the database
4. **Celery Processing**: The appropriate Celery task is dispatched for background processing
5. **Monitoring**: You can monitor progress in the admin panel at http://127.0.0.1:8000/admin_panel/task_monitoring/

## Requirements

- The Django server must be running
- The Celery worker must be running
- Database must be accessible
- Python environment must be properly configured

## Examples

### Upload FAQ Questions
```bash
./data/upload_files.sh data/ivybears_faq_questions.txt
```

### Upload Multiple Files
```bash
./data/upload_files.sh "data/*.txt" text
```

### Upload JSON Data
```bash
./data/upload_files.sh "questions.json" json
```

## Output

The script provides colored output:
- **Blue [INFO]**: General information
- **Green [SUCCESS]**: Successful operations
- **Yellow [WARNING]**: Warnings (non-fatal issues)
- **Red [ERROR]**: Errors (fatal issues)

## Monitoring

After uploading files, you can monitor their processing status at:
http://127.0.0.1:8000/admin_panel/task_monitoring/

The system will show:
- Task ID and status
- Processing progress
- Success/error counts
- Detailed error messages if any issues occur

## Troubleshooting

### Common Issues

1. **Permission Denied**: Make sure the script is executable
   ```bash
   chmod +x data/upload_files.sh
   ```

2. **Django Not Found**: Ensure you're running from the project root directory

3. **Database Connection**: Make sure the Django server is running and database is accessible

4. **Celery Worker**: Ensure the Celery worker is running to process tasks

### Error Messages

- `File not found`: Check that the file path is correct
- `Unsupported file type`: Only .txt, .json, and .csv files are supported
- `No files found matching pattern`: Check your wildcard pattern syntax