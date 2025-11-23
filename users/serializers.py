# from rest_framework import serializers
# from django.contrib.auth import get_user_model
# from django.contrib.auth.password_validation import validate_password


# User = get_user_model()


# class RegisterSerializer(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True)

#     class Meta:
#         model = User
#         fields = ('email','password','full_name')

#     def validate_password(self, value):
#         validate_password(value, self.context['request'].user if 'request' in self.context else None)
#         return value

#     def create(self, validated_data):
#         user = User.objects.create_user(
#         email=validated_data['email'],
#         password=validated_data['password'],
#         full_name=validated_data.get('full_name','')
#         )
#         user.is_active = False
#         user.save()
#         return user
    
from django.contrib.auth import get_user_model, authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


# ----------------------------
# Serializer ثبت نام
# ----------------------------
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('email', 'full_name', 'phone', 'password', 'password2')

    def validate_password(self, value):
        """Validate password using Django's password validators."""
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords must match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


# ----------------------------
# Serializer لاگین
# ----------------------------
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        # Pass request to authenticate for django-axes compatibility
        request = self.context.get('request')
        user = authenticate(request=request, email=attrs['email'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError({
                "non_field_errors": ["Invalid email or password."]
            })
        if not user.is_active:
            raise serializers.ValidationError({
                "non_field_errors": ["Account is not activated. Please contact support."]
            })
        attrs['user'] = user
        return attrs


# ----------------------------
# Serializer پروفایل کاربر
# ----------------------------
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'phone', 'is_active', 'is_staff', 'date_joined')
        read_only_fields = ('id', 'email', 'is_active', 'is_staff', 'date_joined')


# ----------------------------
# Serializer تغییر رمز عبور
# ----------------------------
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True)

    def validate_new_password(self, value):
        """Validate new password using Django's password validators."""
        validate_password(value, user=self.context['request'].user)
        return value
