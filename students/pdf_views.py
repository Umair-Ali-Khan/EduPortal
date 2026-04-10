import io
from datetime import date
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable
)
from .models import Student, Result

DARK     = colors.HexColor('#1a1917')
MUTED    = colors.HexColor('#888888')
LIGHT_BG = colors.HexColor('#f8f6f1')
BORDER   = colors.HexColor('#e8e4da')
PASS_BG  = colors.HexColor('#eaf3de')
PASS_FG  = colors.HexColor('#3b6d11')
WARN_BG  = colors.HexColor('#faeeda')
WARN_FG  = colors.HexColor('#854f0b')
FAIL_BG  = colors.HexColor('#fcebeb')
FAIL_FG  = colors.HexColor('#a32d2d')
ACCENT   = colors.HexColor('#3c3489')
WHITE    = colors.white


def grade_colors(score):
    if score >= 70: return PASS_BG, PASS_FG
    if score >= 50: return WARN_BG, WARN_FG
    return FAIL_BG, FAIL_FG


def score_to_grade(s):
    if s >= 90: return 'A'
    if s >= 80: return 'B'
    if s >= 70: return 'C'
    if s >= 60: return 'D'
    return 'F'


def score_to_status(s):
    if s >= 70: return 'Passing'
    if s >= 55: return 'At Risk'
    return 'Failing'


@login_required
def student_result_pdf(request, pk):
    student = get_object_or_404(
        Student.objects.select_related('department').prefetch_related(
            Prefetch('results', queryset=Result.objects.select_related('course')
                     .order_by('course__semester', 'course__code'))
        ), pk=pk
    )

    results    = list(student.results.all())
    total_cred = sum(r.course.credits for r in results)
    weighted   = sum(r.score * r.course.credits for r in results)
    avg_score  = round(weighted / total_cred) if total_cred else 0
    passed     = sum(1 for r in results if r.score >= 50)
    failed     = len(results) - passed

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=18*mm,  bottomMargin=18*mm)
    W     = doc.width
    story = []

    base = getSampleStyleSheet()
    def sty(name, **kw):
        return ParagraphStyle(name, parent=base['Normal'], **kw)

    H2   = sty('H2', fontSize=11, textColor=DARK, fontName='Helvetica-Bold',
                spaceBefore=14, spaceAfter=6)
    BODY = sty('BODY', fontSize=9, textColor=DARK, leading=14)

    # Header banner
    header_tbl = Table([[
        Paragraph('EduPortal', sty('logo', fontSize=14, textColor=WHITE,
                                    fontName='Helvetica-Bold')),
        Paragraph('Academic Result Transcript',
                  sty('hdr', fontSize=9,
                      textColor=colors.HexColor('#ccccff'),
                      alignment=TA_RIGHT)),
    ]], colWidths=[W*0.6, W*0.4])
    header_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0),(-1,-1), ACCENT),
        ('TOPPADDING',   (0,0),(-1,-1), 10),
        ('BOTTOMPADDING',(0,0),(-1,-1), 10),
        ('LEFTPADDING',  (0,0),(0,-1),  14),
        ('RIGHTPADDING', (-1,0),(-1,-1),14),
        ('VALIGN',       (0,0),(-1,-1), 'MIDDLE'),
    ]))
    story += [header_tbl, Spacer(1, 10*mm)]

    # Student info
    def cell(text, bold=False, color=DARK):
        return Paragraph(text, sty('ic', fontSize=9, textColor=color,
                                    fontName='Helvetica-Bold' if bold else 'Helvetica'))

    info_rows = [
        ['Student Name', student.name,           'Student ID', student.student_id],
        ['Department',   str(student.department), 'Year',       f'Year {student.year}'],
        ['Email',        student.email,           'Enrolled',   str(student.enrolled)],
        ['Academic Year','2024-25',               'Generated',  date.today().strftime('%d %b %Y')],
    ]
    info_data = [[cell(l1,color=MUTED), cell(v1,bold=True),
                  cell(l2,color=MUTED), cell(v2,bold=True)]
                 for l1,v1,l2,v2 in info_rows]

    info_tbl = Table(info_data, colWidths=[W*0.18,W*0.32,W*0.18,W*0.32])
    info_tbl.setStyle(TableStyle([
        ('ROWBACKGROUNDS',(0,0),(-1,-1),[LIGHT_BG, WHITE]),
        ('TOPPADDING',   (0,0),(-1,-1), 6),
        ('BOTTOMPADDING',(0,0),(-1,-1), 6),
        ('LEFTPADDING',  (0,0),(-1,-1), 10),
        ('RIGHTPADDING', (0,0),(-1,-1), 10),
        ('GRID',         (0,0),(-1,-1), 0.4, BORDER),
    ]))
    story += [info_tbl, Spacer(1, 8*mm)]

    # Summary stats
    bg, fg = grade_colors(avg_score)
    stat_items = [
        ('Average Score', f'{avg_score}%',           None,    None),
        ('Grade',         score_to_grade(avg_score),  None,    None),
        ('Status',        score_to_status(avg_score), bg,      fg),
        ('Courses',       str(len(results)),           None,    None),
        ('Credits',       str(total_cred),             None,    None),
        ('Passed',        str(passed),                 PASS_BG, PASS_FG),
        ('Failed',        str(failed),
         FAIL_BG if failed else LIGHT_BG, FAIL_FG if failed else DARK),
    ]

    stat_data = [[
        Table([
            [Paragraph(label, sty('sl', fontSize=7, textColor=MUTED,
                                   fontName='Helvetica', alignment=TA_CENTER))],
            [Paragraph(value, sty('sv', fontSize=14, textColor=vfg or DARK,
                                   fontName='Helvetica-Bold', alignment=TA_CENTER))],
        ], colWidths=[W/7 - 3], rowHeights=[14, 20])
        for label, value, vbg, vfg in stat_items
    ]]
    stat_tbl = Table(stat_data, colWidths=[W/7]*7)
    stat_tbl.setStyle(TableStyle(
        [('BACKGROUND', (i,0),(i,0), stat_items[i][2] or LIGHT_BG)
         for i in range(len(stat_items))] +
        [('TOPPADDING',   (0,0),(-1,-1), 8),
         ('BOTTOMPADDING',(0,0),(-1,-1), 8),
         ('GRID',         (0,0),(-1,-1), 0.4, BORDER)]
    ))
    story += [stat_tbl, Spacer(1, 8*mm)]

    # Results table
    story.append(Paragraph('Course Results', H2))

    col_widths = [W*0.30,W*0.09,W*0.07,W*0.08,W*0.10,W*0.08,W*0.09,W*0.19]
    thead = [Paragraph(t, sty('th', fontSize=8, textColor=MUTED,
                                fontName='Helvetica-Bold', alignment=al))
             for t, al in [
                 ('Course Name',TA_LEFT),('Code',TA_LEFT),
                 ('Credits',TA_CENTER),('Semester',TA_CENTER),
                 ('Score',TA_CENTER),('Grade',TA_CENTER),
                 ('Status',TA_CENTER),('Remarks',TA_LEFT)]]
    rows = [thead]
    row_styles = []
    row_idx = 1

    semesters = {}
    for r in results:
        semesters.setdefault(r.course.semester, []).append(r)

    for sem_num in sorted(semesters.keys()):
        rows.append([Paragraph(f'Semester {sem_num}',
                               sty('sd', fontSize=8, textColor=ACCENT,
                                   fontName='Helvetica-Bold')),
                     '','','','','','',''])
        row_styles += [
            ('BACKGROUND',(0,row_idx),(-1,row_idx), colors.HexColor('#eeedfe')),
            ('SPAN',      (0,row_idx),(-1,row_idx)),
            ('LEFTPADDING',(0,row_idx),(-1,row_idx), 10),
        ]
        row_idx += 1

        for r in semesters[sem_num]:
            rbg, rfg = grade_colors(r.score)
            def cp(text, al=TA_LEFT, bold=False, c=DARK):
                return Paragraph(text, sty('cp', fontSize=8.5, textColor=c,
                                            fontName='Helvetica-Bold' if bold else 'Helvetica',
                                            alignment=al))
            rows.append([
                cp(r.course.name),
                cp(r.course.code, c=MUTED),
                cp(str(r.course.credits), al=TA_CENTER),
                cp(f'Sem {r.course.semester}', al=TA_CENTER, c=MUTED),
                cp(f'{r.score}%', al=TA_CENTER, bold=True),
                cp(r.grade, al=TA_CENTER, bold=True, c=rfg),
                cp('Pass' if r.passed else 'Fail', al=TA_CENTER, c=rfg),
                cp(r.remarks or '—', c=MUTED),
            ])
            row_styles.append(('BACKGROUND',(4,row_idx),(6,row_idx), rbg))
            row_idx += 1

    results_tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    results_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0),(-1,0),  LIGHT_BG),
        ('TOPPADDING',   (0,0),(-1,-1), 6),
        ('BOTTOMPADDING',(0,0),(-1,-1), 6),
        ('LEFTPADDING',  (0,0),(-1,-1), 6),
        ('RIGHTPADDING', (0,0),(-1,-1), 6),
        ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE, LIGHT_BG]),
        ('VALIGN',       (0,0),(-1,-1), 'MIDDLE'),
        ('LINEBELOW',    (0,0),(-1,0),  0.8, BORDER),
    ] + row_styles))
    story += [results_tbl, Spacer(1, 10*mm)]

    # Score bars
    story.append(Paragraph('Score Overview', H2))
    bar_rows = []
    for r in results:
        rbg, rfg = grade_colors(r.score)
        fill_w  = max(int((r.score / 100) * (W * 0.45)), 2)
        empty_w = max(int(W * 0.45 - fill_w), 0)
        bar = Table([['', '']], colWidths=[fill_w, empty_w], rowHeights=[8])
        bar.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(0,0), rfg),
            ('BACKGROUND',(1,0),(1,0), BORDER),
            ('TOPPADDING',   (0,0),(-1,-1), 0),
            ('BOTTOMPADDING',(0,0),(-1,-1), 0),
            ('LEFTPADDING',  (0,0),(-1,-1), 0),
            ('RIGHTPADDING', (0,0),(-1,-1), 0),
        ]))
        bar_rows.append([
            Paragraph(r.course.code,  sty('bc', fontSize=8,  textColor=MUTED, fontName='Courier')),
            Paragraph(r.course.name,  sty('bn', fontSize=8.5,textColor=DARK)),
            bar,
            Paragraph(f'{r.score}%',  sty('bs', fontSize=9,  textColor=rfg,
                                           fontName='Helvetica-Bold', alignment=TA_RIGHT)),
            Paragraph(r.grade,        sty('bg', fontSize=9,  textColor=rfg,
                                           fontName='Helvetica-Bold', alignment=TA_CENTER)),
        ])

    bar_tbl = Table(bar_rows, colWidths=[W*0.10,W*0.30,W*0.45,W*0.08,W*0.07])
    bar_tbl.setStyle(TableStyle([
        ('TOPPADDING',   (0,0),(-1,-1), 5),
        ('BOTTOMPADDING',(0,0),(-1,-1), 5),
        ('LEFTPADDING',  (0,0),(-1,-1), 6),
        ('RIGHTPADDING', (0,0),(-1,-1), 6),
        ('LINEBELOW',    (0,0),(-1,-1), 0.3, BORDER),
        ('VALIGN',       (0,0),(-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS',(0,0),(-1,-1),[WHITE, LIGHT_BG]),
    ]))
    story += [bar_tbl, Spacer(1, 10*mm)]

    # Footer
    story.append(HRFlowable(width='100%', thickness=0.5, color=BORDER))
    story.append(Spacer(1, 3*mm))
    footer = Table([[
        Paragraph('EduPortal — Academic Records System',
                  sty('fl', fontSize=8, textColor=MUTED)),
        Paragraph(f"Generated on {date.today().strftime('%d %B %Y')} · Confidential",
                  sty('fr', fontSize=8, textColor=MUTED, alignment=TA_RIGHT)),
    ]], colWidths=[W*0.5, W*0.5])
    footer.setStyle(TableStyle([
        ('TOPPADDING',   (0,0),(-1,-1), 0),
        ('BOTTOMPADDING',(0,0),(-1,-1), 0),
        ('LEFTPADDING',  (0,0),(-1,-1), 0),
        ('RIGHTPADDING', (0,0),(-1,-1), 0),
    ]))
    story.append(footer)

    doc.build(story)
    buf.seek(0)
    filename = f"result_{student.student_id}_{date.today().isoformat()}.pdf"
    return FileResponse(buf, as_attachment=True, filename=filename,
                        content_type='application/pdf')