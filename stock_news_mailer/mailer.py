import logging
import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from .config import Config

logger = logging.getLogger(__name__)

RETRY_COUNT = 3
RETRY_DELAY = 10


def send_email(html_body: str, subject: str) -> bool:
    msg = MIMEMultipart("alternative")
    msg["From"] = Config.GMAIL_USER
    msg["To"] = Config.RECIPIENT
    msg["Subject"] = subject

    msg.attach(MIMEText(html_body, "html", "utf-8"))

    for attempt in range(1, RETRY_COUNT + 1):
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(Config.GMAIL_USER, Config.GMAIL_APP_PASS)
                server.send_message(msg)
            logger.info("邮件发送成功: %s -> %s", Config.GMAIL_USER, Config.RECIPIENT)
            return True
        except Exception as e:
            logger.warning("邮件发送失败 (第%d次): %s", attempt, e)
            if attempt < RETRY_COUNT:
                time.sleep(RETRY_DELAY)
    logger.error("邮件发送失败，已重试%d次", RETRY_COUNT)
    return False
