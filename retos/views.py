from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Challenge, Submission, SubmissionComment, Category, Tag


@login_required
def challenge_list(request):
    """Lista de retos de escritura"""
    # Base queryset
    base_challenges = Challenge.objects.filter(is_active=True).select_related('created_by').prefetch_related('categories', 'tags')

    # Filtrar por categoría si se especifica
    category_id = request.GET.get('category')
    if category_id:
        base_challenges = base_challenges.filter(categories__id=category_id)

    # Filtrar por tag si se especifica
    tag_id = request.GET.get('tag')
    if tag_id:
        base_challenges = base_challenges.filter(tags__id=tag_id)

    # Separar retos oficiales y de comunidad
    official_challenges = base_challenges.filter(is_official=True).order_by('-created_at')
    community_challenges = base_challenges.filter(is_official=False).order_by('-created_at')

    # Obtener todas las categorías y tags para el filtro
    all_categories = Category.objects.all()
    all_tags = Tag.objects.all()

    context = {
        'official_challenges': official_challenges,
        'community_challenges': community_challenges,
        'all_categories': all_categories,
        'all_tags': all_tags,
        'selected_category': category_id,
        'selected_tag': tag_id,
    }
    return render(request, 'retos/list.html', context)


@login_required
def create_challenge(request):
    """Crear un nuevo reto"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        prompt = request.POST.get('prompt')
        difficulty = request.POST.get('difficulty', 'medio')
        word_limit = request.POST.get('word_limit')
        category_ids = request.POST.getlist('categories')
        tags_input = request.POST.get('tags', '')

        if title and description and prompt:
            challenge = Challenge.objects.create(
                title=title,
                description=description,
                prompt=prompt,
                difficulty=difficulty,
                word_limit=int(word_limit) if word_limit else None,
                created_by=request.user
            )

            # Agregar categorías
            if category_ids:
                challenge.categories.set(category_ids)

            # Procesar y agregar tags
            if tags_input:
                tag_names = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                for tag_name in tag_names:
                    tag, created = Tag.objects.get_or_create(name=tag_name.lower())
                    challenge.tags.add(tag)

            messages.success(request, '¡Reto creado exitosamente!')
            return redirect('retos:list')
        else:
            messages.error(request, 'Por favor completa todos los campos requeridos.')

    # Obtener todas las categorías para el formulario
    categories = Category.objects.all()
    context = {
        'categories': categories,
    }
    return render(request, 'retos/create.html', context)


@login_required
def edit_challenge(request, challenge_id):
    """Editar un reto existente"""
    challenge = get_object_or_404(Challenge, id=challenge_id)

    # Verificar que el usuario sea el creador del reto
    if challenge.created_by != request.user:
        messages.error(request, 'No tienes permiso para editar este reto.')
        return redirect('retos:detail', challenge_id=challenge_id)

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        prompt = request.POST.get('prompt')
        difficulty = request.POST.get('difficulty', 'medio')
        word_limit = request.POST.get('word_limit')
        category_ids = request.POST.getlist('categories')
        tags_input = request.POST.get('tags', '')

        if title and description and prompt:
            challenge.title = title
            challenge.description = description
            challenge.prompt = prompt
            challenge.difficulty = difficulty
            challenge.word_limit = int(word_limit) if word_limit else None
            challenge.save()

            # Actualizar categorías
            if category_ids:
                challenge.categories.set(category_ids)
            else:
                challenge.categories.clear()

            # Actualizar tags
            challenge.tags.clear()
            if tags_input:
                tag_names = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                for tag_name in tag_names:
                    tag, created = Tag.objects.get_or_create(name=tag_name.lower())
                    challenge.tags.add(tag)

            messages.success(request, '¡Reto actualizado exitosamente!')
            return redirect('retos:detail', challenge_id=challenge_id)
        else:
            messages.error(request, 'Por favor completa todos los campos requeridos.')

    # Obtener todas las categorías para el formulario
    categories = Category.objects.all()

    # Preparar los tags como string separado por comas
    current_tags = ', '.join([tag.name for tag in challenge.tags.all()])

    context = {
        'challenge': challenge,
        'categories': categories,
        'current_tags': current_tags,
        'is_edit': True,
    }
    return render(request, 'retos/edit.html', context)


@login_required
def challenge_detail(request, challenge_id):
    """Detalle de un reto"""
    challenge = get_object_or_404(Challenge, id=challenge_id)
    submissions = challenge.submissions.all().select_related('author').prefetch_related('votes')

    # Verificar si el usuario ya participó
    user_submission = submissions.filter(author=request.user).first()

    context = {
        'challenge': challenge,
        'submissions': submissions,
        'user_submission': user_submission,
    }
    return render(request, 'retos/detail.html', context)


@login_required
def submit_challenge(request, challenge_id):
    """Enviar participación a un reto"""
    challenge = get_object_or_404(Challenge, id=challenge_id)

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            Submission.objects.update_or_create(
                challenge=challenge,
                author=request.user,
                defaults={'title': title, 'content': content}
            )
            messages.success(request, '¡Participación enviada exitosamente!')
            return redirect('retos:detail', challenge_id=challenge_id)
        else:
            messages.error(request, 'Por favor completa todos los campos.')

    return render(request, 'retos/submit.html', {'challenge': challenge})


@login_required
def submission_detail(request, submission_id):
    """Detalle de una participación"""
    submission = get_object_or_404(Submission, id=submission_id)
    comments = submission.comments.all().select_related('author')

    context = {
        'submission': submission,
        'comments': comments,
    }
    return render(request, 'retos/submission_detail.html', context)


@login_required
def vote_submission(request, submission_id):
    """Votar por una participación"""
    submission = get_object_or_404(Submission, id=submission_id)

    if request.user in submission.votes.all():
        submission.votes.remove(request.user)
        messages.info(request, 'Voto eliminado.')
    else:
        submission.votes.add(request.user)
        messages.success(request, '¡Voto registrado!')

    return redirect('retos:submission_detail', submission_id=submission_id)
