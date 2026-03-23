# Enriquecimento de Dados — Banda Larga

Pipeline de enriquecimento de listas de clientes B2B para campanhas de banda larga.
Cruza dados de entrada (`.xlsx`) com a base de prefixos da Anatel para identificar a operadora de cada cliente,
segmenta os registros por UF / estratégia / operadora e gera arquivos de mailing prontos para uso.

---

## Funcionalidades

- Identificação automática de operadora via base SMP da Anatel (VIVO, TIM, CLARO, OI, ALGAR)
- Validação de schema dos arquivos de entrada com mensagens de erro precisas
- Geração de mailings segmentados por `UF × Enriquecimento × Operadora`
- Exportação de base consolidada para BI (`base_dash_analytics.csv`)
- Log de auditoria por registro processado
- CLI parametrizável — sem editar código para mudar caminhos ou formato de log

---

## Tecnologias

| Tecnologia | Versão | Uso |
|---|---|---|
| [Python](https://www.python.org/) | 3.11+ | Linguagem principal |
| [pandas](https://pandas.pydata.org/) | ≥ 2.0 | Leitura e transformação de dados |
| [openpyxl](https://openpyxl.readthedocs.io/) | ≥ 3.1 | Leitura/escrita de arquivos `.xlsx` |
| [pandera](https://pandera.readthedocs.io/) | ≥ 0.20 | Validação de schema dos DataFrames |
| [typer](https://typer.tiangolo.com/) | ≥ 0.12 | Interface de linha de comando (CLI) |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | ≥ 1.0 | Gerenciamento de variáveis de ambiente |
| [pytest](https://docs.pytest.org/) | ≥ 8.0 | Testes automatizados |
| [ruff](https://docs.astral.sh/ruff/) | ≥ 0.4 | Lint e formatação de código |
| [mypy](https://mypy.readthedocs.io/) | ≥ 1.10 | Verificação estática de tipos |
| [GitHub Actions](https://docs.github.com/en/actions) | — | Pipeline CI/CD |

---

## Estrutura do Projeto

```
├── application/
│   └── enriquecimento_service.py   # orquestração principal
├── config/
│   ├── settings.py                 # configuração centralizada
│   └── logging_config.py           # logging text/JSON estruturado
├── domain/
│   ├── operadora.py                # regra de negócio pura
│   └── schemas.py                  # contrato de validação de entrada
├── infrastructure/
│   └── anatel_repository.py        # acesso à base da Anatel
├── tests/                          # 30 testes automatizados
├── .github/workflows/ci.yml        # pipeline CI/CD
├── cli.py                          # ponto de entrada CLI
├── pyproject.toml
└── .env.example
```

---

## Instalação

**Pré-requisito:** Python 3.11+

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/projeto_enriquecimento.git
cd projeto_enriquecimento

# 2. Crie e ative um ambiente virtual
py -m venv .venv
.venv\Scripts\activate

# 3. Instale as dependências
py -m pip install -r requirements.txt

# 4. Configure o ambiente
copy .env.example .env
# Edite .env e ajuste BASE_DIR para o caminho do projeto na sua máquina
```

---

## Configuração

Edite o arquivo `.env` (nunca commitar):

```env
BASE_DIR=C:\caminho\para\projeto_enriquecimento
LOG_LEVEL=INFO
LOG_FORMAT=text
```

Coloque os arquivos `.xlsx` de entrada na pasta `entrada/` e o arquivo `SMP_XXXXXXXX_GERAL.txt`
da Anatel na pasta `referencia/`. O arquivo SMP pode ser baixado em:
[https://www.anatel.gov.br/dadosabertos/](https://www.anatel.gov.br/dadosabertos/)

---

## Uso

### 1. Gerar base de referência da Anatel (primeira vez)

```bash
py cli.py gerar-anatel
```

### 2. Processar arquivos de entrada

```bash
py cli.py processar
```

### Opções disponíveis

```bash
# Sobrescrever pastas sem editar .env
py cli.py processar --entrada ./entrada --saida ./saida

# Log em formato JSON (para produção / monitoramento)
py cli.py processar --log-format json

# Ver todos os comandos
py cli.py --help
```

---

## Testes

```bash
py -m pytest tests/ -v
```

---

## Formato dos Arquivos de Entrada

Os arquivos `.xlsx` devem conter ao menos as colunas abaixo (nomes em maiúsculo após normalização):

| Coluna | Obrigatória | Descrição |
|---|---|---|
| `UF` | Sim | Sigla do estado (2 caracteres) |
| `ENRIQUECIMENTO` | Sim | Categoria/estratégia do cliente |
| `LOGRADOURO` | Não | Endereço |
| `NUMERO` | Não | Número do endereço |
| `TELEFONE1` | Não | Telefone principal (usado para lookup de operadora) |
| `TELEFONE2` / `TELEFONE3` | Não | Telefones alternativos |

---

## CI/CD

O pipeline `.github/workflows/ci.yml` executa automaticamente em todo push/PR:

1. `ruff check .` — lint
2. `mypy` — type check
3. `pytest tests/` — testes

---

## Licença

MIT
