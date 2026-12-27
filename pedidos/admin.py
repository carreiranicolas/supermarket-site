from django.contrib import admin
from .models import Status, Pedido, ItemPedido, Pagamento, FormaPagamento

# Register your models here.


#INLINES

class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 1


# MODELSADMIN

@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = [
        'nome'
    ]

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = [
        'usuario',
        'adicionado_em',
        'atualizado_em',
        'excluido',
        'status'

    ]

    inlines = [ItemPedidoInline]

@admin.register(FormaPagamento)
class FormaPagamentoAdmin(admin.ModelAdmin):
    list_display = [
        'nome',
        'adicionado_em',
        'atualizado_em',
        'excluido',
    ]

@admin.register(Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = [
        'pedido',
        'forma_pagamento',
        'valor'
    ]
