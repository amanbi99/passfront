from django.urls import path
from .views import login_view, logout_view, index, change_password,submitted, new_app, edit_app, top_up, register, ResetPasswordView, staff_index, lazy_txn
from django.contrib.auth.views import PasswordResetConfirmView, PasswordResetCompleteView
from django.urls import reverse_lazy

app_name = 'pass251'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register, name='register'),
    path('password-reset/', ResetPasswordView.as_view(), name='password_reset'),
    path('password-reset-confirm/<uidb64>/<token>/',
         PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html', success_url=reverse_lazy('pass251:password_reset_complete')),
         name='password_reset_confirm'),
    path('password-reset-complete/',
         PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'),
         name='password_reset_complete'),
    path('change-password/', change_password, name='change_password'),
    path('', index, name='index'),
    path('submitted/', submitted, name='submitted'),  
    path('new/', new_app, name='new_app'),
    path('edit/<int:app_id>/', edit_app, name='edit_app'),
    path('top-up/', top_up, name='top_up'),
    path('staff/', staff_index, name="staff_index"),
    path('staff/lazy-txn/<str:tr_enc_id>/<str:status>/', lazy_txn, name="staff_lazy_txn")

    
]
