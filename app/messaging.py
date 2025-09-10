import smtplib
from email.message import EmailMessage
from .settings import settings

def send_email(to_email: str, subject: str, body: str) -> bool:
    if not settings.SMTP_HOST:
        print(f"[DEV] Email to {to_email}: {subject}\n{body}\n")
        return True
    msg = EmailMessage()
    msg["From"] = settings.FROM_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            if settings.SMTP_USER and settings.SMTP_PASS:
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception as e:
        print("Email error:", e)
        return False

def send_sms_stub(phone: str, text: str):
    print(f"[DEV] SMS to {phone}: {text}")
    return True
