"""
Admin interface for Question Bank Management
"""

from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from chatbot.question_bank_service import QuestionBankService
import json
from datetime import datetime
import csv
import io
from admin_panel.tasks import process_text_file_upload, process_json_file_upload, process_training_data_task


class QuestionBankAdmin:
    """Custom admin for question bank management"""
    
    def __init__(self):
        self.question_bank = QuestionBankService()
    
    def get_all_entries(self):
        """Get all question bank entries"""
        try:
            # Scroll through the entire collection to retrieve all entries
            result = []
            offset = None

            while True:
                points, next_offset = self.question_bank.client.scroll(
                    collection_name=self.question_bank.collection_name,
                    limit=200,  # Fetch in manageable batches
                    with_payload=True,
                    with_vectors=False,
                    offset=offset
                )

                for point in points:
                    entry = {
                        'id': point.id,
                        'question': point.payload.get('question', ''),
                        'answer': point.payload.get('answer', ''),
                        'category': point.payload.get('category', ''),
                        'tags': point.payload.get('tags', []),
                        'positive_feedback': point.payload.get('positive_feedback', 0),
                        'negative_feedback': point.payload.get('negative_feedback', 0),
                        'created_at': point.payload.get('created_at', ''),
                        'updated_at': point.payload.get('updated_at', '')
                    }
                    result.append(entry)

                if next_offset is None:
                    break
                offset = next_offset

            return result
        except Exception as e:
            messages.error(None, f"Error loading question bank entries: {str(e)}")
            return []
    
    def get_stats(self):
        """Get question bank statistics"""
        entries = self.get_all_entries()
        
        # Calculate statistics
        total_positive = sum(entry.get('positive_feedback', 0) for entry in entries)
        total_negative = sum(entry.get('negative_feedback', 0) for entry in entries)
        
        return {
            'total_entries': len(entries),
            'total_positive_feedback': total_positive,
            'total_negative_feedback': total_negative,
        }
    
    def get_categories(self):
        """Get all unique categories"""
        entries = self.get_all_entries()
        categories = set()
        
        for entry in entries:
            category = entry.get('category', '')
            if category:
                categories.add(category)
        
        return sorted(list(categories))
    
    def list_view(self, request):
        """View for listing question bank entries"""
        try:
            # Get filter parameters
            category = (request.GET.get('category', '') or '').strip()
            search_query = (request.GET.get('search', '') or '').strip()
            
            # Decide retrieval strategy: semantic search when searching, otherwise list all
            if search_query:
                # Use semantic search for relevant matches; include category filter if selected
                entries = self.question_bank.search_questions(
                    query=search_query,
                    limit=100,
                    threshold=None,  # no threshold to ensure we get best matches
                    category=category if category else None
                )
                print(f"Semantic search for '{search_query}' returned {len(entries)} entries")

                # Fallback to substring search if semantic returns no results
                if not entries:
                    all_entries = self.get_all_entries()
                    if category:
                        all_entries = [e for e in all_entries if e.get('category', '') == category]
                    sq = search_query.lower()
                    entries = [e for e in all_entries if sq in e.get('question', '').lower() or sq in e.get('answer', '').lower()]
                    print(f"Fallback substring search returned {len(entries)} entries")
            else:
                # Get all entries and apply category filter client-side
                entries = self.get_all_entries()
                print(f"Retrieved {len(entries)} entries from question bank")
                if category:
                    entries = [e for e in entries if e.get('category', '') == category]
            
            # Get statistics and categories
            stats = self.get_stats()
            categories = self.get_categories()
            
            context = {
                'title': 'Question Bank Management',
                'entries': entries,
                'stats': stats,
                'categories': categories,
                'selected_category': category,
                'search_query': search_query,
                'opts': type('MockOpts', (), {
                    'verbose_name': 'Question Bank Entry',
                    'verbose_name_plural': 'Question Bank Entries',
                    'app_label': 'admin_panel'
                })()
            }
            
            return render(request, 'admin/question_bank/list.html', context)
        except Exception as e:
            messages.error(request, f"Error loading question bank entries: {str(e)}")
            return redirect('admin:index')
    
    def detail_view(self, request):
        """View for getting question details via AJAX"""
        try:
            entry_id = request.GET.get('id')
            if not entry_id:
                return JsonResponse({'error': 'No entry ID provided'}, status=400)
            
            # Get entry details from Qdrant
            points = self.question_bank.client.retrieve(
                collection_name=self.question_bank.collection_name,
                ids=[entry_id],
                with_payload=True
            )
            
            if not points:
                return JsonResponse({'error': 'Entry not found'}, status=404)
            
            point = points[0]
            entry = {
                'id': point.id,
                'question': point.payload.get('question', ''),
                'answer': point.payload.get('answer', ''),
                'category': point.payload.get('category', ''),
                'tags': point.payload.get('tags', []),
                'positive_feedback': point.payload.get('positive_feedback', 0),
                'negative_feedback': point.payload.get('negative_feedback', 0),
                'created_at': point.payload.get('created_at', ''),
                'updated_at': point.payload.get('updated_at', '')
            }
            
            return JsonResponse(entry)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def add_view(self, request):
        """View for adding a new question"""
        if request.method == 'POST':
            try:
                question = request.POST.get('question', '')
                # Accept optional custom answer from the form
                posted_answer = request.POST.get('answer', '')
                category = request.POST.get('category', '')
                new_category = request.POST.get('new_category', '')
                tags_str = request.POST.get('tags', '')
                
                # Use new category if provided
                if new_category:
                    category = new_category
                
                # Parse tags
                tags = [tag.strip() for tag in tags_str.split(',')] if tags_str else []
                
                # Determine final answer: use posted if provided, else generate
                if posted_answer and posted_answer.strip():
                    answer = posted_answer.strip()
                else:
                    # Directly call ask_ada_chatbot function for answer generation
                    try:
                        from chatbot.ada_services import ask_ada_chatbot
                        import logging
                        
                        logger = logging.getLogger(__name__)
                        logger.info(f"Directly calling ask_ada_chatbot for new question: {question[:50]}...")
                        
                        answer = ask_ada_chatbot(question, lang="en")
                        
                        if not answer:
                            logger.error("Empty response received from ask_ada_chatbot")
                            raise Exception("Empty response from chatbot")
                            
                        logger.info(f"Successfully generated answer for new question")
                        
                    except Exception as e:
                        import traceback
                        error_details = traceback.format_exc()
                        logger = logging.getLogger(__name__)
                        logger.error(f"Error in answer generation: {error_details}")
                        messages.error(request, f"Error generating answer: {str(e)}")
                        answer = "Error generating answer. Please try again."
                
                # Add question to question bank
                entry_id = self.question_bank.add_question(
                    question=question,
                    answer=answer,
                    category=category,
                    tags=tags
                )
                
                # Tailor success message based on whether custom answer was used
                if posted_answer and posted_answer.strip():
                    messages.success(request, f"Question added successfully with ID: {entry_id} (custom answer)")
                else:
                    messages.success(request, f"Question added successfully with ID: {entry_id} (answer generated by Ada)")
            except Exception as e:
                messages.error(request, f"Error adding question: {str(e)}")
        
        return redirect('admin_panel:question_bank_list')
    
    def _handle_directory_processing(self, request):
        """Handle directory processing requests"""
        try:
            import os
            from django.conf import settings
            from admin_panel.models import FileUploadTask
            from admin_panel.tasks import process_directory_task
            
            directory_path = request.POST.get('directory_path', '').strip()
            if not directory_path:
                messages.error(request, "Directory path is required for directory processing")
                return redirect('admin_panel:question_bank_list')
            
            # Validate directory exists
            if not os.path.exists(directory_path):
                messages.error(request, f"Directory does not exist: {directory_path}")
                return redirect('admin_panel:question_bank_list')
            
            if not os.path.isdir(directory_path):
                messages.error(request, f"Path is not a directory: {directory_path}")
                return redirect('admin_panel:question_bank_list')
            
            # Create directory processing task record
            upload_task = FileUploadTask.objects.create(
                original_filename="",  # Not applicable for directory processing
                file_path="",  # Not applicable for directory processing
                directory_path=directory_path,
                file_size=0,  # Will be calculated during processing
                file_hash="",  # Not applicable for directory processing
                processing_type='directory_processing',
                status='queued',
                total_items=0,  # Will be calculated during processing
                processed_items=0,
                success_count=0,
                error_count=0,
                uploaded_by=request.user if request.user.is_authenticated else None
            )
            
            # Start Celery task for directory processing
            task = process_directory_task.delay(upload_task.id)
            
            # Update task with Celery task ID
            upload_task.celery_task_id = task.id
            upload_task.save(update_fields=['celery_task_id'])
            
            messages.success(request, f"Directory processing queued successfully! Task ID: {task.id}. Processing will begin shortly.")
            messages.info(request, f"Processing directory: {directory_path}")
            messages.info(request, "You can check the status in the Task Status section below.")
            
            return redirect('admin_panel:question_bank_list')
            
        except Exception as e:
            messages.error(request, f"Error setting up directory processing: {str(e)}")
            return redirect('admin_panel:question_bank_list')
    
    def delete_view(self, request):
        """View for deleting a question"""
        if request.method == 'POST':
            try:
                entry_id = request.POST.get('id')
                if not entry_id:
                    return JsonResponse({'success': False, 'error': 'No entry ID provided'})
                
                # Delete question from question bank
                success = self.question_bank.delete_question(entry_id)
                
                if success:
                    return JsonResponse({'success': True})
                else:
                    return JsonResponse({'success': False, 'error': 'Failed to delete question'})
            except Exception as e:
                return JsonResponse({'success': False, 'error': str(e)})
        
        return JsonResponse({'success': False, 'error': 'Invalid request method'})
    
    def export_view(self, request):
        """View for exporting questions"""
        try:
            entries = self.get_all_entries()
            
            # Format for export
            export_data = []
            for entry in entries:
                export_data.append({
                    'question': entry.get('question', ''),
                    'answer': entry.get('answer', ''),
                    'category': entry.get('category', ''),
                    'tags': entry.get('tags', []),
                    'positive_feedback': entry.get('positive_feedback', 0),
                    'negative_feedback': entry.get('negative_feedback', 0),
                    'created_at': entry.get('created_at', ''),
                    'updated_at': entry.get('updated_at', '')
                })
            
            # Create JSON response
            response = JsonResponse(export_data, safe=False)
            response['Content-Disposition'] = f'attachment; filename="question_bank_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json"'
            
            return response
        except Exception as e:
            messages.error(request, f"Error exporting questions: {str(e)}")
            return redirect('admin_panel:question_bank_list')
    
    def feedback_view(self, request):
        """Handle feedback for a question - updates only the vector database"""
        if request.method == 'POST':
            try:
                question_id = request.POST.get('id')
                feedback_type = request.POST.get('feedback_type')
                
                # Determine if feedback is positive or negative
                positive = feedback_type == 'positive'
                
                # Use the dedicated update_feedback method to update only the vector database
                success = self.question_bank.update_feedback(question_id, positive=positive)
                
                if not success:
                    return JsonResponse({'error': 'Question not found'}, status=404)
                
                # Get the updated question to return current feedback counts
                question = self.question_bank.get_question_by_id(question_id)
                if not question:
                    return JsonResponse({'error': 'Question not found after update'}, status=404)
                
                return JsonResponse({
                    'success': True,
                    'positive_feedback': question['positive_feedback'],
                    'negative_feedback': question['negative_feedback']
                })
            except Exception as e:
                return JsonResponse({'error': str(e)}, status=500)
        
        return JsonResponse({'error': 'Invalid request method'}, status=400)
    
    def regenerate_view(self, request):
        """Regenerate answer for a question by directly calling ask_ada_chatbot"""
        if request.method == 'POST':
            try:
                question_id = request.POST.get('id')
                suggestion = request.POST.get('suggestion', '')
                
                # Get the current question
                question = self.question_bank.get_question_by_id(question_id)
                if not question:
                    return JsonResponse({'error': 'Question not found'}, status=404)
                
                # Prepare the query with the suggestion if provided
                query = question['question']
                if suggestion:
                    query = f"{query}\n\nSuggestions for improvement: {suggestion}"
                
                # Directly call ask_ada_chatbot function instead of using API
                try:
                    from chatbot.ada_services import ask_ada_chatbot
                    import logging
                    
                    logger = logging.getLogger(__name__)
                    logger.info(f"Directly calling ask_ada_chatbot for question ID: {question_id}")
                    
                    new_answer = ask_ada_chatbot(query, lang='en')
                    
                    if not new_answer:
                        logger.error("Empty response received from ask_ada_chatbot")
                        raise Exception("Empty response from chatbot")
                        
                    logger.info(f"Successfully generated new answer for question ID: {question_id}")
                    
                except Exception as e:
                    import traceback
                    error_details = traceback.format_exc()
                    print(f"Error in regenerate_view: {error_details}")
                    raise Exception(f"Failed to generate answer: {str(e)}")
                
                # Update the question with the new answer
                question['answer'] = new_answer
                question['updated_at'] = datetime.now().isoformat()
                
                # Update the question in the database
                self.question_bank.update_question(question_id, question)
                
                return JsonResponse({
                    'success': True,
                    'answer': new_answer
                })
            except Exception as e:
                return JsonResponse({'error': str(e)}, status=500)
        
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    def generate_answer_view(self, request):
        """Generate an answer for a provided question (for new entries)"""
        if request.method == 'POST':
            try:
                question = request.POST.get('question', '').strip()
                suggestion = request.POST.get('suggestion', '').strip()
                if not question:
                    return JsonResponse({'success': False, 'error': 'Question is required'}, status=400)

                # Prepare query with optional suggestion
                query = question
                if suggestion:
                    query = f"{query}\n\nSuggestions for improvement: {suggestion}"

                # Call Ada chatbot directly
                try:
                    from chatbot.ada_services import ask_ada_chatbot
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.info("Generating answer for new question via Ada")
                    answer = ask_ada_chatbot(query, lang='en')
                    if not answer:
                        return JsonResponse({'success': False, 'error': 'Empty response from chatbot'}, status=500)
                except Exception as e:
                    return JsonResponse({'success': False, 'error': str(e)}, status=500)

                return JsonResponse({'success': True, 'answer': answer})
            except Exception as e:
                return JsonResponse({'success': False, 'error': str(e)}, status=500)

        return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)
    
    def import_view(self, request):
        """View for importing questions"""
        if request.method == 'POST':
            try:
                # Check processing mode
                processing_mode = request.POST.get('processing_mode', 'single_file')
                
                if processing_mode == 'directory':
                    # Handle directory processing
                    return self._handle_directory_processing(request)
                else:
                    # Handle single file upload
                    import_file = request.FILES.get('importFile')
                    if not import_file:
                        messages.error(request, "No file provided for import")
                        return redirect('admin_panel:question_bank_list')
                    
                    # Determine file type
                    file_name = import_file.name.lower()
                    file_size = import_file.size
                    
                    # Check if file is large (over 1MB) or if user wants async processing
                    is_large_file = file_size > 1024 * 1024  # 1MB
                    force_async = request.POST.get('async_processing') == 'true'
                    
                    if is_large_file or force_async:
                        # Handle large files with Celery
                        return self._handle_async_file_upload(request, import_file, file_name)
                    else:
                        # Handle small files synchronously (existing logic)
                        return self._handle_sync_file_upload(request, import_file, file_name)
            
            except Exception as e:
                messages.error(request, f"Error importing questions: {str(e)}")
        
        return redirect('admin_panel:question_bank_list')
    
    def _handle_async_file_upload(self, request, import_file, file_name):
        """Handle large file uploads asynchronously using Celery"""
        try:
            import os
            import hashlib
            from django.conf import settings
            from admin_panel.models import FileUploadTask
            from admin_panel.tasks import process_text_file_upload, process_json_file_upload
            
            # Create unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_hash = hashlib.md5(import_file.read()).hexdigest()[:8]
            import_file.seek(0)  # Reset file pointer
            
            safe_filename = f"{timestamp}_{file_hash}_{import_file.name}"
            
            # Determine file type and destination
            if file_name.endswith('.txt'):
                dest_dir = os.path.join(settings.DATA_DIR, 'uploads', 'queued')
                file_type = 'text'
            elif file_name.endswith('.json'):
                dest_dir = os.path.join(settings.DATA_DIR, 'uploads', 'queued')
                file_type = 'json'
            elif file_name.endswith('.csv'):
                dest_dir = os.path.join(settings.DATA_DIR, 'uploads', 'queued')
                file_type = 'csv'
            else:
                messages.error(request, "Unsupported file format. Please upload a JSON, CSV, or TXT file.")
                return redirect('admin_panel:question_bank_list')
            
            # Ensure directory exists
            os.makedirs(dest_dir, exist_ok=True)
            
            # Save file to data directory
            file_path = os.path.join(dest_dir, safe_filename)
            with open(file_path, 'wb+') as destination:
                for chunk in import_file.chunks():
                    destination.write(chunk)
            
            # Create upload task record
            upload_task = FileUploadTask.objects.create(
                filename=import_file.name,
                file_path=file_path,
                file_size=import_file.size,
                file_hash=file_hash,
                file_type=file_type,
                status='queued',
                total_items=0,
                processed_items=0,
                success_count=0,
                error_count=0,
                uploaded_by=request.user if request.user.is_authenticated else None
            )
            
            # Start Celery task based on file type
            if file_type == 'text':
                task = process_text_file_upload.delay(upload_task.id)
            elif file_type == 'json':
                task = process_json_file_upload.delay(upload_task.id)
            elif file_type == 'training_data':
                task = process_training_data_task.delay(upload_task.id)
            else:
                # For CSV, we'll implement this later
                upload_task.mark_as_failed("CSV async processing not yet implemented")
                messages.error(request, "CSV async processing not yet implemented. Please use sync processing for now.")
                return redirect('admin_panel:question_bank_list')
            
            # Update task with Celery task ID
            upload_task.celery_task_id = task.id
            upload_task.save(update_fields=['celery_task_id'])
            
            messages.success(request, f"File upload queued successfully! Task ID: {task.id}. Processing will begin shortly.")
            messages.info(request, "You can check the status in the Task Status section below.")
            
            return redirect('admin_panel:question_bank_list')
            
        except Exception as e:
            messages.error(request, f"Error queuing file upload: {str(e)}")
            return redirect('admin_panel:question_bank_list')
    
    def _handle_sync_file_upload(self, request, import_file, file_name):
        """Handle small file uploads synchronously (existing logic)"""
        if file_name.endswith('.json'):
            # Process JSON file
            data = json.loads(import_file.read().decode('utf-8'))
            
            # Validate data format
            if not isinstance(data, list):
                messages.error(request, "Invalid JSON format. Expected an array of objects.")
                return redirect('admin_panel:question_bank_list')
            
            # Import questions
            success_count, error_count = self.question_bank.bulk_import_questions(data)
            
            messages.success(request, f"Import completed: {success_count} questions imported successfully, {error_count} failed.")
        
        elif file_name.endswith('.csv'):
            # Process CSV file
            csv_data = import_file.read().decode('utf-8')
            reader = csv.DictReader(io.StringIO(csv_data))
            
            # Convert CSV to list of dicts
            data = []
            for row in reader:
                # Process tags if present
                tags = []
                if 'tags' in row and row['tags']:
                    tags = [tag.strip() for tag in row['tags'].split(',')]
                
                data.append({
                    'question': row.get('question', ''),
                    'answer': row.get('answer', ''),
                    'category': row.get('category', ''),
                    'tags': tags
                })
            
            # Import questions
            success_count, error_count = self.question_bank.bulk_import_questions(data)
            
            messages.success(request, f"Import completed: {success_count} questions imported successfully, {error_count} failed.")
        
        elif file_name.endswith('.txt'):
            # Process text file - extract questions
            text_content = import_file.read().decode('utf-8')
            success_count, error_count = self._import_text_questions(text_content)
            
            messages.success(request, f"Text file import completed: {success_count} questions imported successfully, {error_count} failed.")
        
        else:
            messages.error(request, "Unsupported file format. Please upload a JSON, CSV, or TXT file.")
        
        return redirect('admin_panel:question_bank_list')
    
    def _import_text_questions(self, text_content):
        """Helper method to import questions from text file content"""
        try:
            import re
            from chatbot.ada_services import ask_ada_chatbot
            
            # Extract questions using regex - look for numbered questions or lines ending with ?
            questions = []
            
            # Pattern 1: Numbered questions like "1. How do IvyBears..."
            numbered_pattern = r'^\s*\d+\.\s*(.+?)(?=\n\s*\d+\.|\n\s*$|\Z)'
            matches = re.findall(numbered_pattern, text_content, re.MULTILINE | re.DOTALL)
            
            if matches:
                # Use numbered questions
                questions = [q.strip() for q in matches if q.strip()]
            else:
                # Pattern 2: Lines ending with question marks
                question_pattern = r'^\s*(.+?\?)(?=\n|$)'
                matches = re.findall(question_pattern, text_content, re.MULTILINE)
                questions = [q.strip() for q in matches if q.strip()]
            
            # If no questions found, try simple line-by-line approach
            if not questions:
                lines = text_content.split('\n')
                questions = [line.strip() for line in lines if line.strip().endswith('?')]
            
            success_count = 0
            error_count = 0
            
            # Extract category from header if present
            category_match = re.search(r'CATEGORY\s*\d*:\s*(.+)', text_content)
            default_category = category_match.group(1).strip() if category_match else 'General'
            
            for question_text in questions:
                try:
                    if len(question_text) < 10:  # Skip very short questions
                        continue
                    
                    # Generate answer using Ada chatbot
                    answer = ask_ada_chatbot(question_text, lang='en')
                    
                    if answer and len(answer.strip()) > 0:
                        # Add question to question bank
                        self.question_bank.add_question(
                            question=question_text,
                            answer=answer,
                            category=default_category,
                            tags=['imported', 'text-file']
                        )
                        success_count += 1
                    else:
                        error_count += 1
                        
                except Exception as e:
                    print(f"Error processing question '{question_text[:50]}...': {str(e)}")
                    error_count += 1
            
            return success_count, error_count
            
        except Exception as e:
            print(f"Error in _import_text_questions: {str(e)}")
            return 0, 1
    
    def get_upload_tasks(self, request):
        """Get upload task status via AJAX"""
        try:
            from admin_panel.models import FileUploadTask
            
            # Get recent tasks (last 10)
            tasks = FileUploadTask.objects.filter(
                uploaded_by=request.user if request.user.is_authenticated else None
            ).order_by('-created_at')[:10]
            
            task_data = []
            for task in tasks:
                task_data.append({
                    'id': task.id,
                    'filename': task.original_filename,
                    'file_type': task.file_type,
                    'status': task.status,
                    'total_items': task.total_items,
                    'processed_items': task.processed_items,
                    'success_count': task.success_count,
                    'error_count': task.error_count,
                    'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': task.completed_at.strftime('%Y-%m-%d %H:%M:%S') if task.completed_at else None,
                    'error_message': task.error_message,
                    'progress_percentage': task.get_progress_percentage()
                })
            
            return JsonResponse({
                'success': True,
                'tasks': task_data
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def get_task_status(self, request, task_id):
        """Get specific task status"""
        try:
            from admin_panel.models import FileUploadTask
            
            task = FileUploadTask.objects.get(id=task_id)
            
            return JsonResponse({
                'success': True,
                'task': {
                    'id': task.id,
                    'filename': task.original_filename,
                    'file_type': task.file_type,
                    'status': task.status,
                    'total_items': task.total_items,
                    'processed_items': task.processed_items,
                    'success_count': task.success_count,
                    'error_count': task.error_count,
                    'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': task.completed_at.strftime('%Y-%m-%d %H:%M:%S') if task.completed_at else None,
                    'error_message': task.error_message,
                    'progress_percentage': task.get_progress_percentage()
                }
            })
            
        except FileUploadTask.DoesNotExist:
            return JsonResponse({'error': 'Task not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    def retry_task(self, request, task_id):
        """Retry a failed task"""
        try:
            from admin_panel.models import FileUploadTask
            from admin_panel.tasks import process_text_file_upload, process_json_file_upload
            
            task = FileUploadTask.objects.get(id=task_id)
            
            if task.status != 'failed':
                return JsonResponse({'error': 'Only failed tasks can be retried'}, status=400)
            
            # Reset task status
            task.status = 'pending'
            task.error_message = ''
            task.started_at = None
            task.completed_at = None
            task.save()
            
            # Move file back to queued directory
            import os
            import shutil
            
            failed_file_path = os.path.join('/Users/amolc/2025/ivybears-chatbot/data/uploads/failed', task.original_filename)
            queued_file_path = os.path.join('/Users/amolc/2025/ivybears-chatbot/data/uploads/queued', task.original_filename)
            
            if os.path.exists(failed_file_path):
                shutil.move(failed_file_path, queued_file_path)
            
            # Dispatch new task
            if task.file_type == 'json':
                new_task = process_json_file_upload.delay(task.id)
            elif task.file_type == 'training_data':
                new_task = process_training_data_task.delay(task.id)
            else:
                new_task = process_text_file_upload.delay(task.id)
            
            # Update task with new Celery task ID
            task.celery_task_id = new_task.id
            task.save(update_fields=['celery_task_id'])
            
            return JsonResponse({'success': True, 'message': 'Task retry initiated'})
            
        except FileUploadTask.DoesNotExist:
            return JsonResponse({'error': 'Task not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


# Create an instance of the question bank admin
question_bank_admin = QuestionBankAdmin()