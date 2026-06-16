# SGL - Sistema de Gestão Local

Projeto em Python (console) para controle de estoque e movimentações, desenvolvido para o trabalho final da disciplina de Lógica e Desenvolvimento de Algoritmos.

## Como executar

1. Abra o terminal na pasta do projeto.
2. Execute:

```bash
python main.py
```

## Estrutura de arquivos

- `main.py`: menu principal e regras de negócio.
- `utils.py`: validações de entrada e funções de apoio.
- `storage.py`: carga e salvamento em JSON.
- `produtos.json`: base de produtos.
- `movs.json`: histórico de movimentações.
- `relatorio.txt`: arquivo gerado opcionalmente ao exportar relatórios.

## Funcionalidades implementadas

- Cadastro de produtos com ID automático.
- Listagem de produtos com filtro por categoria.
- Ordenação por nome na listagem de produtos.
- Busca parcial por nome e busca por ID.
- Registro de entrada e saída com bloqueio de estoque insuficiente.
- Relatório de movimentações com total de entradas e saídas.
- Relatório gerencial com estatísticas obrigatórias.
- Persistência em `produtos.json` e `movs.json`.
- Exportação de relatórios em `relatorio.txt`.

## Dados de demonstração

O projeto já acompanha:

- 5 produtos cadastrados.
- 8 movimentações registradas.

## Casos de teste sugeridos

1. Cadastro de produto
Entrada: opção `1`, informar nome, categoria, preço válido e estoque inicial válido.
Saída esperada: produto cadastrado com novo ID e salvo ao encerrar o programa.

2. Validação de preço
Entrada: ao cadastrar produto, digitar um preço negativo ou texto inválido.
Saída esperada: o sistema deve exibir mensagem de erro e pedir o valor novamente sem encerrar.

3. Busca parcial
Entrada: opção `3`, pesquisar por `arr` ou `cafe`.
Saída esperada: listar produtos com nome compatível, sem diferenciar maiúsculas e minúsculas.

4. Bloqueio de saída sem estoque
Entrada: opção `5`, escolher um produto e informar quantidade maior que o estoque disponível.
Saída esperada: o sistema deve bloquear a saída e pedir uma nova quantidade.

5. Relatório gerencial
Entrada: opção `7`.
Saída esperada: mostrar maior e menor estoque, valor total em estoque, produtos por categoria e top 3 por valor em estoque.
