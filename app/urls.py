from django.urls import path
from . import views
from . import views_test

urlpatterns = [
    # Public URLs
    path('', views.home, name='home'),
    path('public_register/', views.public_register, name='public_register_with_slash'),
    path('home/', views.home, name='home'),
    path('public_login/', views.public_login, name='public_login'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('reset_password/', views.reset_password, name='reset_password'),
    path('public_logout/', views.public_logout, name='public_logout'),
    path('public_dashboard/', views.public_dashboard, name='public_dashboard'),
    
    # User URLs
    path('profile/', views.user_profile, name='user_profile'),
    path('send_query/', views.send_query, name='send_query'),
    path('manage_query/', views.manage_query, name='manage_query'),
    
    # Admin URLs
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin_profile/', views.admin_profile, name='admin_profile'),
    path('admin_users/', views.all_users, name='all_users'),
    path('admin_users/view/<int:user_id>/', views.view_user, name='view_user'),
    path('admin_users/update/<int:user_id>/', views.update_user, name='update_user'),
    path('admin_users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('admin_users/verify/<int:user_id>/', views.verify_user, name='verify_user'),
    path('admin_engineers/', views.all_engineers, name='all_engineers'),
    path('admin_engineers/view/<int:user_id>/', views.view_engineer, name='view_engineer'),
    path('admin_engineers/update/<int:user_id>/', views.update_engineer, name='update_engineer'),
    path('admin_engineers/delete/<int:user_id>/', views.delete_engineer, name='delete_engineer'),
    path('admin_engineers/verify/<int:user_id>/', views.verify_engineer, name='verify_engineer'),
    path('admin_reports/', views.reports, name='reports'),
    path('manage_complaints/', views.manage_complaints, name='manage_complaints'),
    
    # Engineer URLs
    path('engineer/dashboard/', views.engineer_dashboard, name='engineer_dashboard'),
    path('engineer/profile/', views.engineer_profile, name='engineer_profile'),
    path('engineer/tasks/', views.assigned_tasks, name='assigned_tasks'),
    path('engineer/update_status/<str:task_id>/', views.update_task_status, name='update_task_status'),
    path('engineer/update_availability/', views.update_availability, name='update_availability'),
    path('engineer/view_complaint_details/<str:complaint_id>/', views.view_complaint_details, name='view_complaint_details'),
    
    # Common URLs
    path('view_complaint/', views.view_complaint, name='view_complaint'),
    path('update/<str:pk>/<int:ids>/', views.update, name='update'),
    path('pending_complaint/', views.pending_complaint, name='pending_complaint'),
    path('feedback/', views.feedback, name='feedback'),
    path('verify/', views.verify, name='verify'),
    
    # Chat URLs
    path('user_chat/', views.user_chat, name='user_chat'),
    path('admin_chat/', views.admin_chat, name='admin_chat'),
    path('get_chat_messages/', views.get_chat_messages, name='get_chat_messages'),
    path('get_admin_chat_messages/', views.get_admin_chat_messages, name='get_admin_chat_messages'),
    
    # Test URL
    path('test/', views_test.test_view, name='test_view'),
]