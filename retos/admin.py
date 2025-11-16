from django.contrib import admin
from .models import Challenge, Submission, SubmissionComment, Category, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'created_at')
    search_fields = ('name', 'description')
    date_hierarchy = 'created_at'


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)
    date_hierarchy = 'created_at'


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'difficulty', 'created_by', 'is_official', 'created_at', 'deadline', 'is_active', 'total_submissions')
    list_filter = ('difficulty', 'is_active', 'is_official', 'created_at', 'categories')
    search_fields = ('title', 'description', 'created_by__username')
    filter_horizontal = ('categories', 'tags')
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Información Básica', {
            'fields': ('title', 'description', 'prompt', 'difficulty', 'word_limit')
        }),
        ('Configuración', {
            'fields': ('is_official', 'is_active', 'deadline')
        }),
        ('Clasificación', {
            'fields': ('categories', 'tags')
        }),
        ('Metadatos', {
            'fields': ('created_by',)
        }),
    )


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'challenge', 'submitted_at', 'total_votes')
    list_filter = ('submitted_at', 'challenge')
    search_fields = ('title', 'author__username', 'content')
    date_hierarchy = 'submitted_at'


@admin.register(SubmissionComment)
class SubmissionCommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'submission', 'content_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('author__username', 'content')
    date_hierarchy = 'created_at'

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Contenido'
