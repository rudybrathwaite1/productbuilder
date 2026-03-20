"""Export routes for PDF and Word."""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import io
import re
from fpdf import FPDF
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from core.database import db

router = APIRouter()


async def gather_prd_data():
    goal_doc = await db.settings.find_one({"key": "project_goal"}, {"_id": 0})
    goal_text = goal_doc["value"] if goal_doc else ""
    # Strip HTML tags for plain text export
    goal_plain = re.sub(r'<[^>]+>', ' ', goal_text).strip()
    goal_plain = re.sub(r'\s+', ' ', goal_plain)

    stakeholders = await db.stakeholders.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    painpoints = await db.painpoints.find({}, {"_id": 0}).to_list(100)
    requirements = await db.requirements.find({}, {"_id": 0}).to_list(100)
    uat_items = await db.uat.find({}, {"_id": 0}).to_list(100)
    milestones = await db.milestones.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    feedback = await db.feedback.find({}, {"_id": 0}).to_list(100)
    votes = await db.gonogo.find({}, {"_id": 0}).to_list(100)
    return {
        "goal": goal_plain,
        "stakeholders_business": [s for s in stakeholders if s.get("type") != "it"],
        "stakeholders_it": [s for s in stakeholders if s.get("type") == "it"],
        "painpoints": painpoints,
        "requirements": requirements,
        "uat": uat_items,
        "milestones": milestones,
        "feedback": feedback,
        "votes": votes,
    }


def sanitize(text):
    """Replace unicode chars not supported by standard PDF fonts."""
    replacements = {'\u2013': '-', '\u2014': '--', '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u2026': '...', '\u00a0': ' ', '\u2022': '-', '\u00b7': '-', '\u2192': '->', '\u2190': '<-'}
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'replace').decode('latin-1')


@router.get("/export/pdf")
async def export_pdf():
    data = await gather_prd_data()
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 14, "Product Builder PRD", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Student Consent Compliance Initiative", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    # Project Overview
    if data["goal"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Project Overview", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, sanitize(data["goal"]))
        pdf.ln(4)

    # Business Stakeholders
    if data["stakeholders_business"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Business Stakeholders", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for s in data["stakeholders_business"]:
            line = f"  - {s['name']}"
            if s.get("position"): line += f" ({s['position']})"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # IT Stakeholders
    if data["stakeholders_it"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "IT Stakeholders", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for s in data["stakeholders_it"]:
            line = f"  - {s['name']}"
            if s.get("position"): line += f" ({s['position']})"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Pain Points
    if data["painpoints"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Pain Points", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for p in data["painpoints"]:
            pdf.cell(0, 6, sanitize(f"  [{p.get('status','')}] {p['title']}"), new_x="LMARGIN", new_y="NEXT")
            if p.get("description"):
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(100, 100, 100)
                pdf.multi_cell(0, 5, sanitize(f"    {p['description']}"))
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Helvetica", "", 10)
        pdf.ln(4)

    # Requirements
    if data["requirements"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Requirements", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for r in data["requirements"]:
            pdf.cell(0, 6, sanitize(f"  [{r.get('priority','')}] [{r.get('status','')}] {r['title']}"), new_x="LMARGIN", new_y="NEXT")
            if r.get("description"):
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(100, 100, 100)
                pdf.multi_cell(0, 5, sanitize(f"    {r['description']}"))
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Helvetica", "", 10)
        pdf.ln(4)

    # Milestones
    if data["milestones"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Milestones", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for m in data["milestones"]:
            line = f"  [{m.get('status','')}] {m['title']} | Target: {m.get('target_start','')} - {m.get('target_end','')}"
            if m.get("actual_end"): line += f" | Actual End: {m['actual_end']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # UAT
    if data["uat"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "UAT Items", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for u in data["uat"]:
            line = f"  [{u.get('priority','')}] [{u.get('status','')}] {u['title']}"
            if u.get("tester_name"): line += f" | Tester: {u['tester_name']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Go/No-Go
    if data["votes"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Go / No-Go Votes", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for v in data["votes"]:
            line = f"  {v.get('stakeholder_name','Unknown')}: {v.get('vote','')}"
            if v.get("comment"): line += f" - {v['comment']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Feedback
    if data["feedback"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Stakeholder Feedback", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for f in data["feedback"]:
            pdf.cell(0, 6, sanitize(f"  [{f.get('category','')}] [{f.get('status','')}] {f.get('stakeholder_name','')}"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(0, 5, sanitize(f"    {f.get('comment','')}"))
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Helvetica", "", 10)

    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=Product_Builder_PRD.pdf"})


@router.get("/export/word")
async def export_word():
    data = await gather_prd_data()
    doc = Document()
    style = doc.styles["Normal"]
    style.font.size = Pt(10)
    style.font.name = "Calibri"

    # Title
    title = doc.add_heading("Product Builder PRD", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub = doc.add_paragraph("Student Consent Compliance Initiative")
    sub.runs[0].font.color.rgb = RGBColor(100, 100, 100)
    sub.runs[0].font.size = Pt(12)

    # Project Overview
    if data["goal"]:
        doc.add_heading("Project Overview", level=1)
        doc.add_paragraph(data["goal"])

    # Business Stakeholders
    if data["stakeholders_business"]:
        doc.add_heading("Business Stakeholders", level=1)
        for s in data["stakeholders_business"]:
            txt = s["name"]
            if s.get("position"): txt += f" - {s['position']}"
            doc.add_paragraph(txt, style="List Bullet")

    # IT Stakeholders
    if data["stakeholders_it"]:
        doc.add_heading("IT Stakeholders", level=1)
        for s in data["stakeholders_it"]:
            txt = s["name"]
            if s.get("position"): txt += f" - {s['position']}"
            doc.add_paragraph(txt, style="List Bullet")

    # Pain Points
    if data["painpoints"]:
        doc.add_heading("Pain Points", level=1)
        for p in data["painpoints"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{p.get('status','')}] ")
            run.bold = True
            para.add_run(p["title"])
            if p.get("description"):
                desc = doc.add_paragraph(p["description"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    # Requirements
    if data["requirements"]:
        doc.add_heading("Requirements", level=1)
        for r in data["requirements"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{r.get('priority','')}] [{r.get('status','')}] ")
            run.bold = True
            para.add_run(r["title"])
            if r.get("description"):
                desc = doc.add_paragraph(r["description"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    # Milestones
    if data["milestones"]:
        doc.add_heading("Milestones", level=1)
        table = doc.add_table(rows=1, cols=5)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        for i, h in enumerate(["Milestone", "Status", "Target Start", "Target End", "Actual End"]):
            hdr[i].text = h
            hdr[i].paragraphs[0].runs[0].bold = True
        for m in data["milestones"]:
            row = table.add_row().cells
            row[0].text = m["title"]
            row[1].text = m.get("status", "")
            row[2].text = m.get("target_start", "")
            row[3].text = m.get("target_end", "")
            row[4].text = m.get("actual_end", "")

    # UAT
    if data["uat"]:
        doc.add_heading("UAT Items", level=1)
        table = doc.add_table(rows=1, cols=5)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        for i, h in enumerate(["Title", "Priority", "Status", "Assigned To", "Tester"]):
            hdr[i].text = h
            hdr[i].paragraphs[0].runs[0].bold = True
        for u in data["uat"]:
            row = table.add_row().cells
            row[0].text = u["title"]
            row[1].text = u.get("priority", "")
            row[2].text = u.get("status", "")
            row[3].text = str(u.get("assigned_to", ""))
            row[4].text = u.get("tester_name", "")

    # Go/No-Go
    if data["votes"]:
        doc.add_heading("Go / No-Go Votes", level=1)
        for v in data["votes"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"{v.get('stakeholder_name','Unknown')}: ")
            run.bold = True
            vote_text = v.get("vote", "")
            para.add_run(vote_text)
            if v.get("comment"): para.add_run(f" - {v['comment']}")

    # Feedback
    if data["feedback"]:
        doc.add_heading("Stakeholder Feedback", level=1)
        for f in data["feedback"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{f.get('category','')}] [{f.get('status','')}] {f.get('stakeholder_name','')} ")
            run.bold = True
            if f.get("comment"):
                desc = doc.add_paragraph(f["comment"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers={"Content-Disposition": "attachment; filename=Product_Builder_PRD.docx"})
