from decimal import Decimal

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import duration

from user_app.form import studentForm, VideoForm
from user_app.models import loginTable, UserModel, Course, Video, Rating, Trainer, RatingTrainer, VideoProgress, Payment

from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
# Create your views here.

def userRegistration(request):
    courses = Course.objects.all()  # for dropdown
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        password2 = request.POST.get('password1')
        course_id = request.POST.get('course')
        country = request.POST.get('country')
        village = request.POST.get('village')
        state=request.POST.get('state')
        email = request.POST.get('email')
        price=0.00

        if password != password2:
            messages.info(request, "Passwords do not match!")
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.warning(request, "Email already registered.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.warning(request, "Django user already exists.")
            return redirect('register')

        user = User.objects.create_user(username=username, password=password,email=email)
        user.is_active = False
        user.save()

        # Create loginTable entry
        login_table = loginTable(
            username=username,
            password=password,
            password2=password2,
            type='student'
        )
        login_table.save()

        # Create UserModel entry
        userprofile = UserModel(
            username=username,
            password=password,
            password2=password2,
            country=country,
            state=state,
            village=village,
            price=price,
        )
        userprofile.save()



        if course_id:
            try:
                course = Course.objects.get(id=course_id)
                userprofile.course_name = course  # Only if you allow course assignment
            except Course.DoesNotExist:
                messages.error(request, "Selected course not found.")
                return redirect('register')



        # Create Django auth user
        # if not User.objects.filter(username=username).exists():
        #     user = User.objects.create_user(username=username, password=password)
        #     user.save()
        # else:
        #     messages.warning(request, "Django user already exists.")



        current_site = get_current_site(request)
        subject = "Activate your account"
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_link = f"http://{current_site.domain}/activate/{uid}/{token}/"
        message = render_to_string('email_verification.html', {
            'user': user,
            'activation_link': activation_link
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

        messages.success(request, "Registration successful! Please check your email to activate your account.")
        return redirect('login')

        # messages.success(request, "Registration successful!")
        # return redirect('login')

    return render(request, 'register.html', {'courses': courses})
    # login_table=loginTable()
    # userprofile=UserModel()
    # username = request.POST.get('username')
    # password = request.POST.get('password')
    #
    # if request.method=='POST':
    #     userprofile.username=request.POST['username']
    #     userprofile.password=request.POST['password']
    #     userprofile.password2=request.POST['password1']
    #
    #     login_table.username=request.POST['username']
    #     login_table.password=request.POST['password']
    #     login_table.password2=request.POST['password1']
    #     login_table.type='student'
    #
    #     if request.POST['password']==request.POST['password1']:
    #         login_table.save()
    #         userprofile.save()
    #         user = User.objects.create_user(username=username,password=password,trainer=None)
    #         user.save()
    #         messages.info(request,"registration success!!")
    #         return redirect('login')
    #     else:
    #         messages.info(request,"password not matching!!")
    #         return redirect('register')
    # return render(request,'register.html')

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, "Your account has been activated. You can now log in.")
        return redirect('login')
    else:
        messages.error(request, "Activation link is invalid or has expired.")
        return redirect('register')

def login_page(request):
    if request.method=="POST":
        username=request.POST['username']
        password=request.POST['password']
        user=loginTable.objects.filter(username=username,password=password,type='student').exists()
        try:
            if user is not None:
                user_details=loginTable.objects.get(username=username,password=password)
                user_name=user_details.username
                type=user_details.type

                if type=='student':
                    request.session['username']=user_name
                    return redirect('student')
                elif type=='trainer':
                    request.session['username']=user_name
                    return redirect('trainer')
                elif type=='manager':
                    request.session['username']=user_name
                    return redirect('manager')
            else:
                messages.error(request,'invalid username or password')
        except:
            messages.error(request,"invalid roll")
    return render(request,'login.html')

def student_view(request, course=None, price=None):
    user_name=request.session['username']
    courses=Course.objects.all()

    return render(request,'student.html',{'user_name':user_name,'courses':courses})
def trainer_view(request):
    user_name=request.session['username']
    trainer=Trainer.objects.all()
    return render(request,'trainer.html',{'user_name':user_name,'trainer':trainer})
def manager_view(request):
    user_name=request.session['username']
    return render(request,'manager.html',{'user_name':user_name})

def logout_view(request):
    logout(request)
    return redirect('login')

DOMAIN = settings.DOMAIN


# def create_checkout_session(request,course_id):
#     course = get_object_or_404(Course, id=course_id)
#
#     user_name = request.session['username']
#     # course = UserModel.course_name
#     # print(course,'course')
#     # course = get_object_or_404(Course, id=course_id)
#     user=get_object_or_404(UserModel,username=user_name)
#     # course=user.course_name
#     price = user.price
#     print("PR", price)
#     print(course)
#     if course is None or price<1:
#         return redirect('checkout_input' ,{course_id})
#     stripe.api_key = settings.STRIPE_SECRET_KEY
#
#     success_url = request.build_absolute_uri(
#         reverse('success') + f"?course_id={course.id}"
#     )
#     cancel_url = request.build_absolute_uri(reverse('cancel'))
#
#     session = stripe.checkout.Session.create(
#         payment_method_types=['card'],
#         line_items=[{
#             'price_data': {
#                 'currency': 'usd',
#                 'product_data': {
#                     'name': course.course,
#                 },
#                 'unit_amount': price * 100,
#             },
#             'quantity': 1,
#         }],
#         mode='payment',
#         success_url=success_url,
#         cancel_url=cancel_url,
#     )
#     user.course_name=course
#     return redirect(session.url)


stripe.api_key = settings.STRIPE_SECRET_KEY

def checkout_input_page(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    return render(request, 'custom_checkout.html',{'course': course})



def create_checkout_session(request):
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        amount = request.POST.get('amount')
        username=request.session['username']
        user=get_object_or_404(UserModel,username=username)
        user.price=amount
        user.save()
        print(user.price,'price')
        print(username,'username')

        if not course_id or not amount:
            return redirect('checkout_input')  # fallback

        course = get_object_or_404(Course, id=course_id)

        # Convert to cents for Stripe (assumes USD)
        price_in_cents = int(float(amount) * 100)
        # print(amount,'amount')
        user.price=amount


        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': course.course,
                    },
                    'unit_amount': price_in_cents,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('success')+f"?course_id={course.id}"),
            cancel_url=request.build_absolute_uri(reverse('cancel')),
        )

        return redirect(session.url)
    else:
        return redirect('student')

# def checkout_input_page(request):
#     user_name = request.session['username']
#     user=get_object_or_404(UserModel,username=user_name)
#     price = request.POST.get('amount')
#     user.price=price
#         # print(price,"new")
#         # UserModel.price=price
#         # print('price',price)
#         # UserModel.course_name=course
#         # return redirect('checkout')
#
#     return render(request, 'custom_checkout.html')
#
#


def success(request):
    # course_id = request.GET.get('course_id')
    # course = get_object_or_404(Course, id=course_id)
    # return render(request, 'success.html', {'course': course})
    course_id = request.GET.get('course_id')
    course = get_object_or_404(Course, id=course_id)
    # Get the username from session
    username = request.session.get('username')
    user=get_object_or_404(UserModel,username=username)
    print(user.price,'price')
    print(user.trainer,'trainer')

    if username:
        # Get user from UserModel, not Django auth User
        try:
            user_model = UserModel.objects.get(username=username)
            print(user_model.course_name)
            user_model.course_name = course
            user_model.save()
            Payment.objects.create(
                user=user,
                course=course,
                amount=user.price,
                balance_amount=course.price-user.price)
            print("succcess !!")
        except UserModel.DoesNotExist:
            print("UserModel not found for session username.")
    else:
        print("No username in session.")

    return render(request, 'success.html', {'course': course})

def cancel(request):
    return render(request, 'cancel.html')

# def course_profile(request,course_id):
#     username = request.session['username']
#     course = get_object_or_404(Course, id=course_id)
#
#     videos = Video.objects.all()
#     user = get_object_or_404(UserModel, username=username)
#     user_name=user.username
#     trainer_name=user.trainer
#     trainer = get_object_or_404(Trainer,trainer_name=trainer_name)
#
#     if course:
#
#         return render(request,'studentprofile.html',{'course':course,'videos':videos,'user_name':user_name,'trainer':trainer,'trainer_name':trainer_name})
#     else:
#         print(course, "course")
#         messages.warning(request, "Buy atleast one course")
#         return redirect('student')

def course_profile(request,course_id):
    username = request.session['username']
    print('username', username)

    user=get_object_or_404(UserModel,username=username)
    # course=user.course_name
    trainer_name=user.trainer
    trainer = get_object_or_404(Trainer, trainer_name=trainer_name)
    course = get_object_or_404(Course, id=course_id)
    print(course)
    videos = Video.objects.filter(course=course)

    # Get all watched video IDs by this user
    watched_video_ids = VideoProgress.objects.filter(
        user=user, watched=True
    ).values_list('video_id', flat=True)

    total_videos = videos.count()
    watched_count = len(watched_video_ids)
    progress_percent = (watched_count / total_videos * 100) if total_videos > 0 else 0


    return render(request, 'studentprofile.html', {
        'course': course,
        'videos': videos,
        'progress_percent': progress_percent,
        'watched_video_ids': watched_video_ids,
        'total_videos': total_videos,
        'username':username,'trainer':trainer,'trainer_name':trainer_name})


# def course_profile1(request):
#
#     username = request.session.get('username')
#     print('username',username)
#
#     videos = Video.objects.all()
#     user = get_object_or_404(UserModel, username=username)
#     user_name=user.username
#     print('user_name',user_name)
#     trainer_name=user.trainer
#     course=user.course_name
#
#     trainer = get_object_or_404(Trainer,trainer_name=trainer_name)
#     if course:
#
#         return render(request,'studentprofile.html',{'course':course,'videos':videos,'user_name':user_name,'trainer':trainer,'trainer_name':trainer_name})
#     else:
#
#         messages.warning(request, "You are not selected any course!!!!")
#         return redirect('student')



@login_required
def course_videos(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    videos = Video.objects.filter(course=course)

    user_ratings = Rating.objects.filter(user=request.user)
    rated_video_ids = {r.video.id: r.rating for r in user_ratings}

    return render(request, 'studentprofile.html', {
        'course': course,
        'videos': videos,
        'rated_video_ids': rated_video_ids,
        'user': request.user
    })

@login_required
def rate_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    username=request.session['username']
    print("Current logged-in user:", username)
    user_id=get_object_or_404(UserModel,username=username)

    if request.method == 'POST':
        rating_value = request.POST.get('rating')

        if rating_value:
            Rating.objects.update_or_create(
                user=user_id,
                video=video,
                defaults={'rating': int(rating_value)}
            )
            messages.success(request, "Rating submitted.")
        else:
            messages.warning(request, "Please select a rating.")

    return redirect('courseprofile',course_id=video.course.id)

def rate_trainer(request, trainer_id):
    trainer = get_object_or_404(Trainer, id=trainer_id)
    username = request.session['username']
    print("Current trainer:", trainer)
    user_id = get_object_or_404(UserModel, username=username)

    if request.method == 'POST':
        rating_value = request.POST.get('rating')

        if rating_value:
            RatingTrainer.objects.update_or_create(
                user=user_id,
                trainer=trainer,
                defaults={'rating': int(rating_value)}
            )
            messages.success(request, "Rating submitted.")
        else:
            messages.warning(request, "Please select a rating.")

    return redirect('courseprofile', course_id=trainer.trainer_course.id)

def add_trainer(request):
    courses = Course.objects.all()

    if request.method == 'POST':
        username = request.POST['name']
        password = request.POST['password']
        password2 = request.POST['password1']

        if password != password2:
            messages.info(request, "Passwords do not match!")
            return redirect('addtrainer')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken. Try another.")
            return redirect('addtrainer')

        # Get course instance
        try:
            course = Course.objects.get(id=request.POST['course'])
        except Course.DoesNotExist:
            messages.error(request, "Invalid course selected.")
            return redirect('addtrainer')

        # ✅ Create user
        user = User(username=username)
        user.set_password(password)  # Hash the password
        user.save()

        # ✅ Create login table entry
        logintable = loginTable.objects.create(
            username=username,
            password=password,  # Not secure, ideally hash this too
            password2=password2,
            type='trainer'
        )

        # ✅ Create trainer record
        trainertable = Trainer.objects.create(
            trainer_name=username,
            trainer_password=password,
            trainer_password2=password2,
            trainer_course=course,
            trainer_skypeid=request.POST['skypeid'],
            trainer_whatsapp=request.POST['whatsapp']
        )

        messages.success(request, "Trainer registered successfully!")
        return redirect('manager')

    return render(request, 'addtrainer.html', {'courses': courses})

def add_course(request):
    if request.method=="POST":
        coursetable=Course()
        coursetable.course=request.POST['name']
        coursetable.price = request.POST['price']
        coursetable.duration = request.POST['duration']
        coursetable.save()
        messages.info(request, "Course added!")
        return redirect('manager')
    return render(request,'addcourse.html')


def list_student(request):
    students=UserModel.objects.all()
    return render(request,'liststudent.html',{'students':students})

def set_trainer(request,student_id):
    student = get_object_or_404(UserModel, id=student_id)

    if request.method == "POST":
        form = studentForm(request.POST,request.FILES,instance=student)
        if form.is_valid():
            form.save()
            messages.info(request,"Successfully set trainer")
            return redirect('liststudent')  # or your page name
    else:
        form = studentForm(instance=student)

    return render(request, 'settrainer.html', {'form': form, 'student': student})

def add_video(request):

    trainer_username = request.session.get('username')
    trainer = Trainer.objects.get(trainer_name=trainer_username)
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)

            # Get trainer from session
            trainer_username = request.session.get('username')
            try:
                trainer = Trainer.objects.get(trainer_name=trainer_username)
                video.trainer = trainer
                video.course = trainer.trainer_course
                video.save()
            except Trainer.DoesNotExist:
                messages.error(request, "Trainer not found.")
                return redirect('trainer')

            # Automatically assign course and trainer


            messages.success(request, "Video uploaded successfully.")
            return redirect('trainer')
    else:
        form = VideoForm()
    return render(request, 'addvideo.html', {'form': form,'trainer':trainer})

def list_student_trainer(request):

    trainer = request.session.get('username')
    print(trainer)
    trainer_id=Trainer.objects.get(trainer_name=trainer)
    students = UserModel.objects.filter(trainer_id=trainer_id)


    return render(request,'liststudenttr.html',{'trainer':trainer,'students':students})

def student_details_manager(request,student_id):
    student = UserModel.objects.get(id=student_id)
    username = student.username
    user = get_object_or_404(UserModel, username=username)
    course = user.course_name
    trainer_name = user.trainer
    trainer = get_object_or_404(Trainer, trainer_name=trainer_name)
    # course = get_object_or_404(Course, id=course_id)
    user_id=user.id
    videos = Video.objects.filter(course=course)
    ratings=Rating.objects.filter(user=user_id)
    # for r in ratings:
    #     print("fs",r.video)

    # Get all watched video IDs by this user
    watched_video_ids = VideoProgress.objects.filter(
        user=user, watched=True
    ).values_list('video_id', flat=True)

    total_videos = videos.count()
    watched_count = len(watched_video_ids)
    progress_percent = (watched_count / total_videos * 100) if total_videos > 0 else 0
    return render(request,'studentdetailsmanager.html',{'student':student,'student':student,'course': course,
        'videos': videos,
        'progress_percent': progress_percent,
        'watched_video_ids': watched_video_ids,
        'total_videos': total_videos,
        'username':username,'trainer':trainer,'trainer_name':trainer_name,'ratings':ratings})

def mark_video_watched(request,video_id):
    username = request.session['username']
    user = get_object_or_404(UserModel, username=username)
    video=get_object_or_404(Video,id=video_id)
    progress,created=VideoProgress.objects.get_or_create(user=user,video=video)
    progress.watched=True
    progress.save()
    return redirect('courseprofile',course_id=video.course.id)


def student_details_tr(request,student_id):
    student=UserModel.objects.get(id=student_id)
    username=student.username
    user = get_object_or_404(UserModel, username=username)
    course = user.course_name
    trainer_name = user.trainer
    trainer = get_object_or_404(Trainer, trainer_name=trainer_name)
    # course = get_object_or_404(Course, id=course_id)
    print(course)
    videos = Video.objects.filter(course=course)

    # Get all watched video IDs by this user
    watched_video_ids = VideoProgress.objects.filter(
        user=user, watched=True
    ).values_list('video_id', flat=True)

    total_videos = videos.count()
    watched_count = len(watched_video_ids)
    progress_percent = (watched_count / total_videos * 100) if total_videos > 0 else 0

    return render(request,'studentdetailstr.html',{'student':student,'course': course,
        'videos': videos,
        'progress_percent': progress_percent,
        'watched_video_ids': watched_video_ids,
        'total_videos': total_videos,
        'username':username,'trainer':trainer,'trainer_name':trainer_name})

def payments(request):
    payments=Payment.objects.all()
    user_name = request.session['username']
    print(user_name)
    return render(request,'paymentlist.html',{'payments':payments})