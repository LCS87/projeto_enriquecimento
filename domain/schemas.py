"""
Schemas de validação dos DataFrames de entrada usando pandera.
Falha explicitamente com mensagem clara se o arquivo não atender o contrato.
"""

import pandera.pandas as pa
from pandera.pandas import Column, DataFrameSchema, Check

schema_entrada = DataFrameSchema(
    columns={
        "LOGRADOURO": Column(str, nullable=True),
        "NUMERO": Column(nullable=True),
        "UF": Column(
            str,
            checks=Check.str_length(min_value=2, max_value=2),
            nullable=False,
        ),
        "ENRIQUECIMENTO": Column(str, nullable=False),
    },
    coerce=True,       # tenta converter tipos antes de validar
    strict=False,      # permite colunas extras no DataFrame
)
