from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Profile(models.Model):
  user = models.OneToOneField(User , on_delete=models.CASCADE)
  name = models.CharField(max_length=250)
  cnic = models.IntegerField()
  phone_number  = models.IntegerField()
  address = models.CharField(max_length=500)
  Job_title = models.CharField(max_length=250)
  image = models.ImageField(upload_to='profile_image/' , null=True , blank=True)