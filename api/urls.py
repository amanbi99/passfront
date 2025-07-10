from django.urls import path
from .views import get_pending_applicants, submit_applicant_result, local_applicant_sync, secure_document_download

urlpatterns = [
    path('applicants/', get_pending_applicants),
    path('applicants/<int:pk>/submit/', submit_applicant_result),
    path('applicants/<int:pk>/sync/', local_applicant_sync),
    path('applicants/<int:applicant_id>/document/', secure_document_download),
]
