from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView,TokenRefreshView
from . import views
from django.urls import path,include

router = DefaultRouter()
router.register('tasks',views.TaskViewset,basename='task')


urlpatterns = [
    path('',include(router.urls)),
    path('register/',views.RegisterAPIView.as_view(),name='register'),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]