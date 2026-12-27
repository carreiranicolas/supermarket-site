from django.db import models
from core.models import ModelBase
from contas.models import Usuario
from produtos.models import Produto


# Create your models here.

class Carrinho(ModelBase):

    usuario = models.OneToOneField(
        to=Usuario,
        on_delete=models.CASCADE,
        related_name='carrinho'
    )

    produtos = models.ManyToManyField(
        to=Produto,
        through="ItemCarrinho",
        related_name='carrinhos'
    )

    # O método abaixo será responsável por pegar o carrinho
    # da sessão e mesclar com o do banco (a partir da criação de um novo ou pegando o existente)

    def mesclar_sessao(self, dados: dict):
        
        for id_item, qtd_item in dados.items():
            produto = Produto.objects.filter(pk=int(id_item), excluido=False).first()

            if produto:

                item_carrinho, criado= self.itens_carrinho.get_or_create(
                    produto=produto,
                    defaults={
                        "quantidade": int(qtd_item)
                    } 
                    # O defaults só é utilizado se não existe o item carrinho.
                    # Isso acontece porque se ele já encontrar um item carrinho,
                    # ele não redefine a quantidade, mas sim adiciona a quantidade posteriormente
                )

                if not criado:
                    item_carrinho.quantidade += int(qtd_item)
                    item_carrinho.save()

    def __str__(self):
        return f'Carrinho - {self.usuario}'  


class ItemCarrinho(models.Model):
    carrinho = models.ForeignKey(
        to=Carrinho,
        related_name='itens_carrinho',
        on_delete=models.CASCADE
    )

    produto = models.ForeignKey(
        Produto,
        related_name='itens_carrinho',
        on_delete=models.CASCADE
    )

    quantidade = models.PositiveIntegerField(default=1)

    # Não adicionamos preço aqui por conta da lógica:
    # se mudar o preço do produto, deve mudar no carrinho,
    # então obteremos esse valor na tabela de produtos mesmo

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['carrinho', 'produto'],
                name='unico_produto_por_carrinho'
            )
        ]

    @property
    def subtotal(self):
        return self.produto.preco_com_desconto() * self.quantidade

        # Isso vai melhorar bastante, porque depois, lá na frente, será só fazer:
        # carrinho = Carrinho.objects.get(pk=1)
        # sum(item.subtotal for item in carrinho.itens_carrinho.all())
    
    def __str__(self):
        return f'{self.carrinho} - {self.produto} ({self.quantidade})'