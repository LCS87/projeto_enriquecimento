"""
Repositório responsável pelo acesso à base de prefixos da Anatel.
Isola toda a lógica de I/O e lookup do domínio de negócio.
"""

import logging
import re
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


def _formatar_chave(tel: object) -> Optional[int]:
    """Normaliza um número de telefone para a chave DDD+Prefixo (7 dígitos) como int."""
    if pd.isna(tel):
        return None
    num = re.sub(r"\D", "", str(tel))
    if len(num) == 10:
        num = num[:2] + "9" + num[2:]
    if num.startswith("55") and len(num) > 11:
        num = num[2:]
    if len(num) >= 7:
        try:
            return int(num[:7])
        except ValueError:
            return None
    return None


class AnatelRepository:
    """Carrega e consulta a base de prefixos da Anatel em memória."""

    def __init__(self, caminho_csv: str) -> None:
        self._df = pd.read_csv(caminho_csv, dtype={"CHAVE": str})
        # Converte CHAVE para int para lookup eficiente
        self._df["CHAVE"] = pd.to_numeric(self._df["CHAVE"], errors="coerce")
        self._df = self._df.dropna(subset=["CHAVE"])
        self._df["CHAVE"] = self._df["CHAVE"].astype(int)
        logger.info("AnatelRepository carregado com %d prefixos.", len(self._df))

    def buscar_nome_prestadora(self, telefone: object) -> Optional[str]:
        """
        Recebe um valor bruto de telefone e retorna o nome da prestadora,
        ou None se não encontrado.
        """
        chave = _formatar_chave(telefone)
        if chave is None:
            return None
        match = self._df[self._df["CHAVE"] == chave]
        if match.empty:
            return None
        return str(match["Nome da Prestadora"].values[0])
