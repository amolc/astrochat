#!/usr/bin/env python3
"""
Training Data Processing Module for Celery Integration

This module provides a wrapper function for the training data processing script
to be used with Celery tasks for background processing and progress monitoring.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Callable, Optional

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import the training data processor
from scripts.process_training_data import TrainingDataProcessor


def process_training_data(
    file_path: str, 
    progress_callback: Optional[Callable[[int, int, int, int], None]] = None
) -> Dict[str, Any]:
    """
    Process training data file with progress tracking for Celery integration.
    
    Args:
        file_path: Path to the training data file to process
        progress_callback: Optional callback function for progress updates
                          Signature: (processed, total, success, errors) -> None
    
    Returns:
        Dictionary with processing results:
        {
            'success': bool,
            'message': str,
            'processed_count': int,
            'error_count': int,
            'total_items': int,
            'question_id': str (if successful)
        }
    """
    try:
        # Initialize the processor
        processor = TrainingDataProcessor()
        
        # Check if file exists
        if not os.path.exists(file_path):
            return {
                'success': False,
                'error': f'File not found: {file_path}',
                'processed_count': 0,
                'error_count': 1,
                'total_items': 1
            }
        
        # For single file processing, we have 1 total item
        total_items = 1
        processed_count = 0
        success_count = 0
        error_count = 0
        
        # Call progress callback with initial state
        if progress_callback:
            progress_callback(processed_count, total_items, success_count, error_count)
        
        # Process the file
        result = processor.process_file(file_path)
        
        # Update counters based on result
        processed_count = 1
        if result:
            success_count = 1
            error_count = 0
        else:
            success_count = 0
            error_count = 1
        
        # Call progress callback with final state
        if progress_callback:
            progress_callback(processed_count, total_items, success_count, error_count)
        
        if result:
            return {
                'success': True,
                'message': f'Successfully processed training data file: {os.path.basename(file_path)}',
                'processed_count': processed_count,
                'error_count': error_count,
                'total_items': total_items
            }
        else:
            return {
                'success': False,
                'error': f'Failed to process training data file: {os.path.basename(file_path)}',
                'processed_count': processed_count,
                'error_count': error_count,
                'total_items': total_items
            }
            
    except Exception as e:
        # Update error count and call progress callback
        error_count = 1
        processed_count = 1
        
        if progress_callback:
            progress_callback(processed_count, total_items, success_count, error_count)
        
        return {
            'success': False,
            'error': f'Error processing training data: {str(e)}',
            'processed_count': processed_count,
            'error_count': error_count,
            'total_items': total_items
        }


def process_training_data_directory(
    directory_path: str,
    progress_callback: Optional[Callable[[int, int, int, int], None]] = None
) -> Dict[str, Any]:
    """
    Process all training data files in a directory with progress tracking.
    
    Args:
        directory_path: Path to the directory containing training data files
        progress_callback: Optional callback function for progress updates
    
    Returns:
        Dictionary with processing results
    """
    try:
        # Initialize the processor
        processor = TrainingDataProcessor()
        
        # Check if directory exists
        if not os.path.exists(directory_path):
            return {
                'success': False,
                'error': f'Directory not found: {directory_path}',
                'processed_count': 0,
                'error_count': 1,
                'total_items': 1
            }
        
        # Get all .txt files in the directory
        txt_files = list(Path(directory_path).glob('*.txt'))
        total_items = len(txt_files)
        
        if total_items == 0:
            return {
                'success': True,
                'message': 'No .txt files found in directory',
                'processed_count': 0,
                'error_count': 0,
                'total_items': 0
            }
        
        processed_count = 0
        success_count = 0
        error_count = 0
        
        # Process each file
        for file_path in txt_files:
            try:
                # Call progress callback before processing
                if progress_callback:
                    progress_callback(processed_count, total_items, success_count, error_count)
                
                # Process the file
                result = processor.process_file(str(file_path))
                
                processed_count += 1
                if result:
                    success_count += 1
                else:
                    error_count += 1
                    
            except Exception as e:
                processed_count += 1
                error_count += 1
        
        # Final progress callback
        if progress_callback:
            progress_callback(processed_count, total_items, success_count, error_count)
        
        return {
            'success': True,
            'message': f'Processed {processed_count} files from directory: {os.path.basename(directory_path)}',
            'processed_count': processed_count,
            'error_count': error_count,
            'total_items': total_items,
            'success_count': success_count
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f'Error processing directory: {str(e)}',
            'processed_count': 0,
            'error_count': 1,
            'total_items': 1
        }