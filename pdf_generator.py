"""
PDF GENERATOR - COMPLETE WORKING VERSION
FIXED: MCQ options now correctly show FULL TEXT for Part A
Core structure NOT changed
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors
import os


def generate_pdf(question_paper, output_dir='outputs'):
    os.makedirs(output_dir, exist_ok=True)

    subject = question_paper.get('subject', 'Question_Paper')
    safe_subject = "".join(c for c in subject if c.isalnum() or c in (' ', '_')).strip()
    filename = f"{safe_subject.replace(' ', '_')}_Question_Paper.pdf"
    filepath = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )

    story = []
    styles = getSampleStyleSheet()
    add_custom_styles(styles)

    add_header(story, styles, question_paper)

    for part_name in ['A', 'B', 'C']:
        if part_name in question_paper.get('parts', {}):
            part_data = question_paper['parts'][part_name]
            add_part(story, styles, part_name, part_data)

    doc.build(story)

    print(f"✓ PDF generated: {filepath}")
    return filepath


def add_custom_styles(styles):

    styles.add(ParagraphStyle(
        name='CollegeName',
        fontSize=16,
        spaceAfter=8,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='ExamTitle',
        fontSize=14,
        spaceAfter=10,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='InfoLine',
        fontSize=11,
        spaceAfter=4,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))

    styles.add(ParagraphStyle(
        name='PartHeading',
        fontSize=12,
        spaceAfter=6,
        spaceBefore=15,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    ))

    styles.add(ParagraphStyle(
        name='Instruction',
        fontSize=10,
        spaceAfter=10,
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique'
    ))

    styles.add(ParagraphStyle(
        name='QuestionText',
        fontSize=11,
        spaceAfter=4,
        spaceBefore=4,
        fontName='Helvetica',
        leading=16
    ))

    styles.add(ParagraphStyle(
        name='MCQOption',
        fontSize=11,
        spaceAfter=4,
        spaceBefore=2,
        fontName='Helvetica',
        leading=16,
        leftIndent=20
    ))

    styles.add(ParagraphStyle(
        name='ORText',
        fontSize=11,
        spaceAfter=6,
        spaceBefore=6,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    ))


def add_header(story, styles, question_paper):

    story.append(Paragraph("GOVERNMENT ARTS AND SCIENCE COLLEGE, AVINASHI", styles['CollegeName']))
    story.append(Spacer(1, 0.1 * inch))

    exam_type = question_paper.get('exam_type', 'university')
    title = "Internal Examination" if exam_type == 'internal' else "Model / University Examination"
    story.append(Paragraph(title, styles['ExamTitle']))
    story.append(Spacer(1, 0.15 * inch))

    dept = question_paper.get('department', 'CS')
    subject = question_paper.get('subject', 'Subject')
    marks = question_paper.get('total_marks', 30)

    info = f"Department: {dept} | Subject: {subject} | Total Marks: {marks}"
    story.append(Paragraph(info, styles['InfoLine']))

    duration = "1.5 Hours" if exam_type == 'internal' else "3 Hours"
    story.append(Paragraph(f"Duration: {duration}", styles['InfoLine']))
    story.append(Spacer(1, 0.25 * inch))


def add_part(story, styles, part_name, part_data):

    num_q = part_data.get('num_questions', 0)
    marks_each = part_data.get('marks_per_question', 0)
    total = num_q * marks_each

    heading = f"PART {part_name} ({num_q} × {marks_each} = {total} Marks)"
    story.append(Paragraph(heading, styles['PartHeading']))

    if part_name == 'A':
        instr = "<i>Answer ALL questions</i>"
    else:
        instr = f"<i>Answer any {num_q} questions</i>"

    story.append(Paragraph(instr, styles['Instruction']))
    story.append(Spacer(1, 0.15 * inch))

    for q in part_data.get('questions', []):
        q_type = q.get('type', 'MCQ')

        if q_type == 'MCQ':
            add_mcq_question(story, styles, q)
        elif q_type == 'EITHER_OR':
            add_either_or_question(story, styles, q)
        else:
            add_simple_question(story, styles, q)


# =========================================================
# ✅ FIXED FUNCTION (ONLY CHANGE MADE HERE)
# =========================================================

def add_mcq_question(story, styles, q):

    num = q.get('question_number', 1)
    text = q.get('question', '')
    options = q.get('options', {})
    bloom = q.get('bloom_level', 'Remember')
    marks = q.get('marks', 1)

    header = f"<b>Q{num}. [{bloom}]</b> ({marks} Mark)"
    story.append(Paragraph(header, styles['QuestionText']))
    story.append(Spacer(1, 0.05 * inch))

    story.append(Paragraph(text, styles['QuestionText']))
    story.append(Spacer(1, 0.1 * inch))

    # 🔥 FIX: Handle dictionary properly
    if isinstance(options, dict) and options:
        for label, option_text in options.items():
            full_text = f"{label}) {option_text}"
            story.append(Paragraph(full_text, styles['MCQOption']))
    else:
        # fallback if options missing
        for letter in ['A', 'B', 'C', 'D']:
            story.append(Paragraph(f"{letter}) Option {letter}", styles['MCQOption']))

    story.append(Spacer(1, 0.2 * inch))


def add_simple_question(story, styles, q):

    num = q.get('question_number', 1)
    text = q.get('question', '')
    bloom = q.get('bloom_level', 'Remember')
    marks = q.get('marks', 1)

    header = f"<b>Q{num}.</b> [{bloom}] ({marks} Marks)"
    story.append(Paragraph(header, styles['QuestionText']))
    story.append(Paragraph(text, styles['QuestionText']))
    story.append(Spacer(1, 0.15 * inch))


def add_either_or_question(story, styles, q):

    num = q.get('question_number', 1)
    marks = q.get('marks', 5)
    choices = q.get('choices', [])

    header = f"<b>Q{num}.</b> ({marks} Marks)"
    story.append(Paragraph(header, styles['QuestionText']))
    story.append(Spacer(1, 0.1 * inch))

    if len(choices) > 0:
        a = choices[0]
        story.append(Paragraph(f"<b>(a)</b> {a.get('question','')}", styles['QuestionText']))

    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("OR", styles['ORText']))
    story.append(Spacer(1, 0.1 * inch))

    if len(choices) > 1:
        b = choices[1]
        story.append(Paragraph(f"<b>(b)</b> {b.get('question','')}", styles['QuestionText']))

    story.append(Spacer(1, 0.2 * inch))