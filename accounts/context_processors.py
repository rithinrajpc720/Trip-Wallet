from .models import Login


def user_context(request):
    """Inject current user + active subscription into all templates."""
    ctx = {
        'current_user': None,
        'current_user_type': None,
        'current_display_name': None,
        'current_subscription': None,
    }
    login_id = request.session.get('login_id')
    if login_id:
        try:
            user = Login.objects.get(LOGIN_ID=login_id)
            ctx['current_user'] = user
            ctx['current_user_type'] = user.user_type
            ctx['current_display_name'] = user.get_display_name()
            try:
                from payments.views import get_active_subscription
                ctx['current_subscription'] = get_active_subscription(user)
            except Exception:
                pass
        except Login.DoesNotExist:
            pass
    return ctx
