from django.db import models

# Create your models here.
# forms_app/models.py
from django.db import models
from django.contrib.auth.models import User
class LeadStage(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=20, default='secondary', choices=[
        ('primary', 'Blue'),
        ('secondary', 'Gray'),
        ('success', 'Green'),
        ('danger', 'Red'),
        ('warning', 'Yellow'),
        ('info', 'Cyan'),
        ('dark', 'Dark'),
    ])
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.name
    
    
class Form(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='forms')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class FormField(models.Model):
    FIELD_TYPES = [
        ('text', 'Text'),
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('textarea', 'Textarea'),
        ('number', 'Number'),
        ('date', 'Date'),
        ('select', 'Dropdown'),
    ]
    
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name='fields')
    label = models.CharField(max_length=200)
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES)
    is_required = models.BooleanField(default=False)
    options = models.TextField(blank=True, help_text="Comma separated values for dropdown")
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.form.title} - {self.label}"


# forms_app/models.py mein Lead model UPDATE karo

class Lead(models.Model):
    STAGE_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('site_visit', 'Site Visit'),
        ('negotiation', 'Negotiation'),
        ('closed', 'Closed'),
    ]
    
    form = models.ForeignKey(Form, on_delete=models.SET_NULL, null=True, blank=True)
    form_data = models.JSONField()
    # stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='new')
    stage = models.ForeignKey(LeadStage, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')

    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_leads')
    
    # YEH NAYA FIELD ADD KARO - Property Link
    interested_properties = models.ManyToManyField('properties_app.Property', blank=True, related_name='interested_leads')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Lead #{self.id} - {self.stage}"

class FollowUp(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='followups')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.TextField()
    next_followup_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Follow-up for Lead #{self.lead.id}"
    


# forms_app/models.py mein YEH NAYA MODEL ADD KARO

class LeadAssignment(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='assignments')
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lead_assignments')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assignments_made')
    assigned_at = models.DateTimeField(auto_now_add=True)
    assignment_type = models.CharField(max_length=20, choices=[
        ('manual', 'Manual'),
        ('auto', 'Auto Assignment'),
        ('bulk', 'Bulk Upload')
    ], default='manual')
    
    class Meta:
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"Lead #{self.lead.id} → {self.assigned_to.username}"
    


# forms_app/models.py mein YEH NAYA MODEL ADD KARO

