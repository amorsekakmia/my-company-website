from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import stripe
import json
import logging

from .models import MaintenancePackage, Subscription, PaymentIntent

logger = logging.getLogger(__name__)

# Set Stripe API key
stripe.api_key = settings.STRIPE_SECRET_KEY


@require_POST
@login_required
def create_payment_intent(request):
    """Create a Stripe payment intent for one-time payments"""
    try:
        data = json.loads(request.body)
        amount = int(float(data.get('amount', 0)) * 100)  # Convert to cents
        
        # Create payment intent
        intent = stripe.PaymentIntent.create(
            amount=amount,
            currency='usd',
            metadata={
                'user_id': request.user.id,
                'user_email': request.user.email,
            }
        )
        
        # Save to database
        PaymentIntent.objects.create(
            user=request.user,
            stripe_payment_intent_id=intent.id,
            amount=amount / 100,  # Store in dollars
            currency='USD',
            status=intent.status,
            description=data.get('description', ''),
            metadata=intent.metadata
        )
        
        return JsonResponse({
            'client_secret': intent.client_secret,
            'status': 'success'
        })
        
    except Exception as e:
        logger.error(f"Error creating payment intent: {str(e)}")
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def subscribe_view(request):
    """Handle subscription creation"""
    packages = MaintenancePackage.objects.filter(is_active=True).order_by('price_monthly')
    
    if request.method == 'POST':
        try:
            package_id = request.POST.get('package_id')
            billing_cycle = request.POST.get('billing_cycle', 'monthly')
            
            package = MaintenancePackage.objects.get(id=package_id, is_active=True)
            
            # Get the appropriate Stripe price ID
            price_id = package.stripe_price_id_monthly if billing_cycle == 'monthly' else package.stripe_price_id_yearly
            
            if not price_id:
                return JsonResponse({'error': 'Pricing not configured for this package'}, status=400)
            
            # Create Stripe checkout session
            checkout_session = stripe.checkout.Session.create(
                customer_email=request.user.email,
                payment_method_types=['card'],
                line_items=[{
                    'price': price_id,
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=request.build_absolute_uri('/dashboard/?subscription=success'),
                cancel_url=request.build_absolute_uri('/payments/subscribe/?canceled=true'),
                metadata={
                    'user_id': request.user.id,
                    'package_id': package.id,
                    'billing_cycle': billing_cycle,
                }
            )
            
            return JsonResponse({'checkout_url': checkout_session.url})
            
        except Exception as e:
            logger.error(f"Error creating subscription: {str(e)}")
            return JsonResponse({'error': str(e)}, status=400)
    
    context = {
        'packages': packages,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY
    }
    return render(request, 'payments/subscribe.html', context)


@login_required
def manage_subscription_view(request):
    """Allow users to manage their subscriptions"""
    subscriptions = Subscription.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'subscriptions': subscriptions
    }
    return render(request, 'payments/manage_subscription.html', context)


@csrf_exempt
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET
    
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except ValueError:
        logger.error("Invalid payload in Stripe webhook")
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        logger.error("Invalid signature in Stripe webhook")
        return HttpResponse(status=400)
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        handle_checkout_session_completed(session)
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        handle_subscription_updated(subscription)
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        handle_subscription_deleted(subscription)
    
    elif event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        handle_payment_intent_succeeded(payment_intent)
    
    else:
        logger.info(f'Unhandled event type: {event["type"]}')
    
    return HttpResponse(status=200)


def handle_checkout_session_completed(session):
    """Handle completed checkout session"""
    try:
        if session.mode == 'subscription':
            metadata = session.metadata
            user_id = metadata.get('user_id')
            package_id = metadata.get('package_id')
            billing_cycle = metadata.get('billing_cycle', 'monthly')
            
            if user_id and package_id:
                from django.contrib.auth.models import User
                user = User.objects.get(id=user_id)
                package = MaintenancePackage.objects.get(id=package_id)
                
                # Get the subscription from Stripe
                stripe_subscription = stripe.Subscription.retrieve(session.subscription)
                
                # Create or update subscription in database
                Subscription.objects.update_or_create(
                    stripe_subscription_id=session.subscription,
                    defaults={
                        'user': user,
                        'package': package,
                        'status': stripe_subscription.status,
                        'billing_cycle': billing_cycle,
                        'current_period_start': stripe_subscription.current_period_start,
                        'current_period_end': stripe_subscription.current_period_end,
                        'cancel_at_period_end': stripe_subscription.cancel_at_period_end,
                    }
                )
                
    except Exception as e:
        logger.error(f"Error handling checkout session completed: {str(e)}")


def handle_subscription_updated(stripe_subscription):
    """Handle subscription updates"""
    try:
        subscription = Subscription.objects.get(stripe_subscription_id=stripe_subscription['id'])
        subscription.status = stripe_subscription['status']
        subscription.current_period_start = stripe_subscription['current_period_start']
        subscription.current_period_end = stripe_subscription['current_period_end']
        subscription.cancel_at_period_end = stripe_subscription['cancel_at_period_end']
        subscription.save()
        
    except Subscription.DoesNotExist:
        logger.warning(f"Subscription not found: {stripe_subscription['id']}")
    except Exception as e:
        logger.error(f"Error handling subscription update: {str(e)}")


def handle_subscription_deleted(stripe_subscription):
    """Handle subscription deletion"""
    try:
        subscription = Subscription.objects.get(stripe_subscription_id=stripe_subscription['id'])
        subscription.status = 'canceled'
        subscription.save()
        
    except Subscription.DoesNotExist:
        logger.warning(f"Subscription not found: {stripe_subscription['id']}")
    except Exception as e:
        logger.error(f"Error handling subscription deletion: {str(e)}")


def handle_payment_intent_succeeded(payment_intent):
    """Handle successful payment intent"""
    try:
        pi = PaymentIntent.objects.get(stripe_payment_intent_id=payment_intent['id'])
        pi.status = 'succeeded'
        pi.save()
        
    except PaymentIntent.DoesNotExist:
        logger.warning(f"Payment intent not found: {payment_intent['id']}")
    except Exception as e:
        logger.error(f"Error handling payment intent success: {str(e)}")
