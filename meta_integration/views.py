from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import MetaAdAccount, MetaCampaign, MetaLead, MetaSyncLog
from .forms import MetaAdAccountForm
from .services import MetaAdsService

@login_required
def meta_dashboard(request):
    """Main Meta Ads dashboard"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    ad_accounts = MetaAdAccount.objects.filter(is_active=True)
    recent_leads = MetaLead.objects.all()[:20]
    recent_syncs = MetaSyncLog.objects.all()[:10]
    
    stats = {
        'total_campaigns': MetaCampaign.objects.filter(is_syncing=True).count(),
        'total_meta_leads': MetaLead.objects.count(),
        'imported_leads': MetaLead.objects.filter(is_imported=True).count(),
        'pending_import': MetaLead.objects.filter(is_imported=False).count(),
    }
    
    return render(request, 'meta_integration/dashboard.html', {
        'ad_accounts': ad_accounts,
        'recent_leads': recent_leads,
        'recent_syncs': recent_syncs,
        'stats': stats
    })

@login_required
def add_ad_account(request):
    """Add new Meta Ad Account"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    if request.method == 'POST':
        form = MetaAdAccountForm(request.POST)
        if form.is_valid():
            ad_account = form.save(commit=False)
            ad_account.created_by = request.user
            ad_account.save()
            
            messages.success(request, 'Meta Ad Account added successfully!')
            return redirect('meta_integration:meta_dashboard')
    else:
        form = MetaAdAccountForm()
    
    return render(request, 'meta_integration/add_ad_account.html', {'form': form})

@login_required
def campaign_list(request, account_id):
    """List campaigns for an ad account"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    ad_account = get_object_or_404(MetaAdAccount, id=account_id)
    campaigns = MetaCampaign.objects.filter(ad_account=ad_account)
    
    return render(request, 'meta_integration/campaign_list.html', {
        'ad_account': ad_account,
        'campaigns': campaigns
    })

@login_required
def sync_campaigns(request, account_id):
    """Sync campaigns from Meta"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    ad_account = get_object_or_404(MetaAdAccount, id=account_id)
    
    try:
        service = MetaAdsService(ad_account)
        campaigns = service.fetch_campaigns()
        
        messages.success(request, f'Successfully synced {len(campaigns)} campaigns!')
    except Exception as e:
        messages.error(request, f'Error syncing campaigns: {str(e)}')
    
    return redirect('meta_integration:campaign_list', account_id=account_id)



@login_required
def sync_account_leads(request, account_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    ad_account = get_object_or_404(MetaAdAccount, id=account_id)
    
    try:
        service = MetaAdsService(ad_account)
        result = service.fetch_all_leads_from_account()
        
        if result['fetched'] > 0:
            messages.success(request, 
                f"Success! {result['fetched']} leads fetched, {result['imported']} imported. {result.get('message', '')}")
            # Directly redirect to leads list
            return redirect('meta_integration:meta_lead_list')
        else:
            messages.warning(request, result.get('message', 'No leads found'))
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
    
    return redirect('meta_integration:campaign_list', account_id=account_id)


@login_required
def sync_leads(request, campaign_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    campaign = get_object_or_404(MetaCampaign, id=campaign_id)
    
    try:
        service = MetaAdsService(campaign.ad_account)
        result = service.fetch_leads_for_campaign(campaign)
        
        if result['fetched'] > 0:
            messages.success(request, 
                f"✅ {result['fetched']} new leads fetched from '{campaign.campaign_name}'!")
            return redirect('meta_integration:meta_lead_list')  # Redirect to leads
        else:
            messages.warning(request, result.get('message', 'No new leads found'))
            return redirect('meta_integration:campaign_list', account_id=campaign.ad_account.id)
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        return redirect('meta_integration:campaign_list', account_id=campaign.ad_account.id)

@login_required
def meta_lead_list(request):
    """List all Meta leads"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    leads = MetaLead.objects.all().select_related('campaign', 'crm_lead')
    
    return render(request, 'meta_integration/lead_list.html', {'leads': leads})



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
        
@login_required
def sync_account_leads(request, account_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    ad_account = get_object_or_404(MetaAdAccount, id=account_id)
    
    try:
        service = MetaAdsService(ad_account)
        result = service.fetch_all_leads_from_account()
        
        if result['fetched'] > 0:
            messages.success(request, 
                f"✅ {result['fetched']} leads fetched! {result.get('message', '')}")
            return redirect('meta_integration:meta_lead_list')  # Redirect to leads
        else:
            messages.warning(request, result.get('message', 'No leads found'))
            return redirect('meta_integration:campaign_list', account_id=account_id)
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        return redirect('meta_integration:campaign_list', account_id=account_id)

@login_required
def bulk_import_leads(request):
    """Bulk import selected Meta leads to CRM"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    if request.method == 'POST':
        lead_ids = request.POST.getlist('lead_ids')
        
        if not lead_ids:
            messages.warning(request, 'No leads selected!')
            return redirect('meta_integration:meta_lead_list')
        
        from .services import MetaAdsService
        
        success_count = 0
        error_count = 0
        
        for lead_id in lead_ids:
            try:
                meta_lead = MetaLead.objects.get(id=lead_id)
                
                # Skip if already imported
                if meta_lead.is_imported:
                    continue
                
                # Import to CRM
                service = MetaAdsService(meta_lead.campaign.ad_account)
                if service._import_to_crm(meta_lead):
                    success_count += 1
                else:
                    error_count += 1
                    
            except Exception as e:
                logger.error(f"Error importing lead {lead_id}: {str(e)}")
                error_count += 1
        
        if success_count > 0:
            messages.success(request, f'Successfully imported {success_count} leads to CRM!')
        
        if error_count > 0:
            messages.warning(request, f'{error_count} leads failed to import')
        
        return redirect('meta_integration:meta_lead_list')
    
    return redirect('meta_integration:meta_lead_list')