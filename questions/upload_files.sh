#!/bin/bash

# IvyBears File Upload Script
# This script mimics the web interface file upload functionality
# Usage: ./upload_files.sh [file_pattern] [processing_type]
# Example: ./upload_files.sh "*.txt" text
# Example: ./upload_files.sh "questions.json" json

set -e  # Exit on any error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
UPLOAD_DIR="$PROJECT_ROOT/data/uploads/queued"
PYTHON_SCRIPT="$SCRIPT_DIR/process_upload.py"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [file_pattern] [processing_type]"
    echo ""
    echo "Arguments:"
    echo "  file_pattern     File name or wildcard pattern (e.g., '*.txt', 'questions.json')"
    echo "  processing_type  Processing type: 'text' or 'json' (default: auto-detect)"
    echo ""
    echo "Examples:"
    echo "  $0 '*.txt' text                    # Process all .txt files as text"
    echo "  $0 'questions.json' json           # Process specific JSON file"
    echo "  $0 'data/*.txt'                    # Process all .txt files in data directory"
    echo "  $0 'ivybears_faq_questions.txt'    # Process specific file (auto-detect type)"
    echo ""
    echo "Supported file types: .txt, .json, .csv"
}

# Function to validate file type
validate_file_type() {
    local file="$1"
    local filename=$(basename "$file")
    local extension="${filename##*.}"
    
    case "$(echo "$extension" | tr '[:upper:]' '[:lower:]')" in
        txt|json|csv)
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

# Function to detect processing type from file extension
detect_processing_type() {
    local file="$1"
    local filename=$(basename "$file")
    local extension="${filename##*.}"
    
    case "$(echo "$extension" | tr '[:upper:]' '[:lower:]')" in
        txt)
            echo "text"
            ;;
        json)
            echo "json"
            ;;
        csv)
            echo "csv"
            ;;
        *)
            echo "text"  # Default fallback
            ;;
    esac
}

# Function to create upload directory
create_upload_dir() {
    if [ ! -d "$UPLOAD_DIR" ]; then
        print_info "Creating upload directory: $UPLOAD_DIR"
        mkdir -p "$UPLOAD_DIR"
    fi
}

# Function to process a single file
process_file() {
    local file="$1"
    local processing_type="$2"
    
    # Check if file exists
    if [ ! -f "$file" ]; then
        print_error "File not found: $file"
        return 1
    fi
    
    # Validate file type
    if ! validate_file_type "$file"; then
        print_error "Unsupported file type: $file (only .txt, .json, .csv are supported)"
        return 1
    fi
    
    # Auto-detect processing type if not provided
    if [ -z "$processing_type" ]; then
        processing_type=$(detect_processing_type "$file")
        print_info "Auto-detected processing type: $processing_type"
    fi
    
    print_info "Processing file: $file (type: $processing_type)"
    
    # Call Python script to handle the actual upload processing
    if python3 "$PYTHON_SCRIPT" "$file" "$processing_type"; then
        print_success "Successfully queued: $file"
        return 0
    else
        print_error "Failed to process: $file"
        return 1
    fi
}

# Main script logic
main() {
    # Check arguments
    if [ $# -eq 0 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
        show_usage
        exit 0
    fi
    
    local file_pattern="$1"
    local processing_type="$2"
    
    # Check if we're in the right directory
    if [ ! -f "$PROJECT_ROOT/manage.py" ]; then
        print_error "This script must be run from the IvyBears project directory"
        print_error "Expected to find manage.py at: $PROJECT_ROOT/manage.py"
        exit 1
    fi
    
    # Create upload directory
    create_upload_dir
    
    # Check if Python script exists
    if [ ! -f "$PYTHON_SCRIPT" ]; then
        print_error "Python processing script not found: $PYTHON_SCRIPT"
        print_info "The script will be created automatically..."
    fi
    
    # Process files based on pattern
    local processed_count=0
    local failed_count=0
    
    # Handle wildcard patterns
    if [[ "$file_pattern" == *"*"* ]] || [[ "$file_pattern" == *"?"* ]]; then
        print_info "Processing files matching pattern: $file_pattern"
        
        # Use find to handle wildcards properly
        while IFS= read -r -d '' file; do
            if process_file "$file" "$processing_type"; then
                ((processed_count++))
            else
                ((failed_count++))
            fi
        done < <(find . -name "$file_pattern" -type f -print0 2>/dev/null)
        
        if [ $processed_count -eq 0 ] && [ $failed_count -eq 0 ]; then
            print_warning "No files found matching pattern: $file_pattern"
            exit 1
        fi
    else
        # Handle single file
        if process_file "$file_pattern" "$processing_type"; then
            ((processed_count++))
        else
            ((failed_count++))
        fi
    fi
    
    # Summary
    print_info "Processing complete!"
    print_info "Successfully processed: $processed_count files"
    if [ $failed_count -gt 0 ]; then
        print_warning "Failed to process: $failed_count files"
    fi
    
    if [ $processed_count -gt 0 ]; then
        print_info "Check the admin panel at http://127.0.0.1:8000/admin_panel/task_monitoring/ to monitor progress"
    fi
}

# Run main function
main "$@"