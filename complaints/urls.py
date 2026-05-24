from django.urls import path
from . import views

urlpatterns = [
    path('my/', views.my_complaints, name='my_complaints'),
    path('admin/', views.admin_complaints, name='admin_complaints'),
    path('admin/<int:pk>/respond/', views.admin_complaint_respond, name='admin_complaint_respond'),
]
