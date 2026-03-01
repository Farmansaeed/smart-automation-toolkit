"""
email_notifier.py
=================
Send automated emails with attachments when tasks complete.
Works with Gmail, Outlook, or any SMTP server.

Setup (Gmail):
    1. Enable 2-Factor Authentication on your Google account
    2. Go to: Google Account → Security → App Passwords
    3. Generate an App Password for "Mail"
    4. Use that password here (not your real Gmail password)

Usage:
    from modules.email_notifier import EmailNotifier

    notifier = EmailNotifier(
        sender="your@gmail.com",
        password="your_app_password",
        recipient="client@example.com"
    )
    notifier.send(
        subject="Your Report is Ready",
        body="Hi, please find the report attached.",
        attachment="outputs/report.xlsx"
    )
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime


# SMTP presets for common providers
SMTP_PRESETS = {
    "gmail":   {"host": "smtp.gmail.com",  "port": 587},
    "outlook": {"host": "smtp.office365.com", "port": 587},
    "yahoo":   {"host": "smtp.mail.yahoo.com", "port": 587},
    "zoho":    {"host": "smtp.zoho.com",    "port": 587},
}


class EmailNotifier:
    def __init__(self, sender, password, recipient, provider="gmail", smtp_host=None, smtp_port=587):
        """
        Initialize the email notifier.
        
        Args:
            sender (str): Your email address
            password (str): Your email app password
            recipient (str): Recipient email (or comma-separated list)
            provider (str): "gmail", "outlook", "yahoo", "zoho", or "custom"
            smtp_host (str): Custom SMTP host (if provider="custom")
            smtp_port (int): Custom SMTP port
        """
        self.sender = sender
        self.password = password
        self.recipients = [r.strip() for r in recipient.split(",")]
        
        preset = SMTP_PRESETS.get(provider.lower(), {})
        self.smtp_host = smtp_host or preset.get("host", "smtp.gmail.com")
        self.smtp_port = smtp_port or preset.get("port", 587)

    def send(self, subject, body, attachment=None, html=False):
        """
        Send an email with optional attachment.
        
        Args:
            subject (str): Email subject line
            body (str): Email body (plain text or HTML)
            attachment (str): Path to file to attach (optional)
            html (bool): Set True if body is HTML
            
        Returns:
            bool: True if sent successfully
        """
        msg = MIMEMultipart()
        msg["From"] = self.sender
        msg["To"] = ", ".join(self.recipients)
        msg["Subject"] = subject
        msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000")
        
        # Body
        msg.attach(MIMEText(body, "html" if html else "plain"))
        
        # Attachment
        if attachment and os.path.exists(attachment):
            filename = os.path.basename(attachment)
            with open(attachment, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
            msg.attach(part)
            print(f"  Attached: {filename}")
        elif attachment:
            print(f"  ⚠ Attachment not found: {attachment}")
        
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.ehlo()
                server.starttls()
                server.login(self.sender, self.password)
                server.sendmail(self.sender, self.recipients, msg.as_string())
            print(f"  ✓ Email sent to: {', '.join(self.recipients)}")
            return True
        except smtplib.SMTPAuthenticationError:
            print("  ❌ Auth failed. Check email/password. For Gmail use App Password.")
            return False
        except smtplib.SMTPException as e:
            print(f"  ❌ SMTP error: {e}")
            return False

    def send_report(self, report_path, client_name=""):
        """
        Send a pre-formatted report email with a professional template.
        
        Args:
            report_path (str): Path to the report file
            client_name (str): Client's name for personalization
        """
        filename = os.path.basename(report_path)
        greeting = f"Hi {client_name}," if client_name else "Hello,"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: #1F4E79; padding: 20px; border-radius: 8px 8px 0 0;">
                    <h2 style="color: white; margin: 0;">Your Report is Ready</h2>
                </div>
                <div style="background: #f9f9f9; padding: 25px; border: 1px solid #ddd; border-top: none; border-radius: 0 0 8px 8px;">
                    <p>{greeting}</p>
                    <p>Your automated report has been generated and is attached to this email.</p>
                    <div style="background: #D6E4F0; padding: 15px; border-left: 4px solid #1F4E79; margin: 20px 0; border-radius: 4px;">
                        <strong>File:</strong> {filename}<br>
                        <strong>Generated:</strong> {datetime.now().strftime("%B %d, %Y at %H:%M")}
                    </div>
                    <p>Please open the attachment to view your report. If you have any questions or need any adjustments, just reply to this email.</p>
                    <p>Best regards,<br><strong>Automated Report System</strong></p>
                </div>
                <p style="font-size: 11px; color: #999; text-align: center; margin-top: 15px;">
                    This is an automated message. Generated by Smart Automation Toolkit.
                </p>
            </div>
        </body>
        </html>
        """
        
        return self.send(
            subject=f"Your Report is Ready — {filename}",
            body=html_body,
            attachment=report_path,
            html=True
        )


# ─── Quick demo (won't actually send without real credentials) ────────────────
if __name__ == "__main__":
    print("EmailNotifier module loaded successfully.")
    print("\nTo use it:")
    print("  notifier = EmailNotifier('you@gmail.com', 'app_password', 'client@email.com')")
    print("  notifier.send_report('outputs/report.xlsx', client_name='John')")
    print("\nSee README for Gmail App Password setup instructions.")
