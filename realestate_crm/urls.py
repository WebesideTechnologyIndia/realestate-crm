# realestate_crm/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard_app.urls')),
    path('forms/', include('forms_app.urls')),
    path('properties/', include('properties_app.urls')),
    path('meta/', include('meta_integration.urls')),
    # API URLs
    path('api/properties/', include('properties_app.api_urls')),
    path('api/', include('forms_app.api_urls')),  # YEH NAYA ADD KIYA
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)