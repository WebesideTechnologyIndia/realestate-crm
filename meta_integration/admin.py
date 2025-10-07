from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import MetaAdAccount, MetaCampaign, MetaLead, MetaSyncLog

@admin.register(MetaAdAccount)
class MetaAdAccountAdmin(admin.ModelAdmin):
    list_display = ['name', 'ad_account_id', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'ad_account_id']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Account Info', {
            'fields': ('name', 'ad_account_id', 'is_active')
        }),
        ('Credentials', {
            'fields': ('app_id', 'app_secret', 'access_token'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(MetaCampaign)
class MetaCampaignAdmin(admin.ModelAdmin):
    list_display = ['campaign_name', 'ad_account', 'status', 'is_syncing', 'last_synced_at']
    list_filter = ['status', 'is_syncing', 'ad_account']
    search_fields = ['campaign_name', 'campaign_id']
    readonly_fields = ['campaign_id', 'last_synced_at', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Campaign Info', {
            'fields': ('ad_account', 'campaign_name', 'campaign_id', 'status', 'objective')
        }),
        ('Sync Settings', {
            'fields': ('is_syncing', 'last_synced_at')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(MetaLead)
class MetaLeadAdmin(admin.ModelAdmin):
    list_display = ['lead_id_short', 'name', 'email', 'phone', 'campaign', 'is_imported', 'created_at']
    list_filter = ['is_imported', 'campaign', 'created_at']
    search_fields = ['name', 'email', 'phone', 'lead_id']
    readonly_fields = ['lead_id', 'raw_data', 'created_at', 'imported_at']
    
    fieldsets = (
        ('Lead Info', {
            'fields': ('campaign', 'lead_id', 'name', 'email', 'phone')
        }),
        ('Data', {
            'fields': ('raw_data',),
            'classes': ('collapse',)
        }),
        ('Import Status', {
            'fields': ('is_imported', 'imported_at', 'crm_lead')
        }),
    )
    
    def lead_id_short(self, obj):
        return obj.lead_id[:15] + '...' if len(obj.lead_id) > 15 else obj.lead_id
    lead_id_short.short_description = 'Lead ID'

@admin.register(MetaSyncLog)
class MetaSyncLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'campaign', 'sync_type', 'leads_fetched', 'leads_imported', 'status', 'synced_at']
    list_filter = ['status', 'sync_type', 'synced_at']
    search_fields = ['campaign__campaign_name', 'error_message']
    readonly_fields = ['ad_account', 'campaign', 'sync_type', 'leads_fetched', 'leads_imported', 'status', 'error_message', 'synced_at']
    
    def has_add_permission(self, request):
        return False  # Logs ko manually add nahi karne dete