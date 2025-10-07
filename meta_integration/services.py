from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from django.utils import timezone
from .models import MetaAdAccount, MetaCampaign, MetaLead, MetaSyncLog
from forms_app.models import Lead, LeadStage
import logging
import requests

logger = logging.getLogger(__name__)

class MetaAdsService:
    """Service to interact with Meta Ads API"""
    
    def __init__(self, ad_account_obj):
        self.ad_account_obj = ad_account_obj
        self.access_token = ad_account_obj.access_token
        self.ad_account_id = ad_account_obj.ad_account_id
    
    def fetch_campaigns(self):
        """Fetch all campaigns using direct Graph API call"""
        try:
            url = f"https://graph.facebook.com/v21.0/act_{self.ad_account_id}/campaigns"
            params = {
                'access_token': self.access_token,
                'fields': 'id,name,status,objective'
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            synced_campaigns = []
            
            for campaign in data.get('data', []):
                campaign_obj, created = MetaCampaign.objects.update_or_create(
                    campaign_id=campaign['id'],
                    defaults={
                        'ad_account': self.ad_account_obj,
                        'campaign_name': campaign.get('name', 'Unknown'),
                        'status': campaign.get('status', 'UNKNOWN'),
                        'objective': campaign.get('objective', ''),
                        'last_synced_at': timezone.now()
                    }
                )
                synced_campaigns.append(campaign_obj)
            
            return synced_campaigns
            
        except Exception as e:
            logger.error(f"Error fetching campaigns: {str(e)}")
            return []
    
    

    def fetch_all_leads_from_account(self):
        """Fetch all leads from ad account"""
        try:
            url = f"https://graph.facebook.com/v21.0/act_{self.ad_account_id}/ads"
            params = {
                'access_token': self.access_token,
                'fields': 'id,name,creative{object_story_id}',
                'limit': 100
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code != 200:
                error_detail = response.json()
                return {'fetched': 0, 'imported': 0, 'message': error_detail.get('error', {}).get('message', 'Unknown error')}
            
            ads_data = response.json().get('data', [])
            
            if not ads_data:
                return {'fetched': 0, 'imported': 0, 'message': 'No ads found in account'}
            
            fetched_count = 0
            imported_count = 0
            duplicate_count = 0  # YEH NAYA
            total_leads_found = 0  # YEH NAYA
            lead_forms_found = []
            
            for ad in ads_data:
                ad_id = ad.get('id')
                
                leads_url = f"https://graph.facebook.com/v21.0/{ad_id}/leads"
                leads_params = {
                    'access_token': self.access_token,
                    'fields': 'id,created_time,field_data'
                }
                
                leads_response = requests.get(leads_url, params=leads_params)
                
                if leads_response.status_code == 200:
                    leads_data = leads_response.json().get('data', [])
                    
                    if leads_data:
                        total_leads_found += len(leads_data)  # YEH NAYA
                        lead_forms_found.append(ad.get('name', 'Unknown'))
                        
                        campaign_obj = MetaCampaign.objects.filter(
                            ad_account=self.ad_account_obj
                        ).first()
                        
                        if not campaign_obj:
                            continue
                        
                        for lead_data in leads_data:
                            lead_id = lead_data.get('id')
                            
                            if MetaLead.objects.filter(lead_id=lead_id).exists():
                                duplicate_count += 1  # YEH NAYA
                                continue
                            
                            field_data = lead_data.get('field_data', [])
                            parsed_data = self._parse_field_data(field_data)
                            
                            meta_lead = MetaLead.objects.create(
                                campaign=campaign_obj,
                                lead_id=lead_id,
                                name=parsed_data.get('name', ''),
                                email=parsed_data.get('email', ''),
                                phone=parsed_data.get('phone', ''),
                                raw_data=parsed_data
                            )
                            
                            fetched_count += 1
                            
                            if self._import_to_crm(meta_lead):
                                imported_count += 1
            
            # Better message
            if total_leads_found == 0:
                message = f"Checked {len(ads_data)} ads. No lead forms found."
            elif duplicate_count == total_leads_found:
                message = f"All {total_leads_found} leads already synced. No new leads to import."
            elif fetched_count > 0:
                message = f"Found {total_leads_found} total leads. {fetched_count} new, {duplicate_count} duplicates. "
                if lead_forms_found:
                    message += f"From: {', '.join(lead_forms_found[:3])}"
            else:
                message = f"All leads already synced from {len(lead_forms_found)} ad forms."
            
            return {
                'fetched': fetched_count,
                'imported': imported_count,
                'message': message
            }
            
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            return {'fetched': 0, 'imported': 0, 'message': str(e)}
    

    def _parse_field_data(self, field_data):
        """Parse Meta lead form field data"""
        parsed = {}
        
        for field in field_data:
            field_name = field.get('name', '').lower()
            field_value = field.get('values', [''])[0]
            
            if 'name' in field_name or 'full_name' in field_name:
                parsed['name'] = field_value
            elif 'email' in field_name:
                parsed['email'] = field_value
            elif 'phone' in field_name:
                parsed['phone'] = field_value
            elif 'property' in field_name or 'interest' in field_name:
                parsed['property_interest'] = field_value
            elif 'budget' in field_name:
                parsed['budget'] = field_value
            elif 'message' in field_name or 'comment' in field_name:
                parsed['message'] = field_value
            else:
                parsed[field_name] = field_value
        
        return parsed
    def _import_to_crm(self, meta_lead):
        """Import Meta lead to CRM with detailed error handling"""
        try:
            # Check if already imported
            if meta_lead.is_imported and meta_lead.crm_lead:
                logger.info(f"Lead {meta_lead.lead_id} already imported, skipping")
                return False

            # Get or create default stage
            default_stage = LeadStage.objects.filter(is_active=True).order_by('order').first()

            if not default_stage:
                logger.warning("No default lead stage found, creating one")
                default_stage = LeadStage.objects.create(
                    name='New',
                    color='primary',
                    order=1,
                    is_active=True
                )

            logger.info(f"Using stage: {default_stage.name}")

            # Prepare lead data
            lead_data = {
                'Name': meta_lead.name or 'No Name',
                'Email': meta_lead.email or '',
                'Phone': meta_lead.phone or '',
                'Property Interest': meta_lead.raw_data.get('property_interest', ''),
                'Budget': meta_lead.raw_data.get('budget', ''),
                'Message': meta_lead.raw_data.get('message', ''),
                'Source': f'Meta Ads - {meta_lead.campaign.campaign_name}',
            }

            # Add any extra fields
            for key, value in meta_lead.raw_data.items():
                if key not in ['name', 'email', 'phone', 'property_interest', 'budget', 'message']:
                    lead_data[key] = value

            logger.info(f"Creating CRM lead with data: {lead_data}")

            # Create CRM Lead
            crm_lead = Lead.objects.create(
                form=None,
                form_data=lead_data,
                stage=default_stage
            )

            logger.info(f"CRM Lead created: #{crm_lead.id}")

            # Link back to Meta Lead
            meta_lead.crm_lead = crm_lead
            meta_lead.is_imported = True
            meta_lead.imported_at = timezone.now()
            meta_lead.save()

            logger.info(f"✅ Successfully imported Meta Lead {meta_lead.lead_id} → CRM Lead #{crm_lead.id}")

            return True

        except Exception as e:
            logger.error(f"❌ Error importing lead {meta_lead.lead_id}: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def fetch_leads_for_campaign(self, campaign_obj):
        """Fetch leads for a SPECIFIC campaign"""
        try:
            url = f"https://graph.facebook.com/v21.0/{campaign_obj.campaign_id}/ads"
            params = {
                'access_token': self.access_token,
                'fields': 'id,name',
                'limit': 100
            }

            response = requests.get(url, params=params)

            if response.status_code != 200:
                error_detail = response.json()
                logger.error(f"Error fetching ads: {error_detail}")
                return {
                    'fetched': 0, 
                    'imported': 0, 
                    'message': f"API Error: {error_detail.get('error', {}).get('message', 'Unknown')}"
                }

            ads_data = response.json().get('data', [])

            if not ads_data:
                return {
                    'fetched': 0, 
                    'imported': 0, 
                    'message': f'No ads found in campaign "{campaign_obj.campaign_name}"'
                }

            logger.info(f"Checking {len(ads_data)} ads in campaign {campaign_obj.campaign_name}")

            fetched_count = 0
            imported_count = 0
            duplicate_count = 0  # YEH NAYA
            total_leads_found = 0  # YEH NAYA
            ads_with_leads = []

            for ad in ads_data:
                ad_id = ad.get('id')
                ad_name = ad.get('name', 'Unknown')

                leads_url = f"https://graph.facebook.com/v21.0/{ad_id}/leads"
                leads_params = {
                    'access_token': self.access_token,
                    'fields': 'id,created_time,field_data'
                }

                leads_response = requests.get(leads_url, params=leads_params)

                if leads_response.status_code != 200:
                    continue
                
                leads_data = leads_response.json().get('data', [])

                if leads_data:
                    total_leads_found += len(leads_data)  # YEH NAYA

                for lead_data in leads_data:
                    lead_id = lead_data.get('id')

                    # Duplicate check
                    if MetaLead.objects.filter(lead_id=lead_id).exists():
                        duplicate_count += 1  # YEH NAYA
                        logger.info(f"Lead {lead_id} already synced, skipping")
                        continue
                    
                    field_data = lead_data.get('field_data', [])
                    parsed_data = self._parse_field_data(field_data)

                    meta_lead = MetaLead.objects.create(
                        campaign=campaign_obj,
                        lead_id=lead_id,
                        name=parsed_data.get('name', ''),
                        email=parsed_data.get('email', ''),
                        phone=parsed_data.get('phone', ''),
                        raw_data=parsed_data
                    )

                    fetched_count += 1

                    if self._import_to_crm(meta_lead):
                        imported_count += 1

                if leads_data:
                    ads_with_leads.append(ad_name)

            # Better message logic
            if total_leads_found == 0:
                message = f"No leads found in this campaign's {len(ads_data)} ads."
            elif duplicate_count == total_leads_found:
                message = f"All {total_leads_found} leads already synced previously. No new leads."
            elif fetched_count > 0:
                message = f"Found {total_leads_found} total leads. "
                message += f"{fetched_count} new, {duplicate_count} already synced."
                if ads_with_leads:
                    message += f" From: {', '.join(ads_with_leads[:2])}"
            else:
                message = f"Checked {len(ads_data)} ads, found {duplicate_count} duplicate leads."

            MetaSyncLog.objects.create(
                ad_account=self.ad_account_obj,
                campaign=campaign_obj,
                sync_type='manual',
                leads_fetched=fetched_count,
                leads_imported=imported_count,
                status='success' if fetched_count > 0 else 'partial'
            )

            return {
                'fetched': fetched_count,
                'imported': imported_count,
                'message': message
            }

        except Exception as e:
            logger.error(f"Error: {str(e)}")

            MetaSyncLog.objects.create(
                ad_account=self.ad_account_obj,
                campaign=campaign_obj,
                sync_type='manual',
                status='failed',
                error_message=str(e)
            )

            return {'fetched': 0, 'imported': 0, 'message': str(e)}