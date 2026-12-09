"""Acadiana Mesh SF7/SF9 bridge guide. usage: python3 build.py OUT.pdf LOGO ../firmware/build.py"""
import sys
OUT, LOGO, FW = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(FW).read().split("# ───────── shared content ─────────")[0]
sys.argv = ["x", "/tmp", LOGO, "/tmp"]
exec(src)  # helpers: P, c, callout, code, numbered, bullets, table, Doc, S, styles/colours
from reportlab.platypus import CondPageBreak

class OneDoc(Doc):
    def build(self, path):
        import types
        self.slug = path[:-4]
        OUTDIR_ = "."
        globals()["OUTDIR"] = "."
        Doc.build(self)

d = OneDoc("x", "SF7 / SF9 Bridge Repeater",
           "Set up a Keymind Cascade repeater that links our SF9 mesh with SF7 nodes on the same frequency. "
           "RAK4631 (WisBlock / WisMesh), RAK WisMesh 1W Booster (RAK3401 + RAK13302) and Heltec V4. Updated December 9, 2026.",
           "acadianamesh.com · SF7 / SF9 bridge guide")
W = 6.5 * inch

d.add(table(["Primary radio (radio)", "Second radio (radio2)"],
            [["<b>SF9</b>: 910.525 MHz · BW 62.5 kHz · SF 9 · CR 5", "<b>SF7</b>: 910.525 MHz · BW 62.5 kHz · SF 7 · CR 5 · receive + transmit (rxtx)"]],
            [3.25 * inch, 3.25 * inch]), Spacer(1, 8))
d.add(callout("Status:", "the RAK 1W test unit passed configuration and the timing self-test, and end-to-end tests were reported successful. "
              "Repeat the four message tests (step 6) on every new install: an earlier configuration forwarded Public in one direction only.", "ok"))
d.add(Spacer(1, 6), callout("Not stock firmware:", "the second-radio (radio2) bridge needs <b>Keymind Cascade</b>, a community MeshCore build from Mike Carper's "
              "firmware site (mikecarper.github.io/meshfirmware). Use it only for the bridge repeater; everything else stays on the official firmware from "
              "<b>flasher.meshcore.io</b>.", "tip"))

d.add(P("Set up", "h1"))
d.step("Get your equipment ready", [lambda w: bullets([
    "A <b>RAK4631</b> (WisBlock / WisMesh), a <b>RAK WisMesh 1W Booster</b> (RAK3401 + RAK13302) or a <b>Heltec V4</b>, antenna attached.",
    "A <b>data</b> USB cable, stable power, and a computer with <b>Chrome or Edge</b>.",
    "One <b>SF7</b> companion and one <b>SF9</b> companion for the end-to-end tests.",
    "The repeater's admin password.",
], w)])

d.step("Install the Keymind Cascade repeater firmware", [
    P("Open <b>mikecarper.github.io/meshfirmware</b> and connect over USB. Set <b>Firmware provider</b> to <b>Keymind Cascade</b>, "
      "<b>Hardware</b> to your exact board and <b>Role</b> to <b>repeater</b>, then pick the build for your board:"),
    lambda w: table(["Board (Hardware list)", "Build to pick", "Other builds"], [
        ["<b>RAK WisBlock / WisMesh (RAK 4631)</b>", "<b>Repeater / Unified – Reduced optional sensors + LoRa OTA</b> (marked “PICK THIS”)",
         "Unified – Full: for extra sensors. RAK_4631_repeater_gps_power (Reduced or Full): only if you know your board needs that variant. "
         "Ethernet: only with a RAK Ethernet module."],
        ["<b>RAK WisMesh 1W Booster (3401 + 13302)</b>", "<b>Repeater / Unified – Reduced optional sensors + LoRa OTA</b> (marked “PICK THIS”)",
         "Unified – Full: for extra sensors. RAK_3401_repeater_bridge_rs232_serial1: only for a wired RS232 / Serial1 bridge, not this setup."],
        ["<b>Heltec v4</b>", "<b>Repeater / heltec_v4_repeater-full-usb-wifi-ota</b>",
         "heltec_v4_expansionkit…: Heltec V4 with the Expansion Kit. heltec_v4_tft…: the TFT-screen V4. …espnow_txsync_lab…: experimental, don't use."],
    ], [1.55 * inch, 2.05 * inch, w - 3.6 * inch]),
    Spacer(1, 6),
    P("Pick the exact board: a RAK 1W Booster is not a RAK4631, and the other way round. On RAK boards, Unified – Reduced is the simplest choice, "
      "not a requirement for bridging; choose Full if optional sensors you plan to use need its drivers (table below). Heltec V4 builds come in one "
      "(Full) profile, so the table doesn't apply to it. On a unit that's already set up, use an update that doesn't erase, then check its identity "
      "and settings afterwards.", "small"),
])

d.add(CondPageBreak(3.2 * inch), P("RAK boards: Reduced or Full sensor support", "h2"),
      P("A guide to choosing, not a guarantee for your board. Check each sensor against the build and your wiring; support changes between releases.", "small"),
      table(["Sensor / feature", "Reduced", "Full"], [
          ["Repeater + LoRa OTA", "Yes", "Yes"],
          ["Board voltage / battery telemetry", "Generally kept", "Generally kept"],
          ["Power monitors (INA219 / INA226 / INA3221)*", "Core support intended*", "Core support intended*"],
          ["GPS (where the hardware supports it)*", "Depends on build*", "Depends on build*"],
          ["Temperature + humidity (AHTx0, SHT series)", "Not included", "Included"],
          ["Temp / humidity / pressure (BME280, BMP series)", "Not included", "Included"],
          ["Gas / environment (BME680)", "Not included", "Included; check the build"],
          ["Infrared temperature (MLX90614)", "Not included", "Included; check the build"],
          ["Distance (VL53L0X)", "Not included", "Included; check the build"],
      ], [3.3 * inch, 1.6 * inch, 1.6 * inch]),
      Spacer(1, 4),
      P("* Some GPS and power-monitor combinations need specific pins, firmware flags or fixes; Full doesn't guarantee every sensor works. "
        "For a solar-monitoring build, check the exact sensor driver and telemetry before deploying.", "small"))

d.add(CondPageBreak(3 * inch), P("Configure and verify", "h1"))
d.step("Open the serial console", [P("Use the flasher site's USB <b>Serial console</b> for the first setup (recommended). The repeater's admin "
                                     "<b>Command Line</b> in the MeshCore app also works, but changing the primary radio settings can drop that remote link.")])

d.step("Send these commands, in order", [
    P("One line at a time; wait for each reply before sending the next. Note the comma before <b>rxtx</b>."),
    lambda w: code("set radio 910.525,62.5,9,5", "set radio2 910.525,62.5,7,5,rxtx", "set radio2.cross on", "set repeat on", w=w),
    Spacer(1, 6),
    lambda w: table(["Command", "Reply you should see"], [
        [c("set radio"), "OK - applying in 2s"],
        [c("set radio2"), "OK - radio2 rxtx; initial preamble=512; an overlap warning; timing self-test pending"],
        [c("set radio2.cross on"), "OK"],
        [c("set repeat on"), "OK - repeat is now ON"],
    ], [1.9 * inch, w - 1.9 * inch]),
    Spacer(1, 6),
    callout("Keep both radios on 910.525 MHz.", "The firmware may warn that radio2 overlaps radio1 and suggest another frequency. "
            "<b>Don't change it</b>: radio2 has to stay on 910.525 MHz to hear existing SF7 devices. The tested same-frequency setup passed its timing self-test.", "warn"),
])

d.step("Check every setting", [
    lambda w: code("get radio", "get radio2", "get radio2.cross", "get repeat", "get radio2.status", "get radio2.timing", w=w),
    Spacer(1, 6),
    lambda w: table(["Command", "What you should see"], [
        [c("get radio"), "910.525…,62.5,9,5 (primary on SF9). Extra decimal places are normal."],
        [c("get radio2"), "910.525,62.500,7,5,rxtx,40 (auto), with the overlap warning."],
        [c("get radio2.cross"), "on"],
        [c("get repeat"), "on"],
        [c("get radio2.status"), "rxtx, errors=0, test=4/4,4/4 ready (after the self-test)."],
        [c("get radio2.timing"), "need=32,40; test=4/4,4/4 ready. Timings vary by board."],
    ], [1.9 * inch, w - 1.9 * inch]),
    Spacer(1, 6),
    P("<b>Wait for the timing self-test.</b> The first reply may say preamble=512 and wait=120s; let it finish before reading the result. "
      "A radio2 preamble of 40, shown as <b>40 (auto)</b>, is normal."),
])

d.add(KeepTogether([P("Example from a passing unit (December 8)", "h2"),
      code("get radio2.status  -> rxtx; RX=2,0 TX=2,0 ... errors=0 max=489us",
           "                      preamble=32,40; test=4/4,4/4 ready budget=538us",
           "get radio2.timing  -> chirps=4.60,45.07; need=32,40; switch=538us",
           "                      loop=0us; test=4/4,4/4 ready"),
      Spacer(1, 4),
      P("These counters and timings are a sample, not targets. What matters: <b>ready</b>, the expected radio settings, cross and repeat <b>on</b>, "
        "and errors that don't keep rising.", "small")]))

d.add(CondPageBreak(3 * inch), P("Test and troubleshoot", "h1"))
d.step("Confirm both directions", [
    P("Use an SF7 and an SF9 companion with the right channel and scope. Where you can, keep them out of direct range of each other "
      "so you know the bridge relayed the message."),
    lambda w: table(["Test", "Send from", "Expect at the other end"], [
        ["A · Direct message", "SF7", "SF9 receives it; the receipt comes back"],
        ["B · Direct message", "SF9", "SF7 receives it; the receipt comes back"],
        ["C · Public", "SF7", "SF9 receives that exact Public message"],
        ["D · Public", "SF9", "SF7 receives that exact Public message"],
    ], [1.6 * inch, 1.0 * inch, w - 2.6 * inch]),
    Spacer(1, 6),
    P("Tick each test only after you've seen it yourself. Direct messages with receipts don't prove Public floods cross, and the sender's "
      "“heard repeats” isn't proof either, because the rebroadcast happens on the other spreading factor.", "small"),
])

d.step("If one direction fails", [
    P("At a quiet time, read the counters, send exactly one unique message, then read them again:"),
    lambda w: code("get radio2.status", "[send one unique SF9 Public message]", "get radio2.status", w=w),
    Spacer(1, 6),
    lambda w: table(["What you see", "Look at next"], [
        ["SF9 RX doesn't rise", "Primary SF9 radio settings, link quality, preamble / scan timing."],
        ["SF9 RX rises, SF7 TX doesn't", "Hop limit, flood rules, region / scope, duplicate handling."],
        ["SF9 RX and SF7 TX both rise", "The destination's channel / scope and reception. Counters include other traffic."],
        ["Switch errors keep rising", "Power, timing, firmware and the radio hardware."],
    ], [2.1 * inch, w - 2.1 * inch]),
    Spacer(1, 6),
    P("Read-only commands that help:"),
    lambda w: code("get flood.filter", "get fr.2", "get fr.3", "region", "region get *", "get flood.max", "get flood.moderation", w=w),
    Spacer(1, 4),
    P("Don't delete flood filters blindly: a rule for #wardriving, for example, doesn't affect ordinary Public traffic.", "small"),
])

d.step("Deployment checklist", [lambda w: table(["", "Check"], [[ "☐", x] for x in [
    "Exact board and the right Keymind Cascade repeater build confirmed",
    "SF9 (radio) and SF7 (radio2) settings confirmed, both on 910.525 MHz",
    "radio2.cross and repeat both <b>on</b>",
    "Timing self-test shows <b>ready</b>",
    "Switch errors not rising",
    "Direct messages tested SF7 → SF9 and SF9 → SF7",
    "Public tested in both directions",
    "Antenna, stable power and admin access confirmed",
    "Regions set, <b>us-la-lft</b> at minimum (see the Add Regions guide)",
]], [0.35 * inch, w - 0.35 * inch])])

d.add(P("Links", "h2"), bullets([
    'Keymind Cascade firmware and USB flasher: <a href="https://mikecarper.github.io/meshfirmware/" color="#f94d00">mikecarper.github.io/meshfirmware</a>',
    'Firmware file picker: <a href="https://mikecarper.github.io/MeshCore/firmware_picker/" color="#f94d00">mikecarper.github.io/MeshCore/firmware_picker</a>',
    'RAK 1W BME280 telemetry discussion: <a href="https://github.com/meshcore-dev/MeshCore/issues/2902" color="#f94d00">github.com/meshcore-dev/MeshCore/issues/2902</a>',
    'Questions: the Acadiana Mesh Discord or <a href="mailto:info@acadianamesh.com" color="#f94d00">info@acadianamesh.com</a>',
], W))
d.build(OUT)
