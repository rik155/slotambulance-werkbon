import io, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

RED = 'C62828'
DARK = '191919'


def _materials_text(raw):
    try:
        mats = json.loads(raw or '[]')
    except Exception:
        mats = []
    return '; '.join(f"{m.get('qty',1)}x {m.get('name','')}" for m in mats if m.get('name'))


def build_workbook(workorders):
    # Bouw exact dezelfde structuur als de aangeleverde Slotambulance_Werkbonnen.xlsx.
    wb = Workbook()
    ws = wb.active
    ws.title = 'Werkbonnen'

    headers = [
        'Bonnummer','Datum','Aankomst','Medewerker','Assistentie','Opdrachtgever','Klant',
        'Werkadres','Plaats','Telefoon','E-mail','Werkzaamheden','Duur (min)','Noodsluitwerk (uur)',
        'Materialen','Opmerking','Werk gereed','Betaalwijze','Paraaf aanwezig',
        'Tarief eerste 30 min','Tarief per 15 min','Tarief noodsluitwerk/uur','Materialen €','Totaal €'
    ]
    ws.append(headers)
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=RED)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    thin = Side(style='thin', color='D0D0D0')
    for wo in workorders:
        ws.append([
            wo.id, wo.work_date, wo.arrival_time, wo.employee, wo.assistant, wo.opdrachtgever,
            wo.customer_name, wo.work_address, wo.city, wo.phone, wo.email, wo.description,
            wo.duration_minutes, wo.emergency_hours, _materials_text(wo.materials_json), wo.notes,
            'JA' if wo.work_done else 'NEE', wo.payment_method,
            'JA' if wo.signature_data else 'NEE'
        ])
        r = ws.max_row
        ws.cell(r,20, f'=IFERROR(INDEX(\'Tarieven kantoor\'!B:B,MATCH(D{r},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(r,21, f'=IFERROR(INDEX(\'Tarieven kantoor\'!C:C,MATCH(D{r},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(r,22, f'=IFERROR(INDEX(\'Tarieven kantoor\'!D:D,MATCH(D{r},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(r,23, '')
        ws.cell(r,24, f'=IF(M{r}<=30,T{r},T{r}+ROUNDUP((M{r}-30)/15,0)*U{r})+(N{r}*V{r})+W{r}')
        for c in ws[r]:
            c.border = Border(bottom=thin)
            c.alignment = Alignment(vertical='top', wrap_text=True)
        for col in (20,21,22,23,24):
            ws.cell(r,col).number_format = '€ #,##0.00'

    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    widths = [10,12,10,18,18,18,20,28,16,16,24,42,12,16,34,30,12,14,14,18,18,22,14,16]
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.row_dimensions[1].height=34

    tr = wb.create_sheet('Tarieven kantoor')
    tr.append(['Medewerker','Eerste 30 min €','Per extra 15 min €','Noodsluitwerk per uur €'])
    for c in tr[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=DARK)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    tr.append(['Voorbeeld medewerker','','',''])
    tr['A4'] = 'Alleen kantoor vult dit tabblad in. Tarieven worden niet in de app getoond.'
    tr.merge_cells('A4:D4')
    tr['A4'].font = Font(italic=True, color='777777')
    tr.column_dimensions['A'].width=28
    for col in 'BCD': tr.column_dimensions[col].width=24

    info = wb.create_sheet('Uitleg')
    info['A1']='Slotambulance digitale werkbon'
    info['A1'].font=Font(size=18,bold=True,color=RED)
    info['A3']='1. Medewerkers vullen alleen de werkbon in de app in.'
    info['A4']='2. Tarieven blijven verborgen in de app en worden door kantoor in Excel beheerd.'
    info['A5']='3. Het totaal wordt in Excel automatisch berekend op basis van medewerker en duur.'
    info['A6']='4. Materiaalbedragen kunnen kantoor achteraf in kolom W invullen.'
    info.column_dimensions['A'].width=110

    try:
        wb.calculation.fullCalcOnLoad = True
        wb.calculation.forceFullCalc = True
        wb.calculation.calcMode = 'auto'
    except Exception:
        pass

    out = io.BytesIO(); wb.save(out); out.seek(0); return out
