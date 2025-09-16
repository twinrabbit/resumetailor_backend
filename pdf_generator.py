"""
pdf_generator.py - Generate PDF resume from plain text using FPDF2
"""
from fpdf import FPDF
from fpdf.enums import XPos, YPos

def parse_resume(txt_path):
    with open(txt_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    # Use first 6 non-empty lines as top info (headline, name, email, phone, location, linkedin)
    info = []
    body_start = 0
    for idx, l in enumerate(lines):
        if l.strip():
            info.append(l.strip())
        if len(info) == 6:
            body_start = idx + 1
            break

    headline  = info[0] if len(info) > 0 else ""
    name      = info[1] if len(info) > 1 else ""
    email     = info[2] if len(info) > 2 else ""
    phone     = info[3] if len(info) > 3 else ""
    location  = info[4] if len(info) > 4 else ""
    linkedin  = info[5] if len(info) > 5 else ""

    while body_start < len(lines) and not lines[body_start].strip():
        body_start += 1

    body = "".join(lines[body_start:])

    return {
        "headline": headline,
        "name": name,
        "email": email,
        "phone": phone,
        "location": location,
        "linkedin": linkedin,
        "body": body
    }

def safe_multicell(pdf, line, effective_page_width):
    words = line.split(' ')
    line_buf = ""
    for word in words:
        test_line = (line_buf + ' ' + word).strip() if line_buf else word
        if pdf.get_string_width(test_line) <= effective_page_width:
            line_buf = test_line
        else:
            if line_buf:
                pdf.cell(0, 7, txt=line_buf, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            # handle over-long words
            if pdf.get_string_width(word) > effective_page_width:
                chunk = ""
                for c in word:
                    if pdf.get_string_width(chunk + c) > effective_page_width:
                        pdf.cell(0, 7, txt=chunk, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                        chunk = c
                    else:
                        chunk += c
                if chunk:
                    line_buf = chunk
                else:
                    line_buf = ""
            else:
                line_buf = word
    if line_buf:
        pdf.cell(0, 7, txt=line_buf, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

def generate_pdf_from_txt(txt_path, pdf_path):
    data = parse_resume(txt_path)

    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("DejaVu", "", "DejaVuSans.ttf")
    pdf.add_font("DejaVu", "B", "DejaVuSans-Bold.ttf")
    pdf.add_font("DejaVu", "I", "DejaVuSans-Oblique.ttf")
    pdf.add_font("DejaVu", "BI", "DejaVuSans-BoldOblique.ttf")

    # Name (first, bolder, largest, centered)
    pdf.set_font("DejaVu", "B", 20)
    pdf.cell(0, 14, txt=data["name"], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    # Title/headline (second, bold italic, centered)
    pdf.set_font("DejaVu", "BI", 14)
    pdf.cell(0, 10, txt=data["headline"], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    # Contact line 1: Email, phone, location (centered)
    pdf.set_font("DejaVu", "", 10)
    contact1 = []
    if data["email"]:
        contact1.append("✉ " + data["email"])
    if data["phone"]:
        contact1.append("☎ " + data["phone"])
    if data["location"]:
        contact1.append("⚑ " + data["location"])
    if contact1:
        pdf.cell(0, 9, txt="   |   ".join(contact1), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    # Contact line 2: LinkedIn (centered)
    contact2 = []
    if data["linkedin"]:
        contact2.append("ℹ " + data["linkedin"])
    if contact2:
        pdf.cell(0, 9, txt="   |   ".join(contact2), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    pdf.ln(5)
    pdf.set_left_margin(10)
    pdf.set_right_margin(10)
    pdf.set_font("DejaVu", "", 10)
    effective_page_width = pdf.w - pdf.l_margin - pdf.r_margin

    skills_section = False
    skills = []

    for idx, line in enumerate(data["body"].split("\n")):
        line_stripped = line.strip()
        # Detect section headers
        if line_stripped.endswith(":"):
            if skills_section and skills:
                n_per_row = 3
                cell_width = (effective_page_width) / n_per_row
                for i in range(0, len(skills), n_per_row):
                    row = skills[i:i+n_per_row]
                    for skill in row:
                        pdf.cell(cell_width, 7, txt=f"• {skill}", align="L", border=0)
                    pdf.ln(7)
                skills_section = False
                skills = []
            if line_stripped.lower().startswith("skills"):
                skills_section = True
                skills = []
                pdf.ln(4)
                pdf.set_font("DejaVu", "B", 14)
                pdf.cell(0, 10, txt=line_stripped, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
                pdf.set_font("DejaVu", "", 10)
                continue
            pdf.ln(5)
            pdf.set_font("DejaVu", "B", 14)
            pdf.cell(0, 10, txt=line_stripped, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            pdf.set_font("DejaVu", "", 10)
            pdf.ln(1)
        elif skills_section and line_stripped and not line_stripped.endswith(":"):
            skills.append(line_stripped)
            continue
        elif (
            " at " in line_stripped 
            and ":" in line_stripped.split(" at ")[-1]
            and any(c.isdigit() for c in line_stripped.split(":")[-1])
        ):
            title_part, rest = line_stripped.split(" at ", 1)
            company_part, period_part = rest.rsplit(":", 1)
            y_start = pdf.get_y() + 2
            rect_height = 8.5
            rect_y = y_start - 1
            rect_x = pdf.l_margin - 1
            rect_w = pdf.w - pdf.l_margin - pdf.r_margin + 2
            pdf.set_fill_color(230, 230, 230)
            pdf.rect(rect_x, rect_y, rect_w, rect_height, style='F')
            pdf.set_xy(pdf.l_margin, y_start)
            pdf.set_font("DejaVu", "I", 11)
            pdf.write(rect_height-2, title_part + " at ")
            pdf.set_font("DejaVu", "B", 11)
            pdf.write(rect_height-2, company_part.strip() + ": ")
            period_width = pdf.get_string_width(period_part.strip())
            pdf.set_xy(pdf.w - 2 * pdf.r_margin - period_width, y_start)
            pdf.set_font("DejaVu", "B", 11)
            pdf.write(rect_height-2, period_part.strip())
            pdf.ln(rect_height + 1.5)
            pdf.set_font("DejaVu", "", 11)
        else:
            if pdf.get_y() > 270:
                pdf.add_page()
                pdf.set_font("DejaVu", "", 10)
            pdf.set_font("DejaVu", "", 10)
            safe_multicell(pdf, line_stripped, effective_page_width)

    pdf.output(pdf_path)
    print(f"PDF generated at: {pdf_path}")

# New function: produce PDF bytes (for API streaming response)
def generate_pdf_bytes_from_txt(txt_path):
    data = parse_resume(txt_path)
    return _generate_pdf_bytes_common(data)

# New function: generate PDF bytes directly from a resume string (no file needed)
def generate_pdf_bytes_from_string(resume_text):
    # mimic the parsing logic in parse_resume, but from a string (not a file)
    lines = resume_text.splitlines()
    info = []
    body_start = 0
    for idx, l in enumerate(lines):
        if l.strip():
            info.append(l.strip())
        if len(info) == 6:
            body_start = idx + 1
            break
    headline  = info[0] if len(info) > 0 else ""
    name      = info[1] if len(info) > 1 else ""
    email     = info[2] if len(info) > 2 else ""
    phone     = info[3] if len(info) > 3 else ""
    location  = info[4] if len(info) > 4 else ""
    linkedin  = info[5] if len(info) > 5 else ""
    while body_start < len(lines) and not lines[body_start].strip():
        body_start += 1
    body = "\n".join(lines[body_start:])
    data = {
        "headline": headline,
        "name": name,
        "email": email,
        "phone": phone,
        "location": location,
        "linkedin": linkedin,
        "body": body
    }
    return _generate_pdf_bytes_common(data)

def _generate_pdf_bytes_common(data):
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("DejaVu", "", "DejaVuSans.ttf")
    pdf.add_font("DejaVu", "B", "DejaVuSans-Bold.ttf")
    pdf.add_font("DejaVu", "I", "DejaVuSans-Oblique.ttf")
    pdf.add_font("DejaVu", "BI", "DejaVuSans-BoldOblique.ttf")

    pdf.set_font("DejaVu", "B", 20)
    pdf.cell(0, 14, txt=data["name"], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("DejaVu", "BI", 14)
    pdf.cell(0, 10, txt=data["headline"], new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    pdf.set_font("DejaVu", "", 10)
    contact1 = []
    if data["email"]:
        contact1.append("✉ " + data["email"])
    if data["phone"]:
        contact1.append("☎ " + data["phone"])
    if data["location"]:
        contact1.append("⚑ " + data["location"])
    if contact1:
        pdf.cell(0, 9, txt="   |   ".join(contact1), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    contact2 = []
    if data["linkedin"]:
        contact2.append("ℹ " + data["linkedin"])
    if contact2:
        pdf.cell(0, 9, txt="   |   ".join(contact2), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    pdf.ln(5)
    pdf.set_left_margin(10)
    pdf.set_right_margin(10)
    pdf.set_font("DejaVu", "", 10)
    effective_page_width = pdf.w - pdf.l_margin - pdf.r_margin
    skills_section = False
    skills = []
    for idx, line in enumerate(data["body"].split("\n")):
        line_stripped = line.strip()
        if line_stripped.endswith(":"):
            if skills_section and skills:
                n_per_row = 3
                cell_width = (effective_page_width) / n_per_row
                for i in range(0, len(skills), n_per_row):
                    row = skills[i:i+n_per_row]
                    for skill in row:
                        pdf.cell(cell_width, 7, txt=f"• {skill}", align="L", border=0)
                    pdf.ln(7)
                skills_section = False
                skills = []
            if line_stripped.lower().startswith("skills"):
                skills_section = True
                skills = []
                pdf.ln(4)
                pdf.set_font("DejaVu", "B", 14)
                pdf.cell(0, 10, txt=line_stripped, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
                pdf.set_font("DejaVu", "", 10)
                continue
            pdf.ln(5)
            pdf.set_font("DejaVu", "B", 14)
            pdf.cell(0, 10, txt=line_stripped, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            pdf.set_font("DejaVu", "", 10)
            pdf.ln(1)
        elif skills_section and line_stripped and not line_stripped.endswith(":"):
            skills.append(line_stripped)
            continue
        elif (
            " at " in line_stripped 
            and ":" in line_stripped.split(" at ")[-1]
            and any(c.isdigit() for c in line_stripped.split(":")[-1])
        ):
            title_part, rest = line_stripped.split(" at ", 1)
            company_part, period_part = rest.rsplit(":", 1)
            y_start = pdf.get_y() + 2
            rect_height = 8.5
            rect_y = y_start - 1
            rect_x = pdf.l_margin - 1
            rect_w = pdf.w - pdf.l_margin - pdf.r_margin + 2
            pdf.set_fill_color(230, 230, 230)
            pdf.rect(rect_x, rect_y, rect_w, rect_height, style='F')
            pdf.set_xy(pdf.l_margin, y_start)
            pdf.set_font("DejaVu", "I", 11)
            pdf.write(rect_height-2, title_part + " at ")
            pdf.set_font("DejaVu", "B", 11)
            pdf.write(rect_height-2, company_part.strip() + ": ")
            period_width = pdf.get_string_width(period_part.strip())
            pdf.set_xy(pdf.w - 2 * pdf.r_margin - period_width, y_start)
            pdf.set_font("DejaVu", "B", 11)
            pdf.write(rect_height-2, period_part.strip())
            pdf.ln(rect_height + 1.5)
            pdf.set_font("DejaVu", "", 11)
        else:
            if pdf.get_y() > 270:
                pdf.add_page()
                pdf.set_font("DejaVu", "", 10)
            pdf.set_font("DejaVu", "", 10)
            safe_multicell(pdf, line_stripped, effective_page_width)
    return pdf.output(dest="S")
