import pickle
import os
import json
import random
import logging
from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Profile

# Set up logging
logger = logging.getLogger(__name__)

class SpamDetectionView(APIView):
    model = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if SpamDetectionView.model is None:
            try:
                model_path = os.path.join(os.path.dirname(__file__), 'spam_detector_model.pkl')
                with open(model_path, 'rb') as f:
                    SpamDetectionView.model = pickle.load(f)
                logger.info("Spam detection model loaded successfully.")
            except Exception as e:
                logger.error(f"Error loading model: {e}")
                SpamDetectionView.model = None

    def post(self, request):
        text_data = request.data.get('text', None)
        if text_data is None:
            return Response({'error': 'No text provided'}, status=status.HTTP_400_BAD_REQUEST)

        processed_text = text_data.lower().strip()
        input_data = [processed_text]

        try:
            if SpamDetectionView.model:
                prediction = SpamDetectionView.model.predict(input_data)
                is_spam = prediction[0] == 'spam'
                return Response({'spam': is_spam}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Model not loaded'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return Response({'error': f"Prediction error: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
@csrf_exempt
def send_otp(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get("email")

            if not email:
                return JsonResponse({"error": "Email is required"}, status=400)

            user, created = User.objects.get_or_create(email=email, defaults={"username": email.split('@')[0]})

            # Generate OTP and send email
            otp = random.randint(100000, 999999)
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.set_otp(otp)
            profile.save()

            send_mail(
                "Your OTP Code",
                f"Your OTP code is {otp}. It will expire in 5 minutes.",
                settings.DEFAULT_FROM_EMAIL,
                [email],
            )
            return JsonResponse({"message": "OTP sent successfully"}, status=200)
        except Exception as e:
            return JsonResponse({"error": f"Failed to send OTP: {e}"}, status=500)
    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def verify_otp(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get("email")
            otp = data.get("otp")

            if not email or not otp:
                return JsonResponse({"error": "Email and OTP are required"}, status=400)

            user = User.objects.filter(email=email).first()
            if user and user.profile.otp == int(otp) and user.profile.otp_is_valid():
                user.profile.otp = None
                user.profile.save()
                return JsonResponse({"message": "OTP verified successfully"}, status=200)
            else:
                return JsonResponse({"error": "Invalid or expired OTP"}, status=400)
        except Exception as e:
            print(f"Error in OTP verification: {e}")  # Log error for debugging
            return JsonResponse({"error": f"OTP verification failed: {e}"}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)


