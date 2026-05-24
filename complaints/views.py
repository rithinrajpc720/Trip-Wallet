from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from accounts.decorators import login_required_custom, admin_required
from .models import Complaint
from .forms import ComplaintForm, ComplaintResponseForm


@login_required_custom
def my_complaints(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.current_user
            c.save()
            messages.success(request, '📩 Complaint submitted.')
            return redirect('my_complaints')
    else:
        form = ComplaintForm()
    complaints = Complaint.objects.filter(user=request.current_user)
    user_type = request.current_user.user_type
    template = 'traveler-complaints.html' if user_type == 'traveler' else 'coordinator-complaints.html'
    return render(request, template, {'form': form, 'complaints': complaints})


@admin_required
def admin_complaints(request):
    complaints = Complaint.objects.select_related('user').all()
    return render(request, 'admin-complaints.html', {'complaints': complaints})


@admin_required
def admin_complaint_respond(request, pk):
    c = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        form = ComplaintResponseForm(request.POST, instance=c)
        if form.is_valid():
            form.save()
            messages.success(request, 'Response saved.')
    return redirect('admin_complaints')
