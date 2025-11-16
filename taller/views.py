from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Project, Collaboration, Section, Character, SectionEdit, SectionAuthorship
from django.contrib.auth import get_user_model
import json
from difflib import SequenceMatcher

User = get_user_model()


@login_required
def project_list(request):
    """Lista de proyectos del usuario"""
    # Proyectos propios
    owned_projects = Project.objects.filter(owner=request.user)

    # Proyectos en los que colabora
    collaborative_projects = Project.objects.filter(collaborators=request.user).exclude(owner=request.user)

    context = {
        'owned_projects': owned_projects,
        'collaborative_projects': collaborative_projects,
    }
    return render(request, 'taller/projects.html', context)


@login_required
def create_project(request):
    """Crear un nuevo proyecto"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        genre = request.POST.get('genre', 'ficcion')
        is_public = request.POST.get('is_public') == 'on'

        if title and description:
            project = Project.objects.create(
                title=title,
                description=description,
                genre=genre,
                owner=request.user,
                is_public=is_public
            )
            messages.success(request, '¡Proyecto creado exitosamente!')
            return redirect('taller:detail', project_id=project.id)
        else:
            messages.error(request, 'Por favor completa todos los campos requeridos.')

    return render(request, 'taller/create_project.html')


@login_required
def project_detail(request, project_id):
    """Detalle de un proyecto"""
    project = get_object_or_404(Project, id=project_id)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para ver este proyecto.')
        return redirect('taller:projects')

    sections = project.sections.filter(parent=None).prefetch_related('subsections')
    characters = project.characters.all()
    collaborations = project.collaboration_set.all().select_related('user')

    context = {
        'project': project,
        'sections': sections,
        'characters': characters,
        'collaborations': collaborations,
    }
    return render(request, 'taller/detail.html', context)


@login_required
def edit_project(request, project_id):
    """Editar un proyecto"""
    project = get_object_or_404(Project, id=project_id, owner=request.user)

    if request.method == 'POST':
        project.title = request.POST.get('title', project.title)
        project.description = request.POST.get('description', project.description)
        project.genre = request.POST.get('genre', project.genre)
        project.is_public = request.POST.get('is_public') == 'on'
        project.save()

        messages.success(request, 'Proyecto actualizado exitosamente.')
        return redirect('taller:detail', project_id=project.id)

    return render(request, 'taller/edit_project.html', {'project': project})


@login_required
def delete_project(request, project_id):
    """Borrar un proyecto (solo el propietario)"""
    project = get_object_or_404(Project, id=project_id, owner=request.user)

    if request.method == 'POST':
        project_title = project.title
        project.delete()
        messages.success(request, f'El proyecto "{project_title}" ha sido eliminado exitosamente.')
        return redirect('taller:projects')

    return render(request, 'taller/delete_project.html', {'project': project})


@login_required
def create_section(request, project_id):
    """Crear una nueva sección"""
    project = get_object_or_404(Project, id=project_id)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para editar este proyecto.')
        return redirect('taller:projects')

    if request.method == 'POST':
        title = request.POST.get('title')
        section_type = request.POST.get('section_type', 'contenido')
        content = request.POST.get('content', '')
        parent_id = request.POST.get('parent')

        if title:
            section = Section.objects.create(
                project=project,
                title=title,
                section_type=section_type,
                content=content,
                parent_id=parent_id if parent_id else None
            )

            # Registrar la edición inicial
            if content:
                SectionEdit.objects.create(
                    section=section,
                    user=request.user,
                    content=content
                )

            messages.success(request, 'Sección creada exitosamente.')
            return redirect('taller:detail', project_id=project.id)
        else:
            messages.error(request, 'El título es requerido.')

    sections = project.sections.all()
    return render(request, 'taller/create_section.html', {'project': project, 'sections': sections})


@login_required
def section_detail(request, project_id, section_id):
    """Detalle de una sección (modo edición)"""
    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para ver este proyecto.')
        return redirect('taller:projects')

    # Obtener todos los colaboradores del proyecto (incluyendo el owner)
    all_collaborators = list(project.collaborators.all())
    if project.owner not in all_collaborators:
        all_collaborators.insert(0, project.owner)

    # Obtener ediciones recientes para mostrar autoría
    recent_edits = section.edits.select_related('user').all()[:10]

    context = {
        'project': project,
        'section': section,
        'mode': 'edit',
        'collaborators': all_collaborators,
        'recent_edits': recent_edits,
    }
    return render(request, 'taller/section_detail.html', context)


@login_required
def section_read(request, project_id, section_id):
    """Modo de lectura de una sección (sin edición)"""
    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para ver este proyecto.')
        return redirect('taller:projects')

    # Obtener todos los colaboradores del proyecto (incluyendo el owner)
    all_collaborators = list(project.collaborators.all())
    if project.owner not in all_collaborators:
        all_collaborators.insert(0, project.owner)

    # Obtener ediciones recientes para mostrar autoría
    recent_edits = section.edits.select_related('user').all()[:10]

    context = {
        'project': project,
        'section': section,
        'mode': 'read',
        'collaborators': all_collaborators,
        'recent_edits': recent_edits,
    }
    return render(request, 'taller/section_read.html', context)



@login_required
def edit_section(request, project_id, section_id):
    """Editar una sección"""
    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para editar este proyecto.')
        return redirect('taller:projects')

    if request.method == 'POST':
        old_content = section.content
        new_content = request.POST.get('content', section.content)

        section.title = request.POST.get('title', section.title)
        section.content = new_content
        section.section_type = request.POST.get('section_type', section.section_type)
        section.save()

        # Registrar la edición si el contenido cambió
        if old_content != new_content:
            SectionEdit.objects.create(
                section=section,
                user=request.user,
                content=new_content
            )

        messages.success(request, 'Sección actualizada exitosamente.')
        return redirect('taller:section_detail', project_id=project.id, section_id=section.id)

    return render(request, 'taller/edit_section.html', {'project': project, 'section': section})


@login_required
def section_authorship_data(request, project_id, section_id):
    """API endpoint para obtener datos de autoría de una sección"""
    from django.http import JsonResponse

    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        return JsonResponse({'error': 'No tienes permiso'}, status=403)

    # Obtener todas las ediciones de la sección
    edits = section.edits.select_related('user').order_by('edited_at')

    # Crear un mapa de autoría simple basado en las ediciones
    authorship_data = []

    for edit in edits:
        authorship_data.append({
            'user_id': edit.user.id,
            'username': edit.user.username,
            'timestamp': edit.edited_at.isoformat(),
            'content_length': len(edit.content)
        })

    # Obtener todos los colaboradores con sus colores asignados
    all_collaborators = list(project.collaborators.all())
    if project.owner not in all_collaborators:
        all_collaborators.insert(0, project.owner)

    # Asignar colores a cada colaborador
    colors = [
        '#7c3aed',  # Purple
        '#ec4899',  # Pink
        '#10b981',  # Green
        '#f59e0b',  # Orange
        '#3b82f6',  # Blue
        '#ef4444',  # Red
        '#8b5cf6',  # Violet
        '#14b8a6',  # Teal
        '#f97316',  # Orange-red
        '#06b6d4',  # Cyan
    ]

    collaborators_data = []
    for idx, collab in enumerate(all_collaborators):
        collaborators_data.append({
            'id': collab.id,
            'username': collab.username,
            'color': colors[idx % len(colors)]
        })

    return JsonResponse({
        'edits': authorship_data,
        'collaborators': collaborators_data,
        'current_content': section.content
    })


@login_required
def create_character(request, project_id):
    """Crear un nuevo personaje"""
    project = get_object_or_404(Project, id=project_id)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        messages.error(request, 'No tienes permiso para editar este proyecto.')
        return redirect('taller:projects')

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        role = request.POST.get('role', '')
        image = request.FILES.get('image')

        if name:
            Character.objects.create(
                project=project,
                name=name,
                description=description,
                role=role,
                image=image
            )
            messages.success(request, 'Personaje creado exitosamente.')
            return redirect('taller:detail', project_id=project.id)
        else:
            messages.error(request, 'El nombre es requerido.')

    return render(request, 'taller/create_character.html', {'project': project})


@login_required
def invite_collaborator(request, project_id):
    """Invitar colaborador a un proyecto"""
    from plaza.models import Follow

    project = get_object_or_404(Project, id=project_id, owner=request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        role = request.POST.get('role', 'escritor')

        try:
            user = User.objects.get(username=username)
            if user != request.user:
                # Verificar si ya es colaborador
                if user in project.collaborators.all():
                    messages.warning(request, f'{username} ya es colaborador de este proyecto.')
                else:
                    Collaboration.objects.get_or_create(
                        project=project,
                        user=user,
                        defaults={'role': role}
                    )
                    messages.success(request, f'{username} ha sido invitado al proyecto.')
            else:
                messages.error(request, 'No puedes invitarte a ti mismo.')
        except User.DoesNotExist:
            messages.error(request, 'Usuario no encontrado.')

        return redirect('taller:detail', project_id=project.id)

    # Obtener amigos (usuarios que sigue el usuario actual)
    following_ids = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
    friends = User.objects.filter(id__in=following_ids).exclude(
        id__in=project.collaborators.all().values_list('id', flat=True)
    ).order_by('username')

    context = {
        'project': project,
        'friends': friends,
    }
    return render(request, 'taller/invite.html', context)




@login_required
def save_section_with_authorship(request, project_id, section_id):
    """API endpoint para guardar contenido con información de autoría"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        return JsonResponse({'error': 'No tienes permiso'}, status=403)

    try:
        data = json.loads(request.body)
        content = data.get('content', '')
        delta = data.get('delta', None)  # Delta de Quill con información de autoría

        # Guardar contenido
        old_content = section.content
        section.content = content
        section.save()

        # Registrar la edición
        if old_content != content:
            SectionEdit.objects.create(
                section=section,
                user=request.user,
                content=content,
                delta=delta
            )

        # Guardar o actualizar datos de autoría
        if delta:
            authorship, created = SectionAuthorship.objects.get_or_create(section=section)
            authorship.authorship_data = delta
            authorship.save()

        return JsonResponse({
            'success': True,
            'message': 'Contenido guardado exitosamente'
        })

    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)


@login_required
def get_section_authorship(request, project_id, section_id):
    """API endpoint para obtener datos de autoría detallados"""
    project = get_object_or_404(Project, id=project_id)
    section = get_object_or_404(Section, id=section_id, project=project)

    # Verificar permisos
    if project.owner != request.user and request.user not in project.collaborators.all():
        return JsonResponse({'error': 'No tienes permiso'}, status=403)

    # Obtener datos de autoría
    try:
        authorship = SectionAuthorship.objects.get(section=section)
        authorship_data = authorship.authorship_data
    except SectionAuthorship.DoesNotExist:
        authorship_data = None

    # Obtener todos los colaboradores con sus colores asignados
    all_collaborators = list(project.collaborators.all())
    if project.owner not in all_collaborators:
        all_collaborators.insert(0, project.owner)

    # Asignar colores a cada colaborador
    colors = [
        '#7c3aed',  # Purple
        '#ec4899',  # Pink
        '#10b981',  # Green
        '#f59e0b',  # Orange
        '#3b82f6',  # Blue
        '#ef4444',  # Red
        '#8b5cf6',  # Violet
        '#14b8a6',  # Teal
        '#f97316',  # Orange-red
        '#06b6d4',  # Cyan
    ]

    collaborators_data = []
    for idx, collab in enumerate(all_collaborators):
        collaborators_data.append({
            'id': collab.id,
            'username': collab.username,
            'color': colors[idx % len(colors)]
        })

    return JsonResponse({
        'authorship': authorship_data,
        'collaborators': collaborators_data,
        'current_user_id': request.user.id
    })
