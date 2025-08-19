from django.urls import path

from user_app import views

urlpatterns = [
    path('',views.userRegistration,name='register'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('login/',views.login_page,name='login'),
    path('student/',views.student_view,name='student'),
    path('trainer/',views.trainer_view,name='trainer'),
    path('manager/',views.manager_view,name='manager'),
    path('logout/',views.logout_view,name='logout'),
    # path('checkout/',views.create_checkout_session,name='checkout'),
    # path('checkout/<int:course_id>/',views.checkout_input_page,name='customcheckout'),
    path('checkout/',views.create_checkout_session, name='checkout'),
    path('checkout-input/<int:course_id>/', views.checkout_input_page, name='checkout_input'),

    path('success/',views.success,name='success'),
    path('cancel/',views.cancel,name='cancel'),
    path('course_profile/<int:course_id>/',views.course_profile,name='courseprofile'),
    # path('course_profile1/',views.course_profile1,name='courseprofile1'),
    # path('course/<int:course_id>/', views.course_videos, name='course_videos'),
    path('rate-video/<int:video_id>/', views.rate_video, name='rate_video'),
    path('rate-trainer/<int:trainer_id>/', views.rate_trainer, name='rate_trainer'),
    path('addtrainer', views.add_trainer, name='addtrainer'),
    path('addcourse/', views.add_course, name='addcourse'),
    path('settrainer/<int:student_id>/', views.set_trainer, name='settrainer'),
    path('liststudent/', views.list_student, name='liststudent'),

    path('liststudenttr/', views.list_student_trainer, name='liststudenttr'),
    path('addvideo/',views.add_video, name='addvideo'),
    path('watch_video/<int:video_id>/', views.mark_video_watched, name='mark_video_watched'),
    path('studentdetailstr/<int:student_id>/', views.student_details_tr, name='studentdetailstr'),
    path('studentdetailsmanager/<int:student_id>/', views.student_details_manager, name='studentdetailsmanager'),
    path('payments/', views.payments, name='payments'),

]