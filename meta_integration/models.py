from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class MetaAdAccount(models.Model):
    """Store Meta Ad Account credentials"""
    name = models.CharField(max_length=200)
    ad_account_id = models.CharField(max_length=100, unique=True)
    access_token = models.TextField()
    app_id = models.CharField(max_length=100)
    app_secret = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.ad_account_id})"

class MetaCampaign(models.Model):
    """Store Meta Campaign details"""
    ad_account = models.ForeignKey(MetaAdAccount, on_delete=models.CASCADE, related_name='campaigns')
    campaign_id = models.CharField(max_length=100, unique=True)
    campaign_name = models.CharField(max_length=300)
    status = models.CharField(max_length=50)
    objective = models.CharField(max_length=100, blank=True)
    is_syncing = models.BooleanField(default=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.campaign_name

class MetaLead(models.Model):
    """Store leads from Meta Ads"""
    campaign = models.ForeignKey(MetaCampaign, on_delete=models.CASCADE, related_name='meta_leads')
    lead_id = models.CharField(max_length=100, unique=True)
    
    # Lead data from Meta
    name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    
    # Extra fields from form
    raw_data = models.JSONField(default=dict)
    
    # Link to CRM Lead
    crm_lead = models.OneToOneField(
        'forms_app.Lead', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='meta_lead'
    )
    
    # Status tracking
    is_imported = models.BooleanField(default=False)
    imported_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Meta Lead {self.lead_id} - {self.name or 'No Name'}"

class MetaSyncLog(models.Model):
    """Log for sync activities"""
    ad_account = models.ForeignKey(MetaAdAccount, on_delete=models.CASCADE)
    campaign = models.ForeignKey(MetaCampaign, on_delete=models.CASCADE, null=True, blank=True)
    sync_type = models.CharField(max_length=50, choices=[
        ('manual', 'Manual Sync'),
        ('auto', 'Auto Sync'),
        ('webhook', 'Webhook')
    ])
    leads_fetched = models.IntegerField(default=0)
    leads_imported = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=[
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('partial', 'Partial')
    ])
    error_message = models.TextField(blank=True)
    synced_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-synced_at']