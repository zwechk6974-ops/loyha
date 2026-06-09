import json
import base64
import numpy as np
import cv2
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .decorators import admin_required
from .forms import (
    AdminLoginForm, UserLoginForm, UserCreationForm,
    UserEditForm, PasswordChangeForm
)
from .models import CustomUser
from attendance.models import MapZone, Attendance


def admin_login_view(request):
    if request.user.is_authenticated and request.user.user_type == 'admin':
        return redirect('accounts:admin_dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.user_type == 'admin':
                login(request, user)
                return redirect('accounts:admin_dashboard')
            else:
                messages.error(request, "Siz admin emassiz!")
        else:
            username = request.POST.get('username', '')
            user_exists = CustomUser.objects.filter(username=username).first()
            if user_exists:
                messages.error(request, "Parolni xato kiritdingiz!")
            elif username:
                messages.error(request, "Loginni xato kiritdingiz!")
            else:
                messages.error(request, "Login va parolni xato kiritdingiz!")
            return render(request, 'accounts/admin_login.html', {'form': form, 'error': True})

    form = AdminLoginForm()
    return render(request, 'accounts/admin_login.html', {'form': form})


@admin_required
def admin_dashboard(request):
    users = CustomUser.objects.filter(user_type='user').order_by('-date_joined')
    today_attendance = Attendance.objects.filter(date__date__exact=Attendance.today_date())
    present_count = today_attendance.filter(is_present=True).count()
    total_users = users.count()
    return render(request, 'accounts/admin_dashboard.html', {
        'users': users,
        'total_users': total_users,
        'present_count': present_count,
        'today_attendance': today_attendance,
    })


@admin_required
def user_list(request):
    users = CustomUser.objects.filter(user_type='user').order_by('-date_joined')
    query = request.GET.get('q', '')
    if query:
        users = users.filter(
            first_name__icontains=query
        ) | users.filter(
            last_name__icontains=query
        ) | users.filter(
            username__icontains=query
        )
    return render(request, 'accounts/user_list.html', {'users': users, 'query': query})


@admin_required
def add_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            face_data = request.POST.get('face_data', '')
            if face_data:
                try:
                    format, imgstr = face_data.split(';base64,')
                    ext = format.split('/')[-1]
                    img_data = base64.b64decode(imgstr)
                    import uuid
                    filename = f"faces/{uuid.uuid4()}.{ext}"
                    from django.core.files.base import ContentFile
                    user.face_image.save(filename, ContentFile(img_data), save=False)
                except Exception as e:
                    messages.error(request, f"Rasm yuklashda xatolik: {e}")
            user.save()
            messages.success(request, "Foydalanuvchi muvaffaqiyatli qo'shildi!")
            return redirect('accounts:user_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = UserCreationForm()
    return render(request, 'accounts/add_user.html', {'form': form})


@admin_required
def edit_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, user_type='user')
    if request.method == 'POST':
        form_type = request.POST.get('form_type', '')

        if form_type == 'edit_info':
            form = UserEditForm(request.POST, instance=user)
            if form.is_valid():
                form.save()
                messages.success(request, "Foydalanuvchi ma'lumotlari yangilandi!")
                return redirect('accounts:user_list')
        elif form_type == 'change_password':
            password_form = PasswordChangeForm(request.POST)
            if password_form.is_valid():
                new_password = password_form.cleaned_data['new_password']
                user.set_password(new_password)
                user.save()
                messages.success(request, "Parol muvaffaqiyatli o'zgartirildi!")
                return redirect('accounts:user_list')

    form = UserEditForm(instance=user)
    password_form = PasswordChangeForm()
    return render(request, 'accounts/edit_user.html', {
        'edit_user': user,
        'form': form,
        'password_form': password_form,
    })


@admin_required
def delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, user_type='user')
    if request.method == 'POST':
        user.delete()
        messages.success(request, "Foydalanuvchi o'chirildi!")
    return redirect('accounts:user_list')


@admin_required
def map_zone_view(request):
    map_zone = MapZone.objects.filter(created_by=request.user, is_active=True).first()
    if request.method == 'POST':
        coordinates = request.POST.get('coordinates', '')
        if coordinates:
            if map_zone:
                map_zone.coordinates = coordinates
                map_zone.save()
            else:
                MapZone.objects.create(
                    created_by=request.user,
                    coordinates=coordinates,
                    is_active=True
                )
            messages.success(request, "Hudud muvaffaqiyatli saqlandi!")
            return redirect('accounts:map_zone')
    return render(request, 'accounts/map_zone.html', {'map_zone': map_zone})


def user_login_view(request):
    if request.user.is_authenticated and request.user.user_type == 'user':
        return redirect('attendance:gps_check')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.user_type == 'user':
                login(request, user)
                return redirect('attendance:gps_check')
            else:
                messages.error(request, "Siz foydalanuvchi emassiz!")
        else:
            messages.error(request, "Siz noto'g'ri parol yoki login kiritdingiz!")
            return render(request, 'accounts/user_login.html', {'form': form, 'error': True})

    form = UserLoginForm()
    return render(request, 'accounts/user_login.html', {'form': form})


def admin_logout(request):
    logout(request)
    return redirect('accounts:admin_login')


def user_logout(request):
    logout(request)
    return redirect('accounts:user_login')
