# properties_app/serializers.py
from rest_framework import serializers
from .models import Property, PropertyImage

class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'is_primary']

class PropertySerializer(serializers.ModelSerializer):
    images = PropertyImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Property
        fields = ['id', 'title', 'property_type', 'price', 'location', 'description',
                  'bedrooms', 'bathrooms', 'area_sqft', 'is_featured', 'images', 
                  'created_at', 'updated_at']