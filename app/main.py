import time
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, engine, get_db
from app.models import Evidence, Recommendation, Risk, Ticket
from app.schemas import RecommendationIn, RiskIn, ScenarioComparisonInput, ScorecardInput
from app.services import import_tickets, kpis
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)
app=FastAPI(title=settings.app_name, version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.mount("/static", StaticFiles(directory="app"), name="static")

@app.get("/dashboard", include_in_schema=False)
def dashboard_page():
    return FileResponse("app/dashboard.html")

REQ=Counter('service_desk_http_requests_total','Total de requisicoes',['method','path','status'])
LAT=Histogram('service_desk_http_request_duration_seconds','Duracao das requisicoes',['path'])

@app.middleware('http')
async def metrics_middleware(request, call_next):
    start=time.perf_counter()
    response=await call_next(request)
    path=request.url.path
    REQ.labels(request.method,path,response.status_code).inc()
    LAT.labels(path).observe(time.perf_counter()-start)
    return response

@app.get('/health')
def health(): return {"status":"UP","environment":settings.app_env}

@app.get('/metrics', include_in_schema=False)
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post('/api/v1/imports/tickets', status_code=202)
async def upload_tickets(file: UploadFile=File(...), db: Session=Depends(get_db)):
    content=await file.read()
    if len(content)>settings.max_upload_bytes: raise HTTPException(413,'Arquivo excede o limite')
    try: batch=import_tickets(db,file.filename or 'upload',content)
    except ValueError as e: raise HTTPException(400,str(e)) from e
    return {"id":batch.id,"filename":batch.filename,"status":batch.status,"totalRows":batch.total_rows,"validRows":batch.valid_rows,"invalidRows":batch.invalid_rows}

@app.get('/api/v1/tickets')
def tickets(category:str|None=None,priority:str|None=None,unit:str|None=None,page:int=Query(0,ge=0),size:int=Query(20,ge=1,le=200),db:Session=Depends(get_db)):
    stmt=select(Ticket)
    for field,value in {'category':category,'priority':priority,'unit':unit}.items():
        if value: stmt=stmt.where(getattr(Ticket,field)==value)
    items=list(db.scalars(stmt.offset(page*size).limit(size)))
    return {"page":page,"size":size,"items":[{"id":t.id,"externalId":t.external_id,"category":t.category,"priority":t.priority,"unit":t.unit,"fcr":t.fcr,"slaMet":t.sla_met} for t in items]}

@app.get('/api/v1/kpis')
def get_kpis(category:str|None=None,priority:str|None=None,unit:str|None=None,channel:str|None=None,agent:str|None=None,db:Session=Depends(get_db)):
    return kpis(db,{'category':category,'priority':priority,'unit':unit,'channel':channel,'agent':agent})

@app.get('/api/v1/risks')
def list_risks(db:Session=Depends(get_db)):
    return [{"id":r.id,"title":r.title,"probability":r.probability,"impact":r.impact,"score":r.probability*r.impact,"owner":r.owner,"status":r.status,"trigger":r.trigger} for r in db.scalars(select(Risk))]

@app.post('/api/v1/risks',status_code=201)
def create_risk(data:RiskIn,db:Session=Depends(get_db)):
    r=Risk(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"score":r.probability*r.impact,**data.model_dump()}

@app.post('/api/v1/suppliers/scorecard')
def scorecard(data:ScorecardInput):
    weights={c.name:c.weight for c in data.criteria}
    result=[]
    for s in data.suppliers:
        score=sum(s.scores[k]*weights[k] for k in weights)/100
        result.append({"supplier":s.name,"weightedScore":round(score,4)})
    result.sort(key=lambda x:x['weightedScore'],reverse=True)
    return {"ranking":result}

@app.post('/api/v1/scenarios/compare')
def compare(data:ScenarioComparisonInput):
    result=[]
    for s in data.scenarios:
        year1=s.transition_cost+s.annual_service_cost+s.annual_tool_cost
        recurring=s.annual_service_cost+s.annual_tool_cost
        result.append({"name":s.name,"year1Tco":round(year1,2),"recurringAnnualTco":round(recurring,2),"year1Savings":round(data.baseline_annual_cost-year1,2),"costPerTicket":round(year1/s.annual_ticket_volume,2),"riskScore":s.risk_score})
    return {"scenarios":sorted(result,key=lambda x:(x['year1Tco'],x['riskScore']))}

@app.post('/api/v1/recommendations',status_code=201)
def recommend(data:RecommendationIn,db:Session=Depends(get_db)):
    rec=Recommendation(scenario_name=data.scenario_name,summary=data.summary,status=data.status)
    rec.evidences=[Evidence(**e.model_dump()) for e in data.evidences]
    db.add(rec); db.commit(); db.refresh(rec)
    return {"id":rec.id,"scenarioName":rec.scenario_name,"status":rec.status,"evidenceCount":len(rec.evidences)}
