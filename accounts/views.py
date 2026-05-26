# s:\school\accounts\views.py
"""
Accounts views — Login, Logout, Dashboard routing, Password Reset.
Admin → /admin-dashboard/   Teacher → /dashboard/
"""
import time

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.conf import settings
from reports.gujarati_labels import LABELS
from .forms import (
    AdminLoginForm, TeacherLoginForm, TeacherRegistrationForm,
    PasswordResetForm, PasswordResetConfirmForm, SignupOtpForm,
)
from . import signup_otp


def admin_login_view(request):
    """Admin-only login view."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return redirect('dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_staff:
                    login(request, user)
                    messages.success(request, 'Admin પ્રવેશ સફળ!')
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, 'આ ખાતું Admin નથી. કૃપયા હોતર લૉગ ઇન કરો.')
            else:
                messages.error(request, 'ખોટું યુઝરનેમ અથવા પાસવર્ડ.')
    else:
        form = AdminLoginForm()

    return render(request, 'accounts/admin_login.html', {'form': form})


def teacher_login_view(request):
    """Teacher-only login view."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return redirect('dashboard')

    if request.method == 'POST':
        form = TeacherLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if not user.is_staff:
                    login(request, user)
                    messages.success(request, 'શિક્ષક પ્રવેશ સફળ!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'આ ખાતું Admin છે. કૃપયા Admin લૉગ ઇન કરો.')
            else:
                messages.error(request, 'ખોટું યુઝરનેમ અથવા પાસવર્ડ.')
    else:
        form = TeacherLoginForm()

    return render(request, 'accounts/teacher_login.html', {'form': form})


def teacher_register_view(request):
    """Teacher signup — step 1: details; OTP sent to email."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = TeacherRegistrationForm(request.POST)
        if form.is_valid():
            try:
                signup_otp.start_signup_verification(
                    request,
                    form.cleaned_data['username'],
                    form.cleaned_data['email'],
                    form.cleaned_data['password1'],
                )
            except Exception:
                messages.error(
                    request,
                    'OTP ઈમેલ મોકલી શકાઈ નહીં. ઈમેલ સાચો છે કે તપાસો.',
                )
                return render(request, 'accounts/teacher_register.html', {'form': form})

            messages.success(
                request,
                f'OTP {form.cleaned_data["email"]} પર મોકલ્યો. 10 મિનિટમાં દાખલ કરો.',
            )
            return redirect('accounts:signup_verify_otp')
    else:
        form = TeacherRegistrationForm()

    return render(request, 'accounts/teacher_register.html', {'form': form})


def signup_verify_otp_view(request):
    """Teacher signup — step 2: verify email OTP (max 5 OTP emails)."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    pending = signup_otp.get_pending_signup(request)
    if not pending:
        messages.warning(request, 'પહેલા નોંધણી ફોર્મ ભરો.')
        return redirect('accounts:register')

    if request.method == 'POST':
        if 'resend_otp' in request.POST:
            ok, err = signup_otp.resend_otp(request)
            if ok:
                left = signup_otp.remaining_otp_sends(request)
                messages.success(request, f'નવો OTP મોકલ્યો. બાકી {left} વાર.')
            else:
                signup_otp.clear_pending_signup(request)
                messages.error(request, err)
                return redirect('accounts:register')
            return redirect('accounts:signup_verify_otp')

        form = SignupOtpForm(request.POST)
        if form.is_valid():
            if signup_otp.verify_otp(request, form.cleaned_data['otp']):
                pending = signup_otp.get_pending_signup(request)
                user = User(
                    username=pending['username'],
                    email=pending['email'],
                    is_staff=False,
                )
                user.password = pending['password']
                user.save()
                signup_otp.clear_pending_signup(request)
                messages.success(request, 'ઈમેલ ચકાસાઈ! નોંધણી સફળ. હવે લૉગ ઇન કરો.')
                return redirect('login')
            messages.error(request, 'ખોટો અથવા સમયસીમા સમાપ્ત OTP. ફરી પ્રયાસ કરો.')
    else:
        form = SignupOtpForm()

    return render(request, 'accounts/signup_verify_otp.html', {
        'form': form,
        'masked_email': signup_otp.masked_pending_email(request),
        'otp_sends_left': signup_otp.remaining_otp_sends(request),
        'max_otp_sends': signup_otp.MAX_OTP_SENDS,
    })


def password_reset_view(request):
    """Password reset request view."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.get(email=email)
            
            # Generate reset token
            token_generator = PasswordResetTokenGenerator()
            token = token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            from django.urls import reverse
            reset_path = reverse(
                'accounts:password_reset_confirm',
                kwargs={'uidb64': uid, 'token': token},
            )
            reset_url = request.build_absolute_uri(reset_path)
            
            # Send email
            subject = 'પાસવર્ડ રીસેટ કરવાનું વિનંતી'
            message = f"""
આપના પાસવર્ડ રીસેટ કરવાની વિનંતી નીચેની લિંક પર ક્લિક કરીને પૂર્ણ કરો:

{reset_url}

આ લિંક 24 કલાક માટે માન્ય છે.

હવે તમે આ વિનંતી કર્યા નથી તો આ ઈમેલને અવગણો.

-શાળા દસ્તાવેજ સ્વચાલન સિસ્ટમ
            """
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, 'પાસવર્ડ રીસેટ લિંક તમારા ઈમેલ પર મોકલ્યો છે.')
                return redirect('accounts:password_reset_done')
            except Exception:
                messages.error(
                    request,
                    'ઈમેલ મોકલી શકાઈ નહીં. સર્વર પર Gmail App Password (.env માં EMAIL_HOST_PASSWORD) '
                    'સાચવેલો છે કે નહીં તપાસો.',
                )
    else:
        form = PasswordResetForm()

    return render(request, 'accounts/password_reset.html', {'form': form})


def password_reset_done_view(request):
    """Password reset confirmation page."""
    return render(request, 'accounts/password_reset_done.html')


def password_reset_confirm_view(request, uidb64, token):
    """Password reset confirmation view."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    token_generator = PasswordResetTokenGenerator()
    
    if user is not None and token_generator.check_token(user, token):
        if request.method == 'POST':
            form = PasswordResetConfirmForm(request.POST)
            if form.is_valid():
                password = form.cleaned_data['password1']
                user.set_password(password)
                user.save()
                messages.success(request, 'પાસવર્ડ સફળતાથી બદલાઈ ગયો!')
                return redirect('accounts:password_reset_complete')
        else:
            form = PasswordResetConfirmForm()
        return render(request, 'accounts/password_reset_confirm.html', {
            'form': form,
            'uidb64': uidb64,
            'token': token,
        })
    else:
        messages.error(request, 'પાસવર્ડ રીસેટ લિંક અમાન્ય અથવા સમયસીમા સમાપ્ત.')
        return redirect('accounts:password_reset')


def password_reset_complete_view(request):
    """Password reset complete page."""
    return render(request, 'accounts/password_reset_complete.html')


def register_view(request):
    """Alias — same OTP signup as teacher_register."""
    return teacher_register_view(request)


def home_redirect(request):
    """Send logged-in users to dashboard, others to login."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('dashboard')
    return redirect('login')


def login_view(request):
    """Login view — Unified form."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            request.session.set_expiry(5 * 60 * 60)
            request.session['_auth_login_time'] = time.time()
            messages.success(request, 'સફળ પ્રવેશ! સ્વાગત છે.')
            next_url = request.GET.get('next', '').strip()
            if next_url and next_url.startswith('/') and not next_url.startswith('//'):
                return redirect(next_url)
            if user.is_staff:
                return redirect('admin_dashboard')
            return redirect('dashboard')
        else:
            messages.error(request, 'ખોટું યુઝરનેમ અથવા પાસવર્ડ.')

    if request.GET.get('expired'):
        messages.warning(request, 'સત્ર સમાપ્ત. કૃપા કરીને ફરી લૉગ ઇન કરો (૫ કલાક પછી).')

    return render(request, 'accounts/login.html')


def logout_view(request):
    """Logout and redirect to login."""
    logout(request)
    request.session.flush()
    messages.info(request, 'સફળ રીતે બહાર નીકળ્યા.')
    return redirect('login')


@login_required
def dashboard(request):
    """Teacher dashboard with last templates and recent students."""
    from templates_engine.models import ReportTemplate
    from students.models import Student
    
    templates = ReportTemplate.objects.filter(teacher=request.user)[:5]
    recent_students = Student.objects.filter(teacher=request.user).order_by('-created_at')[:5]
    
    return render(request, 'accounts/dashboard.html', {
        'page_title': 'ડૅશબોર્ડ',
        'templates': templates,
        'recent_students': recent_students,
    })

@login_required
def admin_dashboard(request):
    """Admin dashboard with stats and teacher list."""
    if not request.user.is_staff:
        messages.error(request, 'Admin access required.')
        return redirect('dashboard')

    from students.models import Student
    from templates_engine.models import ReportTemplate
    from django.contrib.auth.models import User
    
    total_students = Student.objects.count()
    total_teachers = User.objects.filter(is_staff=False).count()
    total_reports = ReportTemplate.objects.count()
    
    teachers = User.objects.filter(is_staff=False).prefetch_related('students', 'report_templates')

    return render(request, 'accounts/admin_dashboard.html', {
        'page_title': 'Admin ડૅશબોર્ડ',
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_reports': total_reports,
        'teachers': teachers,
    })
