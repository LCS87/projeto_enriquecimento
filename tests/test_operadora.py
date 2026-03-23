"""Testes unitários para domain/operadora.py — sem I/O, sem pandas."""

import pytest
from domain.operadora import classificar_operadora


@pytest.mark.parametrize("nome, esperado", [
    ("TELEFONICA BRASIL S.A.", "VIVO"),
    ("VIVO S.A.", "VIVO"),
    ("TIM CELULAR S.A.", "TIM"),
    ("CLARO S.A.", "CLARO"),
    ("EMBRATEL S.A.", "CLARO"),
    ("OI MOVEL S.A.", "OI"),
    ("ALGAR TELECOM S.A.", "ALGAR"),
    ("NEXTEL TELECOMUNICACOES", "OUTRAS"),
    ("SERCOMTEL S.A.", "OUTRAS"),
    ("", "OUTRAS"),
    (None, "OUTRAS"),
])
def test_classificar_operadora(nome, esperado):
    assert classificar_operadora(nome) == esperado
