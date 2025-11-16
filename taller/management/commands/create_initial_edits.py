"""
Comando de gestión para crear ediciones iniciales para secciones existentes
que no tienen registros de edición.
"""
from django.core.management.base import BaseCommand
from taller.models import Section, SectionEdit


class Command(BaseCommand):
    help = 'Crea ediciones iniciales para secciones existentes sin historial de edición'

    def handle(self, *args, **options):
        sections_without_edits = Section.objects.filter(edits__isnull=True).distinct()
        
        created_count = 0
        for section in sections_without_edits:
            if section.content:  # Solo crear si hay contenido
                # Crear edición inicial atribuida al dueño del proyecto
                SectionEdit.objects.create(
                    section=section,
                    user=section.project.owner,
                    content=section.content
                )
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Creada edición inicial para: {section.title}'
                    )
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Proceso completado: {created_count} ediciones iniciales creadas'
            )
        )

