"""
Configura logging estruturado.
Em produção (LOG_FORMAT=json) emite JSON por linha — compatível com
Datadog, CloudWatch Logs Insights e qualquer agregador de logs.
"""

import logging
import json
import os
from datetime import datetime, timezone


class _JsonFormatter(logging.Formatter):
    """Formata cada log record como uma linha JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configurar_logging(level: str = "INFO") -> None:
    fmt = os.environ.get("LOG_FORMAT", "text").lower()

    if fmt == "json":
        handler = logging.StreamHandler()
        handler.setFormatter(_JsonFormatter())
    else:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )

    logging.basicConfig(level=getattr(logging, level, logging.INFO), handlers=[handler], force=True)
