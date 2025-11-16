from django.urls import path
from . import views

app_name = 'taller'

urlpatterns = [
    path('', views.project_list, name='projects'),
    path('create/', views.create_project, name='create'),
    path('<int:project_id>/', views.project_detail, name='detail'),
    path('<int:project_id>/edit/', views.edit_project, name='edit'),
    path('<int:project_id>/delete/', views.delete_project, name='delete'),
    path('<int:project_id>/section/create/', views.create_section, name='create_section'),
    path('<int:project_id>/section/<int:section_id>/', views.section_detail, name='section_detail'),
    path('<int:project_id>/section/<int:section_id>/read/', views.section_read, name='section_read'),
    path('<int:project_id>/section/<int:section_id>/edit/', views.edit_section, name='edit_section'),
    path('<int:project_id>/section/<int:section_id>/authorship/', views.section_authorship_data, name='section_authorship'),
    path('<int:project_id>/section/<int:section_id>/save-authorship/', views.save_section_with_authorship, name='save_section_authorship'),
    path('<int:project_id>/section/<int:section_id>/get-authorship/', views.get_section_authorship, name='get_section_authorship'),
    path('<int:project_id>/character/create/', views.create_character, name='create_character'),
    path('<int:project_id>/invite/', views.invite_collaborator, name='invite'),
]

