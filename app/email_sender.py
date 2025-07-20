import smtplib
import ssl
from email.message import EmailMessage
from app.logger import log_result
from app.email_template import render_template

def send_bulk_emails(subject, body_template, recipients, sender_email, sender_password, 
                     common_attachment_path=None, use_individual_attachments=False):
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

                    # Attach common file (if provided)
                    if common_attachment_path:
                        with open(common_attachment_path, "rb") as f:
                            file_data = f.read()
                            file_name = common_attachment_path.split("/")[-1]
                            msg.add_attachment(file_data, maintype="application", subtype="octet-stream", filename=file_name)

                    # Attach individual file (if enabled and exists)
                    if use_individual_attachments and "attachment_path" in recipient:
                        try:
                            with open(recipient["attachment_path"], "rb") as f:
                                file_data = f.read()
                                file_name = recipient["attachment_path"].split("/")[-1]
                                msg.add_attachment(file_data, maintype="application", subtype="octet-stream", filename=file_name)
                        except Exception as ind_err:
                            log_result(recipient["email"], f"Failed to attach individual file: {ind_err}")
                            continue  # Skip sending if individual file is missing

                    server.send_message(msg)
                    log_result(recipient["email"], "Success")
                except Exception as e:
                    log_result(recipient["email"], f"Failed: {e}")
    except Exception as e:
        print("SMTP Error:", e)

