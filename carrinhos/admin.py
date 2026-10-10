from django.contrib import admin
from .models import Carrinho

# Register your models here.

#IN LINES

#TODO: Montar inline de ItemCarrinho


#MODELS ADMIN

@admin.register(Carrinho)
class CarrinhoAdmin(admin.ModelAdmin):
    list_display = [
        'usuario',
        'adicionado_em',
        'atualizado_em'
    ]