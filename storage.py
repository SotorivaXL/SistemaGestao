"""Persistência de dados do SGL em arquivos JSON."""

from __future__ import annotations

import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_PRODUTOS = BASE_DIR / "produtos.json"
ARQUIVO_MOVS = BASE_DIR / "movs.json"


def _carregar_lista(caminho):
    if not caminho.exists():
        return []

    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            return dados if isinstance(dados, list) else []
    except (json.JSONDecodeError, OSError):
        print(f"Aviso: não foi possível carregar {caminho.name}. A lista será iniciada vazia.")
        return []


def carregar_dados():
    """Carrega produtos e movimentações do disco."""
    produtos = _carregar_lista(ARQUIVO_PRODUTOS)
    movs = _carregar_lista(ARQUIVO_MOVS)
    return produtos, movs


def salvar_dados(produtos, movs):
    """Salva produtos e movimentações em JSON com indentação legível."""
    with ARQUIVO_PRODUTOS.open("w", encoding="utf-8") as arquivo_produtos:
        json.dump(produtos, arquivo_produtos, ensure_ascii=False, indent=2)

    with ARQUIVO_MOVS.open("w", encoding="utf-8") as arquivo_movs:
        json.dump(movs, arquivo_movs, ensure_ascii=False, indent=2)
