from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView,
    PasswordResetDoneView, PasswordResetConfirmView,
    PasswordResetCompleteView
)
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from .forms import (
    CustomUserCreationForm, CustomAuthenticationForm,
    CustomPasswordResetForm, CustomSetPasswordForm, UserProfileForm
)

User = get_user_model()


class CustomLoginView(LoginView):
    """Custom login view with remember me functionality"""
    form_class = CustomAuthenticationForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            # Session expires when browser closes
            self.request.session.set_expiry(0)
            self.request.session.modified = True
        else:
            # Session expires in 2 weeks
            self.request.session.set_expiry(1209600)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('accounts:profile')


class CustomRegisterView(CreateView):
    """Custom registration view"""
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            '¡Cuenta creada exitosamente! Ya puedes iniciar sesión.'
        )

        # Auto-login after registration if remember_me is checked
        remember_me = form.cleaned_data.get('remember_me')
        if remember_me:
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password1')
            user = authenticate(email=email, password=password)
            if user:
                login(self.request, user)
                return redirect('accounts:profile')

        return response

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('accounts:profile')
        return super().dispatch(request, *args, **kwargs)


class CustomLogoutView(LogoutView):
    """Custom logout view"""
    template_name = 'accounts/logout.html'


class CustomPasswordResetView(PasswordResetView):
    """Custom password reset view"""
    form_class = CustomPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Custom password reset done view"""
    template_name = 'accounts/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Custom password reset confirm view"""
    form_class = CustomSetPasswordForm
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Custom password reset complete view"""
    template_name = 'accounts/password_reset_complete.html'


@login_required
def profile_view(request):
    """User profile view with statistics"""
    from retos.models import Challenge, Submission
    from plaza.models import Follow
    from django.db.models import Count, Sum

    user = request.user

    # Retos creados por el usuario
    created_challenges = Challenge.objects.filter(created_by=user).prefetch_related('categories', 'tags').order_by('-created_at')

    # Participaciones del usuario
    user_submissions = Submission.objects.filter(author=user).select_related('challenge').prefetch_related('votes').order_by('-submitted_at')

    # Estadísticas de retos creados
    total_challenges_created = created_challenges.count()
    total_submissions_received = sum(challenge.total_submissions() for challenge in created_challenges)

    # Estadísticas de participaciones
    total_submissions = user_submissions.count()
    total_votes_received = sum(submission.total_votes() for submission in user_submissions)

    # Retos por dificultad
    challenges_by_difficulty = {
        'facil': created_challenges.filter(difficulty='facil').count(),
        'medio': created_challenges.filter(difficulty='medio').count(),
        'dificil': created_challenges.filter(difficulty='dificil').count(),
    }

    # Categorías más usadas en retos creados
    from collections import Counter
    categories_used = Counter()
    for challenge in created_challenges:
        for category in challenge.categories.all():
            categories_used[category.name] += 1
    top_categories = categories_used.most_common(5)

    # Estadísticas de amigos/seguimientos
    # Usuarios que sigo
    following = Follow.objects.filter(follower=user).select_related('following').order_by('-created_at')
    # Usuarios que me siguen
    followers = Follow.objects.filter(following=user).select_related('follower').order_by('-created_at')

    # Ordenamiento de amigos
    sort_by = request.GET.get('sort', 'recent')  # recent, username, city, oldest

    if sort_by == 'username':
        following = following.order_by('following__username')
    elif sort_by == 'city':
        following = following.order_by('following__city', 'following__username')
    elif sort_by == 'oldest':
        following = following.order_by('created_at')
    else:  # recent
        following = following.order_by('-created_at')

    context = {
        'user': user,
        'created_challenges': created_challenges[:10],  # Últimos 10
        'user_submissions': user_submissions[:10],  # Últimos 10
        'total_challenges_created': total_challenges_created,
        'total_submissions_received': total_submissions_received,
        'total_submissions': total_submissions,
        'total_votes_received': total_votes_received,
        'challenges_by_difficulty': challenges_by_difficulty,
        'top_categories': top_categories,
        'all_created_challenges': created_challenges,  # Para ver todos
        'all_user_submissions': user_submissions,  # Para ver todos
        'following': following,
        'followers': followers,
        'total_following': following.count(),
        'total_followers': followers.count(),
        'sort_by': sort_by,
    }

    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    """Edit user profile view"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Perfil actualizado exitosamente!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {
        'form': form
    })


def home_view(request):
    """Home page view"""
    return render(request, 'accounts/home.html')


@login_required
def unfollow_user(request, user_id):
    """Unfollow a user"""
    from plaza.models import Follow

    if request.method == 'POST':
        try:
            follow = Follow.objects.get(follower=request.user, following_id=user_id)
            follow.delete()
            messages.success(request, 'Has dejado de seguir a este usuario.')
        except Follow.DoesNotExist:
            messages.error(request, 'No sigues a este usuario.')

    return redirect('accounts:profile')
