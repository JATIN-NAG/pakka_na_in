from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "pakka-na-pitch-deck.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

PAGE = landscape((7.5 * inch, 13.333333 * inch))
W, H = PAGE

PURPLE = HexColor("#5B2A86")
PURPLE_DARK = HexColor("#160D20")
PURPLE_SURFACE = HexColor("#24162E")
PURPLE_SOFT = HexColor("#BFA0E6")
ORANGE = HexColor("#F58B3A")
ORANGE_DARK = HexColor("#C84E00")
CREAM = HexColor("#FFF8EF")
MUTED = HexColor("#756B79")
LIGHT_PURPLE = HexColor("#EEE3F6")
LIGHT_ORANGE = HexColor("#FFF0E4")
GREEN = HexColor("#0F7A4F")
GREEN_SOFT = HexColor("#E4F6EC")
LINE = HexColor("#E5D6CA")


def register_fonts():
    candidates = [
        ("/System/Library/Fonts/Supplemental/Arial.ttf", "Deck"),
        ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "Deck-Bold"),
    ]
    for path, name in candidates:
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont(name, path))
    if "Deck" not in pdfmetrics.getRegisteredFontNames():
        return "Helvetica", "Helvetica-Bold"
    return "Deck", "Deck-Bold"


FONT, FONT_BOLD = register_fonts()


def paragraph(c, text, x, y_top, width, size=20, color=PURPLE_DARK, leading=None,
              bold=False, align=TA_LEFT, max_height=300):
    style = ParagraphStyle(
        "deck",
        fontName=FONT_BOLD if bold else FONT,
        fontSize=size,
        leading=leading or size * 1.28,
        textColor=color,
        alignment=align,
        spaceAfter=0,
        spaceBefore=0,
    )
    p = Paragraph(text, style)
    _, height = p.wrap(width, max_height)
    p.drawOn(c, x, y_top - height)
    return height


def bg(c, dark=False):
    c.setFillColor(PURPLE_DARK if dark else CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(Color(0.96, 0.55, 0.23, alpha=0.10 if dark else 0.07))
    c.circle(W - 30, H + 20, 170, stroke=0, fill=1)


def brand(c, dark=False):
    c.setFont(FONT_BOLD, 17)
    c.setFillColor(PURPLE_SOFT if dark else PURPLE)
    c.drawString(50, H - 42, "Pakka Na")
    c.setFillColor(ORANGE)
    c.drawString(121, H - 42, "?")


def footer(c, page, source=None, dark=False):
    c.setStrokeColor(Color(1, 1, 1, 0.16) if dark else LINE)
    c.line(50, 34, W - 50, 34)
    c.setFont(FONT, 8)
    c.setFillColor(PURPLE_SOFT if dark else MUTED)
    if source:
        c.drawString(50, 19, source[:145])
    c.drawRightString(W - 50, 19, f"{page:02d}")


def title(c, text, subtitle=None, dark=False):
    color = CREAM if dark else PURPLE_DARK
    paragraph(c, text, 50, H - 83, W - 100, 31, color, 35, True)
    if subtitle:
        paragraph(c, subtitle, 50, H - 125, W - 100, 14, PURPLE_SOFT if dark else MUTED, 19)


def rounded(c, x, y, w, h, fill, radius=18, stroke=None, width=1):
    c.setFillColor(fill)
    if stroke:
        c.setStrokeColor(stroke)
        c.setLineWidth(width)
        c.roundRect(x, y, w, h, radius, stroke=1, fill=1)
    else:
        c.roundRect(x, y, w, h, radius, stroke=0, fill=1)


def bullet(c, text, x, y, width, dark=False, size=17, accent=ORANGE):
    c.setFillColor(accent)
    c.circle(x + 5, y - 7, 4, stroke=0, fill=1)
    h = paragraph(c, text, x + 19, y, width - 19, size, CREAM if dark else PURPLE_DARK, size * 1.32)
    return max(h, size * 1.5)


def metric(c, number, label, x, y, w, dark=False):
    paragraph(c, number, x, y, w, 42, ORANGE, 45, True)
    paragraph(c, label, x, y - 55, w, 15, PURPLE_SOFT if dark else MUTED, 20)


c = canvas.Canvas(str(OUTPUT), pagesize=PAGE)
c.setTitle("Pakka Na? Pitch Deck")
c.setAuthor("Pakka Na?")

# 1 Cover
bg(c, dark=True)
c.setFillColor(Color(0.75, 0.63, 0.90, alpha=0.14))
c.circle(W - 105, 110, 155, stroke=0, fill=1)
c.setFont(FONT_BOLD, 26)
c.setFillColor(PURPLE_SOFT)
c.drawString(55, H - 65, "Pakka Na")
c.setFillColor(ORANGE)
c.drawString(164, H - 65, "?")
paragraph(c, "Say it.<br/>Count on it.", 55, H - 150, 560, 54, CREAM, 58, True)
paragraph(c, "Voice-first work records for India's custom-work businesses", 58, H - 305, 560, 20, PURPLE_SOFT, 27)
rounded(c, 58, 70, 315, 54, ORANGE, 18)
paragraph(c, "Livelihoods and small business", 76, 108, 278, 15, PURPLE_DARK, 18, True)
footer(c, 1, dark=True)
c.showPage()

# 2 Problem
bg(c)
brand(c)
title(c, "Spoken agreements disappear after the customer leaves", "Custom work depends on details that rarely fit a form at the counter")
items = [
    ("01", "Repair or alteration details get missed", "The owner and customer remember different versions."),
    ("02", "Price, advance and delivery become disputed", "Loose notes and scattered chats lack one reviewed record."),
    ("03", "Existing software interrupts the conversation", "Typing a form while inspecting an item slows both people down."),
]
for i, (num, head, body) in enumerate(items):
    y = H - 210 - i * 95
    c.setFont(FONT_BOLD, 30)
    c.setFillColor(ORANGE)
    c.drawString(60, y, num)
    paragraph(c, head, 125, y + 7, 690, 19, PURPLE_DARK, 23, True)
    paragraph(c, body, 125, y - 22, 690, 13, MUTED, 18)
footer(c, 2)
c.showPage()

# 3 Users
bg(c, dark=True)
brand(c, dark=True)
title(c, "One phone at the counter", "The first user is the owner or worker who agrees custom jobs several times a day", dark=True)
labels = ["Tailoring", "Jewellery repair", "Appliance repair", "Fabrication", "Printing", "Vehicle service"]
for i, label in enumerate(labels):
    col = i % 3
    row = i // 3
    x = 58 + col * 285
    y = 265 - row * 95
    rounded(c, x, y, 245, 68, PURPLE_SURFACE, 18, Color(1, 1, 1, 0.13))
    c.setFillColor(ORANGE)
    c.circle(x + 28, y + 34, 7, stroke=0, fill=1)
    paragraph(c, label, x + 48, y + 45, 176, 17, CREAM, 21, True)
paragraph(c, "The workflow starts in the language people already use: a natural conversation while both sides inspect the item.", 58, 150, 800, 20, PURPLE_SOFT, 28)
footer(c, 3, dark=True)
c.showPage()

# 4 Core flow
bg(c)
brand(c)
title(c, "The voice-first flow", "One setup, then every Pakka follows the same short loop")
steps = [
    ("1", "Teach once", "Describe the business and choose reusable Pakka Points."),
    ("2", "Talk", "The phone captures the real customer conversation."),
    ("3", "Review", "Structured values appear and required gaps stand out."),
    ("4", "Resume", "Say missing details, then review the same Pakka again."),
]
for i, (n, head, body) in enumerate(steps):
    x = 55 + i * 222
    rounded(c, x, 150, 192, 240, white, 22, LINE)
    rounded(c, x + 18, 336, 42, 42, ORANGE, 14)
    paragraph(c, n, x + 18, 368, 42, 18, PURPLE_DARK, 21, True, TA_CENTER)
    paragraph(c, head, x + 18, 312, 156, 20, PURPLE_DARK, 24, True)
    paragraph(c, body, x + 18, 267, 156, 13, MUTED, 18)
footer(c, 4)
c.showPage()

# 5 Three controls
bg(c, dark=True)
brand(c, dark=True)
title(c, "Three controls during a Pakka", "No assistant chat and no extra decisions while the customer is waiting", dark=True)
controls = [
    ("+", "New", "Save the current Pakka and begin another."),
    ("o", "Talk / Pause", "Control the phone microphone without leaving the flow."),
    ("check", "Review", "See the summary and every missing required detail."),
]
for i, (icon, head, body) in enumerate(controls):
    x = 90 + i * 290
    fill = ORANGE if i == 1 else PURPLE_SURFACE
    rounded(c, x, 185, 250, 188, fill, 24, Color(1, 1, 1, 0.12))
    icon_text = "+" if icon == "+" else ("O" if icon == "o" else "OK")
    paragraph(c, icon_text, x + 25, 338, 200, 25, PURPLE_DARK if i == 1 else CREAM, 28, True, TA_CENTER)
    paragraph(c, head, x + 25, 293, 200, 20, PURPLE_DARK if i == 1 else CREAM, 24, True, TA_CENTER)
    paragraph(c, body, x + 24, 252, 202, 12, PURPLE_DARK if i == 1 else PURPLE_SOFT, 17, False, TA_CENTER)
footer(c, 5, dark=True)
c.showPage()

# 6 Example
bg(c)
brand(c)
title(c, "Jewellery repair example", "The same product works beyond tailoring")
rounded(c, 55, 205, 435, 180, LIGHT_PURPLE, 22)
paragraph(c, '"Customer name is Asha. Repair the broken clasp on her gold chain and polish it. Total is Rs 1,200. Advance is Rs 500. Collection is Saturday evening. Pakka na? Pakka."', 78, 358, 390, 16, PURPLE_DARK, 23)
rows = [
    ("Customer", "Asha"), ("Item", "Gold chain"),
    ("Repair", "Broken clasp + polish"), ("Price", "Rs 1,200"),
    ("Advance", "Rs 500"), ("Collection", "Saturday evening"),
]
for i, (k, v) in enumerate(rows):
    x = 535 + (i % 2) * 200
    y = 390 - (i // 2) * 74
    paragraph(c, k.upper(), x, y, 170, 9, MUTED, 11, True)
    paragraph(c, v, x, y - 17, 170, 15, PURPLE_DARK, 19, True)
rounded(c, 535, 145, 370, 48, GREEN_SOFT, 15)
paragraph(c, "Agreed while talking", 560, 177, 320, 14, GREEN, 17, True, TA_CENTER)
footer(c, 6)
c.showPage()

# 7 Architecture
bg(c, dark=True)
brand(c, dark=True)
title(c, "Technical design", "A working no-key path with optional AI assistance", dark=True)
boxes = [
    (55, "Phone browser", "Speech recognition, editable transcript and read-aloud"),
    (355, "Django", "Autosave, review flow, required fields, versions and status"),
    (655, "PostgreSQL", "Profiles, Pakka Points, transcripts, summaries and revisions"),
]
for x, head, body in boxes:
    rounded(c, x, 230, 250, 155, PURPLE_SURFACE, 20, Color(1, 1, 1, 0.14))
    paragraph(c, head, x + 22, 350, 206, 20, CREAM, 24, True)
    paragraph(c, body, x + 22, 306, 206, 13, PURPLE_SOFT, 18)
c.setStrokeColor(ORANGE)
c.setLineWidth(4)
c.line(305, 307, 345, 307)
c.line(605, 307, 645, 307)
rounded(c, 355, 115, 250, 68, Color(0.96, 0.55, 0.23, alpha=0.14), 18, Color(0.96, 0.55, 0.23, alpha=0.38))
paragraph(c, "Optional Gemini", 377, 163, 206, 16, ORANGE, 19, True, TA_CENTER)
paragraph(c, "suggestions + evidence-based extraction", 377, 137, 206, 11, PURPLE_SOFT, 15, False, TA_CENTER)
footer(c, 7, dark=True)
c.showPage()

# 8 Market
bg(c)
brand(c)
title(c, "A large base, a narrow first wedge", "Registered MSME counts establish context; Pakka Na? targets the custom-work subset")
metric(c, "10.25 crore", "MSMEs and informal micro enterprises registered nationally as of 30 Nov 2026", 60, 355, 360)
metric(c, "48.74 lakh", "Registered MSMEs in Karnataka as of 31 Jan 2026", 520, 355, 350)
rounded(c, 55, 105, 850, 105, LIGHT_ORANGE, 20)
paragraph(c, "Beachhead", 80, 183, 150, 13, ORANGE_DARK, 16, True)
paragraph(c, "Owner-operated repair and custom-work businesses in Bengaluru and Karnataka that already use Android phones and WhatsApp. Start with 20 businesses, then expand by workflow fit.", 200, 185, 665, 16, PURPLE_DARK, 22)
footer(c, 8, "Sources: dashboard.msme.gov.in (30 Nov 2026); MSME Annual Report 2025-26, p.35")
c.showPage()

# 9 Dependencies
bg(c, dark=True)
brand(c, dark=True)
title(c, "Dependencies and honest risks", "The core app starts without secret keys", dark=True)
deps = [
    ("Browser voice", "Availability and accent accuracy vary by device and shop noise.", "Editable transcript and typed fallback"),
    ("Gemini API", "Quota, pricing and model availability can change.", "Rules mode works with no key"),
    ("Hosting", "Free services may sleep and database terms can change.", "Docker Compose remains portable"),
    ("WhatsApp roadmap", "Templates, approval and message costs apply.", "Keep it outside the Round 2 build"),
]
for i, (head, risk, response) in enumerate(deps):
    x = 55 + (i % 2) * 445
    y = 300 - (i // 2) * 145
    paragraph(c, head, x, y + 60, 390, 17, ORANGE, 21, True)
    paragraph(c, risk, x, y + 28, 390, 13, CREAM, 18)
    paragraph(c, response, x, y - 10, 390, 12, PURPLE_SOFT, 16, True)
footer(c, 9, "Official references: render.com/docs/free; ai.google.dev/gemini-api/docs/pricing", dark=True)
c.showPage()

# 10 GTM
bg(c)
brand(c)
title(c, "Rollout and proof", "Validate repeated use before adding more features")
phases = [
    ("Pilot", "20 businesses", "Founder-led onboarding for tailors and jewellery repair counters."),
    ("Prove", "4 usage signals", "Review completion, resolved gaps, summary time and repeat days."),
    ("Expand", "Local channels", "Trade associations, wholesalers and small-business software resellers."),
]
for i, (head, number, body) in enumerate(phases):
    x = 60 + i * 300
    paragraph(c, f"0{i+1}", x, 382, 240, 17, ORANGE_DARK, 20, True)
    paragraph(c, head, x, 348, 240, 23, PURPLE_DARK, 28, True)
    paragraph(c, number, x, 305, 240, 17, PURPLE, 21, True)
    paragraph(c, body, x, 260, 240, 13, MUTED, 18)
rounded(c, 60, 105, 840, 76, LIGHT_PURPLE, 18)
paragraph(c, "Revenue hypothesis: free trial followed by a low monthly business subscription. Test willingness to pay before fixing price.", 85, 156, 790, 16, PURPLE_DARK, 21, True, TA_CENTER)
footer(c, 10)
c.showPage()

# 11 WhatsApp roadmap mockup
bg(c, dark=True)
brand(c, dark=True)
title(c, "Customer confirmation roadmap", "Two messages after owner review - not part of the current prototype", dark=True)
rounded(c, 105, 55, 350, 335, HexColor("#F4EFE8"), 34)
paragraph(c, "1", 135, 365, 30, 15, PURPLE, 18, True, TA_CENTER)
rounded(c, 165, 295, 250, 70, white, 16, LINE)
paragraph(c, "VOICE NOTE", 185, 342, 120, 10, MUTED, 12, True)
paragraph(c, "0:18   play", 185, 318, 190, 14, PURPLE_DARK, 18, True)
paragraph(c, "2", 135, 270, 30, 15, PURPLE, 18, True, TA_CENTER)
rounded(c, 165, 95, 250, 160, white, 16, LINE)
paragraph(c, "Asha - gold chain", 185, 230, 210, 15, PURPLE_DARK, 18, True)
paragraph(c, "Broken clasp + polish<br/>Rs 1,200 | Rs 500 advance<br/>Saturday evening", 185, 200, 205, 12, MUTED, 18)
rounded(c, 185, 108, 92, 34, GREEN, 12)
paragraph(c, "Pakka", 185, 133, 92, 12, white, 15, True, TA_CENTER)
rounded(c, 287, 108, 108, 34, LIGHT_ORANGE, 12)
paragraph(c, "Request change", 287, 133, 108, 9, ORANGE_DARK, 12, True, TA_CENTER)
paragraph(c, "Voice note first", 525, 365, 350, 24, CREAM, 29, True)
paragraph(c, "The customer can hear the reviewed Pakka in the same voice-first experience.", 525, 317, 340, 15, PURPLE_SOFT, 21)
paragraph(c, "Written summary second", 525, 235, 350, 24, CREAM, 29, True)
paragraph(c, "Only the customer's Pakka action becomes final confirmation. Request change starts a revision.", 525, 187, 340, 15, PURPLE_SOFT, 21)
footer(c, 11, dark=True)
c.showPage()

# 12 Close
bg(c, dark=True)
brand(c, dark=True)
paragraph(c, "The conversation<br/>already happens.", 60, H - 150, 620, 42, CREAM, 48, True)
paragraph(c, "Pakka Na? turns it into a work record both sides can count on.", 62, H - 285, 690, 23, PURPLE_SOFT, 31)
rounded(c, 62, 110, 355, 62, ORANGE, 20)
paragraph(c, "Say it. Count on it.", 84, 152, 310, 20, PURPLE_DARK, 24, True, TA_CENTER)
footer(c, 12, dark=True)
c.save()

print(OUTPUT)
