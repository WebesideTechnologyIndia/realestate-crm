# dashboard_app/urls.py
from django.urls import path
from . import views

app_name = 'dashboard_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # User Management - YEH NAYE ADD KIYE
    path('manage-users/', views.manage_users, name='manage_users'),
    path('create-user/', views.create_user, name='create_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]