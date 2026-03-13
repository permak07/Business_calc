from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def subscription_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        profile = request.user.profile
        if profile.subscription_status != 'paid':
            messages.warning(request, 'Для доступа к этой функции необходима платная подписка.')
            return redirect('subscription_required')  # страница с тарифами
        return view_func(request, *args, **kwargs)
    return _wrapped_view