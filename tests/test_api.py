from pathlib import Path

def test_health(client):
    r=client.get('/health'); assert r.status_code==200; assert r.json()['status']=='UP'

def test_import_and_kpis(client):
    p=Path('datasets/tickets_demo.csv')
    with p.open('rb') as f:
        r=client.post('/api/v1/imports/tickets',files={'file':(p.name,f,'text/csv')})
    assert r.status_code==202
    assert r.json()['validRows']==5
    k=client.get('/api/v1/kpis').json()
    assert k['ticketCount']==5
    assert k['fcrRate']==0.6
    assert k['reopenRate']==0.4
    assert k['slaComplianceRate']==0.6
    assert k['averageCsat']==3.8

def test_scorecard(client):
    body={'criteria':[{'name':'Tecnica','weight':60},{'name':'Preco','weight':40}], 'suppliers':[{'name':'A','scores':{'Tecnica':9,'Preco':6}},{'name':'B','scores':{'Tecnica':8,'Preco':8}}]}
    r=client.post('/api/v1/suppliers/scorecard',json=body)
    assert r.status_code==200
    assert r.json()['ranking'][0]['supplier']=='B'

def test_invalid_weights(client):
    body={'criteria':[{'name':'Tecnica','weight':60}], 'suppliers':[{'name':'A','scores':{'Tecnica':9}}]}
    assert client.post('/api/v1/suppliers/scorecard',json=body).status_code==422

def test_risk(client):
    body={'title':'Perda de conhecimento','probability':4,'impact':5,'response':'Plano de transferencia','owner':'Service Owner','status':'Aberto','trigger':'Falhas repetidas'}
    r=client.post('/api/v1/risks',json=body)
    assert r.status_code==201 and r.json()['score']==20

def test_scenarios(client):
    body={'baseline_annual_cost':1620000,'scenarios':[{'name':'Hibrido','transition_cost':90000,'annual_service_cost':1032000,'annual_tool_cost':210000,'annual_ticket_volume':19800,'risk_score':12},{'name':'Interno','transition_cost':0,'annual_service_cost':1500000,'annual_tool_cost':120000,'annual_ticket_volume':19800,'risk_score':9}]}
    r=client.post('/api/v1/scenarios/compare',json=body)
    assert r.status_code==200
    assert r.json()['scenarios'][0]['name']=='Hibrido'

def test_recommendation_requires_evidence(client):
    body={'scenario_name':'Hibrido','summary':'Recomendacao fundamentada em custo, qualidade e preservacao do conhecimento.','evidences':[]}
    assert client.post('/api/v1/recommendations',json=body).status_code==422
