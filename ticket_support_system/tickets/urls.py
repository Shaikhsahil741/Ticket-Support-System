from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_ticket, name='ticket_create'),
    path('list/', views.ticket_list, name='ticket_list'),
    path('<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/ticket/<int:ticket_id>/', views.admin_ticket_detail, name='admin_ticket_detail'),
    path('', views.home, name='home'), 

]
