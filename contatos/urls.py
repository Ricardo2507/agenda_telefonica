from django.urls import path
from . import views

app_name = 'contatos'

urlpatterns = [
    path('', views.index, name='index'),
    path('ajax/contatos/', views.lista_contatos_ajax, name='lista_contatos_ajax'),
    path('adicionar/', views.adicionar_contato, name='adicionar_contato'),
    path('editar/<int:pk>/', views.editar_contato, name='editar_contato'),
    path('excluir/<int:pk>/', views.excluir_contato, name='excluir_contato'),
    path('setor/adicionar/', views.adicionar_setor, name='adicionar_setor'),
]