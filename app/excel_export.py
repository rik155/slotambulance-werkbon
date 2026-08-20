import io, json, base64
from copy import copy
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from PIL import Image as PILImage

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / 'excel_templates' / 'Slotambulance_Standaard_Werkbon.xlsx'


def _materials_text(raw):
    try: mats=json.loads(raw or '[]')
    except Exception: mats=[]
    return '\n'.join(f"{m.get('qty',1)}x {(m.get('name') or '').strip()}" for m in mats if (m.get('name') or '').strip())


def _signature(data_url):
    if not data_url or ',' not in data_url: return None
    try:
        raw=base64.b64decode(data_url.split(',',1)[1])
        bio=io.BytesIO(raw)
        im=PILImage.open(bio); im.load()
        out=io.BytesIO(); im.save(out,'PNG'); out.seek(0); return out
    except Exception: return None


def _copy_sheet(src, dst):
    for row in src.iter_rows():
        for c in row:
            nc=dst[c.coordinate]
            nc.value=c.value
            if c.has_style:
                nc._style=copy(c._style)
                nc.font=copy(c.font); nc.fill=copy(c.fill); nc.border=copy(c.border)
                nc.alignment=copy(c.alignment); nc.number_format=c.number_format; nc.protection=copy(c.protection)
    for k,v in src.column_dimensions.items(): dst.column_dimensions[k]=copy(v)
    for k,v in src.row_dimensions.items(): dst.row_dimensions[k]=copy(v)
    for rng in src.merged_cells.ranges: dst.merge_cells(str(rng))
    dst.sheet_format=copy(src.sheet_format); dst.sheet_properties=copy(src.sheet_properties)
    dst.page_margins=copy(src.page_margins); dst.page_setup=copy(src.page_setup); dst.print_options=copy(src.print_options)
    dst.sheet_view.showGridLines=False


def _fill(ws, wo):
    ws['G7']=wo.work_date
    ws['I7']=''
    ws['C13']=wo.employee
    ws['G13']=wo.assistant
    ws['C14']=wo.opdrachtgever
    ws['G14']=str(wo.id)
    ws['C18']=wo.customer_name
    ws['C19']=wo.work_address
    ws['C20']=wo.city
    ws['C21']=wo.phone
    ws['C22']=wo.email
    ws['B25']=wo.description
    ws['B33']=_materials_text(wo.materials_json)
    if wo.notes:
        ws['B35']=wo.notes
    ws['C60']=wo.arrival_time
    mins=int(wo.duration_minutes or 0)
    ws['C62']='1e half uur +' if mins>30 else ('1e half uur' if mins else '')
    ws['C63']=max(mins-30,0)
    ws['C65']='☒ JA        ☐ NEE' if wo.work_done else '☐ JA        ☒ NEE'
    ws['H65']=wo.payment_method or ''
    sig=_signature(wo.signature_data)
    if sig:
        img=XLImage(sig); img.width=145; img.height=72; ws.add_image(img,'F60')


def build_workbook(workorders):
    wb=load_workbook(TEMPLATE)
    template=wb['Werkbon']
    rows=list(workorders)
    if not rows:
        return _save(wb)

    # Eerste bon gebruikt het originele werkblad; extra bonnen krijgen exact dezelfde layout.
    _fill(template, rows[0])
    template.title=f'Werkbon {rows[0].id}'
    for wo in rows[1:]:
        ws=wb.create_sheet(f'Werkbon {wo.id}')
        _copy_sheet(template,ws)
        # verwijder waarden van de vorige bon uit de invulvelden
        for cell in ['G7','I7','C13','G13','C14','G14','C18','C19','C20','C21','C22','B25','B33','B35','C60','C62','C63','C65','H65']:
            ws[cell]=''
        _fill(ws,wo)
    return _save(wb)


def _save(wb):
    try:
        wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode='auto'
    except Exception: pass
    out=io.BytesIO(); wb.save(out); out.seek(0); return out
