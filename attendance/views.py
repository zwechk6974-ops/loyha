import json
import base64
import numpy as np
import cv2
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import logout

from accounts.decorators import user_required
from accounts.models import CustomUser
from .models import MapZone, Attendance


def point_in_polygon(point, polygon):
    x, y = point
    n = len(polygon)
    inside = False
    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside


@user_required
def gps_check(request):
    return render(request, 'attendance/gps_check.html')


@csrf_exempt
def verify_location(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        lat = data.get('lat')
        lng = data.get('lng')

        map_zone = MapZone.objects.filter(is_active=True).first()
        if not map_zone:
            return JsonResponse({
                'status': 'error',
                'message': 'Hudud belgilanmagan. Iltimos admin bilan bog\'laning!'
            })

        polygon = map_zone.get_coordinates_list()
        if not polygon:
            return JsonResponse({
                'status': 'error',
                'message': 'Hudud koordinatalari topilmadi!'
            })

        if not point_in_polygon((lng, lat), polygon):
            return JsonResponse({
                'status': 'error',
                'message': 'Siz ishda emassiz! Iltimos ish joyingizga keling.'
            })

        attendance, created = Attendance.objects.get_or_create(
            user=request.user,
            date__date=timezone.now().date(),
            defaults={
                'location_lat': lat,
                'location_lng': lng,
                'is_present': False,
            }
        )
        if not created:
            attendance.location_lat = lat
            attendance.location_lng = lng
            attendance.save()

        return JsonResponse({'status': 'success', 'message': 'Joylashuv tasdiqlandi!'})

    return JsonResponse({'status': 'error', 'message': 'Faqat POST so\'rovi qabul qilinadi'})


@csrf_exempt
@user_required
def face_id_view(request):
    return render(request, 'attendance/face_id.html')


@csrf_exempt
def verify_face(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        image_data = data.get('image', '')
        user_id = data.get('user_id')

        if not image_data:
            return JsonResponse({'status': 'error', 'message': 'Rasm topilmadi!'})

        try:
            format, imgstr = image_data.split(';base64,')
            img_bytes = base64.b64decode(imgstr)
            nparr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            user = CustomUser.objects.get(id=user_id)
            if not user.face_image:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Foydalanuvchi yuzi topilmadi!'
                })

            uploaded_face_path = user.face_image.path

            uploaded_img = cv2.imread(uploaded_face_path)
            if uploaded_img is None:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Yuklangan rasmni o\'qishda xatolik!'
                })

            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )

            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray_uploaded = cv2.cvtColor(uploaded_img, cv2.COLOR_BGR2GRAY)

            faces_frame = face_cascade.detectMultiScale(gray_frame, 1.1, 5)
            faces_uploaded = face_cascade.detectMultiScale(gray_uploaded, 1.1, 5)

            if len(faces_frame) == 0:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Yuz aniqlanmadi! Iltimos yuzingizni kameraga to\'g\'ri tuting.'
                })

            if len(faces_uploaded) == 0:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Yuklangan rasmda yuz aniqlanmadi!'
                })

            (fx, fy, fw, fh) = faces_frame[0]
            face_roi = gray_frame[fy:fy+fh, fx:fx+fw]
            face_roi = cv2.resize(face_roi, (200, 200))

            (ux, uy, uw, uh) = faces_uploaded[0]
            uploaded_roi = gray_uploaded[uy:uy+uh, ux:ux+uw]
            uploaded_roi = cv2.resize(uploaded_roi, (200, 200))

            recognizer = cv2.face.LBPHFaceRecognizer_create()

            labels = np.array([1])
            face_images = [uploaded_roi]

            recognizer.train(face_images, labels)
            label, confidence = recognizer.predict(face_roi)

            threshold = 70
            if confidence < threshold:
                attendance, created = Attendance.objects.get_or_create(
                    user=request.user,
                    date__date=timezone.now().date(),
                    defaults={
                        'is_present': True,
                        'face_verified': True,
                    }
                )
                if not created:
                    attendance.is_present = True
                    attendance.face_verified = True
                    attendance.save()

                return JsonResponse({
                    'status': 'success',
                    'message': 'Face ID muvaffaqiyatli tasdiqlandi!',
                    'redirect': '/accounts/admin/dashboard/'
                })
            else:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Aldamang! Yuzingiz tizimdagi rasm bilan mos kelmadi.'
                })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Xatolik yuz berdi: {str(e)}'
            })

    return JsonResponse({'status': 'error', 'message': 'Faqat POST so\'rovi qabul qilinadi'})
