# forms_app/api_urls.py
from django.urls import path
from . import api_views

urlpatterns = [
    path('forms/', api_views.get_forms_list, name='api_forms_list'),
    path('forms/<int:form_id>/', api_views.get_form_detail, name='api_form_detail'),
    path('submit-lead/', api_views.submit_lead, name='api_submit_lead'),
]