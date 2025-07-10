from rest_framework import serializers
from pass251.models import Applicant
import os

class ApplicantSerializer(serializers.ModelSerializer):
    birth_certificate = serializers.SerializerMethodField()
    id_card = serializers.SerializerMethodField()
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_phone_number = serializers.CharField(source='user.phone_number', read_only=True)

    class Meta:
        model = Applicant
        fields = [
            'id',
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
            'user_email', # account_owner_email -> not efficient to sync full user(account owner) data
            'user_phone_number',
            'app_type',
            'site',
            
            'payment_method',
            
            'status',
        ]

    # the following methods are commented out because of the secure document handling
    def get_birth_certificate(self, obj):
        """Return absolute URL for document file."""
        request = self.context.get('request')
        if obj.birth_certificate and request:
            return os.path.basename(obj.birth_certificate.name)
        return None
    
    def get_id_card(self, obj):
        """Return absolute URL for document file."""
        request = self.context.get('request')
        if obj.id_card and request:
            return os.path.basename(obj.id_card.name)
        return None