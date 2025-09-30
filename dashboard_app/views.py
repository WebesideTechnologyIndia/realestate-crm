from django.shortcuts import render

# Create your views here.
# dashboard_app/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from forms_app.models import Form, Lead
from properties_app.models import Property
# dashboard_app/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User, Group  # YEH LINE ADD KARO
from django.contrib import messages
from forms_app.models import Form, Lead
from properties_app.models import Property

# ... baaki sab code same rahega

@login_required
def home(request):
    # Route user to appropriate dashboard based on role
    if request.user.is_staff:
        return redirect('dashboard_app:admin_dashboard')
    elif request.user.groups.filter(name='Marketing').exists():
        return redirect('forms_app:marketing_dashboard')
    elif request.user.groups.filter(name='Sales').exists():
        return redirect('forms_app:sales_dashboard')
    else:
        return render(request, 'dashboard_app/home.html')




@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    total_leads = Lead.objects.count()
    unassigned_leads = Lead.objects.filter(assigned_to__isnull=True).count()
    total_properties = Property.objects.count()
    total_forms = Form.objects.count()
    
    # Recent leads with proper select_related
    recent_leads = Lead.objects.all().select_related('form', 'assigned_to').order_by('-created_at')[:10]
    
    context = {
        'total_leads': total_leads,
        'unassigned_leads': unassigned_leads,
        'total_properties': total_properties,
        'total_forms': total_forms,
        'recent_leads': recent_leads,
    }
    
    return render(request, 'dashboard_app/admin_dashboard.html', context)




# Auth views
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_app:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)
            return redirect('dashboard_app:home')
        else:
            messages.error(request, 'Invalid credentials!')
    
    return render(request, 'dashboard_app/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('dashboard_app:login')



# dashboard_app/views.py ke end mein ADD KARO

@login_required
def manage_users(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'dashboard_app/manage_users.html', {'users': users})

@login_required
def create_user(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    from django.contrib.auth.models import Group
    from .forms import UserCreateForm
    
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            # Create user
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data.get('first_name', ''),
                last_name=form.cleaned_data.get('last_name', '')
            )
            
            # Assign role/group
            role = form.cleaned_data['role']
            if role == 'admin':
                user.is_staff = True
                user.is_superuser = True
                user.save()
            elif role == 'marketing':
                group, created = Group.objects.get_or_create(name='Marketing')
                user.groups.add(group)
            elif role == 'sales':
                group, created = Group.objects.get_or_create(name='Sales')
                user.groups.add(group)
            
            messages.success(request, f'User {user.username} created successfully!')
            return redirect('dashboard_app:manage_users')
    else:
        form = UserCreateForm()
    
    return render(request, 'dashboard_app/create_user.html', {'form': form})

@login_required
def delete_user(request, user_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied!')
        return redirect('dashboard_app:home')
    
    user = get_object_or_404(User, id=user_id)
    
    if user == request.user:
        messages.error(request, 'You cannot delete yourself!')
        return redirect('dashboard_app:manage_users')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully!')
        return redirect('dashboard_app:manage_users')
    
    return render(request, 'dashboard_app/delete_user.html', {'user_to_delete': user})