from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User # Fixes 'User' underline
from django.db import models # Fixes 'models' underline
from django.db.models import Count
from .models import Problem, Submission # Import your own models
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required


def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('problems_list')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            return redirect('problems_list')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})
@login_required
def problems_list(request):
    problems = Problem.objects.all()
    # Changed from 'problemslist.html' to 'problemlist.html'
    return render(request, 'problemlist.html', {'problems': problems})
@login_required
def problem_details(request, pk):
    problem = get_object_or_404(Problem, pk=pk)
    
    if request.method == 'POST':
        user_code = request.POST.get('code')
        # Simple comparison logic
        is_correct = user_code.strip() == problem.correct_code.strip()
        
        Submission.objects.create(
            user=request.user,
            problem=problem,
            user_code=user_code,
            is_correct=is_correct
        )
        return render(request, 'problemdetails.html', {'problem': problem, 'result': is_correct})

    return render(request, 'problemdetails.html', {'problem': problem})

@login_required
def leaderboard(request):
    # Get users and count how many unique problems they solved correctly
    users = User.objects.annotate(
        solved_count=Count('submission', filter=models.Q(submission__is_correct=True), distinct=True)
    ).order_by('-solved_count')
    
    return render(request, 'leaderboard.html', {'users': users})
def logout_view(request):
    auth_logout(request)
    return redirect('login')