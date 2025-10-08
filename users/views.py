from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from django.views import View
from.forms import CustomUserRegistrationForm, CustomAuthenticationForm

class RegistrationView(View):
    template_name = 'registration/register.html'
    form_class = CustomUserRegistrationForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
        return render(request, self.template_name, {'form': form})

class LoginView(View):
    template_name = 'registration/login.html'
    form_class = CustomAuthenticationForm

    def get(self, request):
        form = self.form_class(request)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request=request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
        return render(request, self.template_name, {'form': form})

class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')
