"""Email delivery. In dev mode codes/links are logged to the console; in smtp
mode they're sent via the configured SMTP server."""

from __future__ import annotations

import asyncio
import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.config.config import Email

logger = logging.getLogger(__name__)


def _send_smtp(to: str, subject: str, text: str, html: str) -> None:
    msg = EmailMessage()
    msg["From"] = Email.email_from
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")

    server = smtplib.SMTP(Email.smtp_host, Email.smtp_port, timeout=20)
    try:
        server.ehlo()
        if Email.smtp_use_tls:
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
        if Email.smtp_user:
            server.login(Email.smtp_user, Email.smtp_password or "")
        server.send_message(msg)
    finally:
        server.quit()


async def _deliver(to: str, subject: str, text: str, html: str, dev_label: str) -> None:
    if Email.email_mode != "smtp" or not Email.smtp_host:
        logger.warning("[DEV EMAIL] %s -> %s", dev_label, to)
        print(f"[DEV EMAIL] {dev_label} for {to}:\n{text}")
        return
    await asyncio.to_thread(_send_smtp, to, subject, text, html)


async def send_otp_email(email: str, code: str) -> None:
    await _deliver(
        email, "Your verification code",
        f"Your verification code is {code}.",
        f"<p>Your verification code is <strong>{code}</strong>.</p>",
        f"OTP {code}",
    )
