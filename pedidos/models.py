from django.db import models
from produtos.models import Produto
from contas.models import Usuario
from core.models import ModelBase

# Create your models here.


class Status(ModelBase):

    nome = models.CharField(max_length=25)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Status'
        verbose_name_plural = 'Status'

    def __str__(self):
        return self.nome


class Pedido(ModelBase):
    produtos = models.ManyToManyField(
        to=Produto,
        through="ItemPedido",
        related_name="pedidos"
    )

    usuario = models.ForeignKey(
        to=Usuario,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )

    status = models.ForeignKey(
        to=Status,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )


    @property
    def preco_total(self):
        # Faço: pedido = Pedido.objects.get(pk=1)
        # e a partir do que foi feito abaixo obtenho o preco_total do pedido

        return sum(item.subtotal for item in self.itens_pedido.all())

    def __str__(self):
        return f'Pedido Nº{self.id} - {self.usuario}'

class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens_pedido')
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='itens_pedido')
    quantidade = models.PositiveIntegerField()
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['pedido', 'produto'],
                name='unico_produto_por_pedido'
            )
        ]

    @property
    def subtotal(self):
        return  self.preco_unitario * self.quantidade

    def __str__(self):
        return f'{self.pedido} - {self.produto} ({self.quantidade})'


class FormaPagamento(ModelBase):
    nome = models.CharField(max_length=25)


    class Meta:
        verbose_name = "Forma de Pagamento"
        verbose_name_plural = "Formas de Pagamento"

    def __str__(self):
        return f'{self.nome}'


class Pagamento(ModelBase):

    forma_pagamento = models.ForeignKey(
        to=FormaPagamento,
        on_delete=models.PROTECT,
        related_name='pagamentos'
    )

    pedido = models.OneToOneField(
        to=Pedido,
        on_delete=models.PROTECT,
        related_name="pagamento",
    )
    
    valor = models.DecimalField(max_digits=10, decimal_places=2)
