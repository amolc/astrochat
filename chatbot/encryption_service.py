#!/usr/bin/env python3
"""
Simple encryption service for session ID handling
Uses basic XOR encryption with a fixed salt to protect user information in session IDs
"""

import base64
import logging

logger = logging.getLogger(__name__)

# Fixed salt - matches the frontend
ENCRYPT_SALT = "rabbithole"

def encrypt_session_data(session_data_string):
    """
    Simple XOR encryption for session data using fixed salt
    
    Args:
        session_data_string (str): The session ID string to encrypt
        
    Returns:
        str: Encrypted session data as base64 string
    """
    try:
        # Simple XOR encryption with base64 encoding
        encrypted = ""
        for i, char in enumerate(session_data_string):
            encrypted += chr(ord(char) ^ ord(ENCRYPT_SALT[i % len(ENCRYPT_SALT)]))
        # Return base64 encoded encrypted data
        return base64.urlsafe_b64encode(encrypted.encode()).decode()
    except Exception as e:
        logger.error(f"Encryption failed: {e}")
        # Fallback to base64 encoding only
        return base64.urlsafe_b64encode(session_data_string.encode()).decode()

def decrypt_session_data(encrypted_data_string):
    """
    Simple XOR decryption for session data using fixed salt
    
    Args:
        encrypted_data_string (str): The encrypted session data as base64 string
        
    Returns:
        str: Decrypted session data, or None if decryption fails
    """
    try:
        # Decode from base64
        encrypted = base64.urlsafe_b64decode(encrypted_data_string.encode()).decode()
        # XOR decryption
        decrypted = ""
        for i, char in enumerate(encrypted):
            decrypted += chr(ord(char) ^ ord(ENCRYPT_SALT[i % len(ENCRYPT_SALT)]))
        return decrypted
    except Exception as e:
        logger.error(f"Decryption failed: {e}")
        # Try to return base64 decoded data as fallback
        try:
            return base64.urlsafe_b64decode(encrypted_data_string.encode()).decode()
        except Exception:
            return None