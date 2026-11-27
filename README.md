# 🖥️ MVP Governança de Service Desk Multicanal

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-PostgreSQL-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-métricas-E6522C?style=flat-square&logo=prometheus&logoColor=white)
![License](https://img.shields.io/badge/licença-MIT-green?style=flat-square)

**API REST + Dashboard interativo para governança e análise de tickets de suporte.**

[Funcionalidades](#-funcionalidades) · [Início rápido](#-início-rápido) · [Dashboard](#-dashboard) · [API](#-api) · [Docker](#-docker) · [Variáveis](#-variáveis-de-ambiente)

</div>

---

## 📸 Preview

![preview](dashboard.png)

> Dashboard interativo com KPIs em tempo real, gráficos de FCR/SLA, gestão de riscos, scorecard de fornecedores e simulação de cenários operacionais.

---

## ✨ Funcionalidades

| Módulo | Descrição |
|---|---|
| 📥 **Importação** | Upload de tickets via CSV ou XLSX com validação de dados e relatório de erros |
| 📊 **KPIs** | FCR, taxa de reabertura, CSAT médio, SLA compliance e custo por ticket |
| 🎫 **Tickets** | Consulta paginada com filtros por categoria, prioridade, unidade, canal e agente |
| ⚠️ **Riscos** | Cadastro e acompanhamento de riscos operacionais com score de impacto |
| 🏆 **Scorecard** | Avaliação ponderada de fornecedores por múltiplos critérios |
| 🔀 **Cenários** | Comparação de TCO entre modelos interno, terceirizado e híbrido |
| 💡 **Recomendações** | Registro rastreável de decisões com evidências vinculadas |
| 🔍 **Observabilidade** | Health check + métricas Prometheus (`/metrics`) |
| 🧪 **Testes** | Testes unitários e de integração com pytest |

---

## 🚀 Início rápido

### Pré-requisitos

- Python 3.11+
- pip

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/Governanca-MVP.git
cd Governanca-MVP

# 2. Crie e ative o ambiente virtual
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Suba o servidor
uvicorn app.main:app --reload --port 8080
```

### Endpoints principais

| URL | Descrição |
|---|---|
| http://localhost:8080/dashboard | 📊 Dashboard interativo |
| http://localhost:8080/docs | 📄 Documentação Swagger UI |
| http://localhost:8080/health | ✅ Health check |
| http://localhost:8080/metrics | 📈 Métricas Prometheus |

---

## 📊 Dashboard

O dashboard interativo é servido diretamente pela API em `/dashboard`.  
Para habilitá-lo, adicione ao `app/main.py` logo após `app = FastAPI(...)`:

```python
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/dashboard", include_in_schema=False)
def dashboard_page():
    return FileResponse("dashboard.html")
```

Coloque o arquivo `dashboard.html` na raiz do projeto e acesse:

```
http://localhost:8080/dashboard
```

---

## 📥 Carga de demonstração

Importe os 5 tickets de exemplo incluídos no repositório:

```bash
# Linux / macOS
curl -X POST http://localhost:8080/api/v1/imports/tickets \
  -F "file=@datasets/tickets_demo.csv"

# Windows (PowerShell)
Invoke-RestMethod -Uri http://localhost:8080/api/v1/imports/tickets `
  -Method Post -Form @{ file = Get-Item datasets\tickets_demo.csv }
```

**Resultado esperado:**
```json
{
  "status": "COMPLETED",
  "totalRows": 5,
  "validRows": 5,
  "invalidRows": 0
}
```

### Formato do CSV

O arquivo deve conter as seguintes colunas:

```
Ticket, Data, Canal, Categoria, Prioridade, Unidade, Agente,
1a_resposta_min, Resolucao_min, FCR, Reaberto, CSAT, SLA_cumprido, Custo_estimado_R$
```

> `Prioridade`: P1 · P2 · P3 · P4  
> `FCR`, `Reaberto`, `SLA_cumprido`: 0/1, true/false, sim/não  
> `CSAT`: inteiro de 1 a 5 (ou vazio)

---

## 🔌 API

A documentação completa está disponível no Swagger em `/docs`.  
Resumo dos endpoints:

```
GET  /health                        → status da aplicação
GET  /metrics                       → métricas Prometheus

POST /api/v1/imports/tickets        → importar CSV ou XLSX
GET  /api/v1/tickets                → listar tickets (paginado + filtros)
GET  /api/v1/kpis                   → KPIs consolidados (com filtros)

GET  /api/v1/risks                  → listar riscos
POST /api/v1/risks                  → cadastrar risco

POST /api/v1/suppliers/scorecard    → calcular scorecard ponderado
POST /api/v1/scenarios/compare      → comparar cenários de TCO
POST /api/v1/recommendations        → registrar recomendação com evidências
```

---

## 🧪 Testes

```bash
# Instale as dependências de desenvolvimento
pip install -r requirements-dev.txt

# Execute os testes
pytest -q

# Com cobertura
pytest --cov=app -q
```

---

## 🐳 Docker

```bash
# Build da imagem
docker build -t service-desk-python .

# Executar com SQLite (padrão)
docker run --rm -p 8080:8080 service-desk-python

# Executar com PostgreSQL
docker run --rm -p 8080:8080 \
  -e DATABASE_URL="postgresql+psycopg://servicedesk:servicedesk@host.docker.internal:5432/servicedesk" \
  service-desk-python
```

---

## ⚙️ Variáveis de ambiente

Consulte `.env.example` para a lista completa. As principais:

| Variável | Padrão | Descrição |
|---|---|---|
| `APP_NAME` | `MVP Governanca de Service Desk` | Nome da aplicação |
| `APP_ENV` | `local` | Ambiente (local / prod) |
| `DATABASE_URL` | `sqlite:///./service_desk.db` | String de conexão ao banco |
| `MAX_UPLOAD_BYTES` | `5242880` | Tamanho máximo de upload (5 MB) |

### PostgreSQL

```env
DATABASE_URL=postgresql+psycopg://servicedesk:servicedesk@localhost:5432/servicedesk
```

---

## 🗂️ Estrutura do projeto

```
.
├── app/
│   ├── main.py          # Endpoints FastAPI e configuração das rotas, incluindo o dashboard
│   ├── dashboard.html   # Interface visual interativa do dashboard
│   ├── models.py        # Modelos SQLAlchemy para as entidades do banco de dados
│   ├── schemas.py       # Schemas Pydantic para validação de dados
│   ├── services.py      # Lógica de negócio (importação de tickets e cálculo de KPIs)
│   ├── database.py      # Configuração da conexão e gerenciamento do banco de dados
│   └── config.py        # Configurações da aplicação e variáveis de ambiente
├── datasets/
│   └── tickets_demo.csv   # Dados de demonstração
├── docs/
│   └── dashboard-preview.png  # Screenshot do dashboard
├── scripts/
│   ├── start.sh           # Script de inicialização
│   └── smoke_test.sh      # Teste de fumaça
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── dashboard.html         # Dashboard interativo
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

---

## 📄 Licença

Distribuído sob a licença MIT. Consulte `LICENSE` para mais informações.

---

## 👥 Participantes

| Participante | Função no projeto |
|---|---|
| Alysson Gomes | |
| Aylanna Santos | Desenvolvimento do Dashboard |
| Breno Felipe | Desenvolvimento do Dashboard |
| Lindalva Evellyn | escrita da etapa 3 (Diagnóstico AS-IS baseado em dados) do primeiro relatório e apresentar o projeto posteriormente |
| Matheus Peixoto | Desenvolvimento do Dashboard |
| Natalia Maria | Escrita da etapa 4 (Modelo TO-BE e Governança); Organização das atividades do grupo e Confecção do slide para a apresentação|
| Natthan Gonçalves | |
| Pedro Gutemberg | |

---
