import os
import logging
from typing import List, Generator
from pathlib import Path
from langchain.schema import Document
from langchain.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredWordDocumentLoader
)
import mimetypes

logger = logging.getLogger(__name__)

class DataProcessor:
    """Process various document types and convert them to LangChain Documents"""
    
    def __init__(self, data_directory: str = None):
        self.data_directory = data_directory or os.path.join(os.getcwd(), 'data')
        self.supported_extensions = {
            '.pdf': self._load_pdf,
            '.txt': self._load_text,
            '.docx': self._load_docx,
            '.doc': self._load_docx
        }
    
    def _load_pdf(self, file_path: str) -> List[Document]:
        """Load PDF file using PyPDFLoader"""
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            
            # Add metadata
            for doc in documents:
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'pdf',
                    'file_name': os.path.basename(file_path)
                })
            
            logger.info(f"Loaded {len(documents)} pages from PDF: {file_path}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {str(e)}")
            return []
    
    def _load_text(self, file_path: str) -> List[Document]:
        """Load text file using TextLoader"""
        try:
            loader = TextLoader(file_path, encoding='utf-8')
            documents = loader.load()
            
            # Add metadata
            for doc in documents:
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'txt',
                    'file_name': os.path.basename(file_path)
                })
            
            logger.info(f"Loaded text file: {file_path}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading text file {file_path}: {str(e)}")
            # Try with different encodings
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    loader = TextLoader(file_path, encoding=encoding)
                    documents = loader.load()
                    
                    for doc in documents:
                        doc.metadata.update({
                            'source': file_path,
                            'file_type': 'txt',
                            'file_name': os.path.basename(file_path),
                            'encoding': encoding
                        })
                    
                    logger.info(f"Loaded text file with {encoding} encoding: {file_path}")
                    return documents
                except:
                    continue
            
            logger.error(f"Failed to load text file with any encoding: {file_path}")
            return []
    
    def _load_docx(self, file_path: str) -> List[Document]:
        """Load DOCX/DOC file using UnstructuredWordDocumentLoader"""
        try:
            loader = UnstructuredWordDocumentLoader(file_path)
            documents = loader.load()
            
            # Add metadata
            for doc in documents:
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'docx',
                    'file_name': os.path.basename(file_path)
                })
            
            logger.info(f"Loaded Word document: {file_path}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading Word document {file_path}: {str(e)}")
            return []
    
    def get_all_files(self) -> Generator[str, None, None]:
        """Get all supported files from the data directory recursively"""
        data_path = Path(self.data_directory)
        
        if not data_path.exists():
            logger.error(f"Data directory does not exist: {self.data_directory}")
            return
        
        for file_path in data_path.rglob('*'):
            if file_path.is_file():
                file_extension = file_path.suffix.lower()
                if file_extension in self.supported_extensions:
                    yield str(file_path)
    
    def process_file(self, file_path: str) -> List[Document]:
        """Process a single file and return documents"""
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension not in self.supported_extensions:
            logger.warning(f"Unsupported file type: {file_path}")
            return []
        
        loader_func = self.supported_extensions[file_extension]
        return loader_func(file_path)
    
    def process_all_files(self) -> List[Document]:
        """Process all supported files in the data directory"""
        all_documents = []
        processed_count = 0
        error_count = 0
        
        logger.info(f"Starting to process files from: {self.data_directory}")
        
        for file_path in self.get_all_files():
            try:
                documents = self.process_file(file_path)
                if documents:
                    all_documents.extend(documents)
                    processed_count += 1
                    logger.info(f"Successfully processed: {file_path}")
                else:
                    error_count += 1
                    logger.warning(f"No documents extracted from: {file_path}")
            except Exception as e:
                error_count += 1
                logger.error(f"Error processing file {file_path}: {str(e)}")
        
        logger.info(f"Processing complete. Processed: {processed_count}, Errors: {error_count}, Total documents: {len(all_documents)}")
        return all_documents
    
    def get_file_stats(self) -> dict:
        """Get statistics about files in the data directory"""
        stats = {
            'total_files': 0,
            'supported_files': 0,
            'file_types': {},
            'unsupported_files': []
        }
        
        data_path = Path(self.data_directory)
        
        if not data_path.exists():
            return stats
        
        for file_path in data_path.rglob('*'):
            if file_path.is_file():
                stats['total_files'] += 1
                file_extension = file_path.suffix.lower()
                
                if file_extension in self.supported_extensions:
                    stats['supported_files'] += 1
                    stats['file_types'][file_extension] = stats['file_types'].get(file_extension, 0) + 1
                else:
                    stats['unsupported_files'].append(str(file_path))
        
        return stats

# Example usage function
def load_data_to_vector_db():
    """Load all data from the data directory to the vector database"""
    from .vector_service import vector_db
    
    processor = DataProcessor()
    
    # Get file statistics
    stats = processor.get_file_stats()
    logger.info(f"File statistics: {stats}")
    
    # Process all files
    documents = processor.process_all_files()
    
    if not documents:
        logger.warning("No documents to process")
        return False
    
    # Add documents to vector database
    success = vector_db.add_documents(documents)
    
    if success:
        logger.info(f"Successfully loaded {len(documents)} documents to vector database")
        # Get collection info
        collection_info = vector_db.get_collection_info()
        logger.info(f"Collection info: {collection_info}")
    else:
        logger.error("Failed to load documents to vector database")
    
    return success