# forms_app/serializers.py
from rest_framework import serializers
from .models import Form, FormField, Lead

class FormFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormField
        fields = ['id', 'label', 'field_type', 'is_required', 'options', 'order']

class FormSerializer(serializers.ModelSerializer):
    fields = FormFieldSerializer(many=True, read_only=True)
    
    class Meta:
        model = Form
        fields = ['id', 'title', 'description', 'is_active', 'created_at', 'fields']

class LeadSubmissionSerializer(serializers.Serializer):
    form_id = serializers.IntegerField()
    form_data = serializers.JSONField()
    
    def validate_form_id(self, value):
        try:
            form = Form.objects.get(id=value, is_active=True)
        except Form.DoesNotExist:
            raise serializers.ValidationError("Form not found or inactive")
        return value
    
    def create(self, validated_data):
        form = Form.objects.get(id=validated_data['form_id'])
        lead = Lead.objects.create(
            form=form,
            form_data=validated_data['form_data'],
            stage='new'
        )
        return lead