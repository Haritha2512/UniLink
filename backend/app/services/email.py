import random
import string
from unittest.mock import MagicMock
from app.core.config import settings

try:
    import resend
    resend.api_key = settings.RESEND_API_KEY
except ImportError:
    resend = MagicMock()


def generate_otp(length: int = 6) -> str:
    """Generate a numeric OTP."""
    return "".join(random.choices(string.digits, k=length))


async def send_otp_email(email: str, name: str, otp: str) -> bool:
    """Send OTP verification email via Resend and print to dev console."""
    print(f"\n==========================================")
    print(f"[DEV MODE OTP] Verification code for {email}: {otp}")
    print(f"==========================================\n")

    try:
        if settings.RESEND_API_KEY and settings.RESEND_API_KEY != "re_your_resend_api_key":
            params = {
                "from": f"UniLink <{settings.FROM_EMAIL}>",
                "to": [email],
                "subject": "Verify your UniLink account",
                "html": f"""
                <!DOCTYPE html>
                <html>
                <body style="font-family: Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 40px;">
                  <div style="max-width: 480px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px;">
                    <h1 style="color: #6366f1; margin: 0 0 8px;">UniLink</h1>
                    <p style="color: #94a3b8; margin: 0 0 32px; font-size: 14px;">Saveetha University Student Platform</p>

                    <h2 style="color: #f1f5f9; margin: 0 0 8px;">Hello, {name}! 👋</h2>
                    <p style="color: #94a3b8; margin: 0 0 32px;">
                      Use the verification code below to activate your UniLink account.
                      This code expires in <strong style="color: #f1f5f9;">{settings.OTP_EXPIRE_MINUTES} minutes</strong>.
                    </p>

                    <div style="background: #0f172a; border: 2px solid #6366f1; border-radius: 12px;
                                padding: 24px; text-align: center; margin: 0 0 32px;">
                      <span style="font-size: 40px; font-weight: 800; letter-spacing: 12px; color: #6366f1;">
                        {otp}
                      </span>
                    </div>

                    <p style="color: #64748b; font-size: 12px; margin: 0;">
                      If you did not create a UniLink account, please ignore this email.
                      This email was sent to {email}.
                    </p>
                  </div>
                </body>
                </html>
                """,
            }
            resend.Emails.send(params)
        return True
    except Exception as e:
        print(f"[Email Error] Failed to send OTP to {email}: {e}")
        return False


async def send_welcome_email(email: str, name: str) -> bool:
    """Send welcome email after successful verification."""
    try:
        if settings.RESEND_API_KEY and settings.RESEND_API_KEY != "re_your_resend_api_key":
            params = {
                "from": f"UniLink <{settings.FROM_EMAIL}>",
                "to": [email],
                "subject": "Welcome to UniLink – Saveetha University's Student Platform!",
                "html": f"""
                <!DOCTYPE html>
                <html>
                <body style="font-family: Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 40px;">
                  <div style="max-width: 480px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px;">
                    <h1 style="color: #6366f1; margin: 0 0 8px;">UniLink</h1>
                    <p style="color: #94a3b8; margin: 0 0 32px;">Saveetha University Student Platform</p>
                    <h2 style="color: #f1f5f9;">Welcome aboard, {name}! 🎉</h2>
                    <p style="color: #94a3b8;">
                      Your account is now verified. You can now access study partner matching,
                      the academic collaboration hub, campus marketplace, and more.
                    </p>
                    <a href="{settings.FRONTEND_URL}/dashboard"
                       style="display: inline-block; background: #6366f1; color: white; padding: 12px 24px;
                              border-radius: 8px; text-decoration: none; margin-top: 24px; font-weight: 600;">
                      Go to UniLink →
                    </a>
                  </div>
                </body>
                </html>
                """,
            }
            resend.Emails.send(params)
        return True
    except Exception as e:
        print(f"[Email Error] Failed to send welcome email to {email}: {e}")
        return False
