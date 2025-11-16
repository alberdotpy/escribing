from django.db import models
from django.conf import settings
from django.utils import timezone


class Project(models.Model):
    """Modelo para proyectos de escritura colaborativos"""
    GENRE_CHOICES = [
        ('ficcion', 'Ficción'),
        ('no_ficcion', 'No Ficción'),
        ('poesia', 'Poesía'),
        ('teatro', 'Teatro'),
        ('guion', 'Guión'),
        ('otro', 'Otro'),
    ]

    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    genre = models.CharField(
        max_length=20,
        choices=GENRE_CHOICES,
        default='ficcion',
        verbose_name='Género'
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_projects',
        verbose_name='Propietario'
    )
    collaborators = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='Collaboration',
        related_name='collaborative_projects',
        verbose_name='Colaboradores'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')
    is_public = models.BooleanField(default=False, verbose_name='Público')

    class Meta:
        verbose_name = 'Proyecto'
        verbose_name_plural = 'Proyectos'
        ordering = ['-updated_at']

    def __str__(self):
        return self.title


class Collaboration(models.Model):
    """Modelo para colaboradores en proyectos"""
    ROLE_CHOICES = [
        ('editor', 'Editor'),
        ('escritor', 'Escritor'),
        ('revisor', 'Revisor'),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        verbose_name='Proyecto'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Usuario'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='escritor',
        verbose_name='Rol'
    )
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Unión')

    class Meta:
        verbose_name = 'Colaboración'
        verbose_name_plural = 'Colaboraciones'
        unique_together = ('project', 'user')

    def __str__(self):
        return f"{self.user.username} - {self.project.title} ({self.role})"


class Section(models.Model):
    """Modelo para secciones de un proyecto"""
    SECTION_TYPE_CHOICES = [
        ('contenido', 'Contenido'),
        ('personajes', 'Personajes'),
        ('mapas', 'Mapas'),
        ('notas', 'Notas'),
        ('cronologia', 'Cronología'),
        ('otro', 'Otro'),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='sections',
        verbose_name='Proyecto'
    )
    title = models.CharField(max_length=200, verbose_name='Título')
    section_type = models.CharField(
        max_length=20,
        choices=SECTION_TYPE_CHOICES,
        default='contenido',
        verbose_name='Tipo de Sección'
    )
    content = models.TextField(blank=True, verbose_name='Contenido')
    order = models.IntegerField(default=0, verbose_name='Orden')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subsections',
        verbose_name='Sección Padre'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')

    class Meta:
        verbose_name = 'Sección'
        verbose_name_plural = 'Secciones'
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.project.title} - {self.title}"


class SectionEdit(models.Model):
    """Modelo para rastrear ediciones en secciones (para mostrar autoría)"""
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='edits',
        verbose_name='Sección'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Usuario'
    )
    content = models.TextField(verbose_name='Contenido')
    delta = models.JSONField(null=True, blank=True, verbose_name='Delta de Cambios')  # Nuevo campo para guardar deltas de Quill
    edited_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Edición')

    class Meta:
        verbose_name = 'Edición de Sección'
        verbose_name_plural = 'Ediciones de Sección'
        ordering = ['-edited_at']

    def __str__(self):
        return f"{self.section.title} - {self.user.username} - {self.edited_at.strftime('%Y-%m-%d %H:%M')}"


class SectionAuthorship(models.Model):
    """Modelo para guardar la autoría del contenido a nivel de fragmento"""
    section = models.OneToOneField(
        Section,
        on_delete=models.CASCADE,
        related_name='authorship',
        verbose_name='Sección'
    )
    authorship_data = models.JSONField(
        default=dict,
        verbose_name='Datos de Autoría',
        help_text='Mapa de índices de caracteres a IDs de usuario'
    )
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')

    class Meta:
        verbose_name = 'Autoría de Sección'
        verbose_name_plural = 'Autorías de Sección'

    def __str__(self):
        return f"Autoría: {self.section.title}"


class Character(models.Model):
    """Modelo para personajes en un proyecto"""
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='characters',
        verbose_name='Proyecto'
    )
    name = models.CharField(max_length=200, verbose_name='Nombre')
    description = models.TextField(blank=True, verbose_name='Descripción')
    role = models.CharField(max_length=100, blank=True, verbose_name='Rol')
    image = models.ImageField(
        upload_to='characters/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name='Imagen'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')

    class Meta:
        verbose_name = 'Personaje'
        verbose_name_plural = 'Personajes'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.project.title})"
