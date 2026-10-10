from django.contrib import admin
from .models import Status, Pedido, Pagamento, FormaPagamento

# Register your models here.


#INLINES

#TODO: Montar inline de ItemPedidos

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
        'excluido_em',
        'status'

    ]

@admin.register(FormaPagamento)
class FormaPagamentoAdmin(admin.ModelAdmin):
    list_display = [
        'nome',
        'adicionado_em',
        'atualizado_em',
        'excluido',
        'excluido_em'
    ]

@admin.register(Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = [
        'pedido',
        'forma_pagamento',
        'valor'
    ]
