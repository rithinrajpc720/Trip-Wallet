from django.urls import path
from . import views

urlpatterns = [
    path('my/', views.my_feedback, name='my_feedback'),
    path('admin/', views.admin_feedback, name='admin_feedback'),
]
