from django.contrib import admin
from .models import Carrinho, ItemCarrinho

# Register your models here.

#IN LINES

class ItemCarrinhoInline(admin.TabularInline):
    model = ItemCarrinho
    extra = 1


#MODELS ADMIN

@admin.register(Carrinho)
class CarrinhoAdmin(admin.ModelAdmin):
    list_display = [
        'usuario',
        'adicionado_em',
        'atualizado_em'
    ]

    inlines = [ItemCarrinhoInline]