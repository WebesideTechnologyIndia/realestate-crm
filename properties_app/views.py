from django.shortcuts import render

# Create your views here.
# properties_app/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Property, PropertyImage
from .forms import PropertyForm, PropertyImageForm

# Admin Property Management
@login_required
def property_list(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    properties = Property.objects.all().prefetch_related('images')
    return render(request, 'properties_app/property_list.html', {'properties': properties})

@login_required
def property_create(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        if form.is_valid():
            property = form.save()
            
            # Handle images
            images = request.FILES.getlist('images')
            for img in images:
                PropertyImage.objects.create(property=property, image=img)
            
            messages.success(request, 'Property created successfully!')
            return redirect('properties_app:property_list')
    else:
        form = PropertyForm()
    
    return render(request, 'properties_app/property_form.html', {'form': form, 'action': 'Create'})

@login_required
def property_edit(request, property_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    property = get_object_or_404(Property, id=property_id)
    
    if request.method == 'POST':
        form = PropertyForm(request.POST, instance=property)
        if form.is_valid():
            form.save()
            
            # Handle new images
            images = request.FILES.getlist('images')
            for img in images:
                PropertyImage.objects.create(property=property, image=img)
            
            messages.success(request, 'Property updated successfully!')
            return redirect('properties_app:property_list')
    else:
        form = PropertyForm(instance=property)
    
    return render(request, 'properties_app/property_form.html', {
        'form': form,
        'property': property,
        'action': 'Edit'
    })

@login_required
def property_delete(request, property_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:admin_dashboard')
    
    property = get_object_or_404(Property, id=property_id)
    
    if request.method == 'POST':
        property.delete()
        messages.success(request, 'Property deleted successfully!')
        return redirect('properties_app:property_list')
    
    return render(request, 'properties_app/property_confirm_delete.html', {'property': property})

# Public Property Listing (for API or public view)
def public_property_list(request):
    properties = Property.objects.all().prefetch_related('images')
    return render(request, 'properties_app/public_property_list.html', {'properties': properties})

def public_property_detail(request, property_id):
    property = get_object_or_404(Property, id=property_id)
    return render(request, 'properties_app/public_property_detail.html', {'property': property})