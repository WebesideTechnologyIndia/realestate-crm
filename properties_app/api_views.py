# properties_app/api_views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Property
from .serializers import PropertySerializer

@api_view(['GET'])
def property_list_api(request):
    """Public API for property listing"""
    properties = Property.objects.all().prefetch_related('images')
    
    # Filters
    property_type = request.GET.get('type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    location = request.GET.get('location')
    
    if property_type:
        properties = properties.filter(property_type=property_type)
    if min_price:
        properties = properties.filter(price__gte=min_price)
    if max_price:
        properties = properties.filter(price__lte=max_price)
    if location:
        properties = properties.filter(location__icontains=location)
    
    serializer = PropertySerializer(properties, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def property_detail_api(request, property_id):
    """Public API for property detail"""
    try:
        property = Property.objects.prefetch_related('images').get(id=property_id)
        serializer = PropertySerializer(property)
        return Response(serializer.data)
    except Property.DoesNotExist:
        return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)