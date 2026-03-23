"""Testes da CLI usando typer.testing.CliRunner."""

import os
import pandas as pd
import pytest
from typer.testing import CliRunner
from cli import app

runner = CliRunner()

CSV_ANATEL = """CHAVE,Nome da Prestadora
8291234,TELEFONICA BRASIL S.A.
"""

DF_ENTRADA = pd.DataFrame({
    "DOCUMENTO": ["12345678000100"],
    "EMPRESA": ["EMPRESA TESTE LTDA"],
    "LOGRADOURO": ["RUA DAS FLORES"],
    "NUMERO": ["100"],
    "UF": ["AL"],
    "CIDADE": ["MACEIO"],
    "ENRIQUECIMENTO": ["Cliente aprovado"],
    "OFERTA MKT": ["OFERTA A"],
    "ESTRATEGIA": ["ATIVA"],
    "TELEFONE1": ["82912345678"],
    "VL_FAT_PRESUMIDO": [1500.0],
    "CD_CNAE": ["6110801"],
    "STATUS OBRA": ["LIBERADO"],
})


@pytest.fixture
def env_completo(tmp_path, monkeypatch):
    entrada = tmp_path / "entrada"
    saida = tmp_path / "saida"
    referencia = tmp_path / "referencia"
    entrada.mkdir(); saida.mkdir(); referencia.mkdir()

    anatel_csv = referencia / "referencia_operadoras.csv"
    anatel_csv.write_text(CSV_ANATEL, encoding="utf-8")

    xlsx = entrada / "AL - banda larga - OK.xlsx"
    DF_ENTRADA.to_excel(xlsx, index=False)

    monkeypatch.setenv("BASE_DIR", str(tmp_path))
    return tmp_path


def test_cli_processar_sucesso(env_completo):
    result = runner.invoke(app, ["processar"])
    assert result.exit_code == 0
    assert "Processados" in result.output


def test_cli_processar_sem_anatel(tmp_path, monkeypatch):
    monkeypatch.setenv("BASE_DIR", str(tmp_path))
    (tmp_path / "entrada").mkdir()
    (tmp_path / "saida").mkdir()

    result = runner.invoke(app, ["processar"])
    assert result.exit_code != 0
    assert "Anatel" in result.output or "anatel" in result.output.lower()


def test_cli_gerar_anatel(tmp_path, monkeypatch):
    referencia = tmp_path / "referencia"
    referencia.mkdir()
    (tmp_path / "entrada").mkdir()
    (tmp_path / "saida").mkdir()

    # Cria um .txt fake no formato Anatel
    txt = referencia / "SMP_20260207_GERAL.txt"
    txt.write_text(
        "# Código Nacional;Prefixo;Nome da Prestadora\n82;9123456;TELEFONICA BRASIL S.A.\n",
        encoding="iso-8859-1",
    )
    monkeypatch.setenv("BASE_DIR", str(tmp_path))

    result = runner.invoke(app, ["gerar-anatel"])
    assert result.exit_code == 0
    assert "prefixos" in result.output
