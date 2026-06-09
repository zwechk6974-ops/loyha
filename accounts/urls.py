from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.admin_login_view, name='admin_login'),
    path('login/', views.admin_login_view, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('map-zone/', views.map_zone_view, name='map_zone'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('user/login/', views.user_login_view, name='user_login'),
    path('user/logout/', views.user_logout, name='user_logout'),
]
