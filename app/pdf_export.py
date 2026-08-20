import base64
import io
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE = Path(__file__).resolve().parent
LOCKIT = BASE / 'static' / 'images' / 'lockit-logo.png'
SLOT = BASE / 'static' / 'images' / 'slotambulance-logo.png'
RED = colors.HexColor('#D51D29')
DARK = colors.HexColor('#171717')
MUTED = colors.HexColor('#6B7280')
LINE = colors.HexColor('#E5E7EB')
LIGHT = colors.HexColor('#F7F7F8')


def _txt(value):
    return str(value or '').strip()


def _materials(raw):
    try:
        items = json.loads(raw or '[]')
    except Exception:
        items = []
    rows = []
    for item in items:
        name = _txt(item.get('name'))
        if name:
            rows.append(f"{item.get('qty', 1)}x {name}")
    return rows


def _signature(data_url):
    if not data_url or ',' not in data_url:
        return None
    try:
        return io.BytesIO(base64.b64decode(data_url.split(',', 1)[1]))
    except Exception:
        return None


def build_workorder_pdf(wo):
    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
                            topMargin=14*mm, bottomMargin=15*mm,
                            title=f'Werkbon {wo.id}', author='Slotambulance')
    styles = getSampleStyleSheet()
    body = ParagraphStyle('Body', parent=styles['BodyText'], fontName='Helvetica', fontSize=9.5,
                          leading=13, textColor=DARK)
    small = ParagraphStyle('Small', parent=body, fontSize=8, leading=10, textColor=MUTED)
    label = ParagraphStyle('Label', parent=small, fontName='Helvetica-Bold', fontSize=7.5,
                           leading=9, textTransform='uppercase', spaceAfter=2)
    value = ParagraphStyle('Value', parent=body, fontName='Helvetica-Bold', fontSize=9.5, leading=12)
    section = ParagraphStyle('Section', parent=body, fontName='Helvetica-Bold', fontSize=11,
                             leading=14, textColor=DARK, spaceBefore=4, spaceAfter=7)
    title = ParagraphStyle('Title', parent=body, fontName='Helvetica-Bold', fontSize=21,
                           leading=24, textColor=DARK)
    right = ParagraphStyle('Right', parent=body, alignment=TA_RIGHT, fontSize=9, leading=12)

    story = []
    logos = []
    if LOCKIT.exists(): logos.append(Image(str(LOCKIT), width=37*mm, height=14*mm, kind='proportional'))
    else: logos.append(Paragraph('<b>LOCKIT</b>', value))
    if SLOT.exists(): logos.append(Image(str(SLOT), width=48*mm, height=14*mm, kind='proportional'))
    else: logos.append(Paragraph('<b>SLOTAMBULANCE</b>', value))
    logo_table = Table([[logos[0], logos[1], Paragraph(f'<b>WERKBON</b><br/><font color="#6B7280">#{wo.id}</font>', right)]],
                       colWidths=[42*mm, 55*mm, 81*mm])
    logo_table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(2,0),(2,0),'RIGHT'),
                                    ('LINEBELOW',(0,0),(-1,-1),1.2,RED),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story += [logo_table, Spacer(1, 7*mm)]

    story.append(Paragraph('Digitale werkbon', title))
    story.append(Paragraph('Overzicht van de uitgevoerde werkzaamheden en registratie op locatie.', small))
    story.append(Spacer(1, 5*mm))

    def info_cell(lbl, val):
        return [Paragraph(lbl, label), Paragraph(_txt(val) or '—', value)]

    meta = Table([[info_cell('Datum', wo.work_date), info_cell('Aankomst', wo.arrival_time),
                   info_cell('Medewerker', wo.employee), info_cell('Assistentie', wo.assistant)]],
                 colWidths=[44.5*mm]*4)
    meta.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('BOX',(0,0),(-1,-1),0.5,LINE),
                              ('INNERGRID',(0,0),(-1,-1),0.5,LINE),('VALIGN',(0,0),(-1,-1),'TOP'),
                              ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
                              ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story += [meta, Spacer(1, 5*mm)]

    story.append(Paragraph('Klant & locatie', section))
    customer = Table([
        [info_cell('Klant', wo.customer_name), info_cell('Opdrachtgever', wo.opdrachtgever)],
        [info_cell('Werkadres', wo.work_address), info_cell('Plaats', wo.city)],
        [info_cell('Telefoon', wo.phone), info_cell('E-mail', wo.email)],
    ], colWidths=[89*mm,89*mm])
    customer.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.5,LINE),('INNERGRID',(0,0),(-1,-1),0.5,LINE),
                                  ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),
                                  ('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),
                                  ('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story += [customer, Spacer(1, 5*mm)]

    story.append(Paragraph('Uitgevoerde werkzaamheden', section))
    desc = Paragraph(_txt(wo.description).replace('\n','<br/>') or '—', body)
    desc_box = Table([[desc]], colWidths=[178*mm])
    desc_box.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('BOX',(0,0),(-1,-1),0.5,LINE),
                                  ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
                                  ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
    story += [desc_box, Spacer(1, 4*mm)]

    mats = _materials(wo.materials_json)
    mat_text = '<br/>'.join(mats) if mats else 'Geen materialen geregistreerd'
    detail = Table([
        [info_cell('Duur', f'{int(wo.duration_minutes or 0)} minuten'), info_cell('Noodsluitwerk', f'{wo.emergency_hours or 0} uur')],
        [[Paragraph('MATERIALEN', label), Paragraph(mat_text, body)], [Paragraph('OPMERKING', label), Paragraph(_txt(wo.notes) or '—', body)]],
    ], colWidths=[89*mm,89*mm])
    detail.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.5,LINE),('INNERGRID',(0,0),(-1,-1),0.5,LINE),
                                ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),
                                ('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),
                                ('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story += [detail, Spacer(1, 5*mm)]

    story.append(Paragraph('Afronding', section))
    status = 'Ja' if wo.work_done else 'Nee'
    finish = Table([[info_cell('Werk gereed', status), info_cell('Betaalwijze', wo.payment_method)]], colWidths=[89*mm,89*mm])
    finish.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('BOX',(0,0),(-1,-1),0.5,LINE),
                                ('INNERGRID',(0,0),(-1,-1),0.5,LINE),('LEFTPADDING',(0,0),(-1,-1),8),
                                ('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),
                                ('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story += [finish, Spacer(1, 5*mm)]

    sig = _signature(wo.signature_data)
    sig_items = [Paragraph('HANDTEKENING KLANT', label)]
    if sig:
        sig_items.append(Image(sig, width=55*mm, height=22*mm, kind='proportional'))
    else:
        sig_items.append(Paragraph('Geen handtekening geregistreerd', small))
    sigbox = Table([[sig_items]], colWidths=[178*mm], rowHeights=[30*mm])
    sigbox.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.5,LINE),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                                ('LEFTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),7)]))
    story += [sigbox, Spacer(1, 5*mm), Paragraph('Deze werkbon is digitaal vastgelegd op locatie.', small)]

    doc.build(story)
    out.seek(0)
    return out
