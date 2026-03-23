"""
Regras de negócio para classificação de operadoras.
Módulo puro: sem dependências de infraestrutura (pandas, arquivos, etc).
"""

from typing import Optional

# Mapeamento de termos para marca comercial
_MAPEAMENTO: list[tuple[list[str], str]] = [
    (["TELEFONICA", "VIVO"], "VIVO"),
    (["TIM"], "TIM"),
    (["CLARO", "EMBRATEL"], "CLARO"),
    (["OI"], "OI"),
    (["ALGAR"], "ALGAR"),
]


def classificar_operadora(nome_prestadora: Optional[str]) -> str:
    """
    Recebe o nome bruto da prestadora (ex: 'TELEFONICA BRASIL S.A.')
    e retorna a marca comercial padronizada.

    Returns:
        str: 'VIVO' | 'TIM' | 'CLARO' | 'OI' | 'ALGAR' | 'OUTRAS'
    """
    if not nome_prestadora:
        return "OUTRAS"

    nome = nome_prestadora.upper()
    for termos, marca in _MAPEAMENTO:
        if any(t in nome for t in termos):
            return marca
    return "OUTRAS"
