from django.shortcuts import render

# Create your views here.
# forms_app/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Form, FormField, Lead, FollowUp
from django.contrib.auth.models import User
import json



# Marketing Dashboard - Form Builder
@login_required
def marketing_dashboard(request):
    # Admin ko sabhi forms dikhao
    # Marketing user ko sirf apne forms dikhao
    if request.user.is_staff:
        forms = Form.objects.all()
        leads_count = Lead.objects.count()
    else:
        forms = Form.objects.filter(created_by=request.user)
        leads_count = Lead.objects.filter(form__created_by=request.user).count()
    
    return render(request, 'forms_app/marketing_dashboard.html', {
        'forms': forms,
        'leads_count': leads_count
    })

@login_required
def create_form(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        
        form = Form.objects.create(
            title=title,
            description=description,
            created_by=request.user
        )
        
        # Add default fields
        FormField.objects.create(form=form, label='Name', field_type='text', is_required=True, order=1)
        FormField.objects.create(form=form, label='Email', field_type='email', is_required=True, order=2)
        FormField.objects.create(form=form, label='Phone', field_type='phone', is_required=True, order=3)
        
        messages.success(request, 'Form created successfully!')
        return redirect('forms_app:edit_form', form_id=form.id)
    
    return render(request, 'forms_app/create_form.html')

@login_required
def edit_form(request, form_id):
    # Admin ko sabhi forms edit karne do
    # Marketing user ko sirf apne forms edit karne do
    if request.user.is_staff:
        form = get_object_or_404(Form, id=form_id)
    else:
        form = get_object_or_404(Form, id=form_id, created_by=request.user)
    
    fields = form.fields.all()
    
    if request.method == 'POST':
        # Update form fields
        field_labels = request.POST.getlist('field_label[]')
        field_types = request.POST.getlist('field_type[]')
        field_required = request.POST.getlist('field_required[]')
        
        # Clear existing fields and recreate
        form.fields.all().delete()
        
        for i, label in enumerate(field_labels):
            FormField.objects.create(
                form=form,
                label=label,
                field_type=field_types[i],
                is_required=str(i) in field_required,
                order=i+1
            )
        
        messages.success(request, 'Form updated successfully!')
        return redirect('forms_app:marketing_dashboard')
    
    return render(request, 'forms_app/edit_form.html', {'form': form, 'fields': fields})


# forms_app/views.py - submit_form function UPDATE

def submit_form(request, form_id):
    form = get_object_or_404(Form, id=form_id, is_active=True)
    fields = form.fields.all()
    
    # Process options for dropdown fields
    for field in fields:
        if field.field_type == 'select' and field.options:
            field.options_list = [opt.strip() for opt in field.options.split(',')]
    
    if request.method == 'POST':
        form_data = {}
        for field in fields:
            value = request.POST.get(f'field_{field.id}')
            form_data[field.label] = value
        
        # Get default stage
        from .models import LeadStage
        default_stage = LeadStage.objects.filter(is_active=True).order_by('order').first()
        
        Lead.objects.create(
            form=form,
            form_data=form_data,
            stage=default_stage  # YEH FIX KIYA
        )
        
        messages.success(request, 'Form submitted successfully! Our team will contact you soon.')
        return redirect('forms_app:submit_form', form_id=form_id)
    
    return render(request, 'forms_app/submit_form.html', {'form': form, 'fields': fields})
# Sales Dashboard - Lead Management

@login_required
def sales_dashboard(request):
    # Admin ko SABHI leads dikhao
    # Sales user ko sirf assigned leads dikhao
    if request.user.is_staff:
        leads = Lead.objects.all().select_related('form', 'stage').prefetch_related('interested_properties')
    else:
        leads = Lead.objects.filter(assigned_to=request.user).select_related('form', 'stage').prefetch_related('interested_properties')
    
    # Get all active stages
    stages_list = LeadStage.objects.filter(is_active=True).order_by('order')
    
    # Group leads by stage
    stages = {}
    for stage in stages_list:
        stages[stage.id] = {
            'stage': stage,
            'leads': leads.filter(stage=stage)
        }
    
    return render(request, 'forms_app/sales_dashboard.html', {'stages': stages, 'stages_list': stages_list})

@login_required
def lead_detail(request, lead_id):
    # Admin ko sabhi leads dikhao
    # Sales user ko sirf assigned leads dikhao
    if request.user.is_staff:
        lead = get_object_or_404(Lead, id=lead_id)
    else:
        lead = get_object_or_404(Lead, id=lead_id, assigned_to=request.user)
    
    followups = lead.followups.all()
    
    # Import Property model
    from properties_app.models import Property
    from .models import LeadStage
    
    all_properties = Property.objects.all()
    linked_properties = lead.interested_properties.all()
    all_stages = LeadStage.objects.filter(is_active=True).order_by('order')  # YEH NAYA ADD KIYA
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # Update Stage - YEH UPDATE KIYA
        if action == 'update_stage':
            stage_id = request.POST.get('stage')
            if stage_id:
                new_stage = LeadStage.objects.get(id=stage_id)
                lead.stage = new_stage
                lead.save()
                messages.success(request, f'Lead stage updated to {new_stage.name}!')
        
        # Add Follow-up
        elif action == 'add_followup':
            note = request.POST.get('note')
            next_date = request.POST.get('next_followup_date')
            
            FollowUp.objects.create(
                lead=lead,
                user=request.user,
                note=note,
                next_followup_date=next_date if next_date else None
            )
            messages.success(request, 'Follow-up added successfully!')
        
        # Link Property
        elif action == 'link_property':
            property_id = request.POST.get('property_id')
            if property_id:
                property = Property.objects.get(id=property_id)
                lead.interested_properties.add(property)
                messages.success(request, f'Property "{property.title}" linked to lead!')
        
        # Remove Property Link
        elif action == 'remove_property':
            property_id = request.POST.get('property_id')
            if property_id:
                property = Property.objects.get(id=property_id)
                lead.interested_properties.remove(property)
                messages.success(request, f'Property removed from lead!')
        
        return redirect('forms_app:lead_detail', lead_id=lead.id)
    
    return render(request, 'forms_app/lead_detail.html', {
        'lead': lead,
        'followups': followups,
        'all_properties': all_properties,
        'linked_properties': linked_properties,
        'all_stages': all_stages,  # YEH NAYA ADD KIYA
    })

@login_required
def update_lead_stage(request, lead_id):
    if request.method == 'POST':
        lead = get_object_or_404(Lead, id=lead_id, assigned_to=request.user)
        new_stage = request.POST.get('stage')
        lead.stage = new_stage
        lead.save()
        
        return JsonResponse({'success': True, 'stage': new_stage})
    
    return JsonResponse({'success': False})

# Admin - Assign leads
@login_required
def admin_leads(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    leads = Lead.objects.all().select_related('form', 'assigned_to')
    sales_users = User.objects.filter(groups__name='Sales')
    
    if request.method == 'POST':
        lead_id = request.POST.get('lead_id')
        user_id = request.POST.get('user_id')
        
        lead = get_object_or_404(Lead, id=lead_id)
        lead.assigned_to = User.objects.get(id=user_id)
        lead.save()
        
        messages.success(request, 'Lead assigned successfully!')
        return redirect('forms_app:admin_leads')
    
    return render(request, 'forms_app/admin_leads.html', {
        'leads': leads,
        'sales_users': sales_users
    })



# YEH FUNCTION forms_app/views.py ke END MEIN ADD KARO

# forms_app/views.py mein add_manual_lead function UPDATE karo

@login_required
def add_manual_lead(request):
    if not request.user.is_staff and not request.user.groups.filter(name='Marketing').exists():
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    from .forms import ManualLeadForm
    from .models import LeadStage
    
    if request.method == 'POST':
        form = ManualLeadForm(request.POST)
        if form.is_valid():
            lead_data = {
                'Name': form.cleaned_data['name'],
                'Email': form.cleaned_data['email'],
                'Phone': form.cleaned_data['phone'],
                'Property Interest': form.cleaned_data.get('property_interest', ''),
                'Budget': form.cleaned_data.get('budget', ''),
                'Message': form.cleaned_data.get('message', ''),
                'Source': dict(form.fields['source'].choices)[form.cleaned_data['source']],
            }
            
            # Get first stage as default
            default_stage = LeadStage.objects.filter(is_active=True).order_by('order').first()
            
            lead = Lead.objects.create(
                form=None,
                form_data=lead_data,
                stage=default_stage,  # YEH UPDATE KIYA
                assigned_to=form.cleaned_data.get('assign_to')
            )
            
            interested_properties = form.cleaned_data.get('interested_properties')
            if interested_properties:
                lead.interested_properties.set(interested_properties)
            
            messages.success(request, f'Lead #{lead.id} created successfully!')
            
            if request.user.is_staff:
                return redirect('forms_app:admin_leads')
            else:
                return redirect('forms_app:marketing_dashboard')
    else:
        form = ManualLeadForm()
    
    return render(request, 'forms_app/add_manual_lead.html', {'form': form})

# forms_app/views.py mein YEH FUNCTION ADD KARO

@login_required
def auto_assign_leads(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    if request.method == 'POST':
        from .models import LeadAssignment
        
        # Get all unassigned leads
        unassigned_leads = Lead.objects.filter(assigned_to__isnull=True).order_by('created_at')
        
        # Get all active sales users
        sales_users = User.objects.filter(groups__name='Sales', is_active=True)
        
        if not sales_users.exists():
            messages.error(request, 'No sales users found! Please create sales users first.')
            return redirect('forms_app:admin_leads')
        
        if not unassigned_leads.exists():
            messages.warning(request, 'No unassigned leads found!')
            return redirect('forms_app:admin_leads')
        
        # Round Robin Assignment
        sales_users_list = list(sales_users)
        total_sales_users = len(sales_users_list)
        
        assigned_count = 0
        assignment_summary = {}
        
        for index, lead in enumerate(unassigned_leads):
            user_index = index % total_sales_users
            assigned_user = sales_users_list[user_index]
            
            lead.assigned_to = assigned_user
            lead.save()
            
            # Create assignment record
            LeadAssignment.objects.create(
                lead=lead,
                assigned_to=assigned_user,
                assigned_by=request.user,
                assignment_type='auto'
            )
            
            if assigned_user.username not in assignment_summary:
                assignment_summary[assigned_user.username] = 0
            assignment_summary[assigned_user.username] += 1
            
            assigned_count += 1
        
        summary_msg = f'Successfully auto-assigned {assigned_count} leads: '
        summary_msg += ', '.join([f'{user}: {count} leads' for user, count in assignment_summary.items()])
        
        messages.success(request, summary_msg)
        return redirect('forms_app:admin_leads')
    
    # GET request
    unassigned_count = Lead.objects.filter(assigned_to__isnull=True).count()
    sales_users = User.objects.filter(groups__name='Sales', is_active=True)
    
    distribution = {}
    if sales_users.exists():
        per_user = unassigned_count // sales_users.count()
        remainder = unassigned_count % sales_users.count()
        
        for index, user in enumerate(sales_users):
            count = per_user + (1 if index < remainder else 0)
            distribution[user.username] = count
    
    return render(request, 'forms_app/auto_assign_leads.html', {
        'unassigned_count': unassigned_count,
        'sales_users': sales_users,
        'distribution': distribution
    })



@login_required
def assignment_history(request):
    from .models import LeadAssignment
    from django.contrib.auth.models import User, Group
    from django.utils import timezone
    from datetime import timedelta
    
    # Get user's assignment history
    if request.user.is_staff:
        assignments = LeadAssignment.objects.all().select_related(
            'lead', 'lead__form', 'lead__stage', 'assigned_to', 'assigned_by'
        ).order_by('-assigned_at')
    else:
        assignments = LeadAssignment.objects.filter(
            assigned_to=request.user
        ).select_related(
            'lead', 'lead__form', 'lead__stage', 'assigned_by'
        ).order_by('-assigned_at')
    
    # Today's assignments
    today = timezone.now().date()
    todays_assignments = assignments.filter(assigned_at__date=today)
    
    # This week's assignments
    week_ago = timezone.now() - timedelta(days=7)
    week_assignments = assignments.filter(assigned_at__gte=week_ago)
    
    # Total assignments
    total_assignments = assignments.count()
    
    # Get sales users for filter
    sales_group = Group.objects.filter(name='Sales').first()
    sales_users = User.objects.filter(
        groups=sales_group
    ).order_by('username') if sales_group else []
    
    return render(request, 'forms_app/assignment_history.html', {
        'assignments': assignments,  # ✅ SAARE assignments (no limit)
        'todays_count': todays_assignments.count(),
        'week_count': week_assignments.count(),
        'total_count': total_assignments,
        'todays_assignments': todays_assignments,  # ✅ AAJE KE SAARE (removed [:20])
        'sales_users': sales_users,
    })


# forms_app/views.py mein YEH FUNCTION ADD KARO

import pandas as pd
import openpyxl

@login_required
def bulk_upload_leads(request):
    if not request.user.is_staff and not request.user.groups.filter(name='Marketing').exists():
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    from .forms import BulkLeadUploadForm
    from .models import LeadStage
    
    if request.method == 'POST':
        form = BulkLeadUploadForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES['excel_file']
            assign_to = form.cleaned_data.get('assign_to')
            
            try:
                # Get default stage
                default_stage = LeadStage.objects.filter(is_active=True).order_by('order').first()
                
                if not default_stage:
                    messages.error(request, 'Please create at least one lead stage first!')
                    return redirect('forms_app:manage_stages')
                
                # Read Excel/CSV file
                if excel_file.name.endswith('.csv'):
                    df = pd.read_csv(excel_file)
                else:
                    df = pd.read_excel(excel_file)
                
                # Clean column names (remove spaces)
                df.columns = df.columns.str.strip()
                
                success_count = 0
                error_count = 0
                errors = []
                
                # Process each row
                for index, row in df.iterrows():
                    try:
                        # Create lead data
                        lead_data = {}
                        
                        # Required fields - CHECK karo pehle
                        if 'Name' in df.columns and pd.notna(row.get('Name')) and str(row['Name']).strip():
                            lead_data['Name'] = str(row['Name']).strip()
                        else:
                            errors.append(f"Row {index+2}: Name missing or empty")
                            error_count += 1
                            continue
                        
                        if 'Email' in df.columns and pd.notna(row.get('Email')):
                            lead_data['Email'] = str(row['Email']).strip()
                        
                        if 'Phone' in df.columns and pd.notna(row.get('Phone')):
                            lead_data['Phone'] = str(row['Phone']).strip()
                        
                        # Optional fields
                        if 'Property Interest' in df.columns and pd.notna(row.get('Property Interest')):
                            lead_data['Property Interest'] = str(row['Property Interest']).strip()
                        
                        if 'Budget' in df.columns and pd.notna(row.get('Budget')):
                            lead_data['Budget'] = str(row['Budget']).strip()
                        
                        if 'Message' in df.columns and pd.notna(row.get('Message')):
                            lead_data['Message'] = str(row['Message']).strip()
                        
                        if 'Source' in df.columns and pd.notna(row.get('Source')):
                            lead_data['Source'] = str(row['Source']).strip()
                        else:
                            lead_data['Source'] = 'Excel Upload'
                        
                        # Create lead - STAGE PROPERLY SET KARO
                        Lead.objects.create(
                            form=None,
                            form_data=lead_data,
                            stage=default_stage,  # YEH FIX KIYA - LeadStage object
                            assigned_to=assign_to
                        )
                        
                        success_count += 1
                        
                    except Exception as e:
                        error_count += 1
                        errors.append(f"Row {index+2}: {str(e)}")
                
                # Show results
                if success_count > 0:
                    messages.success(request, f'Successfully imported {success_count} leads!')
                
                if error_count > 0:
                    error_message = f'{error_count} leads failed to import.'
                    if errors:
                        error_message += ' Errors: ' + ', '.join(errors[:5])  # Show first 5 errors
                    messages.warning(request, error_message)
                
                return redirect('forms_app:admin_leads')
                
            except Exception as e:
                messages.error(request, f'Error processing file: {str(e)}')
    else:
        form = BulkLeadUploadForm()
    
    return render(request, 'forms_app/bulk_upload_leads.html', {'form': form})



@login_required
def download_sample_template(request):
    """Download sample Excel template for bulk upload"""
    if not request.user.is_staff and not request.user.groups.filter(name='Marketing').exists():
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    import io
    from django.http import HttpResponse
    
    # Create sample Excel file
    df = pd.DataFrame({
        'Name': ['John Doe', 'Jane Smith'],
        'Email': ['john@example.com', 'jane@example.com'],
        'Phone': ['9876543210', '9876543211'],
        'Property Interest': ['3 BHK Apartment', '2 BHK Villa'],
        'Budget': ['50-70 Lakhs', '80-90 Lakhs'],
        'Message': ['Looking for property in Mumbai', 'Need property near school'],
        'Source': ['Reference', 'Website']
    })
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Leads')
    
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=lead_upload_template.xlsx'
    
    return response


# forms_app/views.py mein YEH FUNCTIONS ADD KARO

@login_required
def delete_lead(request, lead_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    lead = get_object_or_404(Lead, id=lead_id)
    
    if request.method == 'POST':
        lead_name = lead.form_data.get('Name', f'Lead #{lead.id}')
        lead.delete()
        messages.success(request, f'Lead "{lead_name}" deleted successfully!')
        return redirect('forms_app:admin_leads')
    
    return render(request, 'forms_app/delete_lead.html', {'lead': lead})

@login_required
def bulk_delete_leads(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    if request.method == 'POST':
        lead_ids = request.POST.getlist('lead_ids')
        
        if lead_ids:
            deleted_count = Lead.objects.filter(id__in=lead_ids).delete()[0]
            messages.success(request, f'Successfully deleted {deleted_count} leads!')
        else:
            messages.warning(request, 'No leads selected for deletion!')
        
        return redirect('forms_app:admin_leads')
    
    return redirect('forms_app:admin_leads')




# forms_app/views.py mein YEH FUNCTIONS ADD KARO

from .models import LeadStage

@login_required
def manage_stages(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    stages = LeadStage.objects.all().order_by('order')
    return render(request, 'forms_app/manage_stages.html', {'stages': stages})

@login_required
def create_stage(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        color = request.POST.get('color')
        order = request.POST.get('order', 0)
        
        LeadStage.objects.create(
            name=name,
            color=color,
            order=order
        )
        
        messages.success(request, f'Stage "{name}" created successfully!')
        return redirect('forms_app:manage_stages')
    
    return render(request, 'forms_app/create_stage.html')

@login_required
def edit_stage(request, stage_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    stage = get_object_or_404(LeadStage, id=stage_id)
    
    if request.method == 'POST':
        stage.name = request.POST.get('name')
        stage.color = request.POST.get('color')
        stage.order = request.POST.get('order', 0)
        stage.is_active = request.POST.get('is_active') == 'on'
        stage.save()
        
        messages.success(request, 'Stage updated successfully!')
        return redirect('forms_app:manage_stages')
    
    return render(request, 'forms_app/edit_stage.html', {'stage': stage})

@login_required
def delete_stage(request, stage_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    stage = get_object_or_404(LeadStage, id=stage_id)
    
    if request.method == 'POST':
        stage_name = stage.name
        stage.delete()
        messages.success(request, f'Stage "{stage_name}" deleted!')
        return redirect('forms_app:manage_stages')
    
    return render(request, 'forms_app/delete_stage.html', {'stage': stage})