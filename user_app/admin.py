from django.contrib import admin

from user_app.models import UserModel, loginTable,Course,Video,Rating,Trainer,RatingTrainer,VideoProgress,Payment

# Register your models here.
admin.site.register(UserModel)
admin.site.register(loginTable)
admin.site.register(Course)
admin.site.register(Video)
admin.site.register(Rating)
admin.site.register(Trainer)
admin.site.register(RatingTrainer)
admin.site.register(VideoProgress)
admin.site.register(Payment)
