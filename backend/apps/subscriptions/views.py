"""
Subscription and payment views
"""

import stripe
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Subscription, Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def subscription_plans(request):
    """Get available subscription plans"""
    plans = {
        'FREE': settings.SUBSCRIPTION_PLANS['FREE'],
        'PRO': settings.SUBSCRIPTION_PLANS['PRO']
    }
    return Response(plans)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_trial(request):
    """Start 7-day free trial"""
    user = request.user

    # Check if user has already trialed
    if user.has_trialed:
        return Response(
            {'error': 'You have already used your free trial'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Check if user is already PRO
    if user.subscription_tier == 'PRO':
        return Response(
            {'error': 'You already have a PRO subscription'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Start trial
    user.subscription_tier = 'TRIAL'
    user.has_trialed = True
    user.trial_start_date = timezone.now()
    user.trial_end_date = timezone.now() + timedelta(days=7)
    user.save()

    return Response({
        'message': 'Trial started successfully',
        'trial_end_date': user.trial_end_date
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session(request):
    """Create Stripe checkout session for PRO subscription"""
    user = request.user

    try:
        # Create or retrieve Stripe customer
        if not user.stripe_customer_id:
            customer = stripe.Customer.create(
                email=user.email,
                metadata={'user_id': user.id}
            )
            user.stripe_customer_id = customer.id
            user.save()

        # Create checkout session
        checkout_session = stripe.checkout.Session.create(
            customer=user.stripe_customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': settings.SUBSCRIPTION_PLANS['PRO']['price_id'],
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.data.get('success_url', 'http://localhost:3000/success'),
            cancel_url=request.data.get('cancel_url', 'http://localhost:3000/cancel'),
            metadata={'user_id': user.id}
        )

        return Response({
            'checkout_url': checkout_session.url,
            'session_id': checkout_session.id
        })

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_subscription(request):
    """Cancel user's subscription"""
    user = request.user

    if not user.stripe_subscription_id:
        return Response(
            {'error': 'No active subscription found'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # Cancel subscription at period end
        subscription = stripe.Subscription.modify(
            user.stripe_subscription_id,
            cancel_at_period_end=True
        )

        # Update local record
        sub = Subscription.objects.filter(
            stripe_subscription_id=user.stripe_subscription_id,
            user=user
        ).first()

        if sub:
            sub.cancel_at_period_end = True
            sub.save()

        return Response({
            'message': 'Subscription will be cancelled at the end of the billing period',
            'period_end': subscription.current_period_end
        })

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def stripe_webhook(request):
    """Handle Stripe webhook events"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return Response(status=status.HTTP_400_BAD_REQUEST)
    except stripe.error.SignatureVerificationError:
        return Response(status=status.HTTP_400_BAD_REQUEST)

    # Handle different event types
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        handle_checkout_session_completed(session)

    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        handle_subscription_updated(subscription)

    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        handle_subscription_deleted(subscription)

    elif event['type'] == 'invoice.payment_succeeded':
        invoice = event['data']['object']
        handle_invoice_payment_succeeded(invoice)

    elif event['type'] == 'invoice.payment_failed':
        invoice = event['data']['object']
        handle_invoice_payment_failed(invoice)

    return Response(status=status.HTTP_200_OK)


def handle_checkout_session_completed(session):
    """Handle successful checkout"""
    user_id = session['metadata'].get('user_id')
    if not user_id:
        return

    from django.contrib.auth import get_user_model
    User = get_user_model()

    try:
        user = User.objects.get(id=user_id)
        subscription_id = session.get('subscription')

        # Update user subscription
        user.subscription_tier = 'PRO'
        user.stripe_subscription_id = subscription_id
        user.save()

        # Retrieve subscription details from Stripe
        stripe_sub = stripe.Subscription.retrieve(subscription_id)

        # Create subscription record
        Subscription.objects.create(
            user=user,
            stripe_subscription_id=subscription_id,
            status='ACTIVE',
            plan='PRO',
            amount=settings.SUBSCRIPTION_PLANS['PRO']['price'],
            current_period_start=timezone.datetime.fromtimestamp(stripe_sub['current_period_start']),
            current_period_end=timezone.datetime.fromtimestamp(stripe_sub['current_period_end'])
        )

    except User.DoesNotExist:
        pass


def handle_subscription_updated(subscription):
    """Handle subscription updates"""
    try:
        sub = Subscription.objects.get(stripe_subscription_id=subscription['id'])
        sub.status = subscription['status'].upper()
        sub.cancel_at_period_end = subscription.get('cancel_at_period_end', False)
        sub.save()

        # Update user tier
        if sub.status == 'ACTIVE':
            sub.user.subscription_tier = 'PRO'
        else:
            sub.user.subscription_tier = 'FREE'
        sub.user.save()

    except Subscription.DoesNotExist:
        pass


def handle_subscription_deleted(subscription):
    """Handle subscription cancellation"""
    try:
        sub = Subscription.objects.get(stripe_subscription_id=subscription['id'])
        sub.status = 'CANCELLED'
        sub.cancelled_at = timezone.now()
        sub.save()

        # Downgrade user to FREE
        sub.user.subscription_tier = 'FREE'
        sub.user.stripe_subscription_id = None
        sub.user.save()

    except Subscription.DoesNotExist:
        pass


def handle_invoice_payment_succeeded(invoice):
    """Handle successful payment"""
    subscription_id = invoice.get('subscription')
    if not subscription_id:
        return

    try:
        sub = Subscription.objects.get(stripe_subscription_id=subscription_id)

        # Create payment record
        Payment.objects.create(
            user=sub.user,
            subscription=sub,
            stripe_payment_intent_id=invoice.get('payment_intent'),
            amount=invoice['amount_paid'] / 100,  # Convert from cents
            currency=invoice['currency'].upper(),
            status='SUCCEEDED',
            receipt_url=invoice.get('hosted_invoice_url', '')
        )

    except Subscription.DoesNotExist:
        pass


def handle_invoice_payment_failed(invoice):
    """Handle failed payment"""
    subscription_id = invoice.get('subscription')
    if not subscription_id:
        return

    try:
        sub = Subscription.objects.get(stripe_subscription_id=subscription_id)

        # Create failed payment record
        Payment.objects.create(
            user=sub.user,
            subscription=sub,
            stripe_payment_intent_id=invoice.get('payment_intent'),
            amount=invoice['amount_due'] / 100,
            currency=invoice['currency'].upper(),
            status='FAILED'
        )

        # TODO: Send email notification to user

    except Subscription.DoesNotExist:
        pass
