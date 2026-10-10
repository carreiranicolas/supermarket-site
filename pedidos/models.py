from django.db import models
from produtos.models import Produto
from contas.models import Usuario
from core.models import ModelBase

# Create your models here.


class Status(ModelBase):
    STATUS_CHOICES = [
        ("enviado", "Enviado"),
        ("recebido", "Recebido"),
        ("cancelado", "Cancelado")
    ]

    nome = models.CharField(max_length=20, choices=STATUS_CHOICES, default="enviado")

class Pedido(ModelBase):
    produtos = models.ManyToManyField(
        to=Produto,
        through="ItemPedido",
        related_name="pedidos"
    )

    usuario = models.ForeignKey(
        to=Usuario,
        on_delete=models.CASCADE,
        related_name="pedidos"
    )

    status = models.ForeignKey(
        to=Status,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )

    @property
    def preco_total(self):
        # Faço pedido = Pedido.objects.get(pk=1)
        # e a partir do que foi feito abaixo obtenho o preco_total do pedido

        return sum(item.subtotal for item in self.itens_pedido.all())



class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens_pedido')
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='itens_pedido')
    quantidade = models.PositiveIntegerField()
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return  self.preco_unitario * self.quantidade


class Pagamento(ModelBase):
    PAGAMENTO_CHOICES = [
        ("cartão", "Cartão"),
        ("boleto", "Boleto"),
        ("pix", "PIX")
    ]

    pedido = models.OneToOneField(
        to=Pedido,
        on_delete=models.PROTECT,
        related_name="pagamento",
    )
    
    forma = models.CharField(max_length=20, choices=PAGAMENTO_CHOICES, default="pix")

    valor = models.DecimalField(max_digits=10, decimal_places=2)
