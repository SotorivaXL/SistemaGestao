"""Funções utilitárias para entrada de dados e exibição em tabela."""

import unicodedata


def ler_int(msg, minimo=None, maximo=None):
    """Lê um inteiro com validação de faixa."""
    while True:
        try:
            valor = int(input(msg).strip())
            if minimo is not None and valor < minimo:
                print(f"Digite um valor maior ou igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"Digite um valor menor ou igual a {maximo}.")
                continue
            return valor
        except ValueError:
            print("Entrada inválida. Digite um número inteiro.")


def ler_float(msg, minimo=None, maximo=None):
    """Lê um número decimal aceitando ponto ou vírgula."""
    while True:
        try:
            texto = input(msg).strip().replace(",", ".")
            valor = float(texto)
            if minimo is not None and valor < minimo:
                print(f"Digite um valor maior ou igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"Digite um valor menor ou igual a {maximo}.")
                continue
            return valor
        except ValueError:
            print("Entrada inválida. Digite um número válido.")


def ler_texto(msg, obrigatorio=True):
    """Lê texto e, se necessário, exige conteúdo."""
    while True:
        texto = input(msg).strip()
        if texto or not obrigatorio:
            return texto
        print("Esse campo não pode ficar vazio.")


def confirmar(msg):
    """Lê uma confirmação simples S/N."""
    while True:
        resposta = input(msg).strip().lower()
        if resposta in ("s", "n"):
            return resposta == "s"
        print("Resposta inválida. Digite S para sim ou N para não.")


def formatar_moeda(valor):
    """Formata um valor decimal em estilo monetário simples."""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def montar_tabela(cabecalhos, linhas):
    """Gera uma tabela de texto com colunas alinhadas."""
    if not linhas:
        return ""

    larguras = [len(str(coluna)) for coluna in cabecalhos]
    for linha in linhas:
        for indice, valor in enumerate(linha):
            larguras[indice] = max(larguras[indice], len(str(valor)))

    topo = " | ".join(str(coluna).ljust(larguras[indice]) for indice, coluna in enumerate(cabecalhos))
    separador = "-+-".join("-" * largura for largura in larguras)
    corpo = [
        " | ".join(str(valor).ljust(larguras[indice]) for indice, valor in enumerate(linha))
        for linha in linhas
    ]
    return "\n".join([topo, separador, *corpo])


def pausar():
    """Pausa a execução até o usuário pressionar Enter."""
    input("\nPressione Enter para continuar...")


def normalizar_texto(texto):
    """Normaliza texto para comparações sem diferenciar acentos e caixa."""
    texto_normalizado = unicodedata.normalize("NFKD", texto.strip().lower())
    return "".join(caractere for caractere in texto_normalizado if not unicodedata.combining(caractere))
