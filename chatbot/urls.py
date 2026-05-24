from django.urls import path
from . import views

urlpatterns = [
    path('', views.chatbot_view, name='chatbot'),
    path('send/', views.chatbot_send, name='chatbot_send'),
    path('new/', views.chatbot_new, name='chatbot_new'),
    path('delete/<int:session_id>/', views.chatbot_delete, name='chatbot_delete'),
]
