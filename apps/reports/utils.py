"""
EduPrime SMS - Report Card PDF Generator
Uses ReportLab to generate professional PDFs with QR codes
Developer: ElgonNova Tech Solutions
"""
import os
import uuid
import qrcode
from io import BytesIO
from django.conf import settings
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, Image, HRFlowable, KeepTogether)
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics import renderPDF


# ─── Colors ─────────────────────────────────────────────────────────────────
PRIMARY_BLUE = colors.HexColor('#1E3A8A')
GOLD = colors.HexColor('#F59E0B')
GREEN = colors.HexColor('#16A34A')
RED = colors.HexColor('#DC2626')
LIGHT_BLUE = colors.HexColor('#EFF6FF')
LIGHT_GRAY = colors.HexColor('#F8FAFC')
DARK_TEXT = colors.HexColor('#0F172A')
MUTED = colors.HexColor('#64748B')


def generate_qr_code(data: str) -> BytesIO:
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=4, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf


def generate_report_card_pdf(report_card) -> str:
    """
    Generate a professional PDF report card.
    Returns the path to the saved PDF file.
    """
    student = report_card.student
    school = student.school
    term = report_card.term

    # Output path
    output_dir = os.path.join(settings.MEDIA_ROOT, 'report_cards', str(school.id))
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{report_card.report_id}.pdf"
    output_path = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=1.5*cm, bottomMargin=1.5*cm,
        title=f"Report Card — {student.full_name}",
        author=school.name,
    )

    styles = getSampleStyleSheet()
    story = []

    # ── HEADER ────────────────────────────────────────────────────────────
    header_data = [[]]
    # School logo
    if school.logo and os.path.exists(school.logo.path):
        logo_img = Image(school.logo.path, width=2*cm, height=2*cm)
        header_data[0].append(logo_img)
    else:
        header_data[0].append(Paragraph('🏫', ParagraphStyle('logo', fontSize=24, alignment=TA_CENTER)))

    school_info = [
        Paragraph(f'<b>{school.name.upper()}</b>',
                  ParagraphStyle('sname', fontSize=14, textColor=colors.white, alignment=TA_CENTER,
                                 fontName='Helvetica-Bold')),
        Paragraph(school.address,
                  ParagraphStyle('saddr', fontSize=8, textColor=colors.HexColor('#CBD5E1'),
                                 alignment=TA_CENTER)),
        Paragraph(f'Tel: {school.phone}  |  {school.email}',
                  ParagraphStyle('scontact', fontSize=8, textColor=colors.HexColor('#CBD5E1'),
                                 alignment=TA_CENTER)),
    ]
    header_data[0].append(school_info)

    header_table = Table([header_data[0]], colWidths=[2.5*cm, 14*cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PRIMARY_BLUE),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (0,0), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('LEFTPADDING', (0,0), (0,0), 8),
    ]))
    story.append(header_table)

    # ── TITLE BAR ─────────────────────────────────────────────────────────
    title_bar = Table([[
        Paragraph(f'ACADEMIC PROGRESS REPORT — {term.name.upper()} {term.academic_year.year}',
                  ParagraphStyle('title', fontSize=10, textColor=DARK_TEXT,
                                 alignment=TA_CENTER, fontName='Helvetica-Bold',
                                 spaceAfter=0, spaceBefore=0))
    ]], colWidths=[16.5*cm])
    title_bar.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), GOLD),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(title_bar)
    story.append(Spacer(1, 8))

    # ── STUDENT INFO ──────────────────────────────────────────────────────
    def info_cell(label, value):
        return [
            Paragraph(label, ParagraphStyle('lbl', fontSize=7, textColor=MUTED,
                                            fontName='Helvetica-Bold', spaceBefore=0, spaceAfter=0)),
            Paragraph(str(value or '—'), ParagraphStyle('val', fontSize=10, textColor=DARK_TEXT,
                                                        fontName='Helvetica-Bold', spaceBefore=0))
        ]

    info_data = [
        [info_cell('STUDENT NAME', student.full_name), info_cell('ADMISSION NO.', student.admission_number)],
        [info_cell('CLASS/STREAM', student.current_class), info_cell('GENDER', student.get_gender_display())],
        [info_cell('ACADEMIC YEAR', term.academic_year.year), info_cell('POSITION IN CLASS', f"{report_card.position_in_class or '—'} / {report_card.total_students or '—'}")],
    ]
    flat_info = []
    for row in info_data:
        flat_row = []
        for cell in row:
            flat_row.append('\n'.join([p.text for p in cell]) if hasattr(cell[0], 'text') else cell)
        flat_info.append(row)

    # Build info table properly
    info_rows = []
    for row in info_data:
        info_rows.append([Table([[row[0][0]], [row[0][1]]], colWidths=[8*cm]),
                          Table([[row[1][0]], [row[1][1]]], colWidths=[8*cm])])

    student_table = Table(info_rows, colWidths=[8*cm, 8.5*cm])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BLUE),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#BFDBFE')),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#BFDBFE')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(student_table)
    story.append(Spacer(1, 8))

    # ── RESULTS TABLE ─────────────────────────────────────────────────────
    from apps.academics.models import ExamResult
    results = ExamResult.objects.filter(student=student).select_related('subject', 'exam')
    if report_card.exam:
        results = results.filter(exam=report_card.exam)

    result_header = ['SUBJECT', 'CA (30)', 'MID-TERM (30)', 'END-TERM (40)', 'TOTAL (100)', 'GRADE', 'REMARKS']
    result_rows = [result_header]
    for r in results:
        grade = r.compute_grade()
        grade_color = _grade_color(grade)
        result_rows.append([
            r.subject.name,
            str(int(r.marks * 0.3)) if r.marks else '—',
            str(int(r.marks * 0.3)) if r.marks else '—',
            str(int(r.marks * 0.4)) if r.marks else '—',
            f'{float(r.marks):.1f}' if r.marks else '—',
            grade,
            r.remarks or _default_remark(grade),
        ])

    if len(result_rows) == 1:
        result_rows.append(['No results recorded', '', '', '', '', '', ''])

    results_table = Table(result_rows, colWidths=[3.8*cm, 1.8*cm, 2.2*cm, 2.2*cm, 2.2*cm, 1.5*cm, 2.8*cm])
    rs = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_BLUE),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8),
        ('FONTSIZE', (0,1), (-1,-1), 9),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#E2E8F0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_GRAY]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (0,-1), 8),
    ])
    results_table.setStyle(rs)
    story.append(results_table)
    story.append(Spacer(1, 8))

    # ── SUMMARY BOXES ─────────────────────────────────────────────────────
    summary_data = [[
        _summary_box('TOTAL MARKS', str(int(report_card.total_marks or 0)), PRIMARY_BLUE),
        _summary_box('AVERAGE', f"{float(report_card.average_marks or 0):.1f}%", GOLD),
        _summary_box('DIVISION', report_card.division or '—', GREEN),
        _summary_box('POSITION', f"{report_card.position_in_class or '—'}/{report_card.total_students or '—'}", RED),
    ]]
    summary_table = Table(summary_data, colWidths=[4*cm]*4)
    summary_table.setStyle(TableStyle([
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 2),
        ('RIGHTPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 8))

    # ── ATTENDANCE ────────────────────────────────────────────────────────
    from apps.attendance.models import AttendanceRecord
    from django.db.models import Count, Q
    att = AttendanceRecord.objects.filter(student=student, period__isnull=True).aggregate(
        total=Count('id'), present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent'))
    )
    att_pct = round(att['present']/att['total']*100, 1) if att['total'] else 0
    att_data = [[
        Paragraph('<b>ATTENDANCE SUMMARY</b>',
                  ParagraphStyle('ah', fontSize=8, textColor=DARK_TEXT, fontName='Helvetica-Bold')),
        Paragraph(f"Days Present: <b>{att['present']}</b>  |  Days Absent: <b>{att['absent']}</b>  |  Attendance Rate: <b>{att_pct}%</b>",
                  ParagraphStyle('av', fontSize=9, textColor=DARK_TEXT))
    ]]
    att_table = Table(att_data, colWidths=[4*cm, 12.5*cm])
    att_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BLUE),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#BFDBFE')),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(att_table)
    story.append(Spacer(1, 8))

    # ── REMARKS ──────────────────────────────────────────────────────────
    remarks_data = [[
        Table([
            [Paragraph('CLASS TEACHER\'S REMARKS', ParagraphStyle('rl', fontSize=7, textColor=MUTED, fontName='Helvetica-Bold'))],
            [Paragraph(f'<i>{report_card.class_teacher_remarks or "Good performance. Keep up the effort."}</i>',
                       ParagraphStyle('rv', fontSize=9, textColor=DARK_TEXT))]
        ], colWidths=[7.5*cm]),
        Table([
            [Paragraph('HEADTEACHER\'S REMARKS', ParagraphStyle('rl2', fontSize=7, textColor=MUTED, fontName='Helvetica-Bold'))],
            [Paragraph(f'<i>{report_card.headteacher_remarks or "Approved. Continue working hard."}</i>',
                       ParagraphStyle('rv2', fontSize=9, textColor=DARK_TEXT))]
        ], colWidths=[7.5*cm]),
    ]]
    remarks_table = Table(remarks_data, colWidths=[8*cm, 8.5*cm])
    remarks_table.setStyle(TableStyle([
        ('BOX', (0,0), (0,0), 0.5, colors.HexColor('#E2E8F0')),
        ('BOX', (1,0), (1,0), 0.5, colors.HexColor('#E2E8F0')),
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_GRAY),
        ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(remarks_table)
    story.append(Spacer(1, 8))

    # ── SIGNATURES ──────────────────────────────────────────────────────
    sig_data = [[
        _signature_box('Class Teacher', ''),
        _signature_box('Deputy Headteacher', ''),
        _signature_box('Headteacher', ''),
    ]]
    sig_table = Table(sig_data, colWidths=[5.3*cm]*3)
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(sig_table)
    story.append(Spacer(1, 8))

    # ── FOOTER / QR ──────────────────────────────────────────────────────
    verify_url = f"https://verify.eduprime.ug/{report_card.report_id}"
    qr_buf = generate_qr_code(verify_url)
    qr_img = Image(qr_buf, width=1.5*cm, height=1.5*cm)

    footer_data = [[
        qr_img,
        Table([
            [Paragraph(f'<b>Report ID: {report_card.report_id}</b>',
                       ParagraphStyle('rid', fontSize=9, textColor=PRIMARY_BLUE, fontName='Helvetica-Bold'))],
            [Paragraph(f'Scan QR code to verify this document online: {verify_url}',
                       ParagraphStyle('rurl', fontSize=7, textColor=MUTED))],
            [Paragraph(f'Generated: {timezone.now().strftime("%d %B %Y %H:%M")} | OFFICIAL DOCUMENT — NOT VALID WITHOUT SCHOOL STAMP',
                       ParagraphStyle('rgen', fontSize=7, textColor=MUTED))],
        ], colWidths=[12*cm]),
        Table([
            [Paragraph('Powered by', ParagraphStyle('pw', fontSize=7, textColor=MUTED, alignment=TA_RIGHT))],
            [Paragraph('<b>EduPrime SMS</b>', ParagraphStyle('ep', fontSize=8, textColor=PRIMARY_BLUE,
                                                              alignment=TA_RIGHT, fontName='Helvetica-Bold'))],
            [Paragraph('ElgonNova Tech Solutions', ParagraphStyle('en', fontSize=7, textColor=MUTED, alignment=TA_RIGHT))],
        ], colWidths=[3.5*cm]),
    ]]
    footer_table = Table(footer_data, colWidths=[1.8*cm, 12*cm, 3.5*cm])
    footer_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_GRAY),
        ('BOX', (0,0), (-1,-1), 1, PRIMARY_BLUE),
        ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(footer_table)

    doc.build(story)
    return os.path.join('report_cards', str(school.id), filename)


def _summary_box(label, value, bg_color):
    data = [
        [Paragraph(f'<b>{value}</b>', ParagraphStyle('sv', fontSize=16, textColor=colors.white,
                                                      alignment=TA_CENTER, fontName='Helvetica-Bold'))],
        [Paragraph(label, ParagraphStyle('sl', fontSize=7, textColor=colors.HexColor('#E2E8F0'),
                                          alignment=TA_CENTER, fontName='Helvetica-Bold'))],
    ]
    t = Table(data, colWidths=[3.8*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (0,0), 8), ('BOTTOMPADDING', (0,-1), (-1,-1), 6),
        ('TOPPADDING', (0,1), (-1,-1), 0),
        ('ROUNDEDCORNERS', [4]),
    ]))
    return t


def _signature_box(role, name):
    data = [
        [Paragraph('', ParagraphStyle('sigline', fontSize=9))],  # signature space
        [HRFlowable(width='90%', thickness=1, color=PRIMARY_BLUE)],
        [Paragraph(role, ParagraphStyle('sigr', fontSize=8, textColor=MUTED,
                                         alignment=TA_CENTER, fontName='Helvetica-Bold'))],
        [Paragraph(name or '', ParagraphStyle('sign', fontSize=8, alignment=TA_CENTER))],
    ]
    t = Table(data, colWidths=[5*cm])
    t.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (0,0), 20),
    ]))
    return t


def _grade_color(grade):
    if grade in ('D1', 'D2', 'A'): return GREEN
    if grade in ('D3', 'D4', 'B'): return PRIMARY_BLUE
    if grade in ('D5', 'D6', 'C'): return GOLD
    return RED


def _default_remark(grade):
    mapping = {
        'D1': 'Excellent', 'D2': 'Very Good', 'D3': 'Good',
        'D4': 'Credit', 'D5': 'Pass', 'D6': 'Pass',
        'D7': 'Marginal Pass', 'D8': 'Below Expectations', 'F9': 'Fail',
    }
    return mapping.get(grade, '')
