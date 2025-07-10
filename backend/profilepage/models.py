from django.db import models

from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
# Create your models here.

def validate_cnic(value):
  if len(value) != 13 or not value.isdigit():
    raise ValidationError("Digit must be 13 and only digits")
    

class Profile(models.Model):
  user = models.OneToOneField(User , on_delete=models.CASCADE)
  name = models.CharField(max_length=250)
  cnic = models.CharField(max_length=13 , validators=[validate_cnic])
  phone_number  = models.CharField()
  address = models.CharField(max_length=500)
  Job_title = models.CharField(max_length=250)
  image = models.ImageField(upload_to='profile_image/' , null=True , blank=True)
  employee_id = models.CharField(max_length=100)
  joining_date = models.DateField(null=True, blank=True)

  def __str__(self):
      return self.name
  


  
class EmployeeDocument(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='documents')
    document_image = models.ImageField(upload_to='employee_documents/')
    caption = models.CharField(max_length=255, blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.name} - {self.caption or 'No Caption'}"