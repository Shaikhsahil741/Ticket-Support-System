from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import logout
from .forms import SignUpForm

def register_user(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # By default keep new users as non-staff (regular users).
            user.is_staff = False
            user.save()
            messages.success(request, "Registration successful. Please log in.")
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'users/register.html', {'form': form})

def logout_user(request):
    logout(request)
    return redirect('login')
