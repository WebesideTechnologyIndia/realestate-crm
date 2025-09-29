# properties_app/urls.py
from django.urls import path
from . import views

app_name = 'properties_app'

urlpatterns = [
    # Admin Property Management
    path('', views.property_list, name='property_list'),
    path('create/', views.property_create, name='property_create'),
    path('edit/<int:property_id>/', views.property_edit, name='property_edit'),
    path('delete/<int:property_id>/', views.property_delete, name='property_delete'),
    
    # Public Property Views
    path('public/', views.public_property_list, name='public_property_list'),
    path('public/<int:property_id>/', views.public_property_detail, name='public_property_detail'),
]