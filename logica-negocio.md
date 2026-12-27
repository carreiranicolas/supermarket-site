# Lógica de Negócio — Regras e Decisões de Arquitetura

## Carrinho de visitante (sessão)

O carrinho de usuário não logado é implementado via **sessão do Django** (sem persistir no banco enquanto o usuário está anônimo). Ele só vira um registro real (`Carrinho` / `ItemCarrinho`) no momento do login ou cadastro.

Isso é uma decisão de **implementação**, não de **modelagem**: o DER continua o mesmo, com `Carrinho` 1:1 obrigatório com `Usuário`.

## Estrutura do carrinho na sessão

```python
request.session['carrinho'] = {
    produto_id: quantidade,
    ...
}
```

Atenção: o Django serializa a sessão como JSON, então as **chaves do dicionário viram string**. Ao comparar com `Produto.id` (inteiro), é necessário converter (`int(produto_id)`), senão a comparação falha silenciosamente.

## Fluxo de merge no login

Usar o signal `user_logged_in` do Django, para desacoplar da view de login (funciona independente do método de autenticação usado, ex: login social no futuro).

Passos:
1. Ler o dicionário `carrinho` da sessão.
2. Para cada `produto_id` (convertido para `int`) e `quantidade`:
   - Buscar o `Produto` no banco com `excluido=False`. Se não existir mais ou estiver marcado como excluído, ignorar esse item.
   - Verificar se já existe `ItemCarrinho` para esse produto no carrinho do usuário.
     - Se existir: somar as quantidades.
     - Se não existir: criar novo `ItemCarrinho`.
3. Limpar o carrinho da sessão (`request.session['carrinho'] = {}`) — se não fizer isso, um login futuro soma o mesmo carrinho de novo.

O merge só controla o que **entra** no carrinho. Itens que já estavam em `ItemCarrinho` não são revalidados por ele (ver "Exclusão lógica").

## Exclusão lógica (`excluido`)

- Os models que herdam de `ModelBase` têm a flag `excluido`. Marcar `excluido=True` é só uma edição: a linha continua na tabela.
- `delete()` continua apagando o registro de verdade.
- Nenhuma consulta ignora os excluídos automaticamente: toda busca de produto para a loja precisa filtrar por `excluido=False`. Se esse filtro começar a se repetir, avaliar um manager customizado (ex: `Produto.ativos`).
- O campo `excluido_em` foi removido: usava `auto_now=True`, então era preenchido a cada `save()`, mesmo sem exclusão, e nada no projeto usava essa data.

**Produto excluído que já estava no carrinho:** o item continua em `ItemCarrinho`, porque o `on_delete=CASCADE` só age quando o produto é apagado de verdade. Isso deve ser tratado em dois momentos:

1. **Ao exibir o carrinho**: ocultar o item ou mostrá-lo como indisponível, fora do total (a definir).
2. **No checkout**: validar de novo antes de criar o `Pedido`. É a proteção definitiva, pois o produto pode ser excluído com a página do carrinho já aberta.

## Preço: Carrinho vs. Pedido

- **Carrinho**: não guarda preço. Reflete sempre o preço atual do produto, já com desconto (`Produto.preco_com_desconto()`) — se o preço mudar enquanto o item está no carrinho, o carrinho deve refletir o novo valor.
- **Pedido**: o preço é "congelado" no momento da compra, em `ItemPedido.preco_unitario`. Um pedido finalizado não pode mudar de valor se o produto mudar de preço depois.

## Checkout (resumo do fluxo)

1. Ler os itens de `ItemCarrinho` do usuário.
2. Validar cada item: produto não excluído e estoque suficiente, mesmo que já tenha sido verificado antes.
3. Criar um `Pedido` novo, com status inicial (ex: "pendente").
4. Para cada item: criar um `ItemPedido`, copiando produto, quantidade e o preço atual com desconto (`preco_com_desconto()`, não `preco`), que a partir daí fica fixo.
5. Esvaziar o `ItemCarrinho` do usuário — o `Carrinho` em si não é apagado, só fica vazio, pronto para o próximo ciclo.

## Configurações de sessão (settings.py)

```python
# COOKIES

SESSION_COOKIE_AGE = 60 * 60 * 24 * 2    # 2 dias, em segundos (padrão do Django: 2 semanas)
SESSION_SAVE_EVERY_REQUEST = True         # prazo é renovado a cada requisição (padrão: False)

# SESSION_EXPIRE_AT_BROWSER_CLOSE = True
# Deixado comentado de propósito: se ativado, o carrinho de visitante seria perdido
# sempre que a aba fosse fechada, mesmo dentro do prazo de SESSION_COOKIE_AGE.
```

- `SESSION_COOKIE_AGE`: prazo de expiração da sessão, sempre em segundos.
- `SESSION_SAVE_EVERY_REQUEST`: se `True`, o prazo é recalculado a cada requisição (sliding), em vez de fixo desde a criação.
- `SESSION_EXPIRE_AT_BROWSER_CLOSE`: mexe no cookie do navegador, não no prazo do servidor — faz a sessão morrer ao fechar a aba, independente do `SESSION_COOKIE_AGE`. Os dois não são opostos entre si: agem em pontos diferentes do ciclo de vida da sessão e podem ser combinados sem contradição.

## Decisões de modelagem

- Endereço de entrega = mesmo do cadastro do usuário (atributo do `Usuário`, não uma entidade separada).
- `Pagamento` = registro da transação específica de cada pedido (não um catálogo reaproveitável de formas de pagamento).
- `Status` = catálogo reaproveitável (tabela de consulta com os estados possíveis do pedido), por isso a cardinalidade (1,n) em relação a Pedido — diferente de `Pagamento`, que é exclusivo de cada pedido.
- `Pagamento` 1:1 com `Pedido` (`OneToOneField`): cada pedido tem no máximo um registro de pagamento. Trocar para `ForeignKey` se for preciso guardar várias tentativas ou dividir o valor entre formas de pagamento. Acessar `pedido.pagamento` sem pagamento registrado lança exceção.
- `FormaPagamento` = catálogo reaproveitável (ex: Pix, cartão), referenciado por `Pagamento`.
- Um produto aparece em uma única linha por carrinho e por pedido (`UniqueConstraint` em `ItemCarrinho` e `ItemPedido`); mais unidades aumentam `quantidade`. Rever em `ItemPedido` se surgir promoção com preços diferentes para o mesmo produto no mesmo pedido.
- Produto que já consta em um pedido não pode ser apagado do banco (`PROTECT` em `ItemPedido.produto`), para preservar o histórico de vendas.

## Pendências / próximos passos

- [ ] Prototipar leitura/escrita do carrinho em sessão (adicionar, remover, atualizar quantidade).
- [x] Implementar o merge no login via signal `user_logged_in`.
- [x] Tratar o caso de borda: produto removido/excluído durante navegação anônima (ignorado no merge).
- [ ] Filtrar produtos excluídos nas views da loja (listagem, busca, página do produto).
- [ ] Tratar, na exibição do carrinho, itens cujo produto foi excluído.
- [ ] Validar no checkout se os produtos não foram excluídos.
- [ ] Implementar validação de estoque ao adicionar/finalizar (fora do escopo do DER, mas necessário na lógica).
- [x] Adicionar os inlines de `ItemPedido` e `ItemCarrinho` no admin.
- [ ] Fluxo de checkout completo (Carrinho → Pedido → ItemPedido → Pagamento).
