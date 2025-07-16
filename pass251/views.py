from django.shortcuts import render
from .decorators import unauthenticated_user_required, login_required, staff_login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth import logout, authenticate, login
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from .models import *
from .utils import pagination_util, send_mail_util
from .forms import *
from django.contrib import messages
from django.contrib.auth.views import PasswordResetView
from django.contrib.messages.views import SuccessMessageMixin
from django.utils.decorators import method_decorator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils.html import strip_tags
from django.utils import timezone


@unauthenticated_user_required
def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            messages.add_message(request, messages.SUCCESS, 'Login successful! Welcome back, {}'.format(user.first_name))
            if user.submit_count > 0:
                messages.add_message(request, messages.SUCCESS, 'You Have {} New Submitted Applications.'.format(user.submit_count))
            return HttpResponseRedirect(request.GET.get('next', reverse('pass251:index')))
        else:
            # messages.add_message(request, messages.WARNING, 'Failed login attempt!')
            return render(request, "login.html", {
                "message": "Invalid username and/or password.",
                'next': request.GET.get('next')
            })
    else:
        return render(request, "login.html", {
            'next': request.GET.get('next', '')
        })


@unauthenticated_user_required
def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.add_message(request, messages.SUCCESS, 'Registration successful! Welcome, {}'.format(user.first_name))
            config = Config.objects.first()
            if timezone.localtime(timezone.now()) <= config.end_reg_boon:
                user.balance += config.boon_amount
                user.save()
                messages.add_message(request, messages.SUCCESS, f'Congratulation!, You have recieved a welcome bonus of Birr {config.boon_amount}')
            return HttpResponseRedirect(reverse("pass251:index"))

        messages.add_message(request, messages.WARNING, 'Registration failed! Please check the form errors.')
        return render(request, "register.html", {
            'form': form,
            'message': form.errors
        })

    return render(request, "register.html", {
        'form': RegistrationForm()
    })


def logout_view(request):
    logout(request)
    messages.add_message(request, messages.WARNING, 'Logged out!')
    return HttpResponseRedirect(reverse("pass251:index"))


@method_decorator(unauthenticated_user_required, name="dispatch")
class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'password_reset.html'
    email_template_name = 'password_reset_email.html'
    subject_template_name = 'password_reset_subject.txt'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('pass251:index')


@login_required
def change_password(request):
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.add_message(request, messages.SUCCESS, 'Password changed successfully!')
            return HttpResponseRedirect('/')

        messages.add_message(request, messages.ERROR, 'Password change failed! Please check the form errors.')
        return render(request, 'change_password.html', {
            'change_password_form': form,
            'message': form.errors
        })

    return render(request, 'change_password.html', {
        'change_password_form': ChangePasswordForm(request.user),
    })



@login_required
def index(request):
    user = User.objects.get(id=request.user.id)
    pending_apps = user.applicants.filter(status='pending').order_by('-id')
    # active_exams = [(exam, exam.exam_days.filter(student_id=request.user.id).first())
    #                 for exam in active_exams if student_active_exam_util(exam, request)]
    # active_exams = active_exams.filter(id__in=active_exams_id).annotate(
    #     questions_count=Count("questions", filter=Q(questions__eligible=True))).order_by('-id')
    page, page_range, num_pages = pagination_util(pending_apps, page_number=request.GET.get('page', 1))
    return render(request, "index.html", {
        'page': page,
        'page_range': page_range,
        'num_page': num_pages,
        'has_balance': user.balance >= Config.objects.first().price_per_app
    })


@login_required
def submitted(request):
    user = User.objects.get(id=request.user.id)
    submitted_apps = user.applicants.filter(status='submitted').order_by('-id')
    # active_exams = [(exam, exam.exam_days.filter(student_id=request.user.id).first())
    #                 for exam in active_exams if student_active_exam_util(exam, request)]
    # active_exams = active_exams.filter(id__in=active_exams_id).annotate(
    #     questions_count=Count("questions", filter=Q(questions__eligible=True))).order_by('-id')
    page, page_range, num_pages = pagination_util(submitted_apps, page_number=request.GET.get('page', 1))
    user.submit_count = 0
    user.save()  # Reset the submit count after displaying the submitted applications
    return render(request, "submitted.html", {
        'page': page,
        'page_range': page_range,
        'num_page': num_pages,
        'has_balance': user.balance >= Config.objects.first().price_per_app
    })

@login_required
def new_app(request):
    user = User.objects.get(id=request.user.id)
    price_per_app = Config.objects.first().price_per_app
    if user.balance >= price_per_app:
        if request.method == "POST":
            form = ApplicantForm(request.POST, request.FILES)
            if form.is_valid():
                app = form.save(commit=False)
                app.user = user
                app.save()
                # Deduct the price from user's balance
                user.balance -= price_per_app
                user.save()
                messages.add_message(request, messages.SUCCESS, 'Application submitted successfully!')
                return HttpResponseRedirect(reverse("pass251:index"))
            messages.add_message(request, messages.ERROR, 'Application submission failed! Please check the form errors.')
            return render(request, "add_edit_app.html", {
                'form': form,
                'message': form.verbose_errors.items(),
                'title': "New Application",
            })

        return render(request, "add_edit_app.html", {
            'form': ApplicantForm(),
            'title': "New Application",
        })
    return HttpResponseRedirect(reverse("pass251:index")) # if no balance

@login_required
def edit_app(request, app_id):
    if app := Applicant.objects.filter(id=app_id, user_id=request.user.id, status='pending').first():
        config = Config.objects.first()
        if config.start_user_lock_time and config.end_user_lock_time:
            if config.start_user_lock_time <= timezone.localtime(timezone.now()).time() < config.end_user_lock_time:
                messages.add_message(request, messages.WARNING, 'Something went Wrong! please try agin later.')
                return HttpResponseRedirect(reverse("pass251:index")) 
        if request.method == "POST":
            form = ApplicantForm(request.POST, request.FILES, instance=app)
            if form.is_valid():
                app = form.save(commit=False)
                app.synced_to_local = False
                app.save()
                messages.add_message(request, messages.SUCCESS, 'Application updated successfully!')
                return HttpResponseRedirect(reverse("pass251:index"))

            messages.add_message(request, messages.ERROR, 'Application update failed! Please check the form errors.')
            return render(request, "add_edit_app.html", {
                'form': form,
                'message': form.verbose_errors.items(),
                'title': "Edit Application",
            })

        return render(request, "add_edit_app.html", {
            'form': ApplicantForm(instance=app),
            'title': "Edit Application",
        })
    
    return HttpResponse('Application not found', status=404)

@login_required
def top_up(request):
    user = User.objects.get(id=request.user.id)
    config = Config.objects.first()
    if request.method == "POST":
        form =TransactionForm(request.POST)
        if form.is_valid():
            today_tr_count = user.transactions.filter(~Q(status='approved'), created_at__date=timezone.now()).count()
            if today_tr_count >= Config.objects.first(). max_daily_non_approved_tr:
                messages.add_message(request, messages.ERROR, 'Top-up request faild! Maximum number of non approved requests exceeded. Please try again later')
            
            else:
                
                tr = form.save(commit=False)
                tr.user = user
                tr.save()
                messages.add_message(request, messages.SUCCESS, 'Top-up request submitted successfully!')
                email_body = render_to_string('top_up_email.html', {
                                                'username': user.username,
                                                'email': user.email,
                                                'transaction_source': tr.transaction_source,
                                                'Txn_id': tr.tr_id,
                                                'amount': tr.amount,
                                                'accept_link': request.build_absolute_uri(reverse("pass251:staff_lazy_txn", args=[tr.encoded_id, 'approved'])),
                                                'decline_link': request.build_absolute_uri(reverse("pass251:staff_lazy_txn", args=[tr.encoded_id, 'declined'])),
                                            })
       
                
                send_mail_util("New Top-up request", strip_tags(email_body), email_body, ["pass251info@gmail.com"])
            return HttpResponseRedirect(reverse("pass251:index"))

        messages.add_message(request, messages.ERROR, 'Top-up request faild! Please check the form errors.')
        return render(request, "top_up.html", {
            'form': form,
            'message': form.verbose_errors.items(),
            'title': "Top up Balance",
            'price_per_app': config.price_per_app,
            'min_deposit': config.min_deposit,
        })

    return render(request, "top_up.html", {
        'form': TransactionForm(),
        'title': "Top up Balance",
        'price_per_app': config.price_per_app,
        'min_deposit': config.min_deposit,
    })


@staff_login_required
def staff_index(request):
    return HttpResponse("staff index page")

@staff_login_required
def lazy_txn(request, tr_enc_id, status):
    tr = get_object_or_404(Transaction, encoded_id=tr_enc_id)
    if status not in ('approved', 'declined'):
       return HttpResponse("invalid request!", status=400)
    if tr.status != 'pending':
       return HttpResponse("already approved!", status=400)
    tr.status = status
    tr.approved_by = request.user
    tr.save()
    return HttpResponse(f"transaction {status} successfuly!", )


    