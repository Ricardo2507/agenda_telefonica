from django import forms
from .models import Contato, Setor

class ContatoForm(forms.ModelForm):
    class Meta:
        model = Contato
        fields = ['nome', 'telefone', 'email', 'cargo', 'setor']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'telefone': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            'setor': forms.Select(attrs={'class': 'form-select', 'required': True}),
        }

class SetorForm(forms.ModelForm):
    class Meta:
        model = Setor
        fields = ['nome']
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control', 
                'required': True,
                'placeholder': 'Digite o nome do setor'
            }),
        }
    
    def clean_nome(self):
        nome = self.cleaned_data.get('nome')
        if nome:
            nome = nome.strip().title()  # Remove espaços e capitaliza
            # Verifica se já existe (exceto se estiver editando)
            if Setor.objects.filter(nome__iexact=nome).exclude(pk=self.instance.pk if self.instance else None).exists():
                raise forms.ValidationError('Já existe um setor com este nome.')
        return nome