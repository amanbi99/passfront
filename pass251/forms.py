from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import Applicant, Transaction, User, WhiteList, Config
from django import forms

class ChangePasswordForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].widget.attrs.update({'class': 'form-control', 'placeholder': 'Current Password'})
        self.fields["new_password1"].widget.attrs.update({'class': 'form-control', 'placeholder': 'New Password'})
        self.fields["new_password2"].widget.attrs.update({'class': 'form-control',
                                                          'placeholder': 'Confirm New Password'})
        

class ApplicantForm(forms.ModelForm):
    id_card = forms.ImageField(widget=forms.FileInput)
    birth_certificate = forms.ImageField(widget=forms.FileInput)
    class Meta:
        model = Applicant
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'geez_first_name',
            'geez_middle_name',
            'geez_last_name',
            'birth_date',
            'birth_place',
            'birth_certificate_number',
            'email', # applicant's email
            'phone_number', # applicant's phone number
            'gender',
            'marital_status',
            'under_18',
            'address_region',
            'address_city',
            'passport_size',

            'birth_certificate', # can get it drirectly on the back end
            'id_card',
           
            'site',
            
            'payment_method',
        ]
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['site'].widget.attrs.update({'class': 'form-select'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'First Name'})
        self.fields['middle_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Middle Name'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Last Name'})
        self.fields['geez_first_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Amharic First Name'})
        self.fields['geez_middle_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Amharic Middle Name'})
        self.fields['geez_last_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Amharic Last Name'})
        self.fields['birth_date'].widget.attrs.update({'type': 'date', 'class': 'form-control', 'placeholder': 'mm/dd/yyyy'})
        self.fields['under_18'].widget.attrs.update({'class': 'form-check-input', 'role': 'switch'})
        self.fields['birth_place'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Birth Place'})
        self.fields['birth_certificate_number'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Birth Certificate Number'})
        self.fields['phone_number'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Phone Number'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email Address'})
        self.fields['gender'].widget.attrs.update({'class': 'form-select'})
        self.fields['marital_status'].widget.attrs.update({'class': 'form-select'})
        self.fields['address_region'].widget.attrs.update({'class': 'form-select'})
        self.fields['address_city'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Adress City'})
        self.fields['passport_size'].widget.attrs.update({'class': 'form-select'})
        self.fields['birth_certificate'].widget.attrs.update({'class': 'form-control'})
        self.fields['id_card'].widget.attrs.update({'class': 'form-control'})
        self.fields['payment_method'].widget.attrs.update({'class': 'form-select'})
    
    def _post_clean(self):
        super()._post_clean()
        verbose_errors = {}
        verbose_fields = {field.name: field.verbose_name for field in
                   self.Meta.model._meta.get_fields() if hasattr(field, 'verbose_name')}
        for field_name,error in self.errors.items():
            self.fields[field_name].widget.attrs['class'] += ' is-invalid'

            if field_name in verbose_fields:
                verbose_errors[str(verbose_fields[field_name])] = error
            else:
                verbose_errors[field_name] = error
        self.verbose_errors = verbose_errors

        

    # def clean(self):
    #     if not (self.cleaned_data['essay_answer_length'] is None):
    #         if self.cleaned_data['essay_answer_length'] <= 0:
    #             self.add_error('essay_answer_length', 'Essay Answer Length must be greater than zero')
    #         elif (len(self.cleaned_data['ideal_essay_answer'])) > self.cleaned_data['essay_answer_length']:
    #             self.add_error('ideal_essay_answer',
    #                            'Ideal Answer cannot be longer than the answer length')
    #     if self.cleaned_data['weight'] < 0:
    #         self.add_error('weight', 'Weight must be greater than or equal to zero')

    #     return self.cleaned_data

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = [
            'tr_id',
            'amount',
            'transaction_source',
            'description',
           
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['transaction_source'].widget.attrs.update({'class': 'form-select'})
        self.fields['tr_id'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Transaction Number/Txn ID'})
        self.fields['amount'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Amount in Birr'})
        self.fields['description'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Payment Description'})

    
    def _post_clean(self):
        super()._post_clean()
        verbose_errors = {}
        verbose_fields = {field.name: field.verbose_name for field in
                   self.Meta.model._meta.get_fields() if hasattr(field, 'verbose_name')}
        for field_name,error in self.errors.items():
            self.fields[field_name].widget.attrs['class'] += ' is-invalid'

            if field_name in verbose_fields:
                verbose_errors[str(verbose_fields[field_name])] = error
            else:
                verbose_errors[field_name] = error
        self.verbose_errors = verbose_errors

class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number', 'email', 'username', 'password1', 'password2', ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['first_name'] = forms.CharField(
            max_length=30, required=True,
            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            label='First Name',
        )
        self.fields['last_name'] = forms.CharField(
            max_length=30, required=True,
            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            label='Last Name',
        )
        self.fields['email'] = forms.EmailField(
            max_length=50, required=True,
            widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            label='Email',
        )
        self.fields['phone_number'] = forms.CharField(
            max_length=15, required=False,
            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number(optional)'}),
            label='Phone Number',
        )
        
        self.fields['username'] = forms.CharField(
            max_length=30, required=True,
            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            label='Username',
        )
        self.fields['password1'] = forms.CharField(
            max_length=30, required=True,
            widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}),
            label='Password',
        )
        self.fields['password2'] = forms.CharField(
            max_length=30, required=True,
            widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}),
            label='Confirm Password',
        )

    def clean(self):
        if self.cleaned_data['email']:
            if (Config.objects.first().reg_whitelisting) and (not WhiteList.objects.filter(email=self.cleaned_data['email']).exists()):
                self.add_error('email', 'Email adress not whitelisted. Please contact us on telegram.')
            elif User.objects.filter(email=self.cleaned_data['email']).exists():
                self.add_error('email', 'Email Not Available.')

        if self.cleaned_data['phone_number']:
            if (not self.cleaned_data['phone_number'].isdigit()) or (len(self.cleaned_data['phone_number']) != 10) or (not self.cleaned_data['phone_number'].startswith('09')):
                self.add_error('phone_number', 'Phone number must be a 10-digit number starting with 09.')

        return self.cleaned_data
    
    