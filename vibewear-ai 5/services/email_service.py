import smtplib
from email.message import EmailMessage
import config

class EmailService:
    def __init__(self):
        self.server = config.MAIL_SERVER
        self.port = config.MAIL_PORT
        self.use_tls = config.MAIL_USE_TLS
        self.username = config.MAIL_USERNAME
        self.password = config.MAIL_PASSWORD
        self.default_sender = config.MAIL_DEFAULT_SENDER

    def send_email(self, to_email, subject, body_text, body_html=None):
        """
        Sends an email using standard smtplib.
        """
        if not self.username or not self.password:
            print(f"WARNING: Email sending skipped. Credentials not configured. Would have sent to {to_email}.")
            print(f"Subject: {subject}")
            print(f"Body:\n{body_text}")
            return False

        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = self.default_sender
        msg['To'] = to_email
        msg.set_content(body_text)

        if body_html:
            msg.add_alternative(body_html, subtype='html')

        try:
            with smtplib.SMTP(self.server, self.port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Error sending email to {to_email}: {str(e)}")
            return False

    def send_password_reset_email(self, to_email, reset_link):
        subject = "Reset Your VibeWear AI Password"
        
        body_text = f"""Hello,

You requested a password reset for your VibeWear AI account.
Please click the following link to reset your password:

{reset_link}

If you did not request a password reset, please ignore this email.

Best regards,
The VibeWear AI Team
"""
        
        body_html = f"""
        <html>
          <body>
            <h2>Password Reset Request</h2>
            <p>Hello,</p>
            <p>You requested a password reset for your VibeWear AI account. Please click the button below to reset your password:</p>
            <p>
              <a href="{reset_link}" style="display:inline-block;padding:10px 20px;background-color:#15173D;color:#ffffff;text-decoration:none;border-radius:5px;">Reset Password</a>
            </p>
            <p>Or copy and paste this link into your browser:</p>
            <p><a href="{reset_link}">{reset_link}</a></p>
            <p>If you did not request a password reset, please ignore this email.</p>
            <br>
            <p>Best regards,<br>The VibeWear AI Team</p>
          </body>
        </html>
        """
        
        return self.send_email(to_email, subject, body_text, body_html)

email_service = EmailService()
