from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AttendanceSheetViewSet

router = DefaultRouter()
router.register('sheets', AttendanceSheetViewSet, basename='sheet')

urlpatterns = [
    path('attendance/', include(router.urls)),
]
