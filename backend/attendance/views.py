from rest_framework import viewsets
from .models import AttendanceSheet
from .serializers import AttendanceSheetSerializer, AttendanceSheetCreateSerializer

class AttendanceSheetViewSet(viewsets.ModelViewSet):
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AttendanceSheetCreateSerializer
        return AttendanceSheetSerializer

    def get_queryset(self):
        user = self.request.user
        return AttendanceSheet.objects.filter(profile__user=user)

