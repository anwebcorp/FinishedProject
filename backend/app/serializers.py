from rest_framework import serializers
from .models import Profile
from datetime import date
from dateutil.relativedelta import relativedelta

class ProfileSerializers(serializers.ModelSerializer):
    time_since_joining = serializers.SerializerMethodField()
    class Meta:
        model = Profile
        fields = '__all__'

    
    def get_time_since_joining(self, obj):
        if not obj.joining_date:
            return "Joining date not set"

        today = date.today()
        diff = relativedelta(today, obj.joining_date)

        years = diff.years
        months = diff.months
        days = diff.days

        return f"It has been {years} years, {months} months, and {days} days since the joining date."

        

class LoginSerializers(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
