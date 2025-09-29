# forms_app/api_views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import Form
from .serializers import FormSerializer, LeadSubmissionSerializer

@api_view(['GET'])
@permission_classes([AllowAny])
def get_forms_list(request):
    """Get all active forms"""
    forms = Form.objects.filter(is_active=True).prefetch_related('fields')
    serializer = FormSerializer(forms, many=True)
    return Response({
        'success': True,
        'count': forms.count(),
        'forms': serializer.data
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def get_form_detail(request, form_id):
    """Get single form with all fields"""
    try:
        form = Form.objects.prefetch_related('fields').get(id=form_id, is_active=True)
        serializer = FormSerializer(form)
        return Response({
            'success': True,
            'form': serializer.data
        })
    except Form.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Form not found'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([AllowAny])
def submit_lead(request):
    """Submit lead data from form"""
    serializer = LeadSubmissionSerializer(data=request.data)
    
    if serializer.is_valid():
        lead = serializer.save()
        return Response({
            'success': True,
            'message': 'Lead submitted successfully',
            'lead_id': lead.id
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)