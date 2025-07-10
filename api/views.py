from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from pass251.models import Applicant
from .serializers import ApplicantSerializer
from django.http import FileResponse, Http404
import os

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])  # Require token
def get_pending_applicants(request):
    status_filter = request.query_params.get('status', 'pending')
    applicants = Applicant.objects.filter(status=status_filter, synced_to_local=False)
    serializer = ApplicantSerializer(applicants, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])  # Require token
def submit_applicant_result(request, pk):
    try:
        applicant = Applicant.objects.get(pk=pk)
    except Applicant.DoesNotExist:
        return Response({'error': 'Applicant not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.data['status'] == 'submitted':
        required_fields = ['status', 'app_no', 'order_no', 'submitted_at']
        if not all(field in request.data for field in required_fields):
            return Response({'error': 'Missing fields in submission'}, status=status.HTTP_400_BAD_REQUEST)

        
        applicant.app_no = request.data['app_no']
        applicant.order_no = request.data['order_no']
        applicant.submitted_at = request.data['submitted_at']
    applicant.status = request.data['status']
    applicant.save()

    return Response({'message': 'Submission result saved successfully'})


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])  # Require token
def local_applicant_sync(request, pk):
    try:
        applicant = Applicant.objects.get(pk=pk)
    except Applicant.DoesNotExist:
        return Response({'error': 'Applicant not found'}, status=status.HTTP_404_NOT_FOUND)

    
    applicant.synced_to_local = True
    applicant.save()

    return Response({'message': 'sync saved successfully'})

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def secure_document_download(request, applicant_id):
    try:
        applicant = Applicant.objects.get(pk=applicant_id)
        # Optionally: check request.user is authorized to access this
        if request.GET.get('doc_type', '') == 'bc':
            if not applicant.birth_certificate:
                raise Http404("Birth certificate not found")
            file_path = applicant.birth_certificate.path
        elif request.GET.get('doc_type', '') == 'id':
            if not applicant.id_card:
                raise Http404("ID card not found")
            file_path = applicant.id_card.path
        else:
            raise Http404("Invalid document type")
        return FileResponse(open(file_path, 'rb'), content_type='application/octet-stream')
    except Applicant.DoesNotExist:
        raise Http404("Applicant not found")
    except FileNotFoundError:
        raise Http404("Document not found")