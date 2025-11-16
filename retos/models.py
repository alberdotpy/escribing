from django.db import models
from django.conf import settings
from django.utils import timezone


class Category(models.Model):
    """Modelo para categorías de retos"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Nombre')
    description = models.TextField(blank=True, verbose_name='Descripción')
    color = models.CharField(
        max_length=7,
        default='#6366f1',
        verbose_name='Color',
        help_text='Color en formato hexadecimal (ej: #6366f1)'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    """Modelo para etiquetas de retos"""
    name = models.CharField(max_length=50, unique=True, verbose_name='Nombre')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')

    class Meta:
        verbose_name = 'Etiqueta'
        verbose_name_plural = 'Etiquetas'
        ordering = ['name']

    def __str__(self):
        return self.name


class Challenge(models.Model):
    """Modelo para retos de escritura"""
    DIFFICULTY_CHOICES = [
        ('facil', 'Fácil'),
        ('medio', 'Medio'),
        ('dificil', 'Difícil'),
    ]

    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    prompt = models.TextField(verbose_name='Consigna')
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        default='medio',
        verbose_name='Dificultad'
    )
    word_limit = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Límite de Palabras'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_challenges',
        verbose_name='Creado Por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    deadline = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha Límite'
    )
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    is_official = models.BooleanField(
        default=False,
        verbose_name='Reto Oficial',
        help_text='Los retos oficiales son creados por administradores de la plataforma'
    )
    categories = models.ManyToManyField(
        Category,
        related_name='challenges',
        blank=True,
        verbose_name='Categorías'
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='challenges',
        blank=True,
        verbose_name='Etiquetas'
    )

    class Meta:
        verbose_name = 'Reto'
        verbose_name_plural = 'Retos'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def total_submissions(self):
        return self.submissions.count()

    def is_expired(self):
        if self.deadline:
            return timezone.now() > self.deadline
        return False


class Submission(models.Model):
    """Modelo para participaciones en retos"""
    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='Reto'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='Autor'
    )
    title = models.CharField(max_length=200, verbose_name='Título')
    content = models.TextField(verbose_name='Contenido')
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Envío')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')
    votes = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='voted_submissions',
        blank=True,
        verbose_name='Votos'
    )

    class Meta:
        verbose_name = 'Participación'
        verbose_name_plural = 'Participaciones'
        ordering = ['-submitted_at']
        unique_together = ('challenge', 'author')

    def __str__(self):
        return f"{self.title} - {self.author.username}"

    def total_votes(self):
        return self.votes.count()


class SubmissionComment(models.Model):
    """Modelo para comentarios en participaciones"""
    submission = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Participación'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submission_comments',
        verbose_name='Autor'
    )
    content = models.TextField(verbose_name='Contenido')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')

    class Meta:
        verbose_name = 'Comentario'
        verbose_name_plural = 'Comentarios'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} en {self.submission.title}"
