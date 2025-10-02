from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.contrib.postgres.search import TrigramSimilarity
from .models import Contato, Setor
from .forms import ContatoForm, SetorForm
import unicodedata
from django.views.decorators.http import require_POST

def normalizar_texto(texto):
    """Remove acentos e converte para minúsculo"""
    if not texto:
        return ""
    # Normaliza e remove acentos
    texto_normalizado = unicodedata.normalize('NFD', texto.lower())
    return ''.join(c for c in texto_normalizado if unicodedata.category(c) != 'Mn')

def index(request):
    setores = Setor.objects.prefetch_related('contatos').all()
    return render(request, 'contatos/index.html', {'setores': setores})

def lista_contatos_ajax(request):
    try:
        print("=== AJAX REQUEST ===")
        print(f"Method: {request.method}")
        print(f"GET params: {request.GET}")
        
        contatos = Contato.objects.select_related('setor').all()
        
        # Filtro por setor
        setor_id = request.GET.get('setor')
        if setor_id:
            contatos = contatos.filter(setor_id=setor_id)
            print(f"Filtrado por setor: {setor_id}")
        
        # Busca
        search = request.GET.get('search[value]', '').strip()
        if search:
            q_objects = Q()
            q_objects |= Q(nome__icontains=search)
            q_objects |= Q(telefone__icontains=search)
            q_objects |= Q(email__icontains=search)
            q_objects |= Q(cargo__icontains=search)
            q_objects |= Q(setor__nome__icontains=search)
            contatos = contatos.filter(q_objects)
            print(f"Busca aplicada: {search}")
        
        # ORDENAÇÃO - Processar parâmetros do DataTables
        order_column = request.GET.get('order[0][column]')
        order_dir = request.GET.get('order[0][dir]', 'asc')
        
        # Mapear colunas para campos do modelo
        columns_map = {
            '0': 'nome',           # Nome
            '1': 'telefone',       # Telefone  
            '2': 'email',          # Email
            '3': 'cargo',          # Cargo
            '4': 'setor__nome',    # Setor
        }
        
        if order_column and order_column in columns_map:
            order_field = columns_map[order_column]
            if order_dir == 'desc':
                order_field = f'-{order_field}'
            contatos = contatos.order_by(order_field)
            print(f"Ordenação aplicada: {order_field}")
        else:
            # Ordenação padrão
            contatos = contatos.order_by('nome')
        
        # Paginação
        start = int(request.GET.get('start', 0))
        length = int(request.GET.get('length', 10))
        total = contatos.count()
        contatos_paginated = contatos[start:start + length]
        
        print(f"Total: {total}, Start: {start}, Length: {length}")
        
        data = []
        for contato in contatos_paginated:
            data.append({
                'nome': contato.nome,
                'telefone': contato.telefone,
                'email': contato.email or '-',
                'cargo': contato.cargo or '-',
                'setor': contato.setor.nome,
                'acoes': f'''
                    <button class="btn btn-sm btn-primary" onclick="editarContato({contato.id})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="excluirContato({contato.id}, '{contato.nome}')">
                        <i class="fas fa-trash"></i>
                    </button>
                '''
            })
        
        response_data = {
            'draw': int(request.GET.get('draw', 1)),
            'recordsTotal': Contato.objects.count(),
            'recordsFiltered': total,
            'data': data
        }
        
        print(f"Retornando: {len(data)} registros")
        print("=== END AJAX REQUEST ===")
        
        return JsonResponse(response_data)
        
    except Exception as e:
        print(f"ERRO na view: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'error': str(e),
            'draw': int(request.GET.get('draw', 1)),
            'recordsTotal': 0,
            'recordsFiltered': 0,
            'data': []
        })
    
def adicionar_contato(request):
    if request.method == 'POST':
        form = ContatoForm(request.POST)
        if form.is_valid():
            contato = form.save()
            return JsonResponse({
                'success': True, 
                'message': f'Contato {contato.nome} adicionado com sucesso!'
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
    else:
        form = ContatoForm()
        return render(request, 'contatos/modal_contato.html', {
            'form': form, 
            'titulo': 'Adicionar Contato',
            'action_url': '/adicionar/'
        })
def editar_contato(request, pk):
    contato = get_object_or_404(Contato, pk=pk)
    
    if request.method == 'POST':
        form = ContatoForm(request.POST, instance=contato)
        if form.is_valid():
            contato = form.save()
            return JsonResponse({
                'success': True, 
                'message': f'Contato {contato.nome} atualizado com sucesso!'
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
    else:
        form = ContatoForm(instance=contato)
        return render(request, 'contatos/modal_contato.html', {
            'form': form, 
            'titulo': 'Editar Contato',
            'action_url': f'/editar/{pk}/',
            'contato_id': pk
        })
    

@require_POST
def excluir_contato(request, pk):
    try:
        contato = get_object_or_404(Contato, pk=pk)
        nome = contato.nome
        contato.delete()
        return JsonResponse({
            'success': True, 
            'message': f'Contato {nome} excluído com sucesso!'
        })
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Erro ao excluir contato: {str(e)}'
        })

def adicionar_setor(request):
    if request.method == 'POST':
        form = SetorForm(request.POST)
        if form.is_valid():
            setor = form.save()
            return JsonResponse({
                'success': True, 
                'message': f'Setor {setor.nome} adicionado com sucesso!'
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            })
    else:
        form = SetorForm()
        return render(request, 'contatos/modal_setor.html', {
            'form': form, 
            'titulo': 'Adicionar Setor',
            'action_url': '/setor/adicionar/'
        })