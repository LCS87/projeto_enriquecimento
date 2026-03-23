"""
CLI do projeto enriquecimento.
Uso:
    py cli.py processar
    py cli.py processar --entrada ./entrada --saida ./saida
    py cli.py gerar-anatel
    py cli.py processar --log-format json
"""

import sys
import os
import logging
from typing import Optional

import typer

app = typer.Typer(help="Ferramentas de enriquecimento de dados de banda larga.")
logger = logging.getLogger(__name__)


def _bootstrap(log_format: str, log_level: str) -> None:
    """Inicializa logging e settings antes de qualquer comando."""
    os.environ.setdefault("LOG_FORMAT", log_format)
    os.environ.setdefault("LOG_LEVEL", log_level)
    from config.logging_config import configurar_logging
    configurar_logging(level=log_level)


@app.command()
def processar(
    entrada: Optional[str] = typer.Option(None, help="Caminho da pasta de entrada (sobrescreve .env)"),
    saida: Optional[str] = typer.Option(None, help="Caminho da pasta de saída (sobrescreve .env)"),
    log_format: str = typer.Option("text", help="Formato do log: 'text' ou 'json'"),
    log_level: str = typer.Option("INFO", help="Nível de log: DEBUG, INFO, WARNING, ERROR"),
) -> None:
    """Processa os arquivos .xlsx de entrada e gera mailings + base BI."""
    _bootstrap(log_format, log_level)

    from config.settings import carregar_settings
    from infrastructure.anatel_repository import AnatelRepository
    from application.enriquecimento_service import EnriquecimentoService

    settings = carregar_settings()

    # Sobrescreve caminhos se passados via CLI
    if entrada or saida:
        import dataclasses
        settings = dataclasses.replace(
            settings,
            pasta_entrada=entrada or settings.pasta_entrada,
            pasta_saida=saida or settings.pasta_saida,
        )

    if not os.path.exists(settings.arquivo_anatel):
        typer.echo(f"[ERRO] Base Anatel não encontrada: {settings.arquivo_anatel}")
        typer.echo("       Execute primeiro: py cli.py gerar-anatel")
        raise typer.Exit(code=1)

    try:
        repo = AnatelRepository(settings.arquivo_anatel)
    except Exception as e:
        typer.echo(f"[ERRO] Falha ao carregar base Anatel: {e}")
        raise typer.Exit(code=1)

    service = EnriquecimentoService(settings=settings, repo=repo)
    resultados = service.executar()

    erros_totais = sum(len(r.erros) for r in resultados)
    typer.echo(f"\nProcessados: {len(resultados)} arquivo(s) | Erros: {erros_totais}")

    if erros_totais > 0:
        raise typer.Exit(code=1)


@app.command(name="gerar-anatel")
def gerar_anatel(
    log_format: str = typer.Option("text", help="Formato do log: 'text' ou 'json'"),
    log_level: str = typer.Option("INFO", help="Nível de log"),
) -> None:
    """Converte o arquivo SMP da Anatel (.txt) em referencia_operadoras.csv."""
    _bootstrap(log_format, log_level)

    import pandas as pd
    from config.settings import carregar_settings

    settings = carregar_settings()
    arquivo_origem = os.path.join(settings.base_dir, "referencia", "SMP_20260207_GERAL.txt")
    arquivo_destino = settings.arquivo_anatel

    if not os.path.exists(arquivo_origem):
        typer.echo(f"[ERRO] Arquivo Anatel não encontrado: {arquivo_origem}")
        raise typer.Exit(code=1)

    try:
        df = pd.read_csv(arquivo_origem, sep=";", encoding="iso-8859-1")
        df.columns = df.columns.str.replace("# ", "").str.strip()

        ausentes = {"Código Nacional", "Prefixo", "Nome da Prestadora"} - set(df.columns)
        if ausentes:
            typer.echo(f"[ERRO] Colunas ausentes: {ausentes}")
            raise typer.Exit(code=1)

        df["CHAVE"] = df["Código Nacional"].astype(str) + df["Prefixo"].astype(str)
        df_limpo = df[["CHAVE", "Nome da Prestadora"]].drop_duplicates(subset=["CHAVE"])
        df_limpo.to_csv(arquivo_destino, index=False, encoding="utf-8")

        typer.echo(f"Base Anatel gerada com {len(df_limpo)} prefixos em: {arquivo_destino}")
    except typer.Exit:
        raise
    except Exception as e:
        typer.echo(f"[ERRO] {e}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
