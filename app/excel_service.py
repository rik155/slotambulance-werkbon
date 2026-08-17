from pathlib import Path
from io import BytesIO
import base64, re
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from PIL import Image as PILImage

TEMPLATE = Path(__file__).parent / "excel_templates" / "Slotambulance_Werkbon.xlsx"

def _sig_image(data_url: str):
    if not data_url or "," not in data_url:
        return None
    try:
        raw = base64.b64decode(data_url.split(",",1)[1])
        im = PILImage.open(BytesIO(raw)).convert("RGBA")
        # trim mostly transparent/white margins
        bbox = im.getbbox()
        if bbox: im = im.crop(bbox)
        bio = BytesIO(); im.save(bio, format="PNG"); bio.seek(0)
        return bio
    except Exception:
        return None

def create_workbook(order, employees):
    wb = load_workbook(TEMPLATE)
    ws = wb["Werkbon"]
    tariffs = wb["Tarieven kantoor"]
    # refresh office tariff sheet from app settings
    for r in range(4,34):
        for c in range(1,5): tariffs.cell(r,c).value = None
    for idx, emp in enumerate(employees[:30], start=4):
        tariffs.cell(idx,1).value = emp.name
        tariffs.cell(idx,2).value = emp.first_30
        tariffs.cell(idx,3).value = emp.per_15
        tariffs.cell(idx,4).value = emp.emergency_hour

    ws["G7"] = order.work_date
    ws["I7"] = ""
    ws["C13"] = order.employee
    ws["G13"] = order.assistant
    ws["C14"] = order.client
    ws["G14"] = order.bon_number
    ws["C18"] = order.customer_name
    ws["C19"] = order.address
    ws["C21"] = order.phone
    ws["C22"] = order.email
    ws["B25"] = order.work_description
    ws["B33"] = order.materials_description
    ws["I39"] = order.first_30_rate
    ws["I40"] = max(order.total_minutes-30,0)/15 * order.per_15_rate
    ws["I41"] = order.emergency_amount
    ws["I42"] = order.materials_amount
    ws["I43"] = order.total_amount
    ws["C60"] = order.arrival_time
    ws["C62"] = "1e half uur +" if order.total_minutes >= 30 else f"{order.total_minutes} min"
    ws["C63"] = max(order.total_minutes-30,0)
    ws["C65"] = "☒ JA        ☐ NEE" if order.work_ready else "☐ JA        ☒ NEE"
    ws["H60"] = order.payment_method
    sig = _sig_image(order.signature_data)
    if sig:
        img = XLImage(sig); img.width=150; img.height=75
        ws.add_image(img, "F60")
    out = BytesIO(); wb.save(out); out.seek(0)
    return out
