from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='evaluations/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('evaluation/', views.take_evaluation, name='take_evaluation'),
    path('admin-report/', views.admin_report, name='admin_report'),
    path('manual-alert/<int:student_id>/', views.manual_alert, name='manual_alert'),
    path('evaluation-detail/<int:eval_id>/', views.evaluation_detail, name='evaluation_detail'),
]
