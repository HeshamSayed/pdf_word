"""
Email notification system for conversions and subscriptions
"""

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from celery import shared_task


@shared_task
def send_conversion_complete_email(user_email, conversion_id, tool_name, original_filename):
    """Send email when conversion is completed"""

    subject = f'Your {tool_name} conversion is ready!'

    message = f"""
    Hi there!

    Your conversion is complete and ready for download:

    Tool: {tool_name}
    File: {original_filename}

    Download your file now: {settings.SITE_URL}/api/v1/tools/download/{conversion_id}/

    Note: Files are automatically deleted after 1 hour for security.

    ---
    PDF Tools - Fast, Secure, Professional
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
        return {'status': 'sent', 'email': user_email}
    except Exception as e:
        return {'status': 'failed', 'error': str(e)}


@shared_task
def send_conversion_failed_email(user_email, tool_name, original_filename, error_message):
    """Send email when conversion fails"""

    subject = f'Your {tool_name} conversion failed'

    message = f"""
    Hi there,

    Unfortunately, your conversion encountered an error:

    Tool: {tool_name}
    File: {original_filename}
    Error: {error_message}

    Please try again or contact support if the problem persists.

    ---
    PDF Tools Support
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send email: {e}")


@shared_task
def send_subscription_welcome_email(user_email, user_name):
    """Welcome email for new PRO subscribers"""

    subject = '🎉 Welcome to PDF Tools PRO!'

    message = f"""
    Hi {user_name}!

    Thank you for upgrading to PRO! Here's what you now have access to:

    ✅ Unlimited conversions
    ⚡ 5x faster processing with priority queue
    🚫 Zero advertisements
    📦 Batch processing (up to 20 files)
    💯 100MB file size limit
    🔑 API access with 1000 calls/month
    🎯 Priority support

    Get started now: {settings.SITE_URL}/dashboard

    Your API Key: (Available in Settings > API Access)

    ---
    Questions? Reply to this email and we'll help!

    PDF Tools Team
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send welcome email: {e}")


@shared_task
def send_trial_reminder_email(user_email, user_name, days_left):
    """Reminder email for trial users"""

    subject = f'Your PRO trial ends in {days_left} days'

    message = f"""
    Hi {user_name},

    Just a friendly reminder that your PRO trial expires in {days_left} days.

    Don't lose access to:
    • Unlimited conversions
    • 5x faster processing
    • Ad-free experience
    • Batch processing

    Continue your PRO subscription: {settings.SITE_URL}/pricing

    Only $9.99/month - Cancel anytime!

    ---
    PDF Tools Team
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send trial reminder: {e}")


@shared_task
def send_subscription_cancelled_email(user_email, user_name, end_date):
    """Email when subscription is cancelled"""

    subject = 'Your PRO subscription has been cancelled'

    message = f"""
    Hi {user_name},

    We're sorry to see you go! Your PRO subscription has been cancelled.

    You'll continue to have PRO access until: {end_date}

    After that, you'll be moved to our Free plan with 2 conversions per day.

    Changed your mind? You can reactivate anytime: {settings.SITE_URL}/pricing

    ---
    We'd love to hear your feedback on how we can improve!

    PDF Tools Team
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send cancellation email: {e}")


@shared_task
def send_payment_failed_email(user_email, user_name):
    """Email when payment fails"""

    subject = 'Payment failed - Action required'

    message = f"""
    Hi {user_name},

    We were unable to process your payment for PDF Tools PRO.

    To avoid interruption of service, please update your payment method:
    {settings.SITE_URL}/settings

    If you believe this is an error, please contact us.

    ---
    PDF Tools Billing
    """

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send payment failed email: {e}")
