"""SGL - Sistema de Gestão Local (Estoque e Movimentações)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from storage import BASE_DIR, carregar_dados, salvar_dados
from utils import (
    confirmar,
    formatar_moeda,
    ler_float,
    ler_int,
    ler_texto,
    montar_tabela,
    normalizar_texto,
    pausar,
)


def proximo_id(lista):
    """Retorna o próximo ID disponível com base na maior chave 'id'."""
    if not lista:
        return 1
    return max(item["id"] for item in lista) + 1


def buscar_produtos(produtos, texto):
    """Busca parcial por nome e, se numérico, também permite localizar por ID."""
    termo = normalizar_texto(texto)
    encontrados = [
        produto for produto in produtos if termo in normalizar_texto(produto["nome"])
    ]

    if texto.strip().isdigit():
        produto_id = int(texto.strip())
        for produto in produtos:
            if produto["id"] == produto_id and produto not in encontrados:
                encontrados.append(produto)

    return encontrados


def obter_produto_por_id(produtos, produto_id):
    for produto in produtos:
        if produto["id"] == produto_id:
            return produto
    return None


def gerar_tabela_produtos(produtos):
    linhas = []
    for produto in produtos:
        linhas.append(
            [
                produto["id"],
                produto["nome"],
                produto["categoria"],
                formatar_moeda(produto["preco"]),
                produto["estoque"],
                formatar_moeda(produto["estoque"] * produto["preco"]),
            ]
        )

    return montar_tabela(["ID", "Nome", "Categoria", "Preço", "Estoque", "Valor em Estoque"], linhas)


def cadastrar_produto(produtos):
    print("\n=== CADASTRAR PRODUTO ===")
    nome = ler_texto("Nome do produto: ")
    categoria = ler_texto("Categoria (ex.: Alimento, Limpeza, Outros): ")
    preco = ler_float("Preço: ", minimo=0)
    estoque = ler_int("Estoque inicial: ", minimo=0)

    produto = {
        "id": proximo_id(produtos),
        "nome": nome,
        "categoria": categoria.title(),
        "preco": preco,
        "estoque": estoque,
    }
    produtos.append(produto)

    print(f"Produto '{nome}' cadastrado com sucesso com ID {produto['id']}.")


def listar_produtos(produtos):
    print("\n=== LISTAR PRODUTOS ===")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    categoria_filtro = ler_texto("Filtrar por categoria (Enter para mostrar todas): ", obrigatorio=False)
    produtos_filtrados = produtos[:]

    if categoria_filtro:
        termo = normalizar_texto(categoria_filtro)
        produtos_filtrados = [
            produto for produto in produtos_filtrados if termo in normalizar_texto(produto["categoria"])
        ]

    if not produtos_filtrados:
        print("Nenhum produto encontrado para o filtro informado.")
        return

    if confirmar("Ordenar por nome? (S/N): "):
        produtos_filtrados.sort(key=lambda produto: produto["nome"].lower())

    print()
    tabela = gerar_tabela_produtos(produtos_filtrados)
    print(tabela)
    print(f"\nTotal de produtos exibidos: {len(produtos_filtrados)}")


def exibir_resumo_produtos(produtos):
    linhas = [[produto["id"], produto["nome"], produto["estoque"]] for produto in produtos]
    print(montar_tabela(["ID", "Nome", "Estoque"], linhas))


def registrar_mov(produtos, movs, tipo):
    tipo = tipo.upper()
    titulo = "ENTRADA" if tipo == "E" else "SAÍDA"
    print(f"\n=== REGISTRAR {titulo} ===")

    if not produtos:
        print("Cadastre ao menos um produto antes de registrar movimentações.")
        return

    print("\nProdutos disponíveis:")
    exibir_resumo_produtos(produtos)

    produto = None
    while produto is None:
        produto_id = ler_int("\nDigite o ID do produto: ", minimo=1)
        produto = obter_produto_por_id(produtos, produto_id)
        if produto is None:
            print("Produto não encontrado. Tente novamente.")

    quantidade = None
    while quantidade is None:
        tentativa = ler_int("Quantidade: ", minimo=1)
        if tipo == "S" and tentativa > produto["estoque"]:
            print(
                f"Estoque insuficiente. O produto possui {produto['estoque']} unidade(s) disponível(is)."
            )
            continue
        quantidade = tentativa

    data_mov = ler_texto(
        f"Data da movimentação (Enter para usar {date.today().isoformat()}): ", obrigatorio=False
    )
    observacao = ler_texto("Observação (opcional): ", obrigatorio=False)

    if not data_mov:
        data_mov = date.today().isoformat()

    movimentacao = {
        "id": proximo_id(movs),
        "produto_id": produto["id"],
        "tipo": tipo,
        "quantidade": quantidade,
        "data": data_mov,
        "observacao": observacao,
    }
    movs.append(movimentacao)

    if tipo == "E":
        produto["estoque"] += quantidade
    else:
        produto["estoque"] -= quantidade

    print(
        f"Movimentação registrada com sucesso. Estoque atual de '{produto['nome']}': {produto['estoque']}."
    )


def gerar_relatorio_movimentacoes(produtos, movs):
    if not movs:
        return "Nenhuma movimentação registrada."

    linhas = []
    total_entradas = 0
    total_saidas = 0

    for mov in movs:
        produto = obter_produto_por_id(produtos, mov["produto_id"])
        nome_produto = produto["nome"] if produto else "Produto não encontrado"
        linhas.append(
            [
                mov["id"],
                mov["data"],
                mov["tipo"],
                mov["produto_id"],
                nome_produto,
                mov["quantidade"],
                mov["observacao"] or "-",
            ]
        )

        if mov["tipo"] == "E":
            total_entradas += mov["quantidade"]
        else:
            total_saidas += mov["quantidade"]

    tabela = montar_tabela(
        ["ID", "Data", "Tipo", "Produto ID", "Nome do Produto", "Qtd.", "Observação"],
        linhas,
    )
    resumo = (
        f"\nTotal de entradas: {total_entradas}\n"
        f"Total de saídas: {total_saidas}\n"
        f"Saldo movimentado: {total_entradas - total_saidas}"
    )
    return f"{tabela}{resumo}"


def relatorio_movimentacoes(produtos, movs):
    print("\n=== RELATÓRIO DE MOVIMENTAÇÕES ===\n")
    conteudo = gerar_relatorio_movimentacoes(produtos, movs)
    print(conteudo)

    if movs and confirmar("\nExportar este relatório para relatorio.txt? (S/N): "):
        exportar_relatorio("Relatório de Movimentações", conteudo)


def relatorio_gerencial(produtos, movs):
    print("\n=== RELATÓRIO GERENCIAL ===\n")

    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    maior_estoque = max(produto["estoque"] for produto in produtos)
    menor_estoque = min(produto["estoque"] for produto in produtos)

    produtos_maior = [produto for produto in produtos if produto["estoque"] == maior_estoque]
    produtos_menor = [produto for produto in produtos if produto["estoque"] == menor_estoque]

    valor_total = sum(produto["estoque"] * produto["preco"] for produto in produtos)

    por_categoria = {}
    for produto in produtos:
        categoria = produto["categoria"]
        por_categoria[categoria] = por_categoria.get(categoria, 0) + 1

    top_3 = sorted(
        produtos,
        key=lambda produto: produto["estoque"] * produto["preco"],
        reverse=True,
    )[:3]

    linhas_top_3 = [
        [
            produto["id"],
            produto["nome"],
            produto["estoque"],
            formatar_moeda(produto["preco"]),
            formatar_moeda(produto["estoque"] * produto["preco"]),
        ]
        for produto in top_3
    ]

    total_entradas = sum(mov["quantidade"] for mov in movs if mov["tipo"] == "E")
    total_saidas = sum(mov["quantidade"] for mov in movs if mov["tipo"] == "S")

    linhas = [
        "Produtos com MAIOR estoque:",
        ", ".join(f"{produto['nome']} ({produto['estoque']})" for produto in produtos_maior),
        "",
        "Produtos com MENOR estoque:",
        ", ".join(f"{produto['nome']} ({produto['estoque']})" for produto in produtos_menor),
        "",
        f"Valor total do estoque: {formatar_moeda(valor_total)}",
        f"Total de movimentações: {len(movs)}",
        f"Total de entradas registradas: {total_entradas}",
        f"Total de saídas registradas: {total_saidas}",
        "",
        "Quantidade de produtos por categoria:",
    ]

    for categoria, quantidade in sorted(por_categoria.items()):
        linhas.append(f"- {categoria}: {quantidade}")

    linhas.append("")
    linhas.append("Top 3 produtos com maior valor em estoque:")
    linhas.append(montar_tabela(["ID", "Nome", "Estoque", "Preço", "Valor"], linhas_top_3))

    conteudo = "\n".join(linhas)
    print(conteudo)

    if confirmar("\nExportar este relatório para relatorio.txt? (S/N): "):
        exportar_relatorio("Relatório Gerencial", conteudo)


def exportar_relatorio(titulo, conteudo):
    caminho = Path(BASE_DIR) / "relatorio.txt"
    with caminho.open("w", encoding="utf-8") as arquivo:
        arquivo.write(f"{titulo}\n")
        arquivo.write("=" * len(titulo))
        arquivo.write("\n\n")
        arquivo.write(conteudo)
        arquivo.write("\n")

    print(f"Relatório exportado com sucesso para: {caminho}")


def buscar_produto_no_menu(produtos):
    print("\n=== BUSCAR PRODUTO ===")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    texto = ler_texto("Digite parte do nome ou um ID: ")
    encontrados = buscar_produtos(produtos, texto)

    if not encontrados:
        print("Nenhum produto encontrado.")
        return

    print()
    print(gerar_tabela_produtos(encontrados))


def mostrar_menu():
    print("\n" + "=" * 60)
    print("SGL - SISTEMA DE GESTÃO LOCAL")
    print("=" * 60)
    print("1. Cadastrar produto")
    print("2. Listar produtos")
    print("3. Buscar produto por nome")
    print("4. Registrar ENTRADA de estoque")
    print("5. Registrar SAÍDA de estoque")
    print("6. Relatório de movimentações")
    print("7. Relatório gerencial")
    print("8. Salvar e sair")


def executar_menu(produtos, movs):
    while True:
        mostrar_menu()
        opcao = ler_int("Escolha uma opção (1 a 8): ", minimo=1, maximo=8)

        if opcao == 1:
            cadastrar_produto(produtos)
            pausar()
        elif opcao == 2:
            listar_produtos(produtos)
            pausar()
        elif opcao == 3:
            buscar_produto_no_menu(produtos)
            pausar()
        elif opcao == 4:
            registrar_mov(produtos, movs, "E")
            pausar()
        elif opcao == 5:
            registrar_mov(produtos, movs, "S")
            pausar()
        elif opcao == 6:
            relatorio_movimentacoes(produtos, movs)
            pausar()
        elif opcao == 7:
            relatorio_gerencial(produtos, movs)
            pausar()
        else:
            salvar_dados(produtos, movs)
            print("Dados salvos com sucesso. Encerrando o sistema.")
            break


def main():
    produtos, movs = carregar_dados()
    try:
        executar_menu(produtos, movs)
    except KeyboardInterrupt:
        print("\n\nInterrupção detectada. Salvando dados antes de sair...")
        salvar_dados(produtos, movs)
        print("Dados salvos com sucesso. Programa encerrado.")


if __name__ == "__main__":
    main()
