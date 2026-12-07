"""Build 'Managing Regions on a MeshCore Repeater' (Acadiana Mesh) as a PDF."""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, Image, CondPageBreak)

OUT = sys.argv[1]
LOGO = sys.argv[2] if len(sys.argv) > 2 else None

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Sans", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Oblique", F + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("Mono-Bold", F + "DejaVuSansMono-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("Sans", 0, 0, "Sans"); addMapping("Sans", 1, 0, "Sans-Bold"); addMapping("Sans", 0, 1, "Sans-Oblique")

ORANGE = colors.HexColor("#f94d00")
INK = colors.HexColor("#1b1d24")
MUTED = colors.HexColor("#5b6070")
RULE = colors.HexColor("#e3e5ea")
CODEBG = colors.HexColor("#f4f5f7")
TIPBG = colors.HexColor("#fff4ee")
WARNBG = colors.HexColor("#fdf1f1")
WARN = colors.HexColor("#b42318")

base = dict(fontName="Sans", textColor=INK)
S = {
    "title": ParagraphStyle("title", fontName="Sans-Bold", fontSize=22, leading=27, textColor=INK, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Sans", fontSize=10.5, leading=15, textColor=MUTED, spaceAfter=2),
    "h1": ParagraphStyle("h1", fontName="Sans-Bold", fontSize=14.5, leading=19, textColor=INK, spaceBefore=16, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Sans-Bold", fontSize=11.5, leading=15, textColor=INK, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontSize=10, leading=14.5, spaceAfter=6, **base),
    "small": ParagraphStyle("small", fontSize=8.5, leading=12, textColor=MUTED, fontName="Sans"),
    "cell": ParagraphStyle("cell", fontSize=9, leading=12.5, **base),
    "cellb": ParagraphStyle("cellb", fontName="Sans-Bold", fontSize=9, leading=12.5, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=9.5, leading=13.5, textColor=INK),
    "step": ParagraphStyle("step", fontSize=10, leading=14.5, **base),
    "num": ParagraphStyle("num", fontName="Sans-Bold", fontSize=10, leading=14.5, textColor=colors.white, alignment=1),
    "callout": ParagraphStyle("callout", fontSize=9.5, leading=13.5, **base),
}

def c(t):  # inline code
    return f'<font name="Mono" size="9">{t}</font>'

def P(t, s="body"):
    return Paragraph(t, S[s])

def code(*lines):
    body = "<br/>".join(l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;") for l in lines)
    t = Table([[Paragraph(body, S["code"])]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODEBG),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, ORANGE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t

def callout(label, text, bg=TIPBG, edge=ORANGE):
    t = Table([[Paragraph(f"<b>{label}</b> {text}", S["callout"])]], colWidths=[6.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 2.5, edge),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t

def steps(items):
    rows = [[Paragraph(str(i), S["num"]), Paragraph(t, S["step"])] for i, t in enumerate(items, 1)]
    t = Table(rows, colWidths=[0.28 * inch, 6.12 * inch])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, -1), 9),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
          ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0)]
    for r in range(len(rows)):
        st.append(("BACKGROUND", (0, r), (0, r), ORANGE))
    t.setStyle(TableStyle(st))
    return t

def table(header, rows, widths):
    data = [[Paragraph(h, S["cellb"]) for h in header]] + [[Paragraph(x, S["cell"]) for x in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 1, INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    return t

def on_page(canv, doc):
    canv.saveState()
    w, h = letter
    canv.setFillColor(ORANGE); canv.rect(0, h - 6, w, 6, stroke=0, fill=1)
    canv.setFont("Sans", 8); canv.setFillColor(MUTED)
    canv.drawString(inch, 0.55 * inch, "Acadiana Mesh · Managing Regions on a MeshCore Repeater · acadianamesh.com/wiki/manage-regions")
    canv.drawRightString(w - inch, 0.55 * inch, f"Page {doc.page}")
    canv.restoreState()

doc = BaseDocTemplate(OUT, pagesize=letter, leftMargin=inch, rightMargin=inch, topMargin=0.8 * inch,
                      bottomMargin=0.85 * inch, title="Managing Regions on a MeshCore Repeater",
                      author="Acadiana Mesh", subject="Add and manage region scopes on a MeshCore repeater with the MeshCore app")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])

SHOTS = sys.argv[3]
SHOT_W = 1.85 * inch

def shot(name):
    from PIL import Image as PImage
    w, h = PImage.open(f"{SHOTS}/{name}.png").size
    img = Image(f"{SHOTS}/{name}.png", width=SHOT_W, height=SHOT_W * h / w)
    t = Table([[img]], colWidths=[SHOT_W])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t

def marks(items):
    rows = [[Paragraph(str(i), S["num"]), Paragraph(t, S["step"])] for i, t in enumerate(items, 1)]
    t = Table(rows, colWidths=[0.24 * inch, 3.86 * inch])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, -1), 8),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
          ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0)]
    for r in range(len(rows)):
        st.append(("BACKGROUND", (0, r), (0, r), ORANGE))
    t.setStyle(TableStyle(st))
    return t

def step(n, title, flow, img):
    head = Table([[Paragraph(str(n), ParagraphStyle("bn", parent=S["num"], fontSize=12, leading=18)),
                   Paragraph(title, ParagraphStyle("st", parent=S["h1"], spaceBefore=0, spaceAfter=0))]],
                 colWidths=[0.32 * inch, 3.8 * inch])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), INK), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
                              ("LEFTPADDING", (1, 0), (1, 0), 10)]))
    left = [head, Spacer(1, 8)] + flow
    t = Table([[left, shot(img)]], colWidths=[4.45 * inch, 2.05 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), 14), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                           ("LINEABOVE", (0, 0), (-1, 0), 0.6, RULE), ("TOPPADDING", (0, 0), (-1, -1), 12),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    return KeepTogether([t])

def callout_w(label, text, bg=TIPBG, edge=ORANGE, w=4.1 * inch):
    t = Table([[Paragraph(f"<b>{label}</b> {text}", S["callout"])]], colWidths=[w])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 2.5, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

story = []
head = [P("Add Regions to a MeshCore Repeater", "title"),
        P("Step by step in the MeshCore app, with screenshots, plus the Command Line alternative. "
          "For Acadiana Mesh repeaters. December 2026.", "sub")]
if LOGO:
    img = Image(LOGO, width=0.75 * inch, height=0.75 * inch, kind="proportional")
    t = Table([[img, head]], colWidths=[0.95 * inch, 5.55 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(t)
else:
    story += head
story.append(Spacer(1, 4))

story.append(P("What regions do", "h1"))
story.append(P("A region (or <i>scope</i>) is a tag a companion can put on a flood message, such as "
               f"{c('us-la-lft')}. A repeater only forwards a scoped message if that exact region is on its list "
               "and allowed to flood; everything else is dropped. That keeps local traffic local and saves airtime."))
story.append(P(f"Each region stands on its own: allowing {c('us-la')} does <b>not</b> carry {c('us-la-lft')}. "
               f"Unscoped messages (like Public) use the {c('*')} entry, which must stay allowed."))
story.append(P("Acadiana Mesh regions", "h2"))
story.append(P("Acadiana repeaters carry these seven. Type them exactly, in lowercase:"))
story.append(table(["Region", "Covers"], [
    [c("us"), "United States-wide"], [c("us-la"), "Louisiana-wide"],
    [c("us-la-lft"), "Lafayette / Acadiana (our channels and bots use this one)"], [c("us-gc"), "Gulf Coast"],
    [c("us-southeast"), "Southeastern US"], [c("us-south"), "Southern US"], [c("us-east"), "Eastern US"],
], [1.6 * inch, 4.9 * inch]))
story.append(Spacer(1, 6))
story.append(callout_w("Absolute minimum:", f"every repeater must have {c('us-la-lft')}. Our regional channels and the bots are scoped to it, "
                       "so a repeater without it carries none of that traffic. Add all seven, but never leave this one out.", bg=WARNBG, edge=WARN, w=6.5 * inch))
story.append(P("Outside the Lafayette area? The Scope Finder at <b>acadianamesh.com/wiki/#region-finder</b> "
               "gives the codes for a repeater's location.", "small"))
story.append(P("What you need", "h2"))
story.append(steps([
    "The MeshCore app, connected to a companion that can reach the repeater.",
    "The repeater's <b>admin password</b> (guest logins can't change regions).",
    "Up-to-date repeater firmware (the Command Line method needs 1.16+).",
]))

story.append(PageBreakIfNeeded := CondPageBreak(9 * inch))
story.append(step(1, "Log in as admin", [
    P("In the MeshCore app, open your contacts, tap the repeater, enter its admin password and log in."),
    P("The numbered orange marks on each screenshot match the numbered notes.", "small"),
    marks(["Check for the green <b>You are logged in as an Admin</b> bar.", "Tap <b>Settings</b> at the bottom."]),
], "1-logged-in"))
story.append(step(2, "Open Manage Regions", [
    P("On the Settings tab, tap <b>Manage Regions</b> (“Configure regions to repeat”)."),
], "2-settings"))
story.append(step(3, "Add a region", [
    P(f"The list shows what the repeater already carries. A new repeater only has {c('*')} (packets with no scope, "
      "like the Public channel); leave it at <b>Flood Allowed</b>."),
    P("Tap the <b>⋮</b> menu at the top right."),
    marks(["Tap <b>Add Region</b>."]),
    P("Leave <b>Configure Default Region</b> alone.", "small"),
], "3-menu"))
story.append(step(4, "Type the name and confirm", [
    marks([f"Type the region name exactly, for example {c('us')}. Watch for your phone capitalising the first letter.",
           "Tap the <b>✓</b> at the top right."]),
], "4-add"))
story.append(step(5, "Repeat for each region", [
    P("You'll see <b>Region has been added!</b> and the new region in the list with <b>Flood Allowed</b>. "
      "The orange bar means the changes aren't saved yet."),
    P(f"Repeat steps 3 and 4 until all seven regions are listed. Start with {c('us-la-lft')}: it's the one you can't skip."),
], "5-added"))
story.append(step(6, "Save", [
    marks([f"Check that every region you need, {c('us-la-lft')} above all, is listed and says <b>Flood Allowed</b>. (These screenshots show four of the seven.)",
           "Tap the <b>✓</b> at the top of Manage Regions to save."]),
    Spacer(1, 4),
    callout_w("Important:", "until you tap ✓, the repeater forgets the new regions the next time it restarts.", bg=WARNBG, edge=WARN),
], "6-unsaved"))
story.append(step(7, "Done", [
    P("<b>Success: OK</b> appears and the orange bar goes away. The regions are saved and survive a reboot."),
    P(f"To test, send {c('test')} on <b>#test</b> (scoped {c('us-la-lft')}) from a companion near the repeater. "
      "AcadianaBot replies, and <i>heard 1+ repeats</i> under your message means scoped traffic is getting through."),
], "7-saved"))

story.append(CondPageBreak(4 * inch))
story.append(P("Changing or removing a region later", "h1"))
story.append(step(8, "Use the region's ⋮ menu", [
    P("Open <b>Manage Regions</b> again and tap the <b>⋮</b> next to a region."),
    marks(["<b>Deny Flood</b> keeps the region on the list but stops the repeater forwarding it.",
           "<b>Delete Region</b> removes it."]),
    P("Then tap the <b>✓</b> at the top to save."),
    Spacer(1, 4),
    callout_w("Never", f"deny or delete {c('*')} or {c('us-la-lft')}.", bg=WARNBG, edge=WARN),
    Spacer(1, 4),
    P(f"Older setups may still have {c('gc-la-lft-mm')} or {c('us-la-lft-mm')}; we no longer use them, so they can be deleted.", "small"),
], "8-region-menu"))

story.append(CondPageBreak(3 * inch))
story.append(P("Using the Command Line instead", "h1"))
story.append(P("On the repeater's <b>Command Line</b> tab in the app (or over USB), send each line on its own and wait for each reply:"))
story.append(code("region def us", "region def us-la", "region def us-la-lft", "region def us-gc",
                  "region def us-southeast", "region def us-south", "region def us-east", "region save"))
story.append(Spacer(1, 6))
story.append(P(f"{c('region def')} needs firmware 1.16 or newer. On 1.10 to 1.15 use {c('region put &lt;name&gt;')} and "
               f"{c('region allowf &lt;name&gt;')} for each region, then {c('region save')}. Send {c('region')} to list what's set."))

story.append(CondPageBreak(2.5 * inch))
story.append(P("Troubleshooting", "h1"))
story.append(table(["What you see", "What to do"], [
    ["Regions gone after a reboot", "They weren't saved. Add them again and tap ✓ at the top of Manage Regions (or run " + c("region save") + ")."],
    ["No Manage Regions option, or it won't load", "Make sure you logged in with the <b>admin</b> password, update the app, and update the repeater's firmware."],
    ["Public channel stopped working", f"The {c('*')} entry must stay <b>Flood Allowed</b> (Command Line: {c('region allowf *')}, then {c('region save')})."],
    ["#acadiana, #lafayette, #bot or #test don't pass through", f"The repeater is missing {c('us-la-lft')}, or it's set to Deny Flood. Add it (or open its ⋮ menu and allow it) and save."],
    ["Scoped messages still don't pass", "Check the spelling: names must match exactly, in lowercase, and each region must be listed on its own."],
    [f"{c('region def')} is an unknown command", "Firmware is older than 1.16. Update it, or use the older commands above."],
], [2.2 * inch, 4.3 * inch]))
story.append(Spacer(1, 10))
story.append(P("Online version with the same screenshots: acadianamesh.com/wiki/manage-regions. Questions: "
               "info@acadianamesh.com or the Acadiana Mesh Discord.", "small"))

doc.build(story)
print("wrote", OUT)
