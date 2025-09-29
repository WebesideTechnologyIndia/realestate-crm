# properties_app/api_urls.py
from django.urls import path
from . import api_views

urlpatterns = [
    path('properties/', api_views.property_list_api, name='property_list_api'),
    path('properties/<int:property_id>/', api_views.property_detail_api, name='property_detail_api'),
]