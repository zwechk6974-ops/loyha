from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('gps/', views.gps_check, name='gps_check'),
    path('verify-location/', views.verify_location, name='verify_location'),
    path('face-id/', views.face_id_view, name='face_id'),
    path('verify-face/', views.verify_face, name='verify_face'),
]
