from django.utils.dateparse import parse_date
from rest_framework import filters, status, viewsets
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from core.models import Category, Task
from .serializers import CategorySerializer, RegisterSerializer, TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "category__name"]
    ordering_fields = ["created_at", "updated_at", "reminder_date", "priority", "title"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = (
            Task.objects.filter(user=self.request.user)
            .select_related("user", "category")
        )

        params = self.request.query_params

        status_value = params.get("status")
        if status_value in ("true", "false"):
            queryset = queryset.filter(status=(status_value == "true"))

        priority = params.get("priority")
        if priority in ("1", "2", "3"):
            queryset = queryset.filter(priority=int(priority))

        category_id = params.get("category")
        if category_id:
            if category_id == "none":
                queryset = queryset.filter(category__isnull=True)
            elif category_id.isdigit():
                queryset = queryset.filter(category_id=int(category_id))

        reminder_date = params.get("reminder_date")
        if reminder_date:
            parsed = parse_date(reminder_date)
            if parsed:
                queryset = queryset.filter(reminder_date__date=parsed)

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]
    ordering = ["name"]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RegisterAPIView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": "ثبت‌نام با موفقیت انجام شد.",
                "user": {
                    "id": user.pk,
                    "phone": user.phone,
                    "email": user.email,
                    "fullname": user.fullname,
                },
            },
            status=status.HTTP_201_CREATED,
        )
