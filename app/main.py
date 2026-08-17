from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date, datetime
from pathlib import Path
import math
from .database import Base, engine, SessionLocal
from .models import EmployeeTariff, WorkOrder
from .excel_service import create_workbook

Base.metadata.create_all(bind=engine)
app = FastAPI(title="LOCK-it 24/7 Werkbon")
app.mount("/static", StaticFiles(directory=Path(__file__).parent/"static"), name="static")
templates = Jinja2Templates(directory=Path(__file__).parent/"templates")

def db():
    s=SessionLocal()
    try: yield s
    finally: s.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request, s: Session=Depends(db)):
    employees=s.query(EmployeeTariff).filter(EmployeeTariff.active==True).order_by(EmployeeTariff.name).all()
    recent=s.query(WorkOrder).order_by(WorkOrder.id.desc()).limit(8).all()
    return templates.TemplateResponse("index.html", {"request":request,"employees":employees,"recent":recent,"today":date.today().isoformat()})

@app.get("/health")
def health(): return {"status":"ok"}

@app.get("/kantoor", response_class=HTMLResponse)
def office(request: Request, s: Session=Depends(db)):
    employees=s.query(EmployeeTariff).order_by(EmployeeTariff.name).all()
    return templates.TemplateResponse("office.html", {"request":request,"employees":employees})

@app.post("/kantoor/tarief")
def save_tariff(name: str=Form(...), first_30: float=Form(...), per_15: float=Form(...), emergency_hour: float=Form(0), s: Session=Depends(db)):
    emp=s.query(EmployeeTariff).filter(EmployeeTariff.name==name.strip()).first()
    if not emp: emp=EmployeeTariff(name=name.strip()); s.add(emp)
    emp.first_30=first_30; emp.per_15=per_15; emp.emergency_hour=emergency_hour; emp.active=True
    s.commit(); return RedirectResponse('/kantoor',303)

@app.post("/api/calculate")
def calculate(employee: str=Form(...), total_minutes: int=Form(...), materials_amount: float=Form(0), emergency_hours: float=Form(0), s: Session=Depends(db)):
    emp=s.query(EmployeeTariff).filter(EmployeeTariff.name==employee).first()
    if not emp: return JSONResponse({"error":"Geen tarief ingesteld voor deze medewerker"}, status_code=400)
    extra=max(total_minutes-30,0)
    labor=emp.first_30 + math.ceil(extra/15)*emp.per_15
    emer=emergency_hours*emp.emergency_hour
    return {"first30":emp.first_30,"per15":emp.per_15,"labor":round(labor,2),"emergency":round(emer,2),"total":round(labor+emer+materials_amount,2)}

@app.post("/werkbon")
def save_workorder(
    work_date: str=Form(...), arrival_time: str=Form(""), employee: str=Form(...), assistant: str=Form(""), client: str=Form(""), bon_number: str=Form(""),
    customer_name: str=Form(""), address: str=Form(""), phone: str=Form(""), email: str=Form(""), work_description: str=Form(...), materials_description: str=Form(""),
    total_minutes: int=Form(30), materials_amount: float=Form(0), emergency_hours: float=Form(0), work_ready: bool=Form(False), payment_method: str=Form(""), signature_data: str=Form(""),
    s: Session=Depends(db)):
    emp=s.query(EmployeeTariff).filter(EmployeeTariff.name==employee).first()
    if not emp: raise HTTPException(400,"Kantoor moet eerst een tarief voor deze medewerker instellen")
    extra=max(total_minutes-30,0)
    labor=emp.first_30 + math.ceil(extra/15)*emp.per_15
    emer=emergency_hours*emp.emergency_hour
    total=labor+emer+materials_amount
    o=WorkOrder(work_date=work_date,arrival_time=arrival_time,employee=employee,assistant=assistant,client=client,bon_number=bon_number,customer_name=customer_name,address=address,phone=phone,email=email,work_description=work_description,materials_description=materials_description,total_minutes=total_minutes,materials_amount=materials_amount,emergency_hours=emergency_hours,work_ready=work_ready,payment_method=payment_method,signature_data=signature_data,first_30_rate=emp.first_30,per_15_rate=emp.per_15,emergency_hour_rate=emp.emergency_hour,labor_amount=labor,emergency_amount=emer,total_amount=total)
    s.add(o); s.commit(); s.refresh(o)
    return RedirectResponse(f"/werkbon/{o.id}",303)

@app.get("/werkbon/{oid}", response_class=HTMLResponse)
def view_order(oid:int, request:Request, s: Session=Depends(db)):
    o=s.get(WorkOrder,oid)
    if not o: raise HTTPException(404)
    return templates.TemplateResponse("view.html", {"request":request,"o":o})

@app.get("/werkbon/{oid}/excel")
def excel(oid:int, s:Session=Depends(db)):
    o=s.get(WorkOrder,oid)
    if not o: raise HTTPException(404)
    employees=s.query(EmployeeTariff).order_by(EmployeeTariff.name).all()
    bio=create_workbook(o,employees)
    fname=f"Slotambulance_Werkbon_{o.id}_{o.work_date}.xlsx"
    return StreamingResponse(bio,media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',headers={'Content-Disposition':f'attachment; filename="{fname}"'})
