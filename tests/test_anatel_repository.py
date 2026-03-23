"""Testes unitários para infrastructure/anatel_repository.py usando CSV em memória."""

import io
import pytest
import pandas as pd
from unittest.mock import patch
from infrastructure.anatel_repository import AnatelRepository, _formatar_chave


# --- Testes de _formatar_chave ---

@pytest.mark.parametrize("entrada, esperado", [
    ("82912345678", 8291234),   # 11 dígitos normais
    ("8291234567",  8299123),   # 10 dígitos → insere 9 → 82991234567 → primeiros 7 = 8299123
    ("5582912345678", 8291234), # com DDI 55
    ("(82) 9 1234-5678", 8291234),  # formatado com máscara
    (None, None),
    (float("nan"), None),
    ("abc", None),
    ("123", None),              # curto demais
])
def test_formatar_chave(entrada, esperado):
    assert _formatar_chave(entrada) == esperado


# --- Testes de AnatelRepository ---

CSV_FAKE = """CHAVE,Nome da Prestadora
8291234,TELEFONICA BRASIL S.A.
8197777,TIM CELULAR S.A.
8133333,CLARO S.A.
"""


@pytest.fixture
def repo(tmp_path):
    csv_path = tmp_path / "referencia_operadoras.csv"
    csv_path.write_text(CSV_FAKE, encoding="utf-8")
    return AnatelRepository(str(csv_path))


def test_buscar_prestadora_encontrada(repo):
    resultado = repo.buscar_nome_prestadora("82912345678")
    assert resultado == "TELEFONICA BRASIL S.A."


def test_buscar_prestadora_nao_encontrada(repo):
    resultado = repo.buscar_nome_prestadora("99999999999")
    assert resultado is None


def test_buscar_prestadora_telefone_nulo(repo):
    assert repo.buscar_nome_prestadora(None) is None


def test_buscar_prestadora_telefone_invalido(repo):
    assert repo.buscar_nome_prestadora("abc") is None
