"""PDF invoice generation using ReportLab."""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether,
)
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER

# Wanderlust Finance palette
PRIMARY = HexColor('#003566')   # ocean blue
ACCENT = HexColor('#FF6B35')    # sunset orange
GOLD = HexColor('#FFD166')
SUCCESS = HexColor('#06D6A0')
DANGER = HexColor('#EF233C')
TEXT_SECONDARY = HexColor('#6B8CAE')
BORDER = HexColor('#d5e1ee')
SURFACE = HexColor('#F0F4F8')


def _styles():
    base = getSampleStyleSheet()
    s = {
        'h1': ParagraphStyle('h1', parent=base['Heading1'], fontName='Helvetica-Bold',
                             fontSize=24, textColor=PRIMARY, spaceAfter=4),
        'h2': ParagraphStyle('h2', parent=base['Heading2'], fontName='Helvetica-Bold',
                             fontSize=14, textColor=PRIMARY, spaceAfter=6),
        'h3': ParagraphStyle('h3', parent=base['Heading3'], fontName='Helvetica-Bold',
                             fontSize=10, textColor=ACCENT, spaceAfter=4,
                             alignment=TA_LEFT),
        'body': ParagraphStyle('body', parent=base['BodyText'], fontName='Helvetica',
                               fontSize=10, leading=14, textColor=PRIMARY),
        'small': ParagraphStyle('small', parent=base['BodyText'], fontName='Helvetica',
                                fontSize=8, leading=11, textColor=TEXT_SECONDARY),
        'right': ParagraphStyle('right', parent=base['BodyText'], fontName='Helvetica',
                                fontSize=10, leading=14, textColor=PRIMARY, alignment=TA_RIGHT),
        'right_bold': ParagraphStyle('right_bold', parent=base['BodyText'],
                                     fontName='Helvetica-Bold', fontSize=11, leading=15,
                                     textColor=PRIMARY, alignment=TA_RIGHT),
        'tag': ParagraphStyle('tag', parent=base['BodyText'], fontName='Helvetica-Bold',
                              fontSize=9, textColor=PRIMARY, alignment=TA_CENTER,
                              backColor=GOLD, borderPadding=(4, 8, 4, 8)),
        'invoice_num': ParagraphStyle('invoice_num', parent=base['Heading1'],
                                      fontName='Helvetica-Bold', fontSize=18,
                                      textColor=ACCENT, alignment=TA_RIGHT),
    }
    return s


def _draw_page_frame(canvas, doc):
    """Top accent strip + footer."""
    width, height = A4
    # Top orange strip
    canvas.setFillColor(ACCENT)
    canvas.rect(0, height - 6 * mm, width, 6 * mm, stroke=0, fill=1)
    # Footer
    canvas.setFillColor(TEXT_SECONDARY)
    canvas.setFont('Helvetica', 8)
    canvas.drawCentredString(width / 2, 12 * mm,
        '✈️ Trip Wallet — Travel Together. Split Fairly.  '
        '|  noreply@tripwallet.app  |  www.tripwallet.app  '
        '|  This is a DEMO invoice for educational use.')
    canvas.drawCentredString(width / 2, 7 * mm,
        f'Page {doc.page}')


def generate_invoice_pdf(payment):
    """Generate a PDF invoice for a Payment object. Returns BytesIO."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=22 * mm,
        title=f'Invoice {payment.transaction_id}',
        author='Trip Wallet',
    )
    s = _styles()
    story = []
    user = payment.user
    plan = payment.plan
    sub = payment.subscription

    # ============ Header: brand left, invoice no right ============
    header_data = [[
        Paragraph(
            '<font color="#003566"><b>✈️ Trip Wallet</b></font><br/>'
            '<font size="9" color="#6B8CAE">Travel Together. Split Fairly.</font>',
            s['h1']
        ),
        Paragraph(f'<b>INVOICE</b><br/>'
                  f'<font size="11" color="#003566">{payment.transaction_id}</font>',
                  s['invoice_num']),
    ]]
    header = Table(header_data, colWidths=[100 * mm, 70 * mm])
    header.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header)
    story.append(Spacer(1, 4 * mm))

    # Demo notice ribbon
    demo_table = Table([[Paragraph(
        '<b>⚠️ DEMO INVOICE</b> — This is an educational simulation. No real money was charged. '
        'Card numbers were never stored beyond last 4 digits.', s['body']
    )]], colWidths=[170 * mm])
    demo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), HexColor('#FFF4E0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), PRIMARY),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('LINEBEFORE', (0, 0), (0, -1), 4, ACCENT),
    ]))
    story.append(demo_table)
    story.append(Spacer(1, 6 * mm))

    # ============ From / To ============
    from_to_data = [[
        Paragraph('<b>FROM</b>', s['h3']),
        Paragraph('<b>BILL TO</b>', s['h3']),
    ], [
        Paragraph(
            'Trip Wallet (Demo)<br/>'
            'A BCA Final-Year Project<br/>'
            'support@tripwallet.app<br/>'
            'GSTIN: DEMO-NOT-REAL', s['body']
        ),
        Paragraph(
            f'<b>{user.get_display_name()}</b><br/>'
            f'@{user.username}<br/>'
            f'{user.email}<br/>'
            f'Phone: {user.user_phone}', s['body']
        ),
    ]]
    from_to = Table(from_to_data, colWidths=[85 * mm, 85 * mm])
    from_to.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (0, 0), 4),
    ]))
    story.append(from_to)
    story.append(Spacer(1, 6 * mm))

    # ============ Invoice meta ============
    meta_rows = [
        ['Invoice Date', payment.created_at.strftime('%d %B %Y')],
        ['Transaction ID', payment.transaction_id],
        ['Payment Method', payment.get_payment_method_display()],
        ['Status', payment.get_status_display().upper()],
    ]
    if payment.card_last4:
        meta_rows.append(['Card', f'•••• •••• •••• {payment.card_last4}'])
    if payment.upi_id:
        meta_rows.append(['UPI ID', payment.upi_id])
    if payment.completed_at:
        meta_rows.append(['Completed At', payment.completed_at.strftime('%d %b %Y, %H:%M')])

    meta = Table(meta_rows, colWidths=[45 * mm, 125 * mm])
    meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), SURFACE),
        ('TEXTCOLOR', (0, 0), (0, -1), PRIMARY),
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
        ('TEXTCOLOR', (1, 0), (1, -1), PRIMARY),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
    ]))
    story.append(meta)
    story.append(Spacer(1, 8 * mm))

    # ============ Line items ============
    cycle_label = (payment.billing_cycle or 'monthly').title()
    duration_days = sub.expires_at if sub else None
    if sub:
        period_str = (
            f'{sub.started_at.strftime("%d %b %Y")} '
            f'→ {sub.expires_at.strftime("%d %b %Y")}'
        )
    else:
        period_str = '—'

    items_header = ['Description', 'Cycle', 'Period', 'Amount']
    items_rows = [items_header]
    items_rows.append([
        Paragraph(
            f'<b>{plan.icon} {plan.name} Plan</b><br/>'
            f'<font color="#6B8CAE" size="9">{plan.description}</font>',
            s['body']
        ),
        Paragraph(cycle_label, s['body']),
        Paragraph(period_str, s['body']),
        Paragraph(f'₹{payment.amount:,.2f}', s['right']),
    ])

    items = Table(items_rows, colWidths=[80 * mm, 22 * mm, 40 * mm, 28 * mm])
    items.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#FFFFFF')),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('ALIGN', (-1, 0), (-1, 0), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        # Body
        ('VALIGN', (0, 1), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
    ]))
    story.append(items)
    story.append(Spacer(1, 4 * mm))

    # ============ Totals ============
    totals_rows = [
        ['Subtotal', f'₹{payment.amount:,.2f}'],
        ['Tax (Demo)', '₹0.00'],
        ['Discount', '₹0.00'],
        ['', ''],
        ['Total Paid', f'₹{payment.amount:,.2f}'],
    ]
    totals = Table(totals_rows, colWidths=[140 * mm, 30 * mm])
    totals.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -2), 'Helvetica', 10),
        ('TEXTCOLOR', (0, 0), (-1, -2), PRIMARY),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        # total row
        ('BACKGROUND', (0, -1), (-1, -1), ACCENT),
        ('TEXTCOLOR', (0, -1), (-1, -1), HexColor('#FFFFFF')),
        ('FONT', (0, -1), (-1, -1), 'Helvetica-Bold', 12),
        ('TOPPADDING', (0, -1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
        ('LINEABOVE', (0, -1), (-1, -1), 1, ACCENT),
    ]))
    story.append(totals)
    story.append(Spacer(1, 10 * mm))

    # Status badge
    status_colors = {
        'success': SUCCESS, 'pending': GOLD, 'failed': DANGER, 'refunded': TEXT_SECONDARY,
    }
    status_color = status_colors.get(payment.status, TEXT_SECONDARY)
    status_table = Table([[
        Paragraph(f'<font color="white"><b>STATUS: {payment.get_status_display().upper()}</b></font>',
                  ParagraphStyle('s', fontName='Helvetica-Bold', fontSize=11,
                                 alignment=TA_CENTER)),
    ]], colWidths=[170 * mm])
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), status_color),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(status_table)
    story.append(Spacer(1, 8 * mm))

    # ============ Notes ============
    story.append(Paragraph('<b>Notes</b>', s['h3']))
    notes_text = (
        payment.notes or
        'Thank you for your subscription. This subscription auto-renews unless cancelled. '
        'For questions, please contact support@tripwallet.app.'
    )
    story.append(Paragraph(notes_text, s['body']))
    story.append(Spacer(1, 4 * mm))

    # ============ Terms ============
    story.append(Paragraph('<b>Terms &amp; Conditions</b>', s['h3']))
    story.append(Paragraph(
        '1. This is an auto-generated invoice — no signature required.<br/>'
        '2. All amounts are in Indian Rupees (INR).<br/>'
        '3. This is a DEMO invoice for educational purposes. '
        'No actual financial transaction has occurred.<br/>'
        '4. Card details are never stored. Only the last 4 digits are retained for receipts.<br/>'
        '5. To cancel: visit /payments/subscription/ — access continues until expiry.',
        s['small']
    ))

    doc.build(story, onFirstPage=_draw_page_frame, onLaterPages=_draw_page_frame)
    buf.seek(0)
    return buf
