import os
import logging
import json
from datetime import datetime
from flask_mail import Message
from flask import current_app

# Path for storing email logs
EMAIL_LOG_PATH = "email_logs.txt"

def send_email(
    to_email,
    subject,
    text_content=None,
    html_content=None,
    from_email=None
):
    """
    Send an email using Flask-Mail or log it locally if credentials are not available
    
    Parameters:
    to_email (str): Recipient email address
    subject (str): Email subject
    text_content (str, optional): Plain text content
    html_content (str, optional): HTML content
    from_email (str, optional): Sender email address
    
    Returns:
    bool: True if email sent/logged successfully, False otherwise
    """
    # Import mail from app inside the function to avoid circular imports
    from app import mail
    
    # Get default sender email if not provided
    if not from_email:
        from_email = current_app.config.get('MAIL_DEFAULT_SENDER', 'government.schemes.finder@example.com')
    
    # Check if content is provided
    if not html_content and not text_content:
        logging.error("Either text_content or html_content must be provided")
        return False
    
    # Check if we have SMTP configuration
    smtp_username = current_app.config.get('testhost1606@gmail.com')
    smtp_password = current_app.config.get('Test@host16')
    
    if not all([smtp_username, smtp_password]):
        try:
            # Log email to file instead of sending
            email_data = {
                "timestamp": datetime.now().isoformat(),
                "to": to_email,
                "from": from_email,
                "subject": subject,
                "content": text_content or html_content,
                "content_type": "text/html" if html_content else "text/plain"
            }
            
            with open(EMAIL_LOG_PATH, "a") as f:
                f.write(json.dumps(email_data) + "\n")
                
            logging.info(f"Email logged locally (Mail credentials not found): to={to_email}, subject={subject}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to log email locally: {e}")
            return False
    
    # Create a message using Flask-Mail
    try:
        msg = Message(
            subject=subject,
            recipients=[to_email],
            sender=from_email
        )
        
        if text_content:
            msg.body = text_content
        if html_content:
            msg.html = html_content
        
        # Send the email
        mail.send(msg)
        logging.info(f"Email sent successfully via Flask-Mail to {to_email}")
        return True
        
    except Exception as e:
        logging.error(f"Email sending error: {e}")
        
        # If sending fails, log it locally
        try:
            email_data = {
                "timestamp": datetime.now().isoformat(),
                "to": to_email,
                "from": from_email,
                "subject": subject,
                "content": text_content or html_content,
                "content_type": "text/html" if html_content else "text/plain",
                "error": str(e)
            }
            
            with open(EMAIL_LOG_PATH, "a") as f:
                f.write(json.dumps(email_data) + "\n")
                
            logging.info(f"Email logged locally after sending error: to={to_email}, subject={subject}")
            return True
            
        except Exception as log_error:
            logging.error(f"Failed to log email locally: {log_error}")
            return False