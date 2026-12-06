from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from dashboard.views import LandingPageView

app_name = "accounts"

urlpatterns = [

    path('', LandingPageView.as_view(), name='landing_page'),

    path(
        'login/', auth_views.LoginView.as_view(
        template_name='accounts/login.html'
        ),
        name='login'
    ),

    path(
        'logout/', auth_views.LogoutView.as_view(
        template_name='accounts/logout.html'
        ),
        name='logout'
    ),
    path('signup/', views.signup, name='signup'),

    path('users/', views.view_users, name='view_users'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/<uuid:member_id>/edit/', views.edit_user, name='edit_user'),
    path('users/<uuid:member_id>/deactivate/', views.deactivate_user, name='deactivate_user'),
    path('users/<uuid:member_id>/delete/', views.delete_user, name='delete_user'),

]   

