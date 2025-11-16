from django.contrib import admin
from .models import Project, Collaboration, Section, Character, SectionEdit, SectionAuthorship


class CollaborationInline(admin.TabularInline):
    model = Collaboration
    extra = 1


class SectionInline(admin.TabularInline):
    model = Section
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'genre', 'is_public', 'created_at', 'updated_at')
    list_filter = ('genre', 'is_public', 'created_at')
    search_fields = ('title', 'description', 'owner__username')
    date_hierarchy = 'created_at'
    inlines = [CollaborationInline, SectionInline]


@admin.register(Collaboration)
class CollaborationAdmin(admin.ModelAdmin):
    list_display = ('user', 'project', 'role', 'joined_at')
    list_filter = ('role', 'joined_at')
    search_fields = ('user__username', 'project__title')


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'section_type', 'order', 'parent', 'created_at')
    list_filter = ('section_type', 'created_at')
    search_fields = ('title', 'project__title')
    date_hierarchy = 'created_at'


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'role', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'project__title', 'role')
    date_hierarchy = 'created_at'


@admin.register(SectionEdit)
class SectionEditAdmin(admin.ModelAdmin):
    list_display = ('section', 'user', 'edited_at', 'content_preview')
    list_filter = ('edited_at', 'user')
    search_fields = ('section__title', 'user__username', 'content')
    date_hierarchy = 'edited_at'
    readonly_fields = ('edited_at',)

    def content_preview(self, obj):
        """Muestra un preview del contenido"""
        from django.utils.html import strip_tags
        text = strip_tags(obj.content)
        return text[:100] + '...' if len(text) > 100 else text
    content_preview.short_description = 'Vista Previa'


@admin.register(SectionAuthorship)
class SectionAuthorshipAdmin(admin.ModelAdmin):
    list_display = ('section', 'updated_at', 'num_authors')
    list_filter = ('updated_at',)
    search_fields = ('section__title',)
    date_hierarchy = 'updated_at'
    readonly_fields = ('updated_at',)

    def num_authors(self, obj):
        """Muestra el número de autores únicos"""
        if obj.authorship_data and 'ops' in obj.authorship_data:
            authors = set()
            for op in obj.authorship_data['ops']:
                if 'attributes' in op and 'author' in op['attributes']:
                    authors.add(op['attributes']['author'])
            return len(authors)
        return 0
    num_authors.short_description = 'Número de Autores'
