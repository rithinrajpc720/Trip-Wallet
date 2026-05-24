from django.shortcuts import render, redirect
from django.contrib import messages

from accounts.decorators import login_required_custom, admin_required
from .models import Feedback
from .forms import FeedbackForm


@login_required_custom
def my_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.user = request.current_user
            f.save()
            messages.success(request, '⭐ Thanks for your feedback!')
            return redirect('my_feedback')
    else:
        form = FeedbackForm()
    feedbacks = Feedback.objects.filter(user=request.current_user)
    user_type = request.current_user.user_type
    template = 'traveler-feedback.html' if user_type == 'traveler' else 'coordinator-feedback.html'
    return render(request, template, {'form': form, 'feedbacks': feedbacks})


@admin_required
def admin_feedback(request):
    feedbacks = Feedback.objects.select_related('user').all()
    avg = 0
    if feedbacks.exists():
        total = sum(f.rating for f in feedbacks)
        avg = total / feedbacks.count()
    return render(request, 'admin-feedback.html', {'feedbacks': feedbacks, 'avg': round(avg, 2)})
