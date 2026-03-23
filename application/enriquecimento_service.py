"""
EnriquecimentoService — orquestra domínio + infraestrutura.
Responsabilidades:
  - Ler e validar arquivos de entrada
  - Enriquecer dados (endereço + operadora)
  - Persistir mailings segmentados por UF/Enriquecimento/Operadora
  - Gerar base consolidada para BI
  - Emitir log de auditoria por arquivo processado
"""

import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import pandas as pd
import pandera.pandas as pa

from config.settings import Settings
from domain.operadora import classificar_operadora
from domain.schemas import schema_entrada
from infrastructure.anatel_repository import AnatelRepository

logger = logging.getLogger(__name__)

COLUNAS_MAILING = ["DOCUMENTO", "EMPRESA", "ENDEREÇO COMPLETO", "OFERTA MKT", "ESTRATEGIA", "TELEFONE1", "OPERADORA"]
COLUNAS_BI = ["STATUS OBRA", "UF", "CIDADE", "VL_FAT_PRESUMIDO", "CD_CNAE", "ESTRATEGIA", "ENRIQUECIMENTO", "OPERADORA", "FONTE_ARQUIVO"]


@dataclass
class ResultadoProcessamento:
    arquivo: str
    total_registros: int
    grupos_gerados: int
    erros: list[str] = field(default_factory=list)
    inicio: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def _limpar_nome_arquivo(nome: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(nome)).strip().replace(" ", "_")


def _resolver_operadora(row: pd.Series, repo: AnatelRepository) -> str:
    for col in ["TELEFONE1", "TELEFONE2", "TELEFONE3"]:
        if col not in row:
            continue
        nome = repo.buscar_nome_prestadora(row[col])
        if nome:
            return classificar_operadora(nome)
    return "NAO_IDENTIFICADA"


class EnriquecimentoService:
    def __init__(self, settings: Settings, repo: AnatelRepository) -> None:
        self._settings = settings
        self._repo = repo

    def processar_arquivo(self, arquivo: str) -> Optional[ResultadoProcessamento]:
        """Processa um único arquivo .xlsx. Retorna None se o arquivo for inválido."""
        caminho = os.path.join(self._settings.pasta_entrada, arquivo)
        resultado = ResultadoProcessamento(arquivo=arquivo, total_registros=0, grupos_gerados=0)

        try:
            df = pd.read_excel(caminho)
        except Exception as e:
            logger.error("[AUDITORIA] Falha ao ler '%s': %s", arquivo, e)
            resultado.erros.append(f"Leitura: {e}")
            return resultado

        df.columns = df.columns.str.strip().str.upper()

        try:
            schema_entrada.validate(df, lazy=True)
        except pa.errors.SchemaErrors as e:
            logger.error("[AUDITORIA] Schema inválido em '%s':\n%s", arquivo, e.failure_cases.to_string())
            resultado.erros.append(f"Schema: {e.failure_cases.to_string()}")
            return resultado

        resultado.total_registros = len(df)

        df["ENDEREÇO COMPLETO"] = (
            df["LOGRADOURO"].fillna("") + ", " +
            df["NUMERO"].fillna("").astype(str) + " - " +
            df["UF"]
        )
        df["OPERADORA"] = df.apply(lambda r: _resolver_operadora(r, self._repo), axis=1)

        grupos = df.groupby(["UF", "ENRIQUECIMENTO", "OPERADORA"])
        for (uf, enriquecimento, operadora), dados_grupo in grupos:
            uf_sigla = str(uf).strip().upper()
            pasta_uf = os.path.join(self._settings.pasta_saida, uf_sigla)
            os.makedirs(pasta_uf, exist_ok=True)

            nome_saida = f"{uf_sigla}_{_limpar_nome_arquivo(enriquecimento)}_{_limpar_nome_arquivo(operadora)}.xlsx"
            caminho_saida = os.path.join(pasta_uf, nome_saida[:100] + ".xlsx")

            try:
                dados_grupo[[c for c in COLUNAS_MAILING if c in dados_grupo.columns]].to_excel(caminho_saida, index=False)
                resultado.grupos_gerados += 1
                logger.info(
                    "[AUDITORIA] Mailing salvo | arquivo=%s uf=%s enriquecimento=%s operadora=%s registros=%d",
                    arquivo, uf_sigla, enriquecimento, operadora, len(dados_grupo),
                )
            except Exception as e:
                logger.error("[AUDITORIA] Falha ao salvar mailing '%s': %s", caminho_saida, e)
                resultado.erros.append(f"Escrita {caminho_saida}: {e}")

        return resultado

    def gerar_base_bi(self, frames: list[pd.DataFrame]) -> None:
        """Consolida todos os DataFrames e salva o CSV para BI."""
        if not frames:
            logger.warning("[AUDITORIA] Nenhum dado para gerar base BI.")
            return

        df_dash = pd.concat(frames, ignore_index=True)
        df_final = df_dash[[c for c in COLUNAS_BI if c in df_dash.columns]]
        caminho_bi = os.path.join(self._settings.pasta_saida, "base_dash_analytics.csv")

        df_final.to_csv(caminho_bi, index=False, sep=";", encoding="utf-8-sig")
        logger.info("[AUDITORIA] Base BI gerada | registros=%d caminho=%s", len(df_final), caminho_bi)

    def executar(self) -> list[ResultadoProcessamento]:
        """Ponto de entrada principal: processa todos os arquivos da pasta de entrada."""
        arquivos = [f for f in os.listdir(self._settings.pasta_entrada) if f.endswith(".xlsx")]
        if not arquivos:
            logger.warning("Nenhum arquivo .xlsx encontrado em: %s", self._settings.pasta_entrada)
            return []

        logger.info("[AUDITORIA] Início do processamento | total_arquivos=%d", len(arquivos))
        resultados: list[ResultadoProcessamento] = []
        frames_bi: list[pd.DataFrame] = []

        for arquivo in arquivos:
            resultado = self.processar_arquivo(arquivo)
            if resultado:
                resultados.append(resultado)
                # Recarrega o df enriquecido para o BI
                caminho = os.path.join(self._settings.pasta_entrada, arquivo)
                try:
                    df_bi = pd.read_excel(caminho)
                    df_bi.columns = df_bi.columns.str.strip().str.upper()
                    df_bi["OPERADORA"] = df_bi.apply(lambda r: _resolver_operadora(r, self._repo), axis=1)
                    df_bi["FONTE_ARQUIVO"] = arquivo
                    frames_bi.append(df_bi)
                except Exception:
                    pass

        self.gerar_base_bi(frames_bi)

        total_registros = sum(r.total_registros for r in resultados)
        total_erros = sum(len(r.erros) for r in resultados)
        logger.info(
            "[AUDITORIA] Processamento concluído | arquivos=%d registros=%d erros=%d",
            len(resultados), total_registros, total_erros,
        )
        return resultados
