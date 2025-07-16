import smtplib
import os
from email.message import EmailMessage
from typing import List, Optional

class EmailSender:
    """A class to send email using SMTP server, also has optional html content and visuals"""
    def __init__(self, smtp_server: str, port: int, sender_email: str, password: str):
        """
        Initializes the EmailSender with SMTP server details and sender credentials.

        Args:
            smtp_server (str): The SMTP server address (e.g., 'smtp.gmail.com').
            port (int): The port number to use (e.g., 465 for SSL, 587 for STARTTLS).
            sender_email (str): The sender's email address.
            password (str): The sender's email password or app password.
        """
        self.smtp_server = smtp_server
        self.port = port
        self.sender_email = sender_email
        self.password = password

    def send_email(
        self,
        recipient_emails: List[str],
        subject: str,
        body: str,
        is_html: bool = False,
        attachments: Optional[List[str]] = None
    ):
        """
        Sends an email with optional HTML content and attachments.

        Args:
            recipient_emails (List[str]): A list of recipient email addresses.
            subject (str): The subject line of the email.
            body (str): The body content of the email.
            is_html (bool, optional): Whether the body is HTML. Defaults to False.
            attachments (List[str], optional): A list of file paths to attach. Defaults to None.
        """
        msg = EmailMessage()
        msg['From'] = self.sender_email
        msg['To'] = ', '.join(recipient_emails)
        msg['Subject'] = subject

        if is_html:
            msg.add_alternative(body, subtype='html')
        else:
            msg.set_content(body)

        if attachments:
            for file_path in attachments:
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                    file_name = os.path.basename(file_path)
                    msg.add_attachment(file_data, maintype='application', subtype='octet-stream', filename=file_name)

        with smtplib.SMTP_SSL(self.smtp_server, self.port) as server:
            server.login(self.sender_email, self.password)
            server.send_message(msg)
            print("Email sent successfully!")

