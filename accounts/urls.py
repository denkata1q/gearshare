from django.urls import path

from accounts.views import RegisterView, AppLoginView, AppLogoutView
urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', AppLoginView.as_view(), name='login'),
    path('logout/', AppLogoutView.as_view(), name='logout'),
]