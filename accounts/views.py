from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import DetailView, UpdateView
from accounts.forms import ProfileEditForm

UserModel = get_user_model()
from accounts.forms import RegisterForm, LoginForm
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('home')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response=super().form_valid(form)
        login(self.request,self.object)
        messages.success(self.request,f'Welcome to GearShare, {self.object.username}!')
        return response

class AppLoginView(SuccessMessageMixin,LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True
    success_message = 'Welcome back, %(username)s!'

class AppLogoutView(LogoutView):
    pass

class ProfileDetailView(DetailView):
    model = UserModel
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile_user'
    slug_field = 'username'
    slug_url_kwarg = 'username'
    def get_queryset(self):
        return super().get_queryset().select_related('profile')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        items=self.object.items.all()
        context['items_count'] = items.count()
        context['available_items'] = items.filter(is_available=True)[:5]
        return context

class ProfileEditView(LoginRequiredMixin,SuccessMessageMixin, UpdateView):
    form_class = ProfileEditForm
    template_name = 'accounts/profile_edit.html'
    success_message = 'You have successfully edited your profile.'
    def get_object(self, queryset=None):
        return self.request.user.profile

    def get_success_url(self):
        return reverse('profile-detail', kwargs={'username': self.request.user.username})
