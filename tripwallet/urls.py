"""URL Configuration for Trip Wallet."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as account_views

urlpatterns = [
    path('django-admin/', admin.site.urls),
    # Public
    path('', account_views.landing, name='landing'),
    path('accounts/', include('accounts.urls')),
    path('admin-panel/', include('admin_panel.urls')),
    path('coordinator/', include('coordinators.urls')),
    path('traveler/', include('travelers.urls')),
    path('trips/', include('trips.urls')),
    path('expenses/', include('expenses.urls')),
    path('settlements/', include('settlements.urls')),
    path('complaints/', include('complaints.urls')),
    path('feedback/', include('feedback.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('payments/', include('payments.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')

handler404 = 'accounts.views.handler404'
