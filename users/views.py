# from django.shortcuts import render

# from rest_framework_simplejwt.views import TokenObtainPairView
# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework.exceptions import AuthenticationFailed


# class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
#     @classmethod
#     def get_token(cls, user):
#         token = super().get_token(user)
#         # اضافه کردن claims سفارشی
#         token['email'] = user.email
#         return token

#     def validate(self, attrs):
#         data = super().validate(attrs)
#         if not self.user.is_active:
#             raise AuthenticationFailed('Account is not activated')
#         # بررسی قفل حساب یا banned
#         return data

# class MyTokenObtainPairView(TokenObtainPairView):
#     serializer_class = MyTokenObtainPairSerializer


from rest_framework import generics, status, permissions
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer, ChangePasswordSerializer

User = get_user_model()


# ----------------------------
# ثبت نام
# ----------------------------
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        # Return user data with success message
        user_data = UserSerializer(user).data
        return Response({
            'message': 'User registered successfully',
            'user': user_data
        }, status=status.HTTP_201_CREATED)


# ----------------------------
# لاگین
# ----------------------------
class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        # Return tokens with user data
        user_data = UserSerializer(user).data
        return Response({
            'message': 'Login successful',
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            },
            'user': user_data
        }, status=status.HTTP_200_OK)


# ----------------------------
# پروفایل کاربر
# ----------------------------
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ----------------------------
# تغییر رمز عبور
# ----------------------------
class ChangePasswordView(generics.UpdateAPIView):
    serializer_class = ChangePasswordSerializer
    model = User
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, queryset=None):
        return self.request.user

    def update(self, request, *args, **kwargs):
        self.object = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # بررسی رمز قدیمی
        if not self.object.check_password(serializer.validated_data['old_password']):
            return Response({
                "message": "Password change failed",
                "errors": {"old_password": ["Wrong password."]}
            }, status=status.HTTP_400_BAD_REQUEST)
        # تنظیم رمز جدید
        self.object.set_password(serializer.validated_data['new_password'])
        self.object.save()
        return Response({
            "message": "Password updated successfully"
        }, status=status.HTTP_200_OK)
