from django.contrib.auth.decorators import user_passes_test

def admin_required(view_func):
    decorator = user_passes_test(lambda u: u.is_active and u.is_staff)
    return decorator(view_func)
