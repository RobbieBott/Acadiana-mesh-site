"""Build the Acadiana Mesh firmware PDFs (repeater + companion, per task and chip).
usage: python3 build.py OUTDIR LOGO SHOTS"""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, Image, CondPageBreak)
from PIL import Image as PImage

OUTDIR, LOGO, SHOTS = sys.argv[1], sys.argv[2], sys.argv[3]
F = "/usr/share/fonts/truetype/dejavu/"
for n, f in [("Sans", "DejaVuSans"), ("Sans-Bold", "DejaVuSans-Bold"), ("Sans-Oblique", "DejaVuSans-Oblique"), ("Mono", "DejaVuSansMono")]:
    pdfmetrics.registerFont(TTFont(n, F + f + ".ttf"))
addMapping("Sans", 0, 0, "Sans"); addMapping("Sans", 1, 0, "Sans-Bold"); addMapping("Sans", 0, 1, "Sans-Oblique")

ORANGE = colors.HexColor("#f94d00"); INK = colors.HexColor("#1b1d24"); MUTED = colors.HexColor("#5b6070")
RULE = colors.HexColor("#e3e5ea"); CODEBG = colors.HexColor("#f4f5f7"); TIPBG = colors.HexColor("#fff4ee")
WARNBG = colors.HexColor("#fdf1f1"); WARN = colors.HexColor("#b42318"); OKBG = colors.HexColor("#eef7f0"); OK = colors.HexColor("#1f7a3d")
base = dict(fontName="Sans", textColor=INK)
S = {
    "title": ParagraphStyle("title", fontName="Sans-Bold", fontSize=20, leading=25, textColor=INK, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Sans", fontSize=10, leading=14, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="Sans-Bold", fontSize=14, leading=18, textColor=INK, spaceBefore=14, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Sans-Bold", fontSize=11, leading=15, textColor=INK, spaceBefore=8, spaceAfter=3),
    "body": ParagraphStyle("body", fontSize=10, leading=14.5, spaceAfter=6, **base),
    "small": ParagraphStyle("small", fontSize=8.5, leading=12, textColor=MUTED, fontName="Sans", spaceAfter=4),
    "cell": ParagraphStyle("cell", fontSize=9, leading=12.5, **base),
    "cellb": ParagraphStyle("cellb", fontName="Sans-Bold", fontSize=9, leading=12.5, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=9.5, leading=13.5, textColor=INK),
    "step": ParagraphStyle("step", fontSize=10, leading=14.5, **base),
    "num": ParagraphStyle("num", fontName="Sans-Bold", fontSize=9.5, leading=14.5, textColor=colors.white, alignment=1),
    "callout": ParagraphStyle("callout", fontSize=9.5, leading=13.5, **base),
}
def c(t): return f'<font name="Mono" size="9">{t}</font>'
def P(t, s="body"): return Paragraph(t, S[s])

def box(flow, w, bg, edge):
    t = Table([[flow]], colWidths=[w])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 2.5, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t
def callout(label, text, kind="tip", w=6.5 * inch):
    bg, edge = {"tip": (TIPBG, ORANGE), "warn": (WARNBG, WARN), "ok": (OKBG, OK)}[kind]
    return box(Paragraph(f"<b>{label}</b> {text}", S["callout"]), w, bg, edge)
def code(*lines, w=6.5 * inch):
    body = "<br/>".join(l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;") for l in lines)
    return box(Paragraph(body, S["code"]), w, CODEBG, ORANGE)
def numbered(items, w, size=0.24 * inch, bg=ORANGE):
    rows = [[Paragraph(str(i), S["num"]), Paragraph(t, S["step"])] for i, t in enumerate(items, 1)]
    t = Table(rows, colWidths=[size, w - size])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 2),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0)]
    st += [("BACKGROUND", (0, r), (0, r), bg) for r in range(len(rows))]
    t.setStyle(TableStyle(st)); return t
def bullets(items, w):
    return Table([[Paragraph("•", S["step"]), Paragraph(t, S["step"])] for t in items], colWidths=[0.18 * inch, w - 0.18 * inch],
                 style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)])
def table(header, rows, widths):
    data = [[Paragraph(h, S["cellb"]) for h in header]] + [[Paragraph(x, S["cell"]) for x in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 1, INK), ("LINEBELOW", (0, 1), (-1, -1), 0.5, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t
def shot(name, w):
    iw, ih = PImage.open(f"{SHOTS}/{name}.png").size
    t = Table([[Image(f"{SHOTS}/{name}.png", width=w, height=w * ih / iw)]], colWidths=[w])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, RULE)] + [(k, (0, 0), (-1, -1), 0) for k in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
    return t

class Doc:
    def __init__(self, slug, title, sub, url):
        self.slug, self.title, self.sub, self.url, self.story, self.n = slug, title, sub, url, [], 0
        logo = Image(LOGO, width=0.72 * inch, height=0.72 * inch, kind="proportional")
        t = Table([[logo, [P(title, "title"), P(sub, "sub")]]], colWidths=[0.92 * inch, 5.58 * inch])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
        self.story += [t, Spacer(1, 6)]
    def add(self, *f): self.story += list(f)
    def step(self, title, flow, img=None, img_w=1.9 * inch, label=None):
        if label is None: self.n += 1
        label = label or str(self.n)
        tw = 6.5 * inch - (img_w + 0.3 * inch if img else 0)
        head = Table([[Paragraph(label, ParagraphStyle("bn", parent=S["num"], fontSize=12, leading=18)),
                       Paragraph(title, ParagraphStyle("st", parent=S["h1"], spaceBefore=0, spaceAfter=0))]], colWidths=[0.32 * inch, tw - 0.32 * inch])
        head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), INK), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (0, 0), 0),
                                  ("RIGHTPADDING", (0, 0), (0, 0), 0), ("LEFTPADDING", (1, 0), (1, 0), 10)]))
        left = [head, Spacer(1, 7)] + [f(tw) if callable(f) else f for f in flow]
        cells = [[left, shot(img, img_w)]] if img else [[left]]
        t = Table(cells, colWidths=[tw + 0.3 * inch, img_w] if img else [6.5 * inch])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("LINEABOVE", (0, 0), (-1, 0), 0.6, RULE), ("TOPPADDING", (0, 0), (-1, -1), 11), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        self.story.append(KeepTogether([t]))
    def build(self):
        foot = f"Acadiana Mesh · {self.url}"
        def on_page(canv, doc):
            canv.saveState(); w, h = letter
            canv.setFillColor(ORANGE); canv.rect(0, h - 6, w, 6, stroke=0, fill=1)
            canv.setFont("Sans", 7.5); canv.setFillColor(MUTED)
            canv.drawString(inch, 0.55 * inch, foot); canv.drawRightString(w - inch, 0.55 * inch, f"Page {doc.page}")
            canv.restoreState()
        doc = BaseDocTemplate(f"{OUTDIR}/{self.slug}.pdf", pagesize=letter, leftMargin=inch, rightMargin=inch, topMargin=0.75 * inch,
                              bottomMargin=0.85 * inch, title=self.title, author="Acadiana Mesh", subject=self.sub)
        doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)], onPage=on_page)])
        doc.build(self.story)
        print(self.slug, "pages:", doc.page)

# ───────── shared content ─────────
FLASHER = "<b>flasher.meshcore.io</b>"
OFFICIAL = callout("Official site only:", f"use {FLASHER}. meshcore.io is the official MeshCore site; Acadiana Mesh doesn't support the .uk MeshCore sites or firmware from them.", "tip")
def before_usb(d):
    d.add(P("Before you start", "h1"), bullets([
        "<b>Antenna on first.</b> Never power a radio without its antenna attached.",
        "A <b>computer</b> with <b>Chrome or Edge</b> (Safari, Firefox and phones can't use the web flasher).",
        "A <b>data</b> USB cable. Many charging cables carry power only; if no port shows up, try another cable.",
        "Close anything else using the radio's USB port (the MeshCore app over USB, other flasher tabs).",
    ], 6.5 * inch), Spacer(1, 4), OFFICIAL)
ERASE_NEW = callout("Erasing gives the node a new identity:", "a new public key and prefix, with all settings and contacts wiped. That's right for a first install. Never erase when updating.", "warn")
DONT_ERASE = callout("Updating? Don't erase.", "An update keeps the key (and prefix), settings and contacts. <b>Erase device</b> / <b>Erase Flash</b> would wipe all of that and give the node a new key.", "warn")
def pick_device(role_txt, role_mark):
    return [P(f"Open {FLASHER} in Chrome or Edge and pick your device from the list (type its name in <b>Filter</b>)."),
            lambda w: numbered(["Blue Nordic logo = <b>nRF52</b> board.", "Red Espressif logo = <b>ESP32</b> board."], w),
            P(f"Then choose the role: <b>{role_txt}</b> (mark {role_mark} on the role screenshot in the next step).", "small")]
MANUAL_ESP = ("Flasher can't connect? Put it in flashing mode by hand: on a <b>Heltec</b>, hold <b>USER</b> (PRG), press and release <b>RST</b>, "
              "let go of USER (the screen stays black). Other ESP32 boards: hold <b>BOOT</b>, tap <b>RST</b>, let go of BOOT. Flash, then press RST once.")
MANUAL_NRF = ("Not showing up? Put it in flashing mode by hand: press <b>reset twice quickly</b> (RAK4631, T114, Xiao nRF52, ProMicro) until a USB drive appears. "
              "T1000-E: hold the button and reconnect the magnetic cable twice.")
CHECK = ["Log out of the repeater in the MeshCore app and log back in as admin.", f"Send {c('ver')} to confirm the new version.",
         f"Send {c('clock')}. If it's wrong, tap <b>Sync Clock</b> (or send {c('clock sync')}).",
         f"Send {c('region')} and check {c('us-la-lft')} and the other regions are still there.", "Send an <b>Advert</b>."]
def trouble(d, rows):
    d.add(KeepTogether([P("If something goes wrong", "h1"), table(["What you see", "What to do"], rows, [2.1 * inch, 4.4 * inch]),
          Spacer(1, 10), P("Questions? Ask on the Acadiana Mesh Discord or email info@acadianamesh.com.", "small")]))
T_PORT = ["No port in the pop-up", "Try another data cable and USB port, then flashing mode by hand. Windows: look under Ports (COM &amp; LPT) in Device Manager."]
T_BUSY = ["“Failed to open serial port”", "Close the MeshCore app, other flasher tabs and serial monitors; unplug and replug."]
T_NEWKEY = ["New key after updating", "It was erased: its prefix changed and people must re-add it. For a repeater, update its key in the directory with <b>Find it on the mesh</b>."]

def setup_repeater(d):
    d.step("Set it up for Acadiana Mesh", [
        P("Leave it plugged in. On the flasher's main page tap the <b>gears icon</b> (<b>Repeater Setup</b>, mark 3 on the device-list screenshot; it opens config.meshcore.io), click <b>Connect</b> and choose the port. Set:"),
        lambda w: bullets(["<b>Radio:</b> 910.525 MHz, bandwidth 62.5, spreading factor 9, coding rate 5.",
                           "<b>Name:</b> where it is, like “Rayne Water Tower”.",
                           f"<b>Admin password:</b> change it from the default {c('password')}. Guest password: leave blank.",
                           "<b>Location:</b> approximate is fine."], w),
        P("Or use <b>Console</b> (the terminal icon, mark 4) and send these one at a time, with your own values:"),
        lambda w: code("set radio 910.525,62.5,9,5", "set name Rayne Water Tower", "password your-new-admin-password",
                       "set lat 30.2350", "set lon -92.2680", "reboot", w=w),
    ])
    d.step("Finish in the MeshCore app", [
        P("Log into the repeater from your companion as admin, then:"),
        lambda w: numbered(["<b>Sync Clock</b> on the Settings tab.",
                            f"Apply the common settings from the Wiki, including {c('set path.hash.mode 1')} (2-byte paths), and your repeater profile.",
                            f"Add the regions, {c('us-la-lft')} at the very least (see the <i>Add Regions</i> guide).",
                            "Fill in owner info, send an <b>Advert</b>, and claim it in the Repeater Directory at acadianamesh.com/repeaters."], w),
    ])

def setup_companion(d):
    d.step("Set it up for Acadiana Mesh", [
        P("Pair it with the MeshCore app on your phone, then set:"),
        lambda w: bullets(["Your name.", "Radio: preset <b>USA/Canada (Recommended)</b>, then change <b>Spreading Factor to 9</b>: 910.525 MHz, BW 62.5, SF 9, CR 5.",
                           "Path hash size: <b>2 bytes</b>.", "Our channels from acadianamesh.com/channels."], w),
        P("Full walkthrough: Wiki → Getting Started → Setting Up Your Companion.", "small"),
    ])

APP = ("<b>MeshCore Update</b> app by Aleksandrs Sergejevs: free on the App Store (iOS 26+) and Google Play. It downloads the official MeshCore firmware and updates "
       "repeaters over the air: ESP32 over the repeater's MeshCore-OTA WiFi, nRF52 over Bluetooth. It's an independent app, not made by MeshCore.")
def app_option(d, chip):
    how = "joins the repeater's <b>MeshCore-OTA</b> WiFi and uploads the firmware" if chip == "esp32" else "finds the repeater over <b>Bluetooth</b> and uploads the firmware"
    d.step("Option A (easiest): the MeshCore Update app", [
        lambda w: Table([[Image(f"{SHOTS}/app-icon.png", width=0.62 * inch, height=0.62 * inch), Paragraph(APP, S["body"])]],
                        colWidths=[0.8 * inch, w - 0.8 * inch], style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
        lambda w: numbered(["Install <b>MeshCore Update</b> (search “MeshCore Update” in the App Store or Google Play).",
                            f"Put the repeater in update mode: in the MeshCore app, log into it as admin, open <b>Command Line</b> and send {c('start ota')}.",
                            f"In MeshCore Update, pick your hardware and the newest official release, then start the update. The app {how}.",
                            "Stay near the repeater until it finishes, then do the checks at the end of this guide."], w),
        P("If the app can't find or update your repeater, use the manual steps below instead. The app's screens may differ a little from this description.", "small"),
    ], label="A")

# ───────── Repeater guides ─────────
def rep_new(chip):
    d = Doc(f"Repeater-New-{chip.upper().replace('NRF52','nRF52')}", f"Install MeshCore on a New Repeater ({'ESP32' if chip=='esp32' else 'nRF52'})",
            "First-time install over USB at your desk, then setup for Acadiana Mesh. December 2026.", f"acadianamesh.com/wiki/flash-repeater/?task=new&chip={chip}")
    before_usb(d); d.add(Spacer(1, 6), ERASE_NEW)
    d.step("Open the flasher and pick your device", pick_device("Repeater", 2), "home")
    d.step("Choose Repeater", [P("Tap <b>Repeater</b> (mark 2). The newest firmware version is already selected at the top of the <b>Version</b> list; keep it.")], "roles")
    if chip == "esp32":
        d.step("Erase and flash", [lambda w: numbered(["Tick <b>Erase device</b> (mark 1).", "Click <b>Flash!</b> (mark 2), choose the port in the pop-up and click <b>Connect</b>.",
                                                       "Wait for it to finish (a minute or two) without unplugging."], w), P(MANUAL_ESP, "small")], "esp32-page")
    else:
        d.step("Erase and flash", [P("Use the three buttons in order; each asks you to pick the port again."),
                                   lambda w: numbered(["<b>Enter DFU mode</b> (mark 1), pick the port.", "<b>Erase Flash</b> (mark 2), pick the port, wait.",
                                                       "<b>Flash!</b> (mark 3), pick the port, wait."], w), P(MANUAL_NRF, "small")], "nrf52-page")
        d.step("Install the OTAFIX bootloader (recommended)", [
            P("The flasher recommends it (mark 4 on the previous screenshot). With it, a failed over-the-air update can simply be retried instead of needing a ladder."),
            lambda w: numbered(["Double-tap reset so the board shows up as a USB drive.",
                                f"Open {c('INFO_UF2.TXT')} and note the <b>Board-ID</b>. If it already mentions OTAFIX, skip this step.",
                                "From the flasher's <b>Download</b> menu, save the <b>…OTAFIX….uf2</b> file (mark 4) and drag it onto the drive. It reboots by itself.",
                                f"Double-tap reset again to confirm: {c('INFO_UF2.TXT')} now mentions OTAFIX."], w)], "nrf52-download", 2.2 * inch)
    setup_repeater(d)
    rows = [T_PORT, T_BUSY, ["Can't log in after flashing", f"The admin password is the default {c('password')} until you change it."]]
    trouble(d, rows); d.build()

def rep_usb(chip):
    d = Doc(f"Repeater-Update-USB-{'ESP32' if chip=='esp32' else 'nRF52'}", f"Update a Repeater over USB ({'ESP32' if chip=='esp32' else 'nRF52'})",
            "Update the firmware with a cable and keep its key, settings and regions. December 2026.", f"acadianamesh.com/wiki/flash-repeater/?task=usb&chip={chip}")
    before_usb(d); d.add(Spacer(1, 6), DONT_ERASE)
    d.step("Open the flasher and pick your device", pick_device("Repeater", 2), "home")
    d.step("Choose Repeater", [P("Tap <b>Repeater</b> (mark 2) and keep the newest version at the top of the <b>Version</b> list.")], "roles")
    if chip == "esp32":
        d.step("Flash the update, without erasing", [lambda w: numbered(["Make sure <b>Erase device is NOT ticked</b> (mark 1).",
                                                                         "Click <b>Flash!</b> (mark 2), choose the port and click <b>Connect</b>.",
                                                                         "Wait for it to finish; the repeater restarts by itself."], w), P(MANUAL_ESP, "small")], "esp32-page")
    else:
        d.step("Flash the update, without erasing", [lambda w: numbered(["<b>Enter DFU mode</b> (mark 1), pick the port.",
                                                                         "<b>Skip Erase Flash</b> (mark 2).",
                                                                         "<b>Flash!</b> (mark 3), pick the port and wait. The repeater restarts by itself."], w),
                                                     P("Or double-tap reset and drag the <b>.uf2</b> from the Download menu onto the USB drive; that also keeps everything. " + MANUAL_NRF, "small")], "nrf52-page")
    d.step("Check it", [lambda w: numbered(CHECK, w)])
    trouble(d, [T_PORT, T_BUSY, T_NEWKEY]); d.build()

def rep_ota(chip):
    E = chip == "esp32"
    d = Doc(f"Repeater-Update-OTA-{'ESP32' if E else 'nRF52'}", f"Update a Repeater over the Air ({'ESP32' if E else 'nRF52'})",
            "Update a repeater you can't easily plug in, " + ("over its own WiFi." if E else "over Bluetooth.") + " December 2026.",
            f"acadianamesh.com/wiki/flash-repeater/?task=ota&chip={chip}")
    d.add(P("Before you start", "h1"), bullets([
        "Be near the repeater: " + ("<b>WiFi range</b> (tens of metres)." if E else "<b>Bluetooth range</b>, so stand close."),
        "The MeshCore app on your phone, a companion that can reach the repeater, and the repeater's <b>admin password</b>.",
        "Firmware from the official flasher only. " + ("A phone or laptop that can join WiFi and open a web page." if E else "Nordic's nRF Device Firmware Update app, if you use the manual steps."),
    ], 6.5 * inch), Spacer(1, 4), OFFICIAL, Spacer(1, 6), DONT_ERASE)
    if not E:
        d.add(Spacer(1, 6), callout("OTAFIX bootloader:", "the flasher recommends it for nRF52 over-the-air updates, because with it a failed update can simply be retried. "
                                    "It's installed once over USB; add it next time the repeater is on your desk. You can still update without it.", "tip"))
    app_option(d, chip)
    d.add(CondPageBreak(3 * inch), P("Option B: manual steps", "h1"), P("Use these if you'd rather not use the app, or it can't update your repeater. Then do the checks in the last step either way."))
    if E:
        d.step("Download the update file", [P(f"On {FLASHER} pick your device, then <b>Repeater</b> and the newest version. Open <b>Download</b> and save the plain <b>.bin</b> file (mark 2) on the phone or laptop you'll take to the repeater."),
                                            callout("Not the merged file:", "never use the <b>-merged.bin</b> (mark 1) for an over-the-air update.", "warn", w=4.0 * inch)], "esp32-download", 2.2 * inch)
        d.step("Put the repeater in update mode", [P(f"In the MeshCore app, log into the repeater as admin, open its <b>Command Line</b> tab and send {c('start ota')}. It replies with an address like {c('http://192.168.4.1/update')} and turns on its own WiFi for a few minutes.")])
        d.step("Join its WiFi", [P("Near the repeater, connect your phone or laptop to the WiFi network <b>MeshCore-OTA</b>.")])
        d.step("Upload the file", [P(f"Open {c('http://192.168.4.1/update')} in a browser. Check the node name on the page is the repeater you mean, tap <b>Choose file</b>, pick the .bin and wait for the progress bar to finish. Then reconnect your phone to your normal WiFi.")])
    else:
        d.step("Download the update file", [P(f"On {FLASHER} pick your device, then <b>Repeater</b> and the newest version. Open <b>Download</b> and save the <b>.zip</b> (mark 1) to your phone.")], "nrf52-download", 2.2 * inch)
        d.step("Install and set up the DFU app", [P("Install Nordic's <b>nRF Device Firmware Update</b> (search “nrf dfu”). In its Settings, once:"),
                                                  lambda w: bullets(["Packet receipt notifications: <b>on</b>, Number of packets: <b>8</b>",
                                                                     "Disable resume: <b>on</b>, Prepare object delay: <b>0 ms</b>, Force scanning: <b>on</b>",
                                                                     "Android only: Request high MTU: <b>off</b>"], w)])
        d.step("Put the repeater in update mode", [P(f"In the MeshCore app, log into the repeater as admin, open its <b>Command Line</b> tab and send {c('start ota')}. Wait for a reply starting {c('OK')}.")])
        d.step("Upload the file", [P("Within Bluetooth range, open the DFU app, select the .zip, then the repeater, and press <b>Start</b> (or Upload). Keep the phone close until it finishes."),
                                   P("If it fails part way: with OTAFIX it stays in update mode, so run the upload again. Without it, it may need a USB cable to recover.", "small")])
    d.step("Check it", [lambda w: numbered(CHECK, w)])
    rows = [["Progress stalls or fails", f"Send {c('reboot')} to the repeater from the app, then start again from {c('start ota')}."]]
    rows += ([["No MeshCore-OTA WiFi", f"Move closer and check {c('start ota')} got a reply; update mode times out, so send it again."]] if E else
             [["Repeater not listed in the DFU app", f"Send {c('start ota')} again and make sure Force scanning is on; toggle Bluetooth or restart the phone."],
              ["Stuck at “Enabling Bootloader”", "Forget the repeater in your phone's Bluetooth settings and pair it again through the DFU app."]])
    rows.append(T_NEWKEY)
    trouble(d, rows); d.build()

# ───────── Companion guides ─────────
def comp(task, chip):
    E = chip == "esp32"; new = task == "new"; C = "ESP32" if E else "nRF52"
    d = Doc(f"Companion-{'New' if new else 'Update'}-{C}", f"{'Install MeshCore on a Companion' if new else 'Update a Companion'} ({C})",
            ("First-time install with the web flasher, then setup for Acadiana Mesh." if new else "Update the node you carry and keep your contacts, channels and key.") + " December 2026.",
            f"acadianamesh.com/wiki/flash-companion/?task={task}&chip={chip}")
    before_usb(d); d.add(Spacer(1, 6), ERASE_NEW if new else DONT_ERASE)
    if not new:
        d.step("Check your version", [P("In the MeshCore app the node's firmware version is on its device info; the flasher's <b>Version</b> list shows the newest. Optional but worth it: export your settings in the app first.")])
    d.step("Open the flasher and pick your device", pick_device("Companion Bluetooth", 1), "home")
    d.step("Choose the role", [P("Tap <b>Companion Bluetooth</b> (mark 1) for a node you pair with your phone." if new else
                                 "Tap the <b>same role</b> the node has now: usually <b>Companion Bluetooth</b> (mark 1)."),
                               P("Keep the newest version at the top of the <b>Version</b> list.", "small")], "roles")
    if E:
        items = (["Tick <b>Erase device</b> (mark 1).", "Click <b>Flash!</b> (mark 2), choose the port in the pop-up and click <b>Connect</b>.", "Wait a minute or two without unplugging; the node restarts into MeshCore."] if new else
                 ["Make sure <b>Erase device is NOT ticked</b> (mark 1).", "Click <b>Flash!</b> (mark 2), choose the port and click <b>Connect</b>.", "Wait for it to finish without unplugging."])
        d.step("Erase and flash" if new else "Flash the update, without erasing", [lambda w: numbered(items, w), P(MANUAL_ESP, "small")], "esp32-page")
    else:
        items = (["<b>Enter DFU mode</b> (mark 1), pick the port.", "<b>Erase Flash</b> (mark 2), pick the port, wait.", "<b>Flash!</b> (mark 3), pick the port, wait."] if new else
                 ["<b>Enter DFU mode</b> (mark 1), pick the port.", "<b>Skip Erase Flash</b> (mark 2).", "<b>Flash!</b> (mark 3), pick the port and wait."])
        extra = ("Drag-and-drop instead: double-tap reset so it appears as a USB drive and drag the .uf2 from the Download menu onto it. " if True else "") + MANUAL_NRF
        d.step("Erase and flash" if new else "Flash the update, without erasing", [lambda w: numbered(items, w), P(extra, "small")], "nrf52-page")
    if new:
        setup_companion(d)
    else:
        d.step("Check it", [P("Reconnect in the app, check the radio settings are unchanged (910.525 MHz, BW 62.5, SF 9, CR 5) and send an advert. If your phone won't reconnect, forget the node in your phone's Bluetooth settings and pair it again from the app.")])
    rows = [T_PORT, T_BUSY, ["App won't pair after flashing", "Forget the node in your phone's Bluetooth settings, then connect again from the MeshCore app."]]
    if not new: rows.append(["Contacts and name gone", "The node was erased, so it has a new key. Set it up again and re-add your contacts."])
    trouble(d, rows); d.build()

for ch in ("esp32", "nrf52"):
    rep_new(ch); rep_usb(ch); rep_ota(ch); comp("new", ch); comp("update", ch)
