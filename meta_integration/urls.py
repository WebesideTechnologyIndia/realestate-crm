from django.urls import path
from . import views

app_name = 'meta_integration'

urlpatterns = [
    path('', views.meta_dashboard, name='meta_dashboard'),
    path('add-account/', views.add_ad_account, name='add_ad_account'),
    path('campaigns/<int:account_id>/', views.campaign_list, name='campaign_list'),
    path('sync-campaigns/<int:account_id>/', views.sync_campaigns, name='sync_campaigns'),
    path('sync-leads/<int:campaign_id>/', views.sync_leads, name='sync_leads'),
    path('leads/', views.meta_lead_list, name='meta_lead_list'),
    path('webhook/', views.meta_webhook, name='meta_webhook'),
        path('sync-account-leads/<int:account_id>/', views.sync_account_leads, name='sync_account_leads'),
    path('bulk-import-leads/', views.bulk_import_leads, name='bulk_import_leads'),

]