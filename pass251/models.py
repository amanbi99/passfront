from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, FileExtensionValidator
from django.utils import timezone
from PIL import Image
from io import BytesIO
from django.core.files import File
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .utils import send_mail_util
# Create your models here.


SITE_CHOICES = [
        ("Addis Ababa", "Addis Ababa/Addis Ababa"),
        ("samara", "Afar/Samara"),
        ("Bahir Dar", "Amhara/Bahir Dar"),
        ("Dessie", "Amhara/Dessie"),
        ("Hossana", "Central Ethiopia Regional State/Hossana"),
        ("Dire Dawa", "Dire Dawa/Dire Dawa"),
        ("Gambella", "Gambella/Gambella"),
        ("Adama", "Oromia/Adama"),
        ("Jimma", "Oromia/Jimma"),
        ("Hawassa", "Sidama/Hawassa"),
        ("Jigjiga", "Somali/Jigjiga"),
        ("Mekelle", "Tigray/Mekelle"),
    ]

PAYMENT_CHOICES = [
        ('cbe', 'CBE Mobile Banking'),
        ('cbe_birr', 'CBE Birr'),
        ('tele', 'Tele Birr'),
    ]


class User(AbstractUser):
    balance = models.PositiveIntegerField(default=0, help_text="User's balance in birr")
    phone_number = models.CharField(max_length=15, blank=True, null=True, help_text="User's phone number")
    submit_count = models.PositiveIntegerField(default=0, help_text="Number of applications submitted by the user for notification purposes")
    email = models.EmailField('Email', help_text="Email of the user", unique=True, null=False, blank=False)


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Applicant(TimeStampedModel):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('submitted', 'Submitted'),
        ('failed', 'Failed'),
    ]

    APP_TYPE_CHOICES = [
        ('new', 'New Passport'),
        # ('renewal', 'Renewal/Replacement'),
        # ('lost', 'Lost/Stolen'),
        # ('correction', 'Correction'),
    ]

    

    ADDRESS_CHOICES = [
        ('Addis Ababa', 'Addis Ababa'),
        ('Afar', 'Afar'),
        ('Amhara', 'Amhara'),
        ('Benishangul-Gumuz', 'Benishangul-Gumuz'),
        ('Central Ethiopia Regional State', 'Central Ethiopia Regional State'),
        ('Dire Dawa', 'Dire Dawa'),
        ('Gambella', 'Gambella'),
        ('Harari', 'Harari'),
        ('Oromia', 'Oromia'),
        ('Sidama', 'Sidama'),
        ('Somali', 'Somali'),
        ('South Ethiopia Regional State', 'South Ethiopia Regional State'),
        ('South West Ethiopia Peoples', 'South West Ethiopia Peoples'),
        ('Tigray', 'Tigray'),
    ]

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]

    MARITAL_CHOICES = [
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Divorced', 'Divorced'),
        ('Widowed', 'Widowed'),
    ]

    SIZE_CHOICES = [
        ('32', '32 pages'),
        ('64', '64 pages'),
        ('92', '92 pages'),
    ]

    

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applicants', help_text="User who submitted the application")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    # application details
    app_type = models.CharField("Type of application", max_length=10, choices=APP_TYPE_CHOICES, default='new', help_text="Type of application")
    site = models.CharField("Application site", max_length=50, choices=SITE_CHOICES, default='Hawassa', help_text="Site of application")

    # personal details
    def validate_date(d):
        if d > timezone.now().date():
            raise ValidationError("Date cannot be in the future")
    def validate_phone_number(phone):
        if (not phone.isdigit()) or (len(phone) != 10) or (not phone.startswith('09')):
            raise ValidationError("Phone number must be at least 10 digits long and contain only numbers starting with '09'")
        
    first_name = models.CharField("First Name", max_length=50, help_text="Applicant's first name")
    middle_name = models.CharField("Father Name", max_length=50, help_text="Applicant's middle name")
    last_name = models.CharField("Grand Father Name", max_length=50, help_text="Applicant's last name")
    geez_first_name = models.CharField("ስም (In Amharic)", max_length=50, help_text="Applicant's first name in Geez")
    geez_middle_name = models.CharField("የአባት ስም (In Amharic)", max_length=50, help_text="Applicant's middle name in Geez")
    geez_last_name = models.CharField("የአያት ስም (In Amharic)", max_length=50, help_text="Applicant's last name in Geez")
    birth_date = models.DateField("BirthDate", validators=[validate_date], help_text="Applicant's date of birth")
    birth_place = models.CharField("Birth Place", max_length=50, help_text="Applicant's birth place")
    birth_certificate_number = models.CharField("Birth Certificate Unique Id", max_length=50, blank=True, null=True, help_text="Applicant's birth certificate number")
    phone_number = models.CharField("Phone Number", max_length=10, validators=[validate_phone_number], help_text="Applicant's phone number")
    email = models.EmailField("Email", blank=True, null=True, help_text="Applicant's email address")
    gender = models.CharField("Gender", max_length=10, choices=GENDER_CHOICES,  help_text="Applicant's Gender")
    marital_status = models.CharField("Marital Status", max_length=10, choices=MARITAL_CHOICES,  help_text="Applicant's Marital Status")
    under_18 = models.BooleanField("Under 18 Years Old", default=False, help_text="Is the applicant under 18 years old?")
    # address details
    address_region = models.CharField("Address Region", max_length=50, choices=ADDRESS_CHOICES, default='Sidama', help_text="Applicant's address region")
    address_city = models.CharField("Address City", max_length=50, help_text="Applicant's address city")

    # passport details
    passport_size = models.CharField("Passport Page Number", max_length=3, choices=SIZE_CHOICES, default='32', help_text="Passport Number of pages")

    # attached documents
    def validate_image(fieldfile_obj):
        filesize = fieldfile_obj.file.size
        megabyte_limit = 1.0
        if filesize > megabyte_limit*1024*1024:
            raise ValidationError("Max file size is %s MB" % str(megabyte_limit))
        
    birth_certificate = models.ImageField("Authenticated Birth Certificate", upload_to='documents/birth_certificates/%Y/%m/%d/', null=False, blank=False, 
                                          validators=[validate_image, FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], help_text="Upload birth certificate of Applicant")
    id_card = models.ImageField("Valid Applicant/Guardian Id", upload_to='documents/id_cards/%Y/%m/%d/', null=False, blank=False, 
                                validators=[validate_image, FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])], help_text="Upload ID card of Applicant/Guardian")
    # photo = models.ImageField(upload_to='documents/photos/%Y/%m/%d/', null=True, blank=True, validators=[validate_image], help_text="Upload passport photo")
    # old_passport = models.ImageField(upload_to='documents/old_passports/%Y/%m/%d/', null=True, blank=True, validators=[validate_image], help_text="Upload old passport if applicable")

    # payment details
    payment_method = models.CharField("Payment Method", max_length=10, choices=PAYMENT_CHOICES, default='cbe', help_text="Payment method used")

    #submission details
    submitted_at = models.DateTimeField(null=True, blank=True, help_text="Date and time of submission")
    app_no = models.CharField(max_length=50, null=True, blank=True, help_text="Unique application number")
    order_no = models.CharField(max_length=50, null=True, blank=True, help_text="order number for payment")
    synced_to_local = models.BooleanField(default=False, help_text="Has the application been synced to the local database?")

    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._current_birth_certifcate_path = self.birth_certificate.path if self.birth_certificate else None
            self._current_id_card_path = self.id_card.path if self.id_card else None

    class Meta:
        indexes = [
            models.Index(fields=['status', 'synced_to_local'], name='applicant_status_synced_idx'),
            models.Index(fields=['status'], name='applicant_status_idx'),
            models.Index(fields=['user', 'status'], name='applicant_status_user_idx'),

        ]
    # before saving the instance we’re reducing the image and checking under 18 age
    def reduce_image_size(self, document):
        img = Image.open(document)
        thumb_io = BytesIO()
        quality = max((int(60 * 1024 * 1024 * 0.1 / document.size)), 5)  # Calculate quality based on original size, 60% if 100KB, otherwise reduce up to 5% quality
        print(f"Reducing image size to {quality}% for {document.name}")
        img.save(thumb_io, 'jpeg', quality=quality) # compress image
        new_image = File(thumb_io, name=document.name)
        return new_image
    
    def clean(self):
        super().clean()
        today = timezone.now().today()
        age = today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        if (not self.under_18) and (age < 18):
            raise ValidationError({'under_18': ["If the applicant is under 18 years old, Please check the under 18 checkbox.",],
                                   'birth_date': [],})
        elif self.under_18 and (age >= 18):
            raise ValidationError({'under_18': ["If the applicant is above 18 years old, Please uncheck the under 18 checkbox.",],
                                   'birth_date': [],})


    def save(self, *args, **kwargs):
        if not self.pk:  # Only reduce image size if this is a new instance
            if self.birth_certificate.size > 1024 * 1024 * 0.15:  # Check if the file size is greater than 150KB
                self.birth_certificate = self.reduce_image_size(self.birth_certificate)
                
            if self.id_card.size > 1024 * 1024 * 0.15:  # Check if the file size is greater than 150KB
                self.id_card = self.reduce_image_size(self.id_card)
        else:
            # Check if the file paths have changed(i.e., if the files have been updated)
            if self.birth_certificate and self.birth_certificate.path != self._current_birth_certifcate_path:
                if self.birth_certificate.size > 1024 * 1024 * 0.15:
                    self.birth_certificate = self.reduce_image_size(self.birth_certificate)
                    self._current_birth_certifcate_path = self.birth_certificate.path
            if self.id_card and self.id_card.path != self._current_id_card_path:
                if self.id_card.size > 1024 * 1024 * 0.15:
                    self.id_card = self.reduce_image_size(self.id_card)
                    self._current_id_card_path = self.id_card.path

        super().save(*args, **kwargs)

    # delete the old files when the instance is deleted
    def delete(self, *args, **kwargs):
        if self.birth_certificate:
            self.birth_certificate.delete()  # Delete the file from storage
        if self.id_card:
            self.id_card.delete()  # Delete the file from storage
        super().delete(*args, **kwargs)


    

    def __str__(self):
        return f"{self.user.username} -- {self.first_name} {self.middle_name} {self.last_name} - {self.app_type} ({self.status})"


class Config(TimeStampedModel):
    price_per_app = models.PositiveIntegerField(default=100, help_text="price per application in birr")
    start_user_lock_time = models.TimeField(null=True, blank=True, help_text="user lock time from")
    end_user_lock_time = models.TimeField(null=True, blank=True, help_text="user lock time to")
    end_reg_boon = models.DateTimeField(default=timezone.now, blank=True, null=True, help_text="End registration boon date and time")
    boon_amount = models.PositiveIntegerField('Boon Amount in Birr', default=500, help_text="Boon Amount in Birr")
    min_deposit = models.PositiveIntegerField(default=100, help_text="minimum deposit amount in birr")
    reg_whitelisting = models.BooleanField(default=True, help_text="Enable registration whitelisting")
    max_daily_non_approved_tr = models.PositiveIntegerField("Max number of non approved Transactions",default=5, help_text="price per application in birr")

    def __str__(self):
        return f"price: {self.price_per_app}"
    
    def clean(self):
        if Config.objects.exists() and not self.pk:
            raise ValidationError("Only one Config instance is allowed. Please update the existing one instead of creating a new one.")
    
    class Meta:
        verbose_name = "Configuration"
        verbose_name_plural = "Configurations"


class Transaction(TimeStampedModel):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    ]

    def min_deposit_validator(deposit_value):
        
        if deposit_value < Config.objects.first().min_deposit:
            raise ValidationError(f"Minimum deposit amount is {Config.objects.first().min_deposit} Birr")
    def generate_urlsafe_base64_uuid():
        import uuid
        import base64
        # Generate UUID and encode in URL-safe base64 (no padding)
        uuid_bytes = uuid.uuid4().bytes
        return base64.urlsafe_b64encode(uuid_bytes).rstrip(b'=').decode('ascii')


    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    tr_id = models.CharField('Transaction Number/Txn ID', max_length=100, unique=True, help_text="Transaction ID")  # Unique transaction ID
    amount = models.PositiveIntegerField('Amount in Birr', validators=[min_deposit_validator], help_text="Amount in Birr")
    transaction_source = models.CharField('Payment Method', max_length=10, choices=PAYMENT_CHOICES, default='cbe', help_text="Payment method used")  # e.g., 'cbe', 'telel'
    description = models.TextField('Pyament Description', blank=True, null=True)
    status = models.CharField(max_length=20, default='pending',choices=STATUS_CHOICES, help_text="Status of the transaction (e.g., 'pending', 'completed', 'failed')")
    is_approved = models.BooleanField(default=False, help_text="Is the transaction approved?")
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_transactions', help_text="User who approved the transaction")
    notify = models.BooleanField(default=False, help_text="notify user")
    encoded_id = models.CharField(
        max_length=22,  # base64-url encoding of 16-byte UUID without padding
        unique=True,
        default=generate_urlsafe_base64_uuid,
        editable=False
    )

    def __str__(self):
        return f"{self.amount} by {self.user.username} on {self.created_at} - {self.status}"
    
    class Meta:
        indexes = [
            models.Index(fields=['status'], name='transaction_status_idx'),
            models.Index(fields=['user'], name='transaction_user_idx'),
            models.Index(fields=['tr_id'], name='transaction_tr_id_idx'),
            models.Index(fields=['status', "created_at"], name='transaction_status_cr_at_idx'),
            models.Index(fields=['encoded_id'], name='transaction_encoded_id_idx'),


        ]


class WhiteList(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='whitelists', help_text="User who is whitelisted")
    email = models.EmailField('Email', help_text="Email of the user", unique=True)

    def __str__(self):
        return f"{self.email}"
    



@receiver(post_save, sender=Transaction)
def add_balance(sender, instance, created, **kwargs):
    if not created:
        
        if not instance.is_approved and instance.status == 'approved':
            instance.user.balance += instance.amount
            instance.user.save()
            instance.is_approved = True
            instance.notify = True
            instance.save()
            email_body = render_to_string('top_up_notify_email.html', {
                                                'user_full_name': instance.user.first_name,
                                                'transaction_source': instance.get_transaction_source_display(),
                                                'Txn_id': instance.tr_id,
                                                'amount': instance.amount,
                                                'theme_color': "#28a745",
                                                'status_text': "Approved",
                                            })
            send_mail_util("Top-up request Approved!", strip_tags(email_body), email_body, [instance.user.email])

        elif not instance.is_approved and instance.status == 'declined':
            instance.is_approved = True
            instance.notify = True
            instance.save()
            email_body = render_to_string('top_up_notify_email.html', {
                                                'user_full_name': instance.user.first_name,
                                                'transaction_source': instance.get_transaction_source_display(),
                                                'Txn_id': instance.tr_id,
                                                'amount': instance.amount,
                                                'theme_color': "#dc3545",
                                                'status_text': "Declined",
                                            })
            send_mail_util("Top-up request Declined!", strip_tags(email_body), email_body, [instance.user.email])

@receiver(post_delete, sender=Applicant)
def delete_image_hook(sender, instance, using, **kwargs):
    if instance.birth_certificate:
            instance.birth_certificate.delete()  # Delete the file from storage
    if instance.id_card:
        instance.id_card.delete()  # Delete the file from storage

@receiver(post_save, sender=Applicant)
def post_sync(sender, instance, created, **kwargs):
    if not created:
        if instance.status == 'submitted':
            instance.user.submit_count += 1
            instance.user.save()
        elif instance.status == 'failed':
            instance.user.balance += Config.objects.first().price_per_app
            instance.user.save()