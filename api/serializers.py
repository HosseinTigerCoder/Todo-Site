from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from core.models import Category, Task

User = get_user_model()


class TaskSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)
    updated_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)
    completed_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Task
        fields = [
            "id", "user", "title", "priority", "category",
            "reminder_date", "status", "completed_at",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "user", "completed_at", "created_at", "updated_at"]

    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("عنوان وظیفه نمی‌تواند خالی باشد.")
        return value

    def validate_category(self, category):
        if category is None:
            return category
        request = self.context.get("request")
        if request and category.user_id != request.user.id:
            raise serializers.ValidationError("این دسته‌بندی متعلق به شما نیست.")
        return category

    def update(self, instance, validated_data):
        old_status = instance.status
        new_status = validated_data.get("status", old_status)

        instance = super().update(instance, validated_data)

        if new_status and not old_status:
            instance.completed_at = timezone.now()
            instance.save(update_fields=["completed_at"])
        elif not new_status and old_status:
            instance.completed_at = None
            instance.save(update_fields=["completed_at"])

        return instance


class CategorySerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)

    class Meta:
        model = Category
        fields = ["id", "user", "name", "created_at"]
        read_only_fields = ["id", "user", "created_at"]

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("نام دسته‌بندی نمی‌تواند خالی باشد.")

        request = self.context.get("request")
        if request:
            queryset = Category.objects.filter(user=request.user, name__iexact=value)
            if self.instance:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                raise serializers.ValidationError("این دسته‌بندی را قبلاً ساخته‌اید.")
        return value


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
        style={"input_type": "password"},
    )
    email = serializers.EmailField(required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = User
        fields = ["phone", "email", "fullname", "password"]

    def validate_email(self, value):
        # The custom User model permits a missing email.
        return value or None

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)
