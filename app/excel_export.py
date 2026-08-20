import io
import json
from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Side

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / 'excel_templates' / 'Slotambulance_Werkbon.xlsx'


def _materials_text(raw):
    try:
        materials = json.loads(raw or '[]')
    except (TypeError, json.JSONDecodeError):
        materials = []
    parts = []
    for material in materials:
        qty = material.get('qty', 1)
        name = (material.get('name') or '').strip()
        if name:
            parts.append(f'{qty}x {name}')
    return '; '.join(parts)


def _clear_export_rows(ws):
    """Houd de opmaak/kopregel van de aangeleverde template intact."""
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row - 1)


def build_workbook(workorders):
    # De meegestuurde Slotambulance Excel is de bron voor de vormgeving.
    wb = load_workbook(TEMPLATE)
    ws = wb['Werkbonnen']
    _clear_export_rows(ws)

    thin = Side(style='thin', color='D0D0D0')

    for wo in workorders:
        row_number = ws.max_row + 1
        values = [
            wo.id,
            wo.work_date,
            wo.arrival_time,
            wo.employee,
            wo.assistant,
            wo.opdrachtgever,
            wo.customer_name,
            wo.work_address,
            wo.city,
            wo.phone,
            wo.email,
            wo.description,
            wo.duration_minutes,
            wo.emergency_hours,
            _materials_text(wo.materials_json),
            wo.notes,
            'JA' if wo.work_done else 'NEE',
            wo.payment_method,
            'JA' if wo.signature_data else 'NEE',
        ]

        for col, value in enumerate(values, 1):
            ws.cell(row_number, col, value)

        # Kantoortarieven worden opgehaald uit het aparte tabblad.
        # INDEX/MATCH werkt ook in oudere Excel-versies.
        ws.cell(row_number, 20, f'=IFERROR(INDEX(\'Tarieven kantoor\'!B:B,MATCH(D{row_number},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(row_number, 21, f'=IFERROR(INDEX(\'Tarieven kantoor\'!C:C,MATCH(D{row_number},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(row_number, 22, f'=IFERROR(INDEX(\'Tarieven kantoor\'!D:D,MATCH(D{row_number},\'Tarieven kantoor\'!A:A,0)),"")')
        ws.cell(row_number, 23, '')
        ws.cell(
            row_number,
            24,
            f'=IF(M{row_number}<=30,T{row_number},T{row_number}+ROUNDUP((M{row_number}-30)/15,0)*U{row_number})+(N{row_number}*V{row_number})+W{row_number}'
        )

        # Zelfde nette rijopmaak als de aangeleverde Excel.
        for cell in ws[row_number]:
            cell.border = Border(bottom=thin)
            cell.alignment = Alignment(vertical='top', wrap_text=True)

        # Datum/tijd en bedragen netjes presenteren.
        ws.cell(row_number, 2).number_format = 'dd-mm-yyyy'
        ws.cell(row_number, 3).number_format = 'hh:mm'
        for col in (20, 21, 22, 23, 24):
            ws.cell(row_number, col).number_format = '€ #,##0.00'

    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = f'A1:X{max(1, ws.max_row)}'

    # Formules opnieuw laten berekenen wanneer kantoor het bestand opent.
    try:
        wb.calculation.fullCalcOnLoad = True
        wb.calculation.forceFullCalc = True
        wb.calculation.calcMode = 'auto'
    except Exception:
        pass

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out
