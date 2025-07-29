import smtplib
import ssl
from email.message import EmailMessage
import mimetypes
import os
from app.logger import log_result
from app.email_template import render_template


def attach_file(msg, file_path):
    if not os.path.exists(file_path):
        print(f"Attachment file not found: {file_path}")
        return False

    with open(file_path, "rb") as f:
        file_data = f.read()
        file_name = os.path.basename(file_path)
        ctype, encoding = mimetypes.guess_type(file_path)
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(file_data, maintype=maintype, subtype=subtype, filename=file_name)
    return True

def send_bulk_emails(
    subject,
    body,
    recipients,
    sender_email,
    sender_password,
    common_attachment_path=None,
    use_individual_attachments=False
):
   

    context = ssl.create_default_context()
    results = []

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(sender_email, sender_password)
            for recipient in recipients:
                try:
                    personalized_subject = subject.format(**recipient)
                    personalized_body = render_template(body, recipient)
                    recipient_email = recipient.get("email", "[Missing email]")
                    msg = EmailMessage()
                    msg["Subject"] = subject
                    msg["From"] = sender_email
                    msg["To"] = recipient_email
                    msg.set_content(personalized_body)

                    # Attach common file
                    if common_attachment_path:
                        success = attach_file(msg, common_attachment_path)
                        if not success:
                            log_result(recipient_email, "Failed to attach common file")
                            continue

                    # Attach individual file
                    if use_individual_attachments and recipient.get("attachment_path"):
                        success = attach_file(msg, recipient["attachment_path"])
                        if not success:
                            log_result(recipient_email, "Failed to attach individual file")
                            continue

                    server.send_message(msg)
                    log_result(recipient_email, "Success")
                    results.append({
                        "email": recipient_email,
                        "status": "Success"
                    })

                except Exception as e:
                    log_result(recipient_email, f"Failed: {e}")
                    results.append({
                        "email": recipient_email,
                        "status": f"Failed: {e}"
                    })

    except Exception as e:
        print("SMTP Error:", e)

    return results  
