import csv, hashlib, io
from datetime import datetime, timezone
from openpyxl import load_workbook
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models import ImportBatch, ImportError, Ticket

ALIASES = {
 "Ticket":"external_id", "Data":"opened_at", "Canal":"channel", "Categoria":"category",
 "Prioridade":"priority", "Unidade":"unit", "Agente":"agent", "1a_resposta_min":"first_response_minutes",
 "Resolucao_min":"resolution_minutes", "FCR":"fcr", "Reaberto":"reopened", "CSAT":"csat",
 "SLA_cumprido":"sla_met", "Custo_estimado_R$":"estimated_cost"
}
REQUIRED = set(ALIASES)

def _bool(v):
    if isinstance(v, bool): return v
    if str(v).strip().lower() in {"1","true","sim","yes"}: return True
    if str(v).strip().lower() in {"0","false","nao","não","no"}: return False
    raise ValueError("valor booleano invalido")

def _date(v):
    if isinstance(v, datetime): return v.replace(tzinfo=None)
    s=str(v).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    raise ValueError("data invalida")

def read_rows(filename: str, content: bytes):
    ext=filename.lower().rsplit('.',1)[-1]
    if ext == 'csv':
        text=content.decode('utf-8-sig')
        return list(csv.DictReader(io.StringIO(text)))
    if ext == 'xlsx':
        wb=load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        ws=wb.active
        rows=ws.iter_rows(values_only=True)
        headers=[str(x) if x is not None else '' for x in next(rows)]
        return [dict(zip(headers,row)) for row in rows]
    raise ValueError("Formato permitido: CSV ou XLSX")

def import_tickets(db: Session, filename: str, content: bytes):
    batch=ImportBatch(filename=filename, checksum=hashlib.sha256(content).hexdigest())
    db.add(batch); db.flush()
    try: rows=read_rows(filename, content)
    except Exception:
        batch.status='FAILED'; batch.finished_at=datetime.utcnow(); db.commit(); raise
    batch.total_rows=len(rows)
    headers=set(rows[0].keys()) if rows else set()
    missing=REQUIRED-headers
    if missing:
        batch.status='FAILED'; batch.invalid_rows=len(rows); batch.finished_at=datetime.utcnow(); db.commit()
        raise ValueError("Colunas ausentes: " + ", ".join(sorted(missing)))
    valid=0
    for no,row in enumerate(rows,start=2):
        try:
            d={ALIASES[k]: v for k,v in row.items() if k in ALIASES}
            d['external_id']=str(d['external_id']).strip()
            d['opened_at']=_date(d['opened_at'])
            d['priority']=str(d['priority']).strip().upper()
            if d['priority'] not in {'P1','P2','P3','P4'}: raise ValueError('prioridade invalida')
            for k in ('first_response_minutes','resolution_minutes'): d[k]=int(d[k])
            for k in ('fcr','reopened','sla_met'): d[k]=_bool(d[k])
            d['csat']=None if d['csat'] in (None,'') else int(d['csat'])
            if d['csat'] is not None and not 1 <= d['csat'] <= 5: raise ValueError('CSAT fora da faixa')
            d['estimated_cost']=float(d['estimated_cost'])
            for k in ('channel','category','unit','agent'): d[k]=str(d[k]).strip()
            if db.scalar(select(Ticket.id).where(Ticket.external_id==d['external_id'])):
                raise ValueError('ticket duplicado')
            db.add(Ticket(**d, import_batch_id=batch.id)); valid += 1
        except Exception as e:
            db.add(ImportError(batch_id=batch.id,row_number=no,field='registro',code='INVALID_ROW',message=str(e),raw_value=str(row)[:1000]))
    batch.valid_rows=valid; batch.invalid_rows=len(rows)-valid
    batch.status='COMPLETED' if valid else 'FAILED'; batch.finished_at=datetime.utcnow(); db.commit(); db.refresh(batch)
    return batch

def kpis(db: Session, filters: dict):
    stmt=select(Ticket)
    for field,value in filters.items():
        if value: stmt=stmt.where(getattr(Ticket,field)==value)
    tickets=list(db.scalars(stmt))
    n=len(tickets)
    if not n: return {"ticketCount":0,"fcrRate":0,"reopenRate":0,"averageCsat":None,"slaComplianceRate":0,"averageCostPerTicket":0}
    cs=[t.csat for t in tickets if t.csat is not None]
    return {
      "ticketCount":n,
      "fcrRate":round(sum(t.fcr for t in tickets)/n,4),
      "reopenRate":round(sum(t.reopened for t in tickets)/n,4),
      "averageCsat":round(sum(cs)/len(cs),4) if cs else None,
      "slaComplianceRate":round(sum(t.sla_met for t in tickets)/n,4),
      "averageCostPerTicket":round(sum(t.estimated_cost for t in tickets)/n,2),
    }
