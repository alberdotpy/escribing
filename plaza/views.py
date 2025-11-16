from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Post, Comment, Follow
from django.contrib.auth import get_user_model

User = get_user_model()


@login_required
def feed_view(request):
    """Vista del feed de la Plaza Central"""
    from retos.models import Challenge, Submission

    # Obtener usuarios que sigue el usuario actual
    following_users = Follow.objects.filter(follower=request.user).values_list('following', flat=True)

    # Filtro de tipo de contenido
    content_filter = request.GET.get('filter', 'all')

    # Búsqueda de usuarios
    search_query = request.GET.get('search', '').strip()
    search_results = []

    if search_query:
        search_results = User.objects.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        ).exclude(id=request.user.id)[:10]

    # Obtener posts del usuario y de quienes sigue
    posts = Post.objects.filter(
        Q(author=request.user) | Q(author__in=following_users)
    ).select_related('author').prefetch_related('likes', 'comments').order_by('-created_at')

    # Obtener retos recientes de usuarios seguidos
    recent_challenges = Challenge.objects.filter(
        Q(created_by=request.user) | Q(created_by__in=following_users)
    ).select_related('created_by').prefetch_related('categories', 'tags').order_by('-created_at')[:10]

    # Obtener participaciones recientes de usuarios seguidos
    recent_submissions = Submission.objects.filter(
        Q(author=request.user) | Q(author__in=following_users)
    ).select_related('author', 'challenge').prefetch_related('votes').order_by('-submitted_at')[:10]

    # Crear feed unificado con tipo de contenido
    feed_items = []

    if content_filter in ['all', 'posts']:
        for post in posts:
            feed_items.append({
                'type': 'post',
                'item': post,
                'timestamp': post.created_at,
            })

    if content_filter in ['all', 'retos']:
        for challenge in recent_challenges:
            feed_items.append({
                'type': 'challenge',
                'item': challenge,
                'timestamp': challenge.created_at,
            })

    if content_filter in ['all', 'participaciones']:
        for submission in recent_submissions:
            feed_items.append({
                'type': 'submission',
                'item': submission,
                'timestamp': submission.submitted_at,
            })

    # Ordenar feed por timestamp
    feed_items.sort(key=lambda x: x['timestamp'], reverse=True)

    # Sugerencias de usuarios para seguir
    suggested_users = User.objects.exclude(
        Q(id=request.user.id) | Q(id__in=following_users)
    )[:5]

    context = {
        'posts': posts,
        'feed_items': feed_items,
        'suggested_users': suggested_users,
        'content_filter': content_filter,
        'search_query': search_query,
        'search_results': search_results,
    }
    return render(request, 'plaza/feed.html', context)


@login_required
def create_post(request):
    """Crear una nueva publicación"""
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')

        if content:
            post = Post.objects.create(
                author=request.user,
                content=content,
                image=image
            )
            messages.success(request, '¡Publicación creada exitosamente!')
            return redirect('plaza:feed')
        else:
            messages.error(request, 'El contenido no puede estar vacío.')

    return redirect('plaza:feed')


@login_required
def like_post(request, post_id):
    """Dar o quitar me gusta a una publicación"""
    post = get_object_or_404(Post, id=post_id)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
        messages.info(request, 'Me gusta eliminado.')
    else:
        post.likes.add(request.user)
        messages.success(request, '¡Te gusta esta publicación!')

    return redirect('plaza:feed')


@login_required
def add_comment(request, post_id):
    """Agregar un comentario a una publicación"""
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST':
        content = request.POST.get('content')

        if content:
            Comment.objects.create(
                post=post,
                author=request.user,
                content=content
            )
            messages.success(request, 'Comentario agregado.')
        else:
            messages.error(request, 'El comentario no puede estar vacío.')

    return redirect('plaza:feed')


@login_required
def follow_user(request, user_id):
    """Seguir a un usuario"""
    user_to_follow = get_object_or_404(User, id=user_id)

    if user_to_follow != request.user:
        Follow.objects.get_or_create(
            follower=request.user,
            following=user_to_follow
        )
        messages.success(request, f'Ahora sigues a {user_to_follow.username}')

    return redirect('plaza:feed')


@login_required
def unfollow_user(request, user_id):
    """Dejar de seguir a un usuario"""
    user_to_unfollow = get_object_or_404(User, id=user_id)

    Follow.objects.filter(
        follower=request.user,
        following=user_to_unfollow
    ).delete()

    messages.info(request, f'Dejaste de seguir a {user_to_unfollow.username}')
    return redirect('plaza:feed')
