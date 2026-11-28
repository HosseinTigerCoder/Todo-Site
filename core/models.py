from django.db import models
from accounts.models import User
from django.utils import timezone

# Create your models here.
class Task(models.Model):
    PRIORITY_CHOICES = [
        (1,'کم'),
        (2,'متوسط'),
        (3,'زیاد')
    ]
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='tasks')
    title = models.CharField(max_length=255)
    priority = models.IntegerField(choices=PRIORITY_CHOICES,default=2,verbose_name='اهمیت وظیفه')
    reminder_date = models.DateTimeField(blank=True,null=True)
    status = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title