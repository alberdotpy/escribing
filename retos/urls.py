from django.urls import path
from . import views

app_name = 'retos'

urlpatterns = [
    path('', views.challenge_list, name='list'),
    path('create/', views.create_challenge, name='create'),
    path('<int:challenge_id>/', views.challenge_detail, name='detail'),
    path('<int:challenge_id>/edit/', views.edit_challenge, name='edit'),
    path('<int:challenge_id>/submit/', views.submit_challenge, name='submit'),
    path('submission/<int:submission_id>/', views.submission_detail, name='submission_detail'),
    path('submission/<int:submission_id>/vote/', views.vote_submission, name='vote'),
]

