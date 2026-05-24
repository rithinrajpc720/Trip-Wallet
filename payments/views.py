"""Demo payment system. NOT a real payment processor.

All transactions are simulated. Card details are NEVER stored beyond last4.
"""
import random
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone

from accounts.decorators import login_required_custom, admin_required
from .models import SubscriptionPlan, UserSubscription, Payment
from .forms import CardPaymentForm, UpiPaymentForm


def get_active_subscription(user):
    """Returns currently active (non-expired) subscription for a user, or None."""
    if user is None:
        return None
    sub = UserSubscription.objects.filter(user=user, is_active=True).order_by('-started_at').first()
    if sub and sub.is_expired():
        sub.is_active = False
        sub.save(update_fields=['is_active'])
        return None
    return sub


def pricing(request):
    """Public pricing page."""
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('sort_order', 'price_inr')
    user_id = request.session.get('login_id')
    current_sub = None
    if user_id:
        from accounts.models import Login
        try:
            user = Login.objects.get(LOGIN_ID=user_id)
            current_sub = get_active_subscription(user)
        except Login.DoesNotExist:
            pass
    return render(request, 'pricing.html', {
        'plans': plans,
        'current_sub': current_sub,
    })


@login_required_custom
def checkout(request, plan_id):
    """Show checkout form for chosen plan."""
    plan = get_object_or_404(SubscriptionPlan, pk=plan_id, is_active=True)
    user = request.current_user

    # If FREE plan — activate immediately, no payment needed
    if plan.is_free:
        return _activate_free_plan(request, user, plan)

    method = request.GET.get('method', 'card')
    card_form = CardPaymentForm()
    upi_form = UpiPaymentForm()

    return render(request, 'payment-checkout.html', {
        'plan': plan,
        'card_form': card_form,
        'upi_form': upi_form,
        'method': method,
    })


def _activate_free_plan(request, user, plan):
    """Activate free plan immediately — no payment needed."""
    # Deactivate any existing subs
    UserSubscription.objects.filter(user=user, is_active=True).update(is_active=False)
    expires = timezone.now() + timedelta(days=plan.duration_days)
    sub = UserSubscription.objects.create(
        user=user, plan=plan, expires_at=expires, is_active=True,
    )
    Payment.objects.create(
        subscription=sub, user=user, plan=plan, amount=0.0,
        status='success', completed_at=timezone.now(),
        payment_method='demo_card', notes='Free plan activation (no charge).',
    )
    messages.success(request, f'🎉 You are now on the {plan.name} plan!')
    return redirect('subscription_manage')


@login_required_custom
def process_payment(request, plan_id):
    """Process demo payment — randomly succeeds with 90% probability."""
    if request.method != 'POST':
        return redirect('checkout', plan_id=plan_id)

    plan = get_object_or_404(SubscriptionPlan, pk=plan_id, is_active=True)
    user = request.current_user
    method = request.POST.get('payment_method', 'card')

    if method == 'upi':
        form = UpiPaymentForm(request.POST)
    else:
        form = CardPaymentForm(request.POST)

    if not form.is_valid():
        messages.error(request, 'Please fix the errors and retry.')
        # Re-render with errors
        if method == 'upi':
            return render(request, 'payment-checkout.html', {
                'plan': plan, 'upi_form': form, 'card_form': CardPaymentForm(), 'method': 'upi',
            })
        return render(request, 'payment-checkout.html', {
            'plan': plan, 'card_form': form, 'upi_form': UpiPaymentForm(), 'method': 'card',
        })

    # Simulate payment processing
    success = random.random() < 0.9  # 90% success rate

    payment = Payment(
        user=user, plan=plan, amount=plan.price_inr,
        payment_method='demo_upi' if method == 'upi' else 'demo_card',
        status='pending', is_demo=True,
    )
    if method == 'upi':
        payment.upi_id = form.cleaned_data['upi_id']
    else:
        payment.card_last4 = form.card_last4()
        payment.card_holder = form.cleaned_data.get('card_holder', '')
    payment.save()

    if success:
        # Activate subscription
        UserSubscription.objects.filter(user=user, is_active=True).update(is_active=False)
        expires = timezone.now() + timedelta(days=plan.duration_days)
        sub = UserSubscription.objects.create(
            user=user, plan=plan, expires_at=expires, is_active=True,
            auto_renew=request.POST.get('auto_renew') == 'on',
        )
        payment.subscription = sub
        payment.status = 'success'
        payment.completed_at = timezone.now()
        payment.notes = 'Demo payment — simulated success.'
        payment.save()
        messages.success(request, f'💰 Payment successful! You are now on the {plan.name} plan.')
        return redirect('payment_success', payment_id=payment.payment_id)
    else:
        payment.status = 'failed'
        payment.notes = 'Demo payment — simulated failure (10% chance for testing).'
        payment.save()
        messages.error(request, '❌ Payment failed. Please try again.')
        return redirect('payment_failed', payment_id=payment.payment_id)


@login_required_custom
def payment_success(request, payment_id):
    payment = get_object_or_404(Payment, pk=payment_id, user=request.current_user)
    return render(request, 'payment-success.html', {'payment': payment})


@login_required_custom
def payment_failed(request, payment_id):
    payment = get_object_or_404(Payment, pk=payment_id, user=request.current_user)
    return render(request, 'payment-failed.html', {'payment': payment})


@login_required_custom
def payment_history(request):
    payments = Payment.objects.filter(user=request.current_user).select_related('plan').order_by('-created_at')
    return render(request, 'payment-history.html', {'payments': payments})


@login_required_custom
def subscription_manage(request):
    user = request.current_user
    current_sub = get_active_subscription(user)
    history = UserSubscription.objects.filter(user=user).select_related('plan').order_by('-started_at')[:10]
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('sort_order', 'price_inr')
    return render(request, 'subscription-manage.html', {
        'current_sub': current_sub,
        'history': history,
        'plans': plans,
    })


@login_required_custom
def subscription_cancel(request):
    if request.method != 'POST':
        return redirect('subscription_manage')
    user = request.current_user
    sub = get_active_subscription(user)
    if not sub:
        messages.warning(request, 'No active subscription to cancel.')
        return redirect('subscription_manage')
    sub.is_active = False
    sub.cancelled_at = timezone.now()
    sub.auto_renew = False
    sub.save()
    messages.info(request, f'Subscription to {sub.plan.name} cancelled. Access continues until expiry.')
    return redirect('subscription_manage')


# ===== Admin =====

@admin_required
def admin_payments(request):
    payments = Payment.objects.select_related('user', 'plan').all()
    total_revenue = sum(p.amount for p in payments if p.status == 'success')
    success_count = payments.filter(status='success').count()
    failed_count = payments.filter(status='failed').count()
    return render(request, 'admin-payments.html', {
        'payments': payments,
        'total_revenue': total_revenue,
        'success_count': success_count,
        'failed_count': failed_count,
        'plans': SubscriptionPlan.objects.all(),
    })


@admin_required
def admin_subscriptions(request):
    subs = UserSubscription.objects.select_related('user', 'plan').all()
    return render(request, 'admin-subscriptions.html', {
        'subs': subs,
    })
