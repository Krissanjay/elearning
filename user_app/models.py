from django.conf import settings
from django.contrib.auth.models import AbstractUser, User
from django.db import models

# Create your models here.

class loginTable(models.Model):
    username = models.CharField(max_length=200)
    password = models.CharField(max_length=200)
    password2 = models.CharField(max_length=200)
    type=models.CharField(max_length=200)

    def __str__(self):
        return '{}'.format(self.username)

class Course(models.Model):
    course=models.CharField(max_length=200)
    price=models.IntegerField()
    duration=models.CharField(max_length=200)
    def __str__(self):
        return '{}'.format(self.course)
class Video(models.Model):
    video_name=models.CharField(max_length=200)
    video=models.FileField(upload_to='videos/')
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='videos')
    trainer = models.ForeignKey('Trainer', on_delete=models.SET_NULL, null=True, blank=True)


    def __str__(self):
        return '{}'.format(self.video_name)





class Trainer(models.Model):
    trainer_name = models.CharField(max_length=200)
    trainer_password = models.CharField(max_length=200)
    trainer_password2 = models.CharField(max_length=200)
    trainer_skypeid = models.CharField(max_length=200)
    trainer_whatsapp=models.IntegerField()
    trainer_course=models.ForeignKey(Course,on_delete=models.CASCADE)

    def __str__(self):
        return '{}'.format(self.trainer_name)

class UserModel(models.Model):
    username=models.CharField(max_length=200)
    password = models.CharField(max_length=200)
    password2 = models.CharField(max_length=200)
    trainer = models.ForeignKey(Trainer, on_delete=models.SET_NULL, null=True, blank=True,related_name='students')
    course_name = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True,)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    country=models.CharField(max_length=250)
    state=models.CharField(max_length=200,null=True,blank=True)
    village=models.CharField(max_length=200,null=True,blank=True)


    def __str__(self):
        return '{}'.format(self.username)

class Rating(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()

    class Meta:
        unique_together = ('user', 'video')  # prevent multiple ratings

    def __str__(self):
        return f"{self.user.username} rated {self.video.video_name}: {self.rating}"

class RatingTrainer(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.user.username} rated {self.trainer.trainer_name}: {self.rating}"


class VideoProgress(models.Model):
    user=models.ForeignKey(UserModel,on_delete=models.CASCADE)
    video=models.ForeignKey(Video,on_delete=models.CASCADE)
    watched=models.BooleanField(default=False)

    class Meta:
        unique_together=('user','video')

    def __str__(self):
        return f"{self.user.username} watched {self.video.video_name}:{self.watched}"


class Payment(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    balance_amount=models.DecimalField(max_digits=10,decimal_places=2)

    def __str__(self):
        return f"{self.user.username} - {self.course.course} - ${self.amount}"