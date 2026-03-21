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
    from pptx.util import Inches, Pt, Emu
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.dml.color import RGBColor

    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="No quad chart data")

    selected_ids = doc.get("selected_milestones", [])
    milestones = []
    if selected_ids:
        milestones = await db.milestones.find({"id": {"$in": selected_ids}}, {"_id": 0}).sort("order", 1).to_list(100)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # ── Color Palette ──
    NAVY = RGBColor(23, 37, 63)
    WHITE = RGBColor(255, 255, 255)
    OFF_WHITE = RGBColor(248, 249, 250)
    BODY_TEXT = RGBColor(60, 60, 70)
    SUBTLE = RGBColor(130, 130, 145)
    HEADER_BG = RGBColor(23, 37, 63)
    TABLE_HEADER_BG = RGBColor(40, 55, 85)
    TABLE_ALT_ROW = RGBColor(235, 240, 248)
    GREEN = RGBColor(16, 163, 74)
    YELLOW = RGBColor(202, 138, 4)
    RED = RGBColor(220, 38, 38)
    BLUE = RGBColor(37, 99, 235)
    GRAY = RGBColor(148, 163, 184)

    status_colors = {"G": GREEN, "Y": YELLOW, "R": RED, "C": BLUE, "N": GRAY}
    status_labels = {"G": "On Track", "Y": "At Risk", "R": "Off Track", "C": "Complete", "N": "Not Started"}

    # ── Slide Background ──
    bg = slide.background
    bg_fill = bg.fill
    bg_fill.solid()
    bg_fill.fore_color.rgb = OFF_WHITE

    # ── Top Banner Bar ──
    banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()

    # Title text
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.15), Inches(9.5), Inches(0.65))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = doc.get("project_name", "Quad Chart Report")
    p_title.font.size = Pt(26)
    p_title.font.bold = True
    p_title.font.color.rgb = WHITE

    # Subtitle (Owner + Date)
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.75), Inches(9.5), Inches(0.35))
    tf_sub = sub_box.text_frame
    p_sub = tf_sub.paragraphs[0]
    owner = doc.get("owner", "")
    report_date = doc.get("report_date", "")
    p_sub.text = f"Owner: {owner}    |    Report Date: {report_date}" if owner else f"Report Date: {report_date}"
    p_sub.font.size = Pt(13)
    p_sub.font.color.rgb = RGBColor(180, 198, 220)

    # ── Overall Status Badge (circle in top-right) ──
    status_val = doc.get("overall_status", "G")
    s_color = status_colors.get(status_val, GREEN)
    s_label = status_labels.get(status_val, "")

    # "Overall Status" label
    lbl_box = slide.shapes.add_textbox(Inches(10.6), Inches(0.08), Inches(2.2), Inches(0.3))
    tf_lbl = lbl_box.text_frame
    p_lbl = tf_lbl.paragraphs[0]
    p_lbl.text = "OVERALL STATUS"
    p_lbl.font.size = Pt(9)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = RGBColor(140, 160, 190)
    p_lbl.alignment = PP_ALIGN.CENTER

    # Colored circle
    circle_size = Inches(0.65)
    circle_x = Inches(11.35)
    circle_y = Inches(0.35)
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, circle_x, circle_y, circle_size, circle_size)
    circle.fill.solid()
    circle.fill.fore_color.rgb = s_color
    circle.line.fill.background()
    tf_circ = circle.text_frame
    tf_circ.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf_circ.word_wrap = False
    run_circ = tf_circ.paragraphs[0].add_run()
    run_circ.text = status_val
    run_circ.font.size = Pt(28)
    run_circ.font.bold = True
    run_circ.font.color.rgb = WHITE

    # Status label below circle
    slbl_box = slide.shapes.add_textbox(Inches(10.6), Inches(0.95), Inches(2.2), Inches(0.2))
    tf_slbl = slbl_box.text_frame
    p_slbl = tf_slbl.paragraphs[0]
    p_slbl.text = s_label
    p_slbl.font.size = Pt(9)
    p_slbl.font.bold = True
    p_slbl.font.color.rgb = RGBColor(200, 210, 225)
    p_slbl.alignment = PP_ALIGN.CENTER

    # ── Helper: Section Header Bar ──
    def add_section_header(x, y, w, text):
        h = Inches(0.38)
        bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        bar.fill.solid()
        bar.fill.fore_color.rgb = HEADER_BG
        bar.line.fill.background()
        tf = bar.text_frame
        tf.paragraphs[0].text = text
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        # Add left padding via space
        tf.paragraphs[0].text = f"   {text}"
        return h

    # ── Helper: Add a status badge to a table cell ──
    def style_status_cell(cell, code):
        color = status_colors.get(code, GRAY)
        cell.fill.solid()
        cell.fill.fore_color.rgb = color
        for p in cell.text_frame.paragraphs:
            p.text = code
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.CENTER

    # ── Layout Constants ──
    left_col_w = Inches(6.2)
    right_col_w = Inches(6.5)
    left_x = Inches(0.35)
    right_x = Inches(6.7)
    content_top = Inches(1.35)

    # ══════════════════════════════════════
    # TOP-LEFT: Project Description / Goals
    # ══════════════════════════════════════
    hdr_h = add_section_header(left_x, content_top, left_col_w, "Project Description / Goals")
    goals_y = content_top + hdr_h + Inches(0.08)
    txBox_g = slide.shapes.add_textbox(left_x + Inches(0.1), goals_y, left_col_w - Inches(0.2), Inches(1.6))
    tf_g = txBox_g.text_frame
    tf_g.word_wrap = True
    goals_text = (doc.get("goals", "") or "").strip()
    if goals_text:
        for line in goals_text.split("\n"):
            if line.strip():
                p = tf_g.add_paragraph() if tf_g.paragraphs[0].text else tf_g.paragraphs[0]
                p.text = f"\u2022  {line.strip()}" if not line.strip().startswith(("\u2022", "-", "*")) else f"  {line.strip()}"
                p.font.size = Pt(11)
                p.font.color.rgb = BODY_TEXT
                p.space_after = Pt(4)
    else:
        tf_g.paragraphs[0].text = "No goals defined."
        tf_g.paragraphs[0].font.size = Pt(11)
        tf_g.paragraphs[0].font.color.rgb = SUBTLE

    # ══════════════════════════════════════
    # TOP-RIGHT: Milestones Table
    # ══════════════════════════════════════
    add_section_header(right_x, content_top, right_col_w, "Milestones")
    ms_y = content_top + hdr_h + Inches(0.08)

    if milestones:
        rows = len(milestones) + 1
        row_h = Inches(0.35)
        tbl_shape = slide.shapes.add_table(rows, 3, right_x, ms_y, right_col_w, row_h * rows)
        table = tbl_shape.table
        table.columns[0].width = Inches(3.8)
        table.columns[1].width = Inches(1.5)
        table.columns[2].width = Inches(1.2)

        # Header row
        for i, h in enumerate(["Milestone", "End Date", "Status"]):
            cell = table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_HEADER_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(11)
                p.font.bold = True
                p.font.color.rgb = WHITE
                p.alignment = PP_ALIGN.CENTER if i > 0 else PP_ALIGN.LEFT

        ms_status_map = {"Completed": "C", "In Progress": "G", "At Risk": "Y", "Delayed": "R", "Off Track": "R", "Not Started": "N"}
        for idx, ms in enumerate(milestones):
            row_idx = idx + 1
            # Alternate row bg
            row_bg = TABLE_ALT_ROW if idx % 2 == 0 else WHITE
            for col in range(2):
                table.cell(row_idx, col).fill.solid()
                table.cell(row_idx, col).fill.fore_color.rgb = row_bg

            # Milestone name
            cell_name = table.cell(row_idx, 0)
            cell_name.text = ms.get("title", "")
            for p in cell_name.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = BODY_TEXT

            # End date
            cell_date = table.cell(row_idx, 1)
            cell_date.text = ms.get("target_end", "")
            for p in cell_date.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = BODY_TEXT
                p.alignment = PP_ALIGN.CENTER

            # Status — colored cell
            ms_st = ms_status_map.get(ms.get("status", "Not Started"), "N")
            style_status_cell(table.cell(row_idx, 2), ms_st)
    else:
        no_ms = slide.shapes.add_textbox(right_x + Inches(0.1), ms_y, right_col_w - Inches(0.2), Inches(0.4))
        no_ms.text_frame.paragraphs[0].text = "No milestones selected."
        no_ms.text_frame.paragraphs[0].font.size = Pt(11)
        no_ms.text_frame.paragraphs[0].font.color.rgb = SUBTLE

    # ══════════════════════════════════════
    # MIDDLE-LEFT: Highlights + Upcoming (side by side)
    # ══════════════════════════════════════
    mid_y = Inches(3.4)
    half_w = Inches(3.05)

    add_section_header(left_x, mid_y, half_w, "Highlights")
    add_section_header(left_x + half_w + Inches(0.1), mid_y, half_w, "Upcoming Activities")

    hl_y = mid_y + hdr_h + Inches(0.08)

    # Highlights
    txBox_h = slide.shapes.add_textbox(left_x + Inches(0.1), hl_y, half_w - Inches(0.2), Inches(1.7))
    tf_h = txBox_h.text_frame
    tf_h.word_wrap = True
    for hl in doc.get("highlights", []):
        p = tf_h.add_paragraph() if tf_h.paragraphs[0].text else tf_h.paragraphs[0]
        p.text = f"\u2022  {hl}"
        p.font.size = Pt(10)
        p.font.color.rgb = BODY_TEXT
        p.space_after = Pt(4)
    if not doc.get("highlights"):
        tf_h.paragraphs[0].text = "No highlights."
        tf_h.paragraphs[0].font.size = Pt(10)
        tf_h.paragraphs[0].font.color.rgb = SUBTLE

    # Upcoming
    txBox_u = slide.shapes.add_textbox(left_x + half_w + Inches(0.2), hl_y, half_w - Inches(0.2), Inches(1.7))
    tf_u = txBox_u.text_frame
    tf_u.word_wrap = True
    for up in doc.get("upcoming", []):
        p = tf_u.add_paragraph() if tf_u.paragraphs[0].text else tf_u.paragraphs[0]
        p.text = f"\u2022  {up}"
        p.font.size = Pt(10)
        p.font.color.rgb = BODY_TEXT
        p.space_after = Pt(4)
    if not doc.get("upcoming"):
        tf_u.paragraphs[0].text = "No upcoming activities."
        tf_u.paragraphs[0].font.size = Pt(10)
        tf_u.paragraphs[0].font.color.rgb = SUBTLE

    # ══════════════════════════════════════
    # BOTTOM: Issues / Risks Table (full width)
    # ══════════════════════════════════════
    issues = doc.get("issues", [])
    issue_y = Inches(5.35)
    full_w = Inches(12.6)
    add_section_header(left_x, issue_y, full_w, "Issues / Risks")

    if issues:
        i_rows = len(issues) + 1
        row_h = Inches(0.35)
        i_tbl_shape = slide.shapes.add_table(i_rows, 5, left_x, issue_y + hdr_h + Inches(0.08), full_w, row_h * i_rows)
        i_table = i_tbl_shape.table
        i_table.columns[0].width = Inches(3.5)
        i_table.columns[1].width = Inches(1.5)
        i_table.columns[2].width = Inches(4.2)
        i_table.columns[3].width = Inches(1.3)
        i_table.columns[4].width = Inches(2.1)
        for i, h in enumerate(["Issue / Risk", "Owner(s)", "Mitigation / Next Steps", "Impact", "Due Date"]):
            cell = i_table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_HEADER_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(11)
                p.font.bold = True
                p.font.color.rgb = WHITE
        for idx, issue in enumerate(issues):
            row_bg = TABLE_ALT_ROW if idx % 2 == 0 else WHITE
            vals = [
                issue.get("issue", ""),
                issue.get("owner", ""),
                issue.get("mitigation", ""),
                issue.get("impact", ""),
                issue.get("due_date", ""),
            ]
            for col, val in enumerate(vals):
                cell = i_table.cell(idx + 1, col)
                cell.text = val
                cell.fill.solid()
                cell.fill.fore_color.rgb = row_bg
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(10)
                    p.font.color.rgb = BODY_TEXT
    else:
        no_iss = slide.shapes.add_textbox(left_x + Inches(0.1), issue_y + hdr_h + Inches(0.1), full_w, Inches(0.4))
        no_iss.text_frame.paragraphs[0].text = "No issues or risks reported."
        no_iss.text_frame.paragraphs[0].font.size = Pt(11)
        no_iss.text_frame.paragraphs[0].font.color.rgb = SUBTLE

    # ══════════════════════════════════════
    # LEGEND BAR (bottom of slide)
    # ══════════════════════════════════════
    legend_y = Inches(7.05)
    legend_items = [
        ("G", "On Track", GREEN),
        ("Y", "At Risk", YELLOW),
        ("R", "Off Track", RED),
        ("N", "Not Started", GRAY),
        ("C", "Complete", BLUE),
    ]
    dot_size = Inches(0.22)
    x_cursor = Inches(0.5)
    for code, label, color in legend_items:
        # Colored dot
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, x_cursor, legend_y, dot_size, dot_size)
        dot.fill.solid()
        dot.fill.fore_color.rgb = color
        dot.line.fill.background()
        tf_dot = dot.text_frame
        tf_dot.paragraphs[0].alignment = PP_ALIGN.CENTER
        run_d = tf_dot.paragraphs[0].add_run()
        run_d.text = code
        run_d.font.size = Pt(9)
        run_d.font.bold = True
        run_d.font.color.rgb = WHITE

        # Label text
        lbl = slide.shapes.add_textbox(x_cursor + dot_size + Inches(0.05), legend_y, Inches(1), dot_size)
        lbl.text_frame.paragraphs[0].text = label
        lbl.text_frame.paragraphs[0].font.size = Pt(9)
        lbl.text_frame.paragraphs[0].font.color.rgb = BODY_TEXT
        x_cursor += dot_size + Inches(0.05) + Inches(0.9)

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    filename = f"QuadChart_{doc.get('report_date', 'export').replace('/', '-')}.pptx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
