import smtplib
from email.message import EmailMessage
from flask import current_app


class MailError(Exception):
    pass

def send_mail(to: str, subject: str, body: str) -> None:
    username = current_app.config.get("MAIL_USERNAME") or ""
    password = (current_app.config.get("MAIL_PASSWORD") or "").replace(" ", "")
    mail_from = current_app.config.get("MAIL_FROM") or username
    server = current_app.config.get("MAIL_SERVER") or "smtp.gmail.com"
    port = int(current_app.config.get("MAIL_PORT") or 587)

    if not username or not password:
        raise MailError("Mail username or password is not configured", 500)

    message = EmailMessage()
    message["From"] = mail_from
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP(server, port, timeout=20) as smpt:
            smpt.starttls()
            smpt.login(username, password)
            smpt.send_message(message)
    except smtplib.SMTPException as e:
        raise MailError(f"Failed to send mail: {e}", 500)
    except Exception as e:
        raise MailError(f"Failed to send mail: {e}", 500)
    except Exception as e:
        raise MailError(f"Failed to send mail: {e}", 500)