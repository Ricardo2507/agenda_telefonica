from django.contrib import admin
from .models import Setor, Contato

@admin.register(Setor)
class SetorAdmin(admin.ModelAdmin):
    list_display = ['nome', 'descricao', 'criado_em']
    search_fields = ['nome']
    list_filter = ['criado_em']

@admin.register(Contato)
class ContatoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'telefone', 'email', 'cargo', 'setor', 'criado_em']
    list_filter = ['setor', 'criado_em']
    search_fields = ['nome', 'telefone', 'email']
    list_per_page = 20