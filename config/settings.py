"""
Centraliza toda a configuração do projeto.
Lê variáveis de ambiente via .env e expõe um objeto Settings tipado.
"""

import os
import sys
import logging
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    base_dir: str
    pasta_entrada: str
    pasta_saida: str
    arquivo_anatel: str
    log_level: str


def carregar_settings() -> Settings:
    base_dir = os.environ.get("BASE_DIR")
    if not base_dir:
        # Permite rodar sem .env usando o diretório do próprio projeto
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logger.warning("BASE_DIR não definido — usando diretório do projeto: %s", base_dir)

    return Settings(
        base_dir=base_dir,
        pasta_entrada=os.path.join(base_dir, "entrada"),
        pasta_saida=os.path.join(base_dir, "saida"),
        arquivo_anatel=os.path.join(base_dir, "referencia", "referencia_operadoras.csv"),
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    )
