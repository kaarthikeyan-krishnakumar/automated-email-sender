import smtplib
import ssl
from email.message import EmailMessage
from app.logger import log_result
from app.email_template import render_template

def send_bulk_emails(subject, body_template, recipients, sender_email, sender_password):
    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(sender_email, sender_password)
            for recipient in recipients:
                try:
                    msg = EmailMessage()
                    msg["Subject"] = subject
                    msg["From"] = sender_email
                    msg["To"] = recipient["email"]
                    msg.set_content(render_template(body_template, recipient))
                    server.send_message(msg)
                    log_result(recipient["email"], "Success")
                except Exception as e:
                    log_result(recipient["email"], f"Failed: {e}")
    except Exception as e:
        print("SMTP Error:", e)
