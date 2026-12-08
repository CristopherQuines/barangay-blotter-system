from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Web App Routes
    path('', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='blotter/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('report/new/', views.create_report_view, name='create_report'),

    # API Routes for Tkinter
    path('api/login/', views.api_admin_login, name='api_admin_login'),
    path('api/reports/', views.api_get_reports, name='api_get_reports'),
    path('api/reports/<int:report_id>/update/', views.api_update_report, name='api_update_report'),
    path('api/residents/', views.api_get_residents, name='api_get_residents'),
    path('api/residents/<int:user_id>/verify/', views.api_verify_resident, name='api_verify_resident'),
    path('api/residents/<int:user_id>/reject/', views.api_reject_resident, name='api_reject_resident'),
]