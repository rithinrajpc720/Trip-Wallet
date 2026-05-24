from .models import Login


def user_context(request):
    """Inject current user into all templates."""
    ctx = {
        'current_user': None,
        'current_user_type': None,
        'current_display_name': None,
    }
    login_id = request.session.get('login_id')
    if login_id:
        try:
            user = Login.objects.get(LOGIN_ID=login_id)
            ctx['current_user'] = user
            ctx['current_user_type'] = user.user_type
            ctx['current_display_name'] = user.get_display_name()
        except Login.DoesNotExist:
            pass
    return ctx
