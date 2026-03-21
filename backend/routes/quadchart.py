"""Quad Chart routes."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from datetime import datetime, timezone
import io
import uuid
from core.database import db

router = APIRouter()


@router.get("/quadchart")
async def get_quadchart():
    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        return {
            "project_name": "Prospective Student Consent, Preferences, and website compliance",
            "owner": "",
            "report_date": datetime.now(timezone.utc).strftime("%m/%d/%Y"),
            "overall_status": "G",
            "goals": "",
            "highlights": [],
            "upcoming": [],
            "selected_milestones": [],
            "issues": []
        }
    return doc


@router.put("/quadchart")
async def save_quadchart(data: dict):
    data.pop("_id", None)
    existing = await db.quadchart.find_one({})
    if existing:
        await db.quadchart.replace_one({"_id": existing["_id"]}, data)
    else:
        await db.quadchart.insert_one(data)
    return {"status": "saved"}


# ─── Public Share Link ───

@router.post("/quadchart/share")
async def generate_share_link():
    """Generate a permanent public share token for the Quad Chart."""
    existing = await db.quadchart_shares.find_one({}, {"_id": 0})
    if existing:
        return {"token": existing["token"]}
    token = str(uuid.uuid4())[:12]
    await db.quadchart_shares.insert_one({"token": token, "created_at": datetime.now(timezone.utc).isoformat()})
    return {"token": token}


@router.get("/quadchart/share/{token}")
async def get_shared_quadchart(token: str):
    """Public endpoint — no auth required. Returns Quad Chart data for the given share token."""
    share = await db.quadchart_shares.find_one({"token": token})
    if not share:
        raise HTTPException(status_code=404, detail="Invalid or expired share link")
    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="No Quad Chart data available")
    # Enrich with milestones
    selected_ids = doc.get("selected_milestones", [])
    milestones = []
    if selected_ids:
        milestones = await db.milestones.find({"id": {"$in": selected_ids}}, {"_id": 0}).sort("order", 1).to_list(100)
    # Enrich with requirements completion
    reqs = await db.requirements.find({}, {"_id": 0, "status": 1}).to_list(1000)
    completed_reqs = [r for r in reqs if r.get("status") in ("Completed", "Done")]
    doc["milestones_data"] = milestones
    doc["requirements_summary"] = {"total": len(reqs), "completed": len(completed_reqs)}
    return doc


@router.get("/quadchart/export/pptx")
async def export_quadchart_pptx():
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor

    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="No quad chart data")

    # Get milestones data
    selected_ids = doc.get("selected_milestones", [])
    milestones = []
    if selected_ids:
        milestones = await db.milestones.find({"id": {"$in": selected_ids}}, {"_id": 0}).sort("order", 1).to_list(100)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Colors
    TEAL = RGBColor(0, 128, 128)
    WHITE = RGBColor(255, 255, 255)
    DARK_GRAY = RGBColor(51, 51, 51)
    GREEN = RGBColor(34, 139, 34)
    YELLOW = RGBColor(204, 204, 0)
    RED = RGBColor(220, 20, 60)
    BLUE = RGBColor(0, 102, 204)
    GRAY = RGBColor(169, 169, 169)

    status_colors = {"G": GREEN, "Y": YELLOW, "R": RED, "C": BLUE, "N": GRAY}

    # Header
    txBox = slide.shapes.add_textbox(Inches(0.3), Inches(0.2), Inches(8), Inches(0.6))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"Project Name: {doc.get('project_name', '')}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY

    txBox2 = slide.shapes.add_textbox(Inches(0.3), Inches(0.7), Inches(8), Inches(0.3))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = f"Owner: {doc.get('owner', '')}  {doc.get('report_date', '')}"
    p2.font.size = Pt(10)
    p2.font.color.rgb = DARK_GRAY

    # Status box
    status_val = doc.get("overall_status", "G")
    s_color = status_colors.get(status_val, GREEN)

    txBox3 = slide.shapes.add_textbox(Inches(8.5), Inches(0.3), Inches(1), Inches(0.3))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = "Status"
    p3.font.size = Pt(9)
    p3.alignment = PP_ALIGN.CENTER
    p3.font.color.rgb = DARK_GRAY

    shape = slide.shapes.add_shape(1, Inches(8.7), Inches(0.6), Inches(0.5), Inches(0.35))
    shape.fill.solid()
    shape.fill.fore_color.rgb = s_color
    shape.line.fill.background()
    tf_s = shape.text_frame
    tf_s.paragraphs[0].text = status_val
    tf_s.paragraphs[0].font.size = Pt(14)
    tf_s.paragraphs[0].font.bold = True
    tf_s.paragraphs[0].font.color.rgb = WHITE
    tf_s.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Quadrant Headers
    left_w = Inches(6.2)
    right_w = Inches(5.8)
    header_h = Inches(0.35)
    top_y = Inches(1.2)

    def add_header_bar(x, y, w, h, text):
        shape = slide.shapes.add_shape(1, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = TEAL
        shape.line.fill.background()
        tf = shape.text_frame
        tf.paragraphs[0].text = text
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    add_header_bar(Inches(0.3), top_y, left_w, header_h, "Project Description/Goals")
    add_header_bar(Inches(6.6), top_y, right_w, header_h, "Milestones")

    # Goals content
    goals_y = top_y + header_h + Inches(0.05)
    txBox_g = slide.shapes.add_textbox(Inches(0.3), goals_y, left_w, Inches(1.5))
    tf_g = txBox_g.text_frame
    tf_g.word_wrap = True
    for line in (doc.get("goals", "") or "").split("\n"):
        if line.strip():
            p = tf_g.add_paragraph() if tf_g.paragraphs[0].text else tf_g.paragraphs[0]
            p.text = line
            p.font.size = Pt(9)
            p.font.color.rgb = DARK_GRAY
            p.space_after = Pt(2)

    # Highlights and Upcoming
    mid_y = Inches(3.0)
    half_left = Inches(3.05)

    add_header_bar(Inches(0.3), mid_y, half_left, header_h, "Highlights / Major Accomplishments")
    add_header_bar(Inches(3.4), mid_y, half_left, header_h, "Upcoming Activities")

    hl_y = mid_y + header_h + Inches(0.05)
    txBox_h = slide.shapes.add_textbox(Inches(0.3), hl_y, half_left, Inches(1.8))
    tf_h = txBox_h.text_frame
    tf_h.word_wrap = True
    for hl in doc.get("highlights", []):
        p = tf_h.add_paragraph() if tf_h.paragraphs[0].text else tf_h.paragraphs[0]
        p.text = f"* {hl}"
        p.font.size = Pt(9)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(2)

    txBox_u = slide.shapes.add_textbox(Inches(3.4), hl_y, half_left, Inches(1.8))
    tf_u = txBox_u.text_frame
    tf_u.word_wrap = True
    for up in doc.get("upcoming", []):
        p = tf_u.add_paragraph() if tf_u.paragraphs[0].text else tf_u.paragraphs[0]
        p.text = f"* {up}"
        p.font.size = Pt(9)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(2)

    # Milestones table
    ms_y = top_y + header_h + Inches(0.05)
    if milestones:
        rows = len(milestones) + 1
        table = slide.shapes.add_table(rows, 3, Inches(6.6), ms_y, right_w, Inches(0.3 * rows)).table
        table.columns[0].width = Inches(3.5)
        table.columns[1].width = Inches(1.2)
        table.columns[2].width = Inches(1.1)
        for i, h in enumerate(["Milestone", "End Date", "Status"]):
            cell = table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(230, 230, 230)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.bold = True
                p.font.color.rgb = DARK_GRAY
        ms_status_map = {"Completed": "C", "In Progress": "G", "At Risk": "Y", "Delayed": "R", "Off Track": "R", "Not Started": "N"}
        for idx, ms in enumerate(milestones):
            table.cell(idx + 1, 0).text = ms.get("title", "")
            table.cell(idx + 1, 1).text = ms.get("target_end", "")
            ms_st = ms_status_map.get(ms.get("status", "Not Started"), "N")
            table.cell(idx + 1, 2).text = ms_st
            for col in range(3):
                for p in table.cell(idx + 1, col).text_frame.paragraphs:
                    p.font.size = Pt(8)
                    p.font.color.rgb = DARK_GRAY

    # Issues/Risks Table
    issues = doc.get("issues", [])
    issue_y = Inches(5.0)
    add_header_bar(Inches(0.3), issue_y, Inches(12.1), header_h, "Issues/Risks")

    if issues:
        i_rows = len(issues) + 1
        i_table = slide.shapes.add_table(i_rows, 5, Inches(0.3), issue_y + header_h + Inches(0.05), Inches(12.1), Inches(0.3 * i_rows)).table
        i_table.columns[0].width = Inches(3.5)
        i_table.columns[1].width = Inches(1.5)
        i_table.columns[2].width = Inches(4)
        i_table.columns[3].width = Inches(1.2)
        i_table.columns[4].width = Inches(1.9)
        for i, h in enumerate(["Issue / Risks", "Owner(s)", "Mitigation / Next Steps", "Impact (H/M/L)", "Due Date"]):
            cell = i_table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(230, 230, 230)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.bold = True
                p.font.color.rgb = DARK_GRAY
        for idx, issue in enumerate(issues):
            i_table.cell(idx + 1, 0).text = issue.get("issue", "")
            i_table.cell(idx + 1, 1).text = issue.get("owner", "")
            i_table.cell(idx + 1, 2).text = issue.get("mitigation", "")
            i_table.cell(idx + 1, 3).text = issue.get("impact", "")
            i_table.cell(idx + 1, 4).text = issue.get("due_date", "")
            for col in range(5):
                for p in i_table.cell(idx + 1, col).text_frame.paragraphs:
                    p.font.size = Pt(8)
                    p.font.color.rgb = DARK_GRAY

    # Legend
    legend_y = Inches(7.0)
    txBox_l = slide.shapes.add_textbox(Inches(0.3), legend_y, Inches(10), Inches(0.3))
    tf_l = txBox_l.text_frame
    p_l = tf_l.paragraphs[0]
    p_l.font.size = Pt(8)
    legend_items = [("G", "On Track", GREEN), ("Y", "At Risk", YELLOW), ("R", "Off Track", RED), ("N", "Not Started", GRAY), ("C", "Complete", BLUE)]
    for code, label, color in legend_items:
        run = p_l.add_run()
        run.text = f"  {code} {label}  "
        run.font.size = Pt(8)
        run.font.color.rgb = color

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    filename = f"QuadChart_{doc.get('report_date', 'export').replace('/', '-')}.pptx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
