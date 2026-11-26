# Projeto 1 — Service Desk — Lote 02 Python

Implementação de referência do MVP de Governança de Service Desk Multicanal.

## Funcionalidades
- API REST com FastAPI e documentação em `/docs`;
- persistência com SQLAlchemy;
- SQLite por padrão e PostgreSQL por variável de ambiente;
- importação CSV e XLSX;
- validação de dados e relatório de erros;
- consulta paginada e filtros;
- KPIs: FCR, reabertura, CSAT, SLA e custo por ticket;
- cadastro de riscos;
- scorecard ponderado de fornecedores;
- comparação de cenários operacionais;
- recomendação com evidências;
- health check e métricas Prometheus;
- testes unitários e de API.

## Execução local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8080
```

Acesse:
- Swagger: http://localhost:8080/docs
- Health: http://localhost:8080/health
- Métricas: http://localhost:8080/metrics

## Carga de demonstração

```bash
curl -X POST http://localhost:8080/api/v1/imports/tickets   -F "file=@datasets/tickets_demo.csv"
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Docker

```bash
docker build -t service-desk-python .
docker run --rm -p 8080:8080 service-desk-python
```

## Variáveis
Consulte `.env.example`. Para PostgreSQL, use:

```text
DATABASE_URL=postgresql+psycopg://servicedesk:servicedesk@localhost:5432/servicedesk
```
