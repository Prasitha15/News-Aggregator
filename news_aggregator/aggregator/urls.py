from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_page, name='login'),
    path('signup/', views.signup_page, name='signup'),
    path('login/', views.handle_login, name='handle_login'),
    path('logout/', views.handle_logout, name='logout'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('admin_dashboard/update/<int:article_id>/', views.update_article, name='update_article'),
    path('admin_dashboard/delete/<int:article_id>/', views.delete_article, name='delete_article'),
    path('post_article/', views.post_article, name='post_article'),
    path('verify_otp/', views.verify_otp, name='verify_otp'),
    path('article/<int:article_id>/', views.article_detail, name='article_detail'),

]