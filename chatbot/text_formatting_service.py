"""
Text formatting service for chatbot responses.
Handles server-side text formatting including markdown-like syntax, links, and special formatting.
"""

import re
import logging

logger = logging.getLogger(__name__)


class TextFormatter:
    """
    Service for formatting chatbot response text with markdown-like syntax support.
    """
    
    def __init__(self):
        # Define regex patterns for various formatting
        self.url_regex = re.compile(r'\[([^\]]+)\]\((https?://[^\s]+)\)')  # Matches [text](url)
        self.bold_regex = re.compile(r'\*\*(.*?)\*\*')  # Matches **bold** text
        self.highlight_regex = re.compile(r'==([^=]+)==')  # Matches ==highlighted text==
        self.header4_regex = re.compile(r'^####\s*(.*)$', re.MULTILINE)  # Matches lines starting with ####
        self.header3_regex = re.compile(r'^###\s*(.*)$', re.MULTILINE)   # Matches lines starting with ###
        self.bullet_heading_regex = re.compile(r'^\s*-\s*([^:]+):', re.MULTILINE)  # Matches bullet point headings
        self.newline_regex = re.compile(r'\n')  # Detects newline characters
        
    def remove_short_answer_prefix(self, text: str) -> str:
        """
        Remove 'Short answer:' or 'Short Answer:' prefix from responses.
        
        Args:
            text (str): Response text that may contain Short Answer prefix
            
        Returns:
            str: Text with Short Answer prefix removed
        """
        if not text:
            return text
            
        try:
            # Remove both lowercase and title case variations
            text = re.sub(r'^\s*Short answer:\s*', '', text, flags=re.IGNORECASE)
            return text.strip()
        except Exception as e:
            logger.error(f"Error removing Short Answer prefix: {str(e)}")
            return text
    
    def format_text(self, text: str) -> str:
        """
        Apply comprehensive text formatting to the input text.
        
        Args:
            text (str): Raw text to format
            
        Returns:
            str: Formatted text with HTML markup
        """
        if not text:
            return text
            
        try:
            # First remove Short Answer prefix
            formatted_text = self.remove_short_answer_prefix(text)
            
            # Skip formatting if text already contains HTML tags (to prevent double formatting)
            if any(tag in formatted_text for tag in ['<strong>', '<a href=', '<span class=']):
                logger.debug("Text already contains HTML formatting, skipping additional formatting")
                return formatted_text
            
            # Replace **bold** with <strong> tags
            formatted_text = self.bold_regex.sub(r'<strong>\1</strong>', formatted_text)
            
            # Replace ==highlighted text== with <span class="highlight"> tags
            formatted_text = self.highlight_regex.sub(r'<span class="highlight">\1</span>', formatted_text)
            
            # Replace bullet point headings with bold formatting
            formatted_text = self.bullet_heading_regex.sub(r'- <strong>\1</strong>:', formatted_text)
            
            # Replace #### headers with <h4> tags
            formatted_text = self.header4_regex.sub(r'<h4>\1</h4>', formatted_text)
            
            # Replace ### headers with <h3> tags
            formatted_text = self.header3_regex.sub(r'<h3>\1</h3>', formatted_text)
            
            # Replace [text](url) with clickable links
            formatted_text = self.url_regex.sub(r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', formatted_text)
            
            # Only convert newlines to <br> if the text doesn't already contain HTML formatting
            # This prevents conflicts with LLM-generated structured responses
            if not any(tag in formatted_text for tag in ['<h3>', '<h4>', '<strong>', '<span class="highlight">']):
                formatted_text = self.newline_regex.sub('<br>', formatted_text)
            
            logger.debug(f"Text formatting applied successfully")
            return formatted_text
            
        except Exception as e:
            logger.error(f"Error in text formatting: {str(e)}")
            return text  # Return original text if formatting fails
    
    def format_response(self, text: str) -> str:
        """
        Format chatbot response text - alias for format_text for backward compatibility.
        
        Args:
            text (str): Response text to format
            
        Returns:
            str: Formatted response text with HTML markup
        """
        return self.format_text(text)
    
    def format_product_recommendations(self, text: str) -> str:
        """
        Special formatting for product recommendations.
        
        Args:
            text (str): Product recommendation text
            
        Returns:
            str: Formatted product recommendation text
        """
        return self.format_text(text)
    
    def strip_formatting(self, text: str) -> str:
        """
        Remove all formatting from text, useful for plain text outputs.
        
        Args:
            text (str): Formatted text
            
        Returns:
            str: Plain text without formatting
        """
        if not text:
            return text
            
        try:
            # Remove HTML tags
            plain_text = re.sub(r'<[^>]+>', '', text)
            
            # Remove markdown-like formatting
            plain_text = self.bold_regex.sub(r'\1', plain_text)
            plain_text = self.highlight_regex.sub(r'\1', plain_text)
            plain_text = re.sub(r'####\s*', '', plain_text)
            plain_text = re.sub(r'###\s*', '', plain_text)
            
            return plain_text
            
        except Exception as e:
            logger.error(f"Error in strip formatting: {str(e)}")
            return text


# Global instance for easy import
text_formatter = TextFormatter()