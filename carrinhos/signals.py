from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

#Aqui estamos fazendo a implementação de um signal que será responsável pela criação 
# do carrinho quando o usuário fizer o login

from .models import Carrinho


# Receiver recebe um signal (nesse caso o signal builtin user_logged_in), que irá
# disparar a função mesclar_carrinho_da_sessao toda vez que um usuario loggar
@receiver(user_logged_in)
def mesclar_carrinho_da_sessao(sender, request, user, **kwargs):
    carrinho, _ = Carrinho.objects.get_or_create(usuario=user)

    dados_carrinho_sessao = request.session.get("carrinho", "")

    if dados_carrinho_sessao:
    
        carrinho.mesclar_sessao(dados_carrinho_sessao)

        request.session['carrinho'] = {}







