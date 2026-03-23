"""
Testes de integração para EnriquecimentoService.
Usa tmp_path do pytest — sem dependência de arquivos reais.
"""

import os
import pytest
import pandas as pd
from unittest.mock import MagicMock
from config.settings import Settings
from application.enriquecimento_service import EnriquecimentoService


CSV_ANATEL = """CHAVE,Nome da Prestadora
8291234,TELEFONICA BRASIL S.A.
8197777,TIM CELULAR S.A.
"""

DF_ENTRADA = pd.DataFrame({
    "DOCUMENTO": ["12345678000100"],
    "EMPRESA": ["EMPRESA TESTE LTDA"],
    "LOGRADOURO": ["RUA DAS FLORES"],
    "NUMERO": ["100"],
    "UF": ["AL"],
    "CIDADE": ["MACEIO"],
    "ENRIQUECIMENTO": ["Cliente aprovado até R$ 1500.00"],
    "OFERTA MKT": ["OFERTA A"],
    "ESTRATEGIA": ["ATIVA"],
    "TELEFONE1": ["82912345678"],
    "VL_FAT_PRESUMIDO": [1500.0],
    "CD_CNAE": ["6110801"],
    "STATUS OBRA": ["LIBERADO"],
})


@pytest.fixture
def ambiente(tmp_path):
    """Monta estrutura de pastas e arquivos mínimos para o service."""
    entrada = tmp_path / "entrada"
    saida = tmp_path / "saida"
    referencia = tmp_path / "referencia"
    entrada.mkdir()
    saida.mkdir()
    referencia.mkdir()

    # Cria CSV da Anatel
    anatel_csv = referencia / "referencia_operadoras.csv"
    anatel_csv.write_text(CSV_ANATEL, encoding="utf-8")

    # Cria arquivo de entrada
    xlsx_path = entrada / "AL - banda larga - OK.xlsx"
    DF_ENTRADA.to_excel(xlsx_path, index=False)

    settings = Settings(
        base_dir=str(tmp_path),
        pasta_entrada=str(entrada),
        pasta_saida=str(saida),
        arquivo_anatel=str(anatel_csv),
        log_level="INFO",
    )
    return settings, str(anatel_csv)


def test_processar_arquivo_sucesso(ambiente):
    from infrastructure.anatel_repository import AnatelRepository
    settings, anatel_csv = ambiente
    repo = AnatelRepository(anatel_csv)
    service = EnriquecimentoService(settings=settings, repo=repo)

    resultado = service.processar_arquivo("AL - banda larga - OK.xlsx")

    assert resultado is not None
    assert resultado.total_registros == 1
    assert resultado.grupos_gerados == 1
    assert resultado.erros == []


def test_processar_arquivo_inexistente(ambiente):
    from infrastructure.anatel_repository import AnatelRepository
    settings, anatel_csv = ambiente
    repo = AnatelRepository(anatel_csv)
    service = EnriquecimentoService(settings=settings, repo=repo)

    resultado = service.processar_arquivo("nao_existe.xlsx")

    assert resultado is not None
    assert len(resultado.erros) > 0


def test_executar_gera_base_bi(ambiente):
    from infrastructure.anatel_repository import AnatelRepository
    settings, anatel_csv = ambiente
    repo = AnatelRepository(anatel_csv)
    service = EnriquecimentoService(settings=settings, repo=repo)

    service.executar()

    caminho_bi = os.path.join(settings.pasta_saida, "base_dash_analytics.csv")
    assert os.path.exists(caminho_bi)
    df_bi = pd.read_csv(caminho_bi, sep=";")
    assert len(df_bi) > 0


def test_gerar_base_bi_sem_dados(ambiente):
    from infrastructure.anatel_repository import AnatelRepository
    settings, anatel_csv = ambiente
    repo = AnatelRepository(anatel_csv)
    service = EnriquecimentoService(settings=settings, repo=repo)

    # Não deve lançar exceção
    service.gerar_base_bi([])
