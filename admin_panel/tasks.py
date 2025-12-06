import os
import hashlib
import json
from datetime import datetime
from typing import Dict, List, Tuple, Any
from celery import shared_task, Task
from celery.utils.log import get_task_logger
from django.conf import settings
from django.utils import timezone
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from chatbot.question_bank_service import QuestionBankService
from admin_panel.models import FileUploadTask

logger = get_task_logger(__name__)


class CallbackTask(Task):
    """Base task class with callback functionality"""
    
    def on_success(self, retval, task_id, args, kwargs):
        """Success callback"""
        logger.info(f"Task {task_id} completed successfully")
        
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Failure callback"""
        logger.error(f"Task {task_id} failed: {exc}")
        
        # Update task status in database
        try:
            if args and len(args) > 0:
                task_id_arg = args[0]
                upload_task = FileUploadTask.objects.get(id=task_id_arg)
                upload_task.mark_as_failed(str(exc))
        except Exception as update_exc:
            logger.error(f"Failed to update task status: {update_exc}")


@shared_task(base=CallbackTask, bind=True)
def process_directory_task(self, upload_task_id: int) -> Dict[str, any]:
    """
    Process all files in a directory by creating individual file processing tasks
    
    Args:
        upload_task_id: ID of the FileUploadTask instance for directory processing
        
    Returns:
        Dictionary with processing results
    """
    logger.info(f"Starting directory processing for task {upload_task_id}")
    
    try:
        # Get the upload task
        upload_task = FileUploadTask.objects.get(id=upload_task_id)
        upload_task.mark_as_processing()
        
        directory_path = upload_task.directory_path
        if not directory_path:
            raise ValueError("Directory path is required for directory processing")
        
        if not os.path.exists(directory_path):
            raise ValueError(f"Directory does not exist: {directory_path}")
        
        if not os.path.isdir(directory_path):
            raise ValueError(f"Path is not a directory: {directory_path}")
        
        # Supported file extensions
        supported_extensions = ['.txt', '.json', '.csv']
        
        # Find all supported files in the directory
        files_to_process = []
        total_size = 0
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                
                if file_ext in supported_extensions:
                    file_size = os.path.getsize(file_path)
                    files_to_process.append({
                        'path': file_path,
                        'name': file,
                        'size': file_size,
                        'extension': file_ext
                    })
                    total_size += file_size
        
        if not files_to_process:
            upload_task.mark_as_completed()
            return {
                'success': True,
                'message': f'No supported files found in directory: {directory_path}',
                'files_processed': 0,
                'total_files': 0
            }
        
        # Update task with total count and size
        upload_task.total_items = len(files_to_process)
        upload_task.file_size = total_size
        upload_task.save(update_fields=['total_items', 'file_size'])
        
        logger.info(f"Found {len(files_to_process)} files to process in {directory_path}")
        
        # Create individual file processing tasks
        created_tasks = []
        success_count = 0
        error_count = 0
        
        for i, file_info in enumerate(files_to_process):
            try:
                # Calculate file hash
                with open(file_info['path'], 'rb') as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()[:8]
                
                # Create individual file upload task
                individual_task = FileUploadTask.objects.create(
                    original_filename=file_info['name'],
                    file_path=file_info['path'],
                    file_size=file_info['size'],
                    file_hash=file_hash,
                    processing_type='training_data',  # Default to training data processing
                    status='queued',
                    total_items=1,
                    processed_items=0,
                    success_count=0,
                    error_count=0,
                    uploaded_by=upload_task.uploaded_by
                )
                
                # Queue appropriate processing task based on file extension
                if file_info['extension'] == '.txt':
                    task = process_training_data_task.delay(individual_task.id)
                elif file_info['extension'] == '.json':
                    task = process_json_file_upload.delay(individual_task.id)
                elif file_info['extension'] == '.csv':
                    # For now, mark as failed since CSV processing isn't fully implemented
                    individual_task.mark_as_failed("CSV processing not yet implemented")
                    error_count += 1
                    continue
                
                # Update individual task with Celery task ID
                individual_task.celery_task_id = task.id
                individual_task.save(update_fields=['celery_task_id'])
                
                created_tasks.append({
                    'file': file_info['name'],
                    'task_id': individual_task.id,
                    'celery_task_id': task.id
                })
                
                success_count += 1
                
                # Update progress
                upload_task.processed_items = i + 1
                upload_task.success_count = success_count
                upload_task.error_count = error_count
                upload_task.save(update_fields=['processed_items', 'success_count', 'error_count'])
                
                logger.info(f"Created task for file: {file_info['name']} (Task ID: {individual_task.id})")
                
            except Exception as file_error:
                logger.error(f"Error creating task for file {file_info['name']}: {file_error}")
                error_count += 1
                upload_task.error_count = error_count
                upload_task.save(update_fields=['error_count'])
        
        # Mark directory processing task as completed
        upload_task.mark_as_completed()
        
        result = {
            'success': True,
            'message': f'Directory processing completed. Created {success_count} file processing tasks.',
            'directory_path': directory_path,
            'total_files_found': len(files_to_process),
            'tasks_created': success_count,
            'errors': error_count,
            'created_tasks': created_tasks
        }
        
        logger.info(f"Directory processing completed for task {upload_task_id}: {result}")
        return result
        
    except FileUploadTask.DoesNotExist:
        error_msg = f"FileUploadTask with id {upload_task_id} not found"
        logger.error(error_msg)
        return {
            'success': False,
            'error': error_msg
        }
    except Exception as e:
        error_msg = f"Error processing directory: {str(e)}"
        logger.error(error_msg)
        
        try:
            upload_task = FileUploadTask.objects.get(id=upload_task_id)
            upload_task.mark_as_failed(error_msg)
        except:
            pass
        
        return {
            'success': False,
            'error': error_msg
        }


@shared_task(base=CallbackTask, bind=True)
def process_training_data_task(self, upload_task_id: int) -> Dict[str, any]:
    """
    Process training data using the training data processing script
    
    Args:
        upload_task_id: ID of the FileUploadTask instance
        
    Returns:
        Dictionary with processing results
    """
    logger.info(f"Starting training data processing for task {upload_task_id}")
    
    try:
        # Get the upload task
        upload_task = FileUploadTask.objects.get(id=upload_task_id)
        
        # Update status to processing
        upload_task.mark_as_processing()
        upload_task.celery_task_id = self.request.id
        upload_task.save(update_fields=['celery_task_id'])
        
        # Import the training data processor
        from chatbot.process_training_data import process_training_data
        
        # Get the file path
        file_path = upload_task.file_path
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Processing training data file: {file_path}")
        
        # Create a progress callback function
        def progress_callback(processed: int, total: int, success: int, errors: int):
            """Callback to update task progress"""
            try:
                upload_task.refresh_from_db()
                upload_task.update_progress(
                    processed_items=processed,
                    success_count=success,
                    error_count=errors
                )
                logger.info(f"Progress update: {processed}/{total} processed, {success} success, {errors} errors")
            except Exception as e:
                logger.error(f"Error updating progress: {e}")
        
        # Process the training data
        result = process_training_data(
            file_path=file_path,
            progress_callback=progress_callback
        )
        
        # Update final status
        if result.get('success', False):
            upload_task.mark_as_completed(
                success_count=result.get('processed_count', 0),
                error_count=result.get('error_count', 0)
            )
            
            logger.info(f"Training data processing completed successfully: {result}")
            
            return {
                'status': 'completed',
                'message': result.get('message', 'Training data processed successfully'),
                'processed_count': result.get('processed_count', 0),
                'error_count': result.get('error_count', 0),
                'total_items': result.get('total_items', 0)
            }
        else:
            error_msg = result.get('error', 'Unknown error occurred')
            upload_task.mark_as_failed(error_msg)
            raise Exception(error_msg)
            
    except FileUploadTask.DoesNotExist:
        logger.error(f"FileUploadTask with ID {upload_task_id} not found")
        raise
        
    except Exception as e:
        logger.error(f"Error processing training data: {e}")
        if 'upload_task' in locals():
            upload_task.mark_as_failed(str(e))
        raise


@shared_task(base=CallbackTask, bind=True)
def process_text_file_upload(self, upload_task_id: int) -> Dict[str, any]:
    """
    Process uploaded text file containing questions
    
    Args:
        upload_task_id: ID of the FileUploadTask instance
        
    Returns:
        Dictionary with processing results
    """
    logger.info(f"Starting text file processing for task {upload_task_id}")
    
    try:
        # Get the upload task
        upload_task = FileUploadTask.objects.get(id=upload_task_id)
        
        # Update status to processing
        upload_task.mark_as_processing()
        upload_task.celery_task_id = self.request.id
        upload_task.save(update_fields=['celery_task_id'])
        
        # Read the file
        file_path = upload_task.file_path
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"Read file with {len(content)} characters")
        
        # Parse questions from text
        questions = parse_questions_from_text(content)
        total_questions = len(questions)
        
        logger.info(f"Found {total_questions} questions in file")
        
        # Update task with total items
        upload_task.total_items = total_questions
        upload_task.save(update_fields=['total_items'])
        
        if total_questions == 0:
            upload_task.mark_as_completed(success_count=0, error_count=0)
            return {
                'status': 'completed',
                'message': 'No questions found in file',
                'total_questions': 0,
                'success_count': 0,
                'error_count': 0
            }
        
        # Initialize question bank service
        question_bank = QuestionBankService()
        
        # Process each question
        success_count = 0
        error_count = 0
        processed_items = 0
        
        for i, question_data in enumerate(questions):
            try:
                # Extract question and metadata
                question_text = question_data['question']
                category = question_data.get('category', 'General')
                tags = question_data.get('tags', ['imported', 'text-file'])
                
                # Generate AI answer using ask_ada_chatbot
                logger.info(f"Generating AI answer for question {i+1}: {question_text[:50]}...")
                try:
                    from chatbot.ada_services import ask_ada_chatbot
                    answer_text = ask_ada_chatbot(question_text, lang="en")
                    if not answer_text:
                        answer_text = "Unable to generate answer - please review manually"
                        logger.warning(f"Empty response from ask_ada_chatbot for question {i+1}")
                except Exception as ai_error:
                    logger.error(f"Error generating AI answer for question {i+1}: {ai_error}")
                    answer_text = "Error generating answer - please review manually"
                
                # Add question and AI-generated answer to question bank
                result = question_bank.add_question(
                    question=question_text,
                    answer=answer_text,  # AI-generated answer
                    category=category,
                    tags=tags + ['ai-generated']  # Add tag to indicate AI-generated answer
                )
                
                if result:  # result is a UUID string if successful
                    success_count += 1
                    logger.info(f"Successfully added question {i+1} with AI answer: {question_text[:50]}... (ID: {result})")
                else:
                    error_count += 1
                    logger.warning(f"Failed to add question {i+1}: {question_text[:50]}...")
                
                processed_items += 1
                
                # Update progress every 5 questions
                if (i + 1) % 5 == 0:
                    upload_task.update_progress(
                        processed_items=processed_items,
                        success_count=success_count,
                        error_count=error_count
                    )
                
            except Exception as e:
                logger.error(f"Error processing question {i+1}: {e}")
                error_count += 1
                processed_items += 1
        
        # Final update
        upload_task.mark_as_completed(success_count=success_count, error_count=error_count)
        
        logger.info(f"Text file processing completed: {success_count} success, {error_count} errors")
        
        return {
            'status': 'completed',
            'message': f'Processed {total_questions} questions',
            'total_questions': total_questions,
            'success_count': success_count,
            'error_count': error_count
        }
        
    except FileUploadTask.DoesNotExist:
        logger.error(f"FileUploadTask with ID {upload_task_id} not found")
        raise
        
    except Exception as e:
        logger.error(f"Error processing text file: {e}")
        if 'upload_task' in locals():
            upload_task.mark_as_failed(str(e))
        raise


@shared_task(base=CallbackTask, bind=True)
def process_json_file_upload(self, upload_task_id: int) -> Dict[str, any]:
    """
    Process uploaded JSON file containing questions
    
    Args:
        upload_task_id: ID of the FileUploadTask instance
        
    Returns:
        Dictionary with processing results
    """
    logger.info(f"Starting JSON file processing for task {upload_task_id}")
    
    try:
        # Get the upload task
        upload_task = FileUploadTask.objects.get(id=upload_task_id)
        
        # Update status to processing
        upload_task.mark_as_processing()
        upload_task.celery_task_id = self.request.id
        upload_task.save(update_fields=['celery_task_id'])
        
        # Read the file
        file_path = upload_task.file_path
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"Loaded JSON data")
        
        # Handle different JSON formats
        questions = []
        if isinstance(data, list):
            # List of question objects
            questions = data
        elif isinstance(data, dict):
            if 'questions' in data:
                # Object with questions array
                questions = data['questions']
            else:
                # Single question object
                questions = [data]
        else:
            raise ValueError("Invalid JSON format")
        
        total_questions = len(questions)
        logger.info(f"Found {total_questions} questions in JSON")
        
        # Update task with total items
        upload_task.total_items = total_questions
        upload_task.save(update_fields=['total_items'])
        
        if total_questions == 0:
            upload_task.mark_as_completed(success_count=0, error_count=0)
            return {
                'status': 'completed',
                'message': 'No questions found in JSON file',
                'total_questions': 0,
                'success_count': 0,
                'error_count': 0
            }
        
        # Initialize question bank service
        question_bank = QuestionBankService()
        
        # Process each question
        success_count = 0
        error_count = 0
        processed_items = 0
        
        for i, q in enumerate(questions):
            try:
                question_text = q.get('question', '')
                answer_text = q.get('answer', '')
                category = q.get('category', 'General')
                tags = q.get('tags', ['imported', 'json-file'])
                
                if not question_text or not answer_text:
                    logger.warning(f"Skipping question {i+1}: missing question or answer")
                    error_count += 1
                    processed_items += 1
                    continue
                
                # Add to question bank
                result = question_bank.add_question(
                    question=question_text,
                    answer=answer_text,
                    category=category,
                    tags=tags if isinstance(tags, list) else []
                )
                
                if result:  # result is a UUID string if successful
                    success_count += 1
                    logger.info(f"Successfully added question {i+1}: {question_text[:50]}... (ID: {result})")
                else:
                    error_count += 1
                    logger.warning(f"Failed to add question {i+1}: {question_text[:50]}...")
                
                processed_items += 1
                
                # Update progress every 5 questions
                if (i + 1) % 5 == 0:
                    upload_task.update_progress(
                        processed_items=processed_items,
                        success_count=success_count,
                        error_count=error_count
                    )
                
            except Exception as e:
                logger.error(f"Error processing question {i+1}: {e}")
                error_count += 1
                processed_items += 1
        
        # Final update
        upload_task.mark_as_completed(success_count=success_count, error_count=error_count)
        
        logger.info(f"JSON file processing completed: {success_count} success, {error_count} errors")
        
        return {
            'status': 'completed',
            'message': f'Processed {total_questions} questions',
            'total_questions': total_questions,
            'success_count': success_count,
            'error_count': error_count
        }
        
    except FileUploadTask.DoesNotExist:
        logger.error(f"FileUploadTask with ID {upload_task_id} not found")
        raise
        
    except Exception as e:
        logger.error(f"Error processing JSON file: {e}")
        if 'upload_task' in locals():
            upload_task.mark_as_failed(str(e))
        raise


def parse_questions_from_text(content: str) -> List[Dict[str, any]]:
    """
    Parse questions from text content using ChatGPT for intelligent parsing
    
    Args:
        content: Text content containing questions
        
    Returns:
        List of question dictionaries
    """
    try:
        from langchain_openai import ChatOpenAI
        from langchain.prompts import ChatPromptTemplate
        import json
        
        # Initialize ChatGPT
        llm = ChatOpenAI(model="gpt-4o-mini")  # Using smaller model for cost efficiency
        
        # Create intelligent parsing prompt
        parsing_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intelligent document parser that extracts questions from text content.
Your task is to analyze the provided text and extract all questions, regardless of format.

Instructions:
1. Identify ALL questions in the text, regardless of format
2. Focus only on extracting the question text - ignore any answers in the text
3. Categorize questions appropriately based on their content
4. Preserve the original question wording
5. Handle various formats: numbered lists, bullet points, paragraphs, etc.
6. Extract questions that may not end with question marks but are clearly questions
7. Handle multi-line questions

Return the results in this exact JSON format:
{{
    "questions": [
        {{
            "question": "the complete question text",
            "answer": "Answer not provided in text",
            "category": "appropriate category (General, Science, History, etc.)",
            "tags": ["imported", "text-file", "intelligent-parsed"]
        }}
    ]
}}

Always set answer to "Answer not provided in text" since we will generate AI answers separately.
If no clear category exists, use "General".
"""),
            ("human", "Please parse this text content and extract all questions (ignore any answers in the text):\n\n{content}")
        ])
        
        # Create the parsing chain
        parsing_chain = parsing_prompt | llm
        
        # Get intelligent parsing result
        result = parsing_chain.invoke({"content": content})
        
        # Parse the JSON response
        try:
            parsed_data = json.loads(result.content)
            questions = parsed_data.get("questions", [])
            
            # Validate and clean the results
            validated_questions = []
            for q in questions:
                if q.get("question") and q.get("question").strip():
                    # Ensure all required fields are present
                    validated_q = {
                        "question": q.get("question", "").strip(),
                        "answer": q.get("answer", "Answer not provided in text").strip(),
                        "category": q.get("category", "General").strip(),
                        "tags": q.get("tags", ["imported", "text-file", "intelligent-parsed"])
                    }
                    validated_questions.append(validated_q)
            
            logger.info(f"ChatGPT successfully parsed {len(validated_questions)} questions from text")
            return validated_questions
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse ChatGPT response as JSON: {e}")
            logger.error(f"Raw response: {result.content}")
            # Fall back to regex parsing if ChatGPT response is invalid
            return parse_questions_from_text_fallback(content)
            
    except Exception as e:
        logger.error(f"Error using ChatGPT for parsing: {e}")
        # Fall back to regex parsing if ChatGPT fails
        return parse_questions_from_text_fallback(content)


def parse_questions_from_text_fallback(content: str) -> List[Dict[str, any]]:
    """
    Fallback regex-based parsing for when ChatGPT parsing fails
    
    Args:
        content: Text content containing questions
        
    Returns:
        List of question dictionaries
    """
    import re
    
    questions = []
    lines = content.strip().split('\n')
    
    # Pattern 1: Numbered questions (1., 2., etc.)
    numbered_pattern = re.compile(r'^\s*(\d+)\.\s*(.+)')
    
    # Pattern 2: Questions ending with ?
    question_pattern = re.compile(r'(.+\?)')
    
    # Pattern 3: Category detection
    category_pattern = re.compile(r'CATEGORY:\s*(.+)', re.IGNORECASE)
    
    current_category = "General"
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check for category
        category_match = category_pattern.search(line)
        if category_match:
            current_category = category_match.group(1).strip()
            continue
        
        # Check for numbered question
        numbered_match = numbered_pattern.match(line)
        if numbered_match:
            question_text = numbered_match.group(2).strip()
            if question_text:
                questions.append({
                    'question': question_text,
                    'answer': 'Answer not provided in text',
                    'category': current_category,
                    'tags': ['imported', 'text-file', 'numbered', 'fallback-parsed']
                })
            continue
        
        # Check for question ending with ?
        question_match = question_pattern.match(line)
        if question_match:
            question_text = question_match.group(1).strip()
            if question_text:
                questions.append({
                    'question': question_text,
                    'answer': 'Answer not provided in text',
                    'category': current_category,
                    'tags': ['imported', 'text-file', 'fallback-parsed']
                })
    
    return questions