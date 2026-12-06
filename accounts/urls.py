from django.urls import path

from accounts.views import RegisterView, AppLoginView, AppLogoutView, ProfileEditView, ProfileDetailView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', AppLoginView.as_view(), name='login'),
    path('logout/', AppLogoutView.as_view(), name='logout'),
    path('profile/edit/', ProfileEditView.as_view(), name='profile-edit'),
    path('profile/<str:username>/', ProfileDetailView.as_view(), name='profile-detail'),
]