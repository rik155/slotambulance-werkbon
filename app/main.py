from pathlib import Path
import json, os
from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .database import Base, engine, SessionLocal
from .models import WorkOrder
from .excel_export import build_workbook
from .pdf_export import build_workorder_pdf

BASE = Path(__file__).resolve().parent
Base.metadata.create_all(bind=engine)
app = FastAPI(title='Slotambulance Werkbon')
app.mount('/static', StaticFiles(directory=BASE/'static'), name='static')
templates = Jinja2Templates(directory=BASE/'templates')

def db():
    s=SessionLocal()
    try: yield s
    finally: s.close()

@app.get('/', response_class=HTMLResponse)
def home(request: Request, s: Session=Depends(db)):
    recent=s.query(WorkOrder).order_by(WorkOrder.id.desc()).limit(8).all()
    return templates.TemplateResponse('index.html', {'request':request,'recent':recent})

@app.get('/nieuw', response_class=HTMLResponse)
def new_form(request: Request):
    return templates.TemplateResponse('form.html', {'request':request})

@app.post('/werkbon')
def create_workorder(
    work_date: str=Form(...), arrival_time: str=Form(''), employee: str=Form(...), assistant: str=Form(''),
    opdrachtgever: str=Form(''), customer_name: str=Form(''), work_address: str=Form(...), city: str=Form(''),
    phone: str=Form(''), email: str=Form(''), description: str=Form(...), duration_minutes: int=Form(...),
    emergency_hours: str=Form('0'), materials_json: str=Form('[]'), notes: str=Form(''),
    work_done: str=Form('yes'), payment_method: str=Form(''), signature_data: str=Form(''), s: Session=Depends(db)):
    wo=WorkOrder(work_date=work_date,arrival_time=arrival_time,employee=employee,assistant=assistant,
      opdrachtgever=opdrachtgever,customer_name=customer_name,work_address=work_address,city=city,phone=phone,email=email,
      description=description,duration_minutes=duration_minutes,emergency_hours=emergency_hours,materials_json=materials_json,
      notes=notes,work_done=(work_done=='yes'),payment_method=payment_method,signature_data=signature_data)
    s.add(wo); s.commit(); s.refresh(wo)
    return RedirectResponse(f'/werkbon/{wo.id}', status_code=303)

@app.get('/werkbon/{workorder_id}', response_class=HTMLResponse)
def detail(workorder_id:int, request:Request, s:Session=Depends(db)):
    wo=s.get(WorkOrder,workorder_id)
    if not wo: return HTMLResponse('Werkbon niet gevonden',404)
    mats=json.loads(wo.materials_json or '[]')
    return templates.TemplateResponse('detail.html', {'request':request,'wo':wo,'materials':mats})

@app.get('/werkbon/{workorder_id}/pdf')
def workorder_pdf(workorder_id:int, s:Session=Depends(db)):
    wo=s.get(WorkOrder,workorder_id)
    if not wo: return HTMLResponse('Werkbon niet gevonden',404)
    out=build_workorder_pdf(wo)
    filename=f'Slotambulance_Werkbon_{wo.id}.pdf'
    return StreamingResponse(out, media_type='application/pdf', headers={'Content-Disposition':f'attachment; filename={filename}'})

@app.get('/excel')
def excel(s:Session=Depends(db)):
    rows=s.query(WorkOrder).order_by(WorkOrder.id.asc()).all()
    out=build_workbook(rows)
    return StreamingResponse(out, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', headers={'Content-Disposition':'attachment; filename=Slotambulance_Werkbonnen.xlsx'})

@app.get('/health')
def health():
    return JSONResponse({'status':'ok','database':'postgresql' if os.getenv('DATABASE_URL') else 'sqlite'})
