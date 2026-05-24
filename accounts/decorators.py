from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .models import Login


def _get_user(request):
    login_id = request.session.get('login_id')
    if not login_id:
        return None
    try:
        return Login.objects.get(LOGIN_ID=login_id, is_active=True)
    except Login.DoesNotExist:
        return None


def login_required_custom(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = _get_user(request)
        if not user:
            messages.warning(request, 'Please log in to continue.')
            return redirect('landing')
        request.current_user = user
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = _get_user(request)
        if not user or user.user_type != 'admin':
            messages.error(request, 'Admin access required.')
            return redirect('admin_login')
        request.current_user = user
        return view_func(request, *args, **kwargs)
    return wrapper


def coordinator_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = _get_user(request)
        if not user or user.user_type != 'coordinator':
            messages.error(request, 'Coordinator access required.')
            return redirect('coordinator_login')
        request.current_user = user
        return view_func(request, *args, **kwargs)
    return wrapper


def traveler_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = _get_user(request)
        if not user or user.user_type != 'traveler':
            messages.error(request, 'Traveler access required.')
            return redirect('traveler_login')
        request.current_user = user
        return view_func(request, *args, **kwargs)
    return wrapper


def trip_access_required(view_func):
    """Allow if coordinator owns the trip or traveler is participant."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = _get_user(request)
        if not user:
            return redirect('landing')
        trip_id = kwargs.get('trip_id')
        from trips.models import Trip, TripParticipant
        try:
            trip = Trip.objects.get(trip_id=trip_id)
        except Trip.DoesNotExist:
            messages.error(request, 'Trip not found.')
            return redirect('landing')
        allowed = False
        if user.user_type == 'admin':
            allowed = True
        elif user.user_type == 'coordinator' and trip.coordinator.login_id == user.LOGIN_ID:
            allowed = True
        elif user.user_type == 'traveler':
            allowed = TripParticipant.objects.filter(trip=trip, traveler__login=user, is_active=True).exists()
        if not allowed:
            messages.error(request, 'You do not have access to this trip.')
            return redirect('landing')
        request.current_user = user
        request.current_trip = trip
        return view_func(request, *args, **kwargs)
    return wrapper
