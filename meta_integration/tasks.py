from celery import shared_task
from .models import MetaAdAccount, MetaCampaign
from .services import MetaAdsService
import logging

logger = logging.getLogger(__name__)

@shared_task
def auto_sync_all_campaigns():
    """Auto sync all active campaigns - Run this every few hours"""
    
    ad_accounts = MetaAdAccount.objects.filter(is_active=True)
    
    for ad_account in ad_accounts:
        try:
            service = MetaAdsService(ad_account)
            
            # Sync campaigns first
            campaigns = service.fetch_campaigns()
            logger.info(f"Synced {len(campaigns)} campaigns for {ad_account.name}")
            
            # Sync leads for each active campaign
            active_campaigns = MetaCampaign.objects.filter(
                ad_account=ad_account,
                is_syncing=True
            )
            
            for campaign in active_campaigns:
                result = service.fetch_leads_for_campaign(campaign)
                logger.info(f"Synced {result['fetched']} leads for campaign {campaign.campaign_name}")
                
        except Exception as e:
            logger.error(f"Error syncing ad account {ad_account.name}: {str(e)}")

@shared_task
def sync_single_campaign(campaign_id):
    """Sync leads for a single campaign"""
    try:
        campaign = MetaCampaign.objects.get(id=campaign_id)
        service = MetaAdsService(campaign.ad_account)
        result = service.fetch_leads_for_campaign(campaign)
        
        return {
            'success': True,
            'fetched': result['fetched'],
            'imported': result['imported']
        }
    except Exception as e:
        logger.error(f"Error syncing campaign {campaign_id}: {str(e)}")
        return {'success': False, 'error': str(e)}
    

from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
import json
import hashlib
import hmac

@csrf_exempt
def meta_webhook(request):
    """Handle Meta Leadgen webhooks"""
    
    if request.method == 'GET':
        # Webhook verification
        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')
        
        VERIFY_TOKEN = 'YOUR_VERIFY_TOKEN_HERE'  # Set this in settings
        
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            return HttpResponse(challenge)
        else:
            return HttpResponse('Verification failed', status=403)
    
    elif request.method == 'POST':
        # Process incoming leads
        try:
            data = json.loads(request.body)
            
            for entry in data.get('entry', []):
                for change in entry.get('changes', []):
                    if change.get('field') == 'leadgen':
                        leadgen_id = change['value'].get('leadgen_id')
                        
                        # Fetch and process this lead
                        # You'll need to implement this based on your MetaAdsService
                        process_webhook_lead.delay(leadgen_id)
            
            return HttpResponse('OK')
            
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}")
            return HttpResponse('Error', status=500)
        

@shared_task
def process_webhook_lead(leadgen_id):
    """Process a lead received via webhook"""
    try:
        # Find which campaign this lead belongs to
        # Fetch lead details from Meta API
        # Import to CRM
        
        logger.info(f"Processing webhook lead: {leadgen_id}")
        # Implementation details based on your needs
        
    except Exception as e:
        logger.error(f"Error processing webhook lead: {str(e)}")