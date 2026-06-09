from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:admin_login')
        if request.user.user_type != 'admin':
            messages.error(request, "Sizga bu sahifaga kirish ruxsati yo'q!")
            return redirect('accounts:admin_login')
        return view_func(request, *args, **kwargs)
    return wrapper


def user_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:user_login')
        if request.user.user_type != 'user':
            messages.error(request, "Sizga bu sahifaga kirish ruxsati yo'q!")
            return redirect('accounts:user_login')
        return view_func(request, *args, **kwargs)
    return wrapper
