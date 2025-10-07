from django.contrib import admin


from django.contrib import admin
from .models import LeadStage, Form, FormField, Lead, FollowUp, LeadAssignment

@admin.register(LeadStage)
class LeadStageAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'color']
    search_fields = ['name']
    ordering = ['order']

@admin.register(Form)
class FormAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_by', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description']

@admin.register(FormField)
class FormFieldAdmin(admin.ModelAdmin):
    list_display = ['label', 'form', 'field_type', 'is_required', 'order']
    list_filter = ['field_type', 'is_required']
    search_fields = ['label', 'form__title']
    ordering = ['form', 'order']

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_name', 'stage', 'assigned_to', 'created_at']
    list_filter = ['stage', 'assigned_to', 'created_at']
    search_fields = ['form_data', 'id']
    readonly_fields = ['created_at', 'updated_at']
    
    def get_name(self, obj):
        return obj.form_data.get('Name', 'No Name')
    get_name.short_description = 'Name'

@admin.register(FollowUp)
class FollowUpAdmin(admin.ModelAdmin):
    list_display = ['lead', 'user', 'next_followup_date', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['note', 'lead__id']
    readonly_fields = ['created_at']

@admin.register(LeadAssignment)
class LeadAssignmentAdmin(admin.ModelAdmin):
    list_display = ['lead', 'assigned_to', 'assigned_by', 'assignment_type', 'assigned_at']
    list_filter = ['assignment_type', 'assigned_to', 'assigned_at']
    search_fields = ['lead__id', 'assigned_to__username']
    readonly_fields = ['assigned_at']