# forms_app/urls.py
from django.urls import path
from . import views

app_name = 'forms_app'

urlpatterns = [
    # Marketing Dashboard
    path('marketing/', views.marketing_dashboard, name='marketing_dashboard'),
    path('create/', views.create_form, name='create_form'),
    path('edit/<int:form_id>/', views.edit_form, name='edit_form'),
    
    # Manual Lead - YEH NAYA ADD KIYA
    path('add-lead/', views.add_manual_lead, name='add_manual_lead'),
    
    # Public Form Submission
    path('submit/<int:form_id>/', views.submit_form, name='submit_form'),
    
    # Sales Dashboard
    path('sales/', views.sales_dashboard, name='sales_dashboard'),
    path('lead/<int:lead_id>/', views.lead_detail, name='lead_detail'),
    path('lead/<int:lead_id>/update-stage/', views.update_lead_stage, name='update_lead_stage'),
     path('admin/lead/delete/<int:lead_id>/', views.delete_lead, name='delete_lead'),
    path('admin/leads/bulk-delete/', views.bulk_delete_leads, name='bulk_delete_leads'),
    # Admin Lead Management
    path('admin/leads/', views.admin_leads, name='admin_leads'),
 path('admin/auto-assign/', views.auto_assign_leads, name='auto_assign_leads'),
    path('assignment-history/', views.assignment_history, name='assignment_history'),  # YEH NAYA

        path('bulk-upload/', views.bulk_upload_leads, name='bulk_upload_leads'),
    path('download-template/', views.download_sample_template, name='download_template'),


     path('admin/stages/', views.manage_stages, name='manage_stages'),
    path('admin/stages/create/', views.create_stage, name='create_stage'),
    path('admin/stages/edit/<int:stage_id>/', views.edit_stage, name='edit_stage'),
    path('admin/stages/delete/<int:stage_id>/', views.delete_stage, name='delete_stage'),

]