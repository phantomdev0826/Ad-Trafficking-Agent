"""Generate portfolio screenshots for Conductor as PIL composites.

  workflow.png  — Two-phase agent state machine
  planner.png   — Vertex AI Agent Engine console (planner run)
  approval.png  — Approval email view
  executor.png  — Executor run with Google Ad Manager resource IDs
  sheet.png     — Generated trafficking sheet

Run from repo root:  python3 scripts/make_screenshots.py
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Palette — enterprise blue
BG          = (248, 250, 252)   # slate-50
SURFACE     = (255, 255, 255)
SURFACE_2   = (250, 251, 253)
BORDER      = (226, 232, 240)   # slate-200
BORDER_SOFT = (241, 245, 249)
INK         = (15, 23, 42)      # slate-900
INK_SECOND  = (71, 85, 105)     # slate-600
INK_DIM     = (148, 163, 184)   # slate-400
ACCENT      = (79, 70, 229)     # indigo-600
ACCENT_SOFT = (224, 231, 255)   # indigo-100
GREEN       = (16, 185, 129)    # emerald-500
GREEN_SOFT  = (220, 252, 231)
RED         = (239, 68, 68)
RED_SOFT    = (254, 226, 226)
AMBER       = (245, 158, 11)
AMBER_SOFT  = (254, 243, 199)
BLUE        = (37, 99, 235)
BLUE_SOFT   = (219, 234, 254)
GMAIL_RED   = (234, 67, 53)
GAM_GREEN   = (52, 168, 83)
SIDEBAR     = (248, 250, 252)

W, H = 1600, 1000
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def f(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    if mono:
        p = ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
             if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
    else:
        p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
             if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    try:
        return ImageFont.truetype(p, size=size)
    except OSError:
        return ImageFont.load_default()


def canvas(bg=BG):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img, "RGBA")


def card(d, x, y, w, h, *, fill=SURFACE, border=BORDER, radius=12):
    d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=fill, outline=border, width=1)


def text(d, xy, s, *, font, fill=INK, anchor="lt"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def chip(d, x, y, label, *, fill=ACCENT_SOFT, ink=ACCENT, pad=(10, 6), bold=True):
    fnt = f(13, bold=bold)
    bbox = d.textbbox((0, 0), label, font=fnt)
    w = bbox[2] - bbox[0] + pad[0] * 2
    h = bbox[3] - bbox[1] + pad[1] * 2
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=fill)
    text(d, (x + pad[0], y + pad[1] - 2), label, font=fnt, fill=ink)
    return w


def draw_topbar(d, title: str, subtitle: str = ""):
    d.rectangle((0, 0, W, 56), fill=SURFACE)
    d.line((0, 56, W, 56), fill=BORDER, width=1)
    # Logo
    d.rounded_rectangle((24, 14, 56, 46), radius=8, fill=ACCENT)
    text(d, (40, 30), "C", font=f(18, bold=True), fill=SURFACE, anchor="mm")
    text(d, (68, 28), title, font=f(15, bold=True), anchor="lm")
    if subtitle:
        d.line((220, 16, 220, 40), fill=BORDER, width=1)
        text(d, (236, 28), subtitle, font=f(12), fill=INK_DIM, anchor="lm")
    text(d, (W - 84, 28), "us-central1", font=f(12, mono=True), fill=INK_DIM, anchor="rm")
    d.ellipse((W - 64, 14, W - 32, 46), fill=ACCENT_SOFT, outline=BORDER)
    text(d, (W - 48, 30), "V", font=f(13, bold=True), fill=ACCENT, anchor="mm")


def draw_sidebar(d, active: str):
    d.rectangle((0, 56, 240, H), fill=SIDEBAR)
    d.line((240, 56, 240, H), fill=BORDER, width=1)
    text(d, (24, 88), "Conductor", font=f(11, bold=True), fill=INK_DIM)
    items = ["Runs", "Workflow", "Inbox", "Sheets", "Approvals", "Logs", "Settings"]
    y = 116
    for label in items:
        is_active = label == active
        if is_active:
            d.rounded_rectangle((16, y - 6, 224, y + 28), radius=8, fill=SURFACE, outline=BORDER)
        text(d, (32, y + 10), label,
             font=f(14, bold=is_active),
             fill=ACCENT if is_active else INK_SECOND, anchor="lm")
        y += 44
    # Footer
    d.rounded_rectangle((16, H - 124, 224, H - 24), radius=8, fill=SURFACE, outline=BORDER)
    text(d, (32, H - 104), "Vertex AI", font=f(11, bold=True), fill=INK_DIM)
    text(d, (32, H - 82), "reasoning-engine", font=f(13, bold=True))
    text(d, (32, H - 60), "id: 6618613597490642944", font=f(10, mono=True), fill=INK_DIM)
    d.ellipse((32, H - 40, 42, H - 30), fill=GREEN)
    text(d, (50, H - 35), "deployed · healthy", font=f(11), fill=INK_DIM, anchor="lm")


def arrow(d, x1, y1, x2, y2, *, color=INK_DIM, width=2):
    import math
    d.line((x1, y1, x2, y2), fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    ah_len = 12
    ahx = x2 - ah_len * math.cos(ang)
    ahy = y2 - ah_len * math.sin(ang)
    d.polygon([(x2, y2),
               (ahx - 6 * math.sin(ang), ahy + 6 * math.cos(ang)),
               (ahx + 6 * math.sin(ang), ahy - 6 * math.cos(ang))], fill=color)


# ─────────────────────────────────────────────────────────────
# workflow.png — Two-phase agent state machine
# ─────────────────────────────────────────────────────────────
def workflow():
    img, d = canvas()
    draw_topbar(d, "Conductor", "Two-phase agent on Vertex AI Agent Engine")
    draw_sidebar(d, "Workflow")

    text(d, (280, 88), "End-to-end workflow", font=f(22, bold=True))
    text(d, (280, 118), "Email arrives → Planner proposes → Specialist approves → Executor commits", font=f(13), fill=INK_DIM)

    # Lanes — Email | Planner | HITL | Executor | Ad Server
    lane_y = 180
    lane_h = 740
    lanes = [
        ("Inbox",     280,  GMAIL_RED,  "Gmail Watch + Pub/Sub"),
        ("Planner",   500,  ACCENT,     "Tools A · B · C"),
        ("HITL",      820,  AMBER,      "Specialist approval"),
        ("Executor", 1060,  ACCENT,     "Tool D"),
        ("Ad server",1300,  GAM_GREEN,  "Google Ad Manager"),
    ]
    for name, x, color, sub in lanes:
        # Lane header pill
        d.rounded_rectangle((x, lane_y, x + 220, lane_y + 50), radius=10, fill=color)
        text(d, (x + 110, lane_y + 18), name.upper(), font=f(12, bold=True), fill=SURFACE, anchor="mm")
        text(d, (x + 110, lane_y + 36), sub, font=f(10), fill=SURFACE, anchor="mm")
        # Lane background
        d.rounded_rectangle((x, lane_y + 60, x + 220, lane_y + lane_h - 60),
                            radius=10, fill=SURFACE, outline=BORDER, width=1)

    # Steps — one per lane
    def step(lane_x, sy, title, lines, *, color=ACCENT):
        card(d, lane_x + 10, sy, 200, 110, radius=8, fill=SURFACE_2, border=BORDER)
        d.rectangle((lane_x + 10, sy, lane_x + 14, sy + 110), fill=color)
        text(d, (lane_x + 24, sy + 14), title, font=f(13, bold=True))
        for i, line in enumerate(lines):
            text(d, (lane_x + 24, sy + 38 + i * 16), line, font=f(11, mono=True), fill=INK_SECOND)

    # Inbox lane (x=280)
    step(280, 260, "IO email", ["subject: IO_TAGS_FILE", "attach: IO_aug.xlsx", "from: alyssa@", "       agency.com"], color=GMAIL_RED)
    step(280, 400, "Pub/Sub", ["topic:", "  gmail-watch-push", "msg_id: 4e2b…", "size: 248 KB"], color=GMAIL_RED)
    step(280, 540, "Cloud Function", ["trigger: pubsub.run", "duration: 0.42 s", "→ vertex agent"], color=GMAIL_RED)

    # Planner lane (x=500)
    step(500, 260, "Tool A — email", ["validate sender ✓", "extract .xlsx ✓", "rows: 18 lines", "ads: 6 placements"], color=ACCENT)
    step(500, 400, "Tool B — OMS", ["lookup advertiser", "Acme Co. · IO-7421", "budget: $42,000", "usage:  $18,200", "remaining ✓"], color=ACCENT)
    step(500, 540, "Tool C — sheet", ["generate sheet", "tabs: 3", "rows: 18", "TKR_2026-08.xlsx"], color=ACCENT)
    step(500, 680, "Send approval", ["draft reply", "attach sheet", "→ alyssa@agency"], color=ACCENT)

    # HITL lane (x=820)
    step(820, 380, "Approval email", ["6 line items planned", "$42,000 advertiser", "sheet preview ↓"], color=AMBER)
    step(820, 520, "Reply 'approved'", ["from: alyssa@", "subject: Re: …", "body: approved", "→ executor"], color=AMBER)

    # Executor lane (x=1060)
    step(1060, 260, "Tool D — orders", ["create order", "OrderId 4421987", "advertiser: Acme", "status: DRAFT"], color=ACCENT)
    step(1060, 400, "Tool D — line items", ["6 line items", "type: STANDARD", "cost: CPM", "all PAUSED"], color=ACCENT)
    step(1060, 540, "Tool D — creatives", ["link 14 creatives", "size: 728×90", "size: 300×250", "associations OK"], color=ACCENT)
    step(1060, 680, "Confirmation", ["reply specialist", "with resource IDs", "→ archive run"], color=ACCENT)

    # Ad server lane (x=1300)
    step(1300, 320, "Order created", ["id: 4421987", "name: Acme · Aug"], color=GAM_GREEN)
    step(1300, 460, "Line items", ["6 created · PAUSED", "ready to activate"], color=GAM_GREEN)
    step(1300, 600, "Creatives", ["14 linked", "all sizes verified"], color=GAM_GREEN)

    # Arrows between lanes
    arrow(d, 500, 315, 510, 315, color=INK_DIM)
    arrow(d, 720, 595, 830, 435, color=AMBER)
    arrow(d, 1040, 575, 1070, 575, color=GREEN)
    arrow(d, 1280, 735, 1310, 375, color=INK_DIM)

    img.save(OUT / "workflow.png", optimize=True)
    print("✓ workflow.png")


# ─────────────────────────────────────────────────────────────
# planner.png — Vertex AI Agent Engine console (planner run)
# ─────────────────────────────────────────────────────────────
def planner():
    img, d = canvas()
    draw_topbar(d, "Conductor", "Vertex AI · reasoning-engine run")
    draw_sidebar(d, "Runs")

    # Top — run header
    text(d, (280, 88), "Run #4421987 — Planner phase", font=f(22, bold=True))
    text(d, (280, 118), "Triggered by IO email from alyssa@agency.com · 2026-08-12 14:23 UTC", font=f(13), fill=INK_DIM)

    # Status chips
    cx = 280
    cx += chip(d, cx, 144, "PLANNER", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "completed", fill=GREEN_SOFT, ink=GREEN) + 8
    cx += chip(d, cx, 144, "tools 3/3 ok", fill=GREEN_SOFT, ink=GREEN) + 8
    cx += chip(d, cx, 144, "duration 6.41 s", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "tokens 8,412", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "$0.029", fill=ACCENT_SOFT, ink=ACCENT) + 8

    # Span waterfall
    panel_y = 200
    panel_h = 360
    card(d, 280, panel_y, 880, panel_h)
    text(d, (300, panel_y + 18), "Execution trace", font=f(15, bold=True))
    text(d, (300, panel_y + 42), "Tool call timeline · click a span for I/O", font=f(11), fill=INK_DIM)

    # Span data: (label, start_s, dur_s, color)
    spans = [
        ("planner.start",            0.00, 0.05, ACCENT),
        ("  reason.intent",          0.05, 0.42, ACCENT),
        ("  tool.email_service",     0.47, 0.31, GREEN),
        ("    parse xlsx attachment",0.50, 0.18, GREEN),
        ("    validate sender",      0.68, 0.10, GREEN),
        ("  reason.next_tool",       0.78, 0.21, ACCENT),
        ("  tool.boostr_oms",        0.99, 1.84, BLUE),
        ("    lookup advertiser",    1.05, 0.42, BLUE),
        ("    fetch budget",         1.47, 0.68, BLUE),
        ("    validate dates",       2.15, 0.68, BLUE),
        ("  reason.next_tool",       2.83, 0.18, ACCENT),
        ("  tool.sheet_generator",   3.01, 2.40, AMBER),
        ("    template render",      3.05, 0.81, AMBER),
        ("    line-item loop ×18",   3.86, 1.45, AMBER),
        ("    write xlsx + s3 put",  5.31, 0.10, AMBER),
        ("  reason.finalize",        5.41, 0.32, ACCENT),
        ("  email.send_approval",    5.73, 0.68, GREEN),
    ]
    total = 6.41
    bx = 300
    by = panel_y + 76
    bw = 840
    label_w = 280
    chart_w = bw - label_w - 20
    for label, st, dur, color in spans:
        text(d, (bx, by + 5), label, font=f(11, mono=True), fill=INK_SECOND)
        # bar
        bar_x = bx + label_w + (chart_w * st / total)
        bar_w = max(2, int(chart_w * dur / total))
        d.rounded_rectangle((bar_x, by + 2, bar_x + bar_w, by + 14), radius=2, fill=color)
        # duration label
        if bar_w > 50:
            text(d, (bar_x + 4, by + 8), f"{dur:.2f}s", font=f(10, mono=True), fill=SURFACE, anchor="lm")
        else:
            text(d, (bar_x + bar_w + 6, by + 8), f"{dur:.2f}s", font=f(10, mono=True), fill=INK_DIM, anchor="lm")
        by += 16

    # Right side — tool detail panel
    sx = 1180
    sy = panel_y
    card(d, sx, sy, 396, panel_h)
    text(d, (sx + 20, sy + 18), "tool.boostr_oms", font=f(15, bold=True))
    chip(d, sx + 250, sy + 18, "1.84 s", fill=BLUE_SOFT, ink=BLUE, pad=(8, 4))
    text(d, (sx + 20, sy + 50), "Input", font=f(11, bold=True), fill=INK_DIM)
    code_lines = [
        '{',
        '  "advertiser_name": "Acme Co.",',
        '  "io_number": "IO-7421",',
        '  "as_of": "2026-08-12"',
        '}',
    ]
    cy = sy + 72
    for ln in code_lines:
        text(d, (sx + 28, cy), ln, font=f(11, mono=True), fill=INK_SECOND)
        cy += 17

    text(d, (sx + 20, sy + 180), "Output", font=f(11, bold=True), fill=INK_DIM)
    out_lines = [
        '{',
        '  "advertiser_id": "ADV-3392",',
        '  "io": {',
        '    "id": "IO-7421",',
        '    "budget":     42000.00,',
        '    "usage":      18200.00,',
        '    "remaining":  23800.00,',
        '    "start": "2026-08-01",',
        '    "end":   "2026-08-31"',
        '  },',
        '  "valid": true',
        '}',
    ]
    cy = sy + 202
    for ln in out_lines:
        text(d, (sx + 28, cy), ln, font=f(11, mono=True), fill=INK_SECOND)
        cy += 16

    # Bottom — Approval email preview
    ey = panel_y + panel_h + 24
    eh = H - ey - 40
    card(d, 280, ey, 880, eh)
    text(d, (300, ey + 16), "Outbound email", font=f(15, bold=True))
    text(d, (300, ey + 38), "to: alyssa@agency.com · subject: Re: IO_TAGS_FILE — TKR 2026-08", font=f(11, mono=True), fill=INK_DIM)
    body = [
        "Hi Alyssa,",
        "",
        "Planned actions for IO-7421 (Acme Co., August 2026):",
        "  • Create order  Acme · Aug 2026  (advertiser ADV-3392)",
        "  • 6 line items  type=STANDARD  cost=CPM  start 2026-08-01",
        "  • 14 creatives  sizes 728×90, 300×250, 970×250",
        "",
        "Trafficking sheet attached.  Reply 'approved' to proceed.",
        "Reply with corrections, or 'cancel' to abort.",
        "",
        "— Conductor",
    ]
    by_ = ey + 70
    for ln in body:
        text(d, (300, by_), ln, font=f(12, mono=True))
        by_ += 18

    # Right — next step
    nsx = 1180
    nsy = ey
    nh = eh
    card(d, nsx, nsy, 396, nh)
    text(d, (nsx + 20, nsy + 16), "Next step", font=f(15, bold=True))
    text(d, (nsx + 20, nsy + 42), "Waiting on specialist reply", font=f(11), fill=INK_DIM)
    chip(d, nsx + 20, nsy + 76, "AWAITING APPROVAL", fill=AMBER_SOFT, ink=AMBER)
    text(d, (nsx + 20, nsy + 130), "On reply", font=f(11, bold=True), fill=INK_DIM)
    text(d, (nsx + 20, nsy + 152), "'approved' → executor", font=f(12, mono=True))
    text(d, (nsx + 20, nsy + 172), "anything else → human", font=f(12, mono=True))
    text(d, (nsx + 20, nsy + 192), "no reply 24h → ping", font=f(12, mono=True))

    img.save(OUT / "planner.png", optimize=True)
    print("✓ planner.png")


# ─────────────────────────────────────────────────────────────
# approval.png — Approval email view
# ─────────────────────────────────────────────────────────────
def approval():
    img, d = canvas(bg=SURFACE)
    # Custom email-client topbar
    d.rectangle((0, 0, W, 56), fill=SURFACE)
    d.line((0, 56, W, 56), fill=BORDER, width=1)
    # Gmail-like logo
    d.rounded_rectangle((24, 14, 60, 46), radius=6, fill=GMAIL_RED)
    text(d, (42, 30), "M", font=f(18, bold=True), fill=SURFACE, anchor="mm")
    text(d, (72, 28), "Gmail", font=f(15, bold=True), anchor="lm")
    text(d, (146, 28), "Inbox · Conductor approvals", font=f(12), fill=INK_DIM, anchor="lm")
    # Search box
    d.rounded_rectangle((420, 12, 1100, 44), radius=8, fill=BG, outline=BORDER)
    text(d, (440, 28), "🔍  Search mail", font=f(13), fill=INK_DIM, anchor="lm")
    # User avatar
    d.ellipse((W - 56, 14, W - 24, 46), fill=AMBER_SOFT, outline=BORDER)
    text(d, (W - 40, 30), "A", font=f(13, bold=True), fill=AMBER, anchor="mm")

    # Left sidebar — inbox labels
    d.rectangle((0, 56, 240, H), fill=BG)
    d.line((240, 56, 240, H), fill=BORDER, width=1)
    d.rounded_rectangle((16, 88, 110, 124), radius=8, fill=GMAIL_RED)
    text(d, (63, 106), "+ Compose", font=f(13, bold=True), fill=SURFACE, anchor="mm")
    inbox_items = [
        ("Inbox",     "12", True),
        ("Starred",    "3", False),
        ("Sent",      "—",  False),
        ("Drafts",     "1", False),
        ("Approvals", "—",  False),
        ("Conductor", "—",  False),
        ("Spam",      "—",  False),
    ]
    ly = 156
    for label, count, is_active in inbox_items:
        if is_active:
            d.rounded_rectangle((8, ly, 232, ly + 32), radius=16, fill=AMBER_SOFT)
        text(d, (32, ly + 16), label, font=f(13, bold=is_active),
             fill=GMAIL_RED if is_active else INK_SECOND, anchor="lm")
        text(d, (216, ly + 16), count, font=f(11, mono=True), fill=INK_DIM, anchor="rm")
        ly += 40

    # Email content area
    ex = 264
    ey = 80

    # Subject line
    text(d, (ex, ey), "Approval needed — IO-7421 Acme Co. (August 2026)", font=f(22, bold=True))

    chip(d, ex, ey + 38, "INBOX", fill=AMBER_SOFT, ink=AMBER)
    text(d, (ex + 92, ey + 50), "·  2 minutes ago", font=f(12), fill=INK_DIM, anchor="lm")

    # From / to block
    ey += 90
    d.ellipse((ex, ey, ex + 44, ey + 44), fill=ACCENT_SOFT)
    text(d, (ex + 22, ey + 22), "C", font=f(18, bold=True), fill=ACCENT, anchor="mm")
    text(d, (ex + 60, ey + 6), "Conductor", font=f(14, bold=True))
    text(d, (ex + 60, ey + 26), "<conductor@agency.com>  to me", font=f(12), fill=INK_DIM)
    # Reply icon hints
    text(d, (W - 64, ey + 22), "↩  ↪  ⋯", font=f(15), fill=INK_DIM, anchor="rm")

    # Email body
    ey += 80
    body_lines = [
        ("Hi Alyssa,",                                                              False, INK),
        ("",                                                                         False, INK),
        ("I've prepared the trafficking sheet for IO-7421 (Acme Co., August 2026).", False, INK),
        ("Please review the planned actions below and reply with one of:",            False, INK),
        ("",                                                                          False, INK),
        ("   approved        — proceed to executor",                                  True,  GREEN),
        ("   cancel          — abort and notify me",                                  True,  RED),
        ("   <corrections>   — edit sheet, I'll re-plan",                              True,  AMBER),
        ("",                                                                          False, INK),
        ("─── Planned actions ─────────────────────────────────────────",             True,  INK_DIM),
    ]
    for line, mono, color in body_lines:
        text(d, (ex, ey), line, font=f(13, mono=mono), fill=color)
        ey += 22

    # Planned actions box
    ey += 6
    box_w = 1100
    box_h = 260
    card(d, ex, ey, box_w, box_h, fill=SURFACE_2, border=BORDER)
    text(d, (ex + 22, ey + 18), "Order  ·  Acme · Aug 2026", font=f(14, bold=True))
    text(d, (ex + 22, ey + 42), "Advertiser: ADV-3392 (Acme Co.)  ·  Budget: $42,000  ·  Remaining: $23,800",
         font=f(11, mono=True), fill=INK_SECOND)

    # Line items table
    table_y = ey + 80
    headers = ["#", "Line item", "Size", "Imp", "CPM", "Run dates"]
    widths = [40, 380, 110, 110, 90, 240]
    hx = ex + 22
    for h_, w_ in zip(headers, widths):
        text(d, (hx, table_y), h_, font=f(11, bold=True), fill=INK_DIM)
        hx += w_
    table_y += 22
    d.line((ex + 22, table_y, ex + box_w - 22, table_y), fill=BORDER, width=1)

    rows = [
        ("1", "Acme · Display · Premium ATF",  "728×90",   "1,200,000", "$8.50", "Aug 1 – Aug 31"),
        ("2", "Acme · Display · Sidebar BTF",  "300×250",  "  800,000", "$6.20", "Aug 1 – Aug 31"),
        ("3", "Acme · Native · Article ATF",   "300×250",  "  600,000", "$11.00","Aug 5 – Aug 25"),
        ("4", "Acme · Display · Mobile Bnr",   "320×50",   "  900,000", "$5.40", "Aug 1 – Aug 31"),
        ("5", "Acme · Video · Pre-roll",       "—",        "  150,000", "$28.00","Aug 8 – Aug 22"),
        ("6", "Acme · Display · Billboard",    "970×250",  "  400,000", "$14.50","Aug 1 – Aug 15"),
    ]
    for row in rows:
        table_y += 8
        rx = ex + 22
        for cell, w_ in zip(row, widths):
            text(d, (rx, table_y), cell, font=f(11, mono=True), fill=INK)
            rx += w_
        table_y += 14

    # Attachment chip
    ay = ey + box_h + 18
    d.rounded_rectangle((ex, ay, ex + 280, ay + 56), radius=10, fill=SURFACE_2, outline=BORDER)
    d.rounded_rectangle((ex + 12, ay + 12, ex + 44, ay + 44), radius=6, fill=GREEN_SOFT)
    text(d, (ex + 28, ay + 28), "xlsx", font=f(11, bold=True), fill=GREEN, anchor="mm")
    text(d, (ex + 56, ay + 18), "TKR_Acme_2026-08.xlsx", font=f(12, bold=True))
    text(d, (ex + 56, ay + 36), "248 KB · 3 tabs · 18 rows", font=f(10), fill=INK_DIM)

    # Reply preview row
    ay += 80
    text(d, (ex, ay), "Reply with one of:", font=f(11, bold=True), fill=INK_DIM)
    ay += 18
    chip(d, ex, ay, "approved", fill=GREEN_SOFT, ink=GREEN, pad=(14, 8))
    chip(d, ex + 132, ay, "cancel", fill=RED_SOFT, ink=RED, pad=(14, 8))
    chip(d, ex + 232, ay, "<corrections>", fill=AMBER_SOFT, ink=AMBER, pad=(14, 8))

    img.save(OUT / "approval.png", optimize=True)
    print("✓ approval.png")


# ─────────────────────────────────────────────────────────────
# executor.png — Executor run with GAM resource IDs
# ─────────────────────────────────────────────────────────────
def executor():
    img, d = canvas()
    draw_topbar(d, "Conductor", "Vertex AI · reasoning-engine run")
    draw_sidebar(d, "Runs")

    text(d, (280, 88), "Run #4421987 — Executor phase", font=f(22, bold=True))
    text(d, (280, 118), "Triggered by 'approved' reply from alyssa@agency.com · 2026-08-12 14:31 UTC", font=f(13), fill=INK_DIM)

    cx = 280
    cx += chip(d, cx, 144, "EXECUTOR", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "completed", fill=GREEN_SOFT, ink=GREEN) + 8
    cx += chip(d, cx, 144, "20/20 GAM calls ok", fill=GREEN_SOFT, ink=GREEN) + 8
    cx += chip(d, cx, 144, "duration 4.82 s", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "tokens 1,118", fill=ACCENT_SOFT, ink=ACCENT) + 8
    cx += chip(d, cx, 144, "$0.011", fill=ACCENT_SOFT, ink=ACCENT) + 8

    # Resources created — left panel
    rx, ry = 280, 200
    rw, rh = 880, 720
    card(d, rx, ry, rw, rh)
    text(d, (rx + 22, ry + 18), "Resources created", font=f(15, bold=True))
    text(d, (rx + 22, ry + 42), "All resources in PAUSED state — specialist activates manually", font=f(11), fill=INK_DIM)

    # Section: Order
    sy = ry + 76
    chip(d, rx + 22, sy, "ORDER", fill=GAM_GREEN, ink=SURFACE)
    sy += 36
    rows_order = [
        ("id",            "4421987"),
        ("name",          "Acme · Aug 2026"),
        ("advertiserId",  "ADV-3392"),
        ("status",        "DRAFT"),
        ("startDate",     "2026-08-01"),
        ("endDate",       "2026-08-31"),
        ("currency",      "USD"),
        ("trafficker",    "alyssa@agency.com"),
    ]
    for k, v in rows_order:
        text(d, (rx + 32, sy), k, font=f(11, mono=True), fill=INK_DIM)
        text(d, (rx + 200, sy), v, font=f(11, mono=True))
        sy += 18

    # Section: Line items
    sy += 8
    chip(d, rx + 22, sy, "LINE ITEMS · 6", fill=GAM_GREEN, ink=SURFACE)
    sy += 36
    lines = [
        ("4421988", "Display · Premium ATF",  "728×90",   "$8.50  CPM", "PAUSED"),
        ("4421989", "Display · Sidebar BTF",  "300×250",  "$6.20  CPM", "PAUSED"),
        ("4421990", "Native · Article ATF",   "300×250",  "$11.00 CPM", "PAUSED"),
        ("4421991", "Display · Mobile Banner","320×50",   "$5.40  CPM", "PAUSED"),
        ("4421992", "Video · Pre-roll",       "—",        "$28.00 CPM", "PAUSED"),
        ("4421993", "Display · Billboard",    "970×250",  "$14.50 CPM", "PAUSED"),
    ]
    # header
    text(d, (rx + 32, sy), "id", font=f(11, bold=True), fill=INK_DIM)
    text(d, (rx + 110, sy), "name", font=f(11, bold=True), fill=INK_DIM)
    text(d, (rx + 380, sy), "size", font=f(11, bold=True), fill=INK_DIM)
    text(d, (rx + 510, sy), "rate", font=f(11, bold=True), fill=INK_DIM)
    text(d, (rx + 680, sy), "status", font=f(11, bold=True), fill=INK_DIM)
    sy += 18
    d.line((rx + 32, sy, rx + rw - 32, sy), fill=BORDER, width=1)
    sy += 6
    for lid, name, size, rate, status in lines:
        text(d, (rx + 32, sy), lid, font=f(11, mono=True))
        text(d, (rx + 110, sy), name, font=f(11, mono=True))
        text(d, (rx + 380, sy), size, font=f(11, mono=True), fill=INK_SECOND)
        text(d, (rx + 510, sy), rate, font=f(11, mono=True), fill=INK_SECOND)
        chip(d, rx + 670, sy - 4, status, fill=AMBER_SOFT, ink=AMBER, pad=(8, 3))
        sy += 22

    # Section: Creatives
    sy += 14
    chip(d, rx + 22, sy, "CREATIVES · 14 linked", fill=GAM_GREEN, ink=SURFACE)
    sy += 36
    crow = [
        ("728×90",  "5"),
        ("300×250", "5"),
        ("970×250", "2"),
        ("320×50",  "2"),
    ]
    cxx = rx + 32
    for sz, n in crow:
        d.rounded_rectangle((cxx, sy, cxx + 200, sy + 40), radius=8, fill=SURFACE_2, outline=BORDER)
        text(d, (cxx + 14, sy + 20), sz, font=f(12, mono=True, bold=True), anchor="lm")
        text(d, (cxx + 180, sy + 20), f"× {n}", font=f(12, mono=True), fill=ACCENT, anchor="rm")
        cxx += 212

    # Right panel — outbound confirmation email + audit
    ex = 1180
    ey = 200
    card(d, ex, ey, 396, 380)
    text(d, (ex + 20, ey + 18), "Confirmation email", font=f(15, bold=True))
    text(d, (ex + 20, ey + 42), "to: alyssa@agency.com", font=f(11, mono=True), fill=INK_DIM)
    body = [
        "Hi Alyssa,",
        "",
        "Acme · Aug 2026 is live in Google Ad",
        "Manager (PAUSED, ready to activate).",
        "",
        "  Order        4421987",
        "  Line items   6  (PAUSED)",
        "  Creatives    14 linked",
        "  Sheet        TKR_Acme_2026-08.xlsx",
        "",
        "Toggle to ACTIVE in GAM when you're",
        "ready. Reply with corrections if any",
        "of the placements look wrong.",
        "",
        "— Conductor",
    ]
    by_ = ey + 70
    for ln in body:
        text(d, (ex + 20, by_), ln, font=f(11, mono=True), fill=INK_SECOND)
        by_ += 18

    # Audit trail panel
    ey = 600
    card(d, ex, ey, 396, 320)
    text(d, (ex + 20, ey + 18), "Audit trail", font=f(15, bold=True))
    text(d, (ex + 20, ey + 42), "Immutable log · GCS bucket", font=f(11), fill=INK_DIM)
    events = [
        ("14:23:01", "io.received",        INK_DIM),
        ("14:23:03", "planner.start",      ACCENT),
        ("14:23:09", "planner.completed",  GREEN),
        ("14:23:10", "approval.sent",      AMBER),
        ("14:30:48", "approval.received",  GREEN),
        ("14:30:49", "executor.start",     ACCENT),
        ("14:30:53", "gam.order.created",  GAM_GREEN),
        ("14:30:55", "gam.line_items×6",   GAM_GREEN),
        ("14:30:58", "gam.creatives×14",   GAM_GREEN),
        ("14:31:00", "confirmation.sent",  GREEN),
        ("14:31:01", "run.archived",       INK_DIM),
    ]
    ay = ey + 72
    for ts, evt, color in events:
        text(d, (ex + 20, ay), ts, font=f(11, mono=True), fill=INK_DIM)
        d.ellipse((ex + 96, ay + 4, ex + 106, ay + 14), fill=color)
        text(d, (ex + 114, ay), evt, font=f(11, mono=True), fill=INK_SECOND)
        ay += 22

    img.save(OUT / "executor.png", optimize=True)
    print("✓ executor.png")


# ─────────────────────────────────────────────────────────────
# sheet.png — Generated trafficking sheet (Excel-style)
# ─────────────────────────────────────────────────────────────
def sheet():
    img, d = canvas(bg=SURFACE)
    # Excel-style topbar
    d.rectangle((0, 0, W, 56), fill=(33, 115, 70))   # Excel green
    text(d, (24, 28), "XLS", font=f(15, bold=True), fill=SURFACE, anchor="lm")
    text(d, (76, 28), "TKR_Acme_2026-08.xlsx", font=f(14, bold=True), fill=SURFACE, anchor="lm")
    text(d, (380, 28), "·  generated by Conductor  ·  2026-08-12 14:23 UTC", font=f(12), fill=(220, 235, 226), anchor="lm")
    text(d, (W - 24, 28), "AutoSave: ON", font=f(12), fill=(220, 235, 226), anchor="rm")

    # Tabs row
    d.rectangle((0, H - 38, W, H), fill=BG)
    d.line((0, H - 38, W, H - 38), fill=BORDER, width=1)
    tab_x = 24
    tabs = [
        ("Order", True),
        ("Line items", False),
        ("Creatives", False),
        ("Targeting", False),
        ("Notes", False),
    ]
    for name, is_active in tabs:
        bbox = d.textbbox((0, 0), name, font=f(12, bold=is_active))
        tw = bbox[2] - bbox[0] + 36
        if is_active:
            d.rounded_rectangle((tab_x, H - 36, tab_x + tw, H - 4), radius=4, fill=SURFACE, outline=BORDER)
        text(d, (tab_x + tw // 2, H - 20), name, font=f(12, bold=is_active),
             fill=INK if is_active else INK_DIM, anchor="mm")
        tab_x += tw + 4

    # Formula bar
    fb_y = 64
    d.rectangle((0, fb_y, W, fb_y + 30), fill=BG)
    d.line((0, fb_y + 30, W, fb_y + 30), fill=BORDER, width=1)
    d.rounded_rectangle((24, fb_y + 4, 88, fb_y + 26), radius=4, fill=SURFACE, outline=BORDER)
    text(d, (56, fb_y + 15), "A1", font=f(12, mono=True), anchor="mm")
    text(d, (104, fb_y + 15), "fx", font=f(12, mono=True, bold=True), fill=INK_DIM, anchor="lm")
    text(d, (148, fb_y + 15), "Order · Acme · Aug 2026", font=f(13, mono=True), anchor="lm")

    # Column / row headers
    grid_top = fb_y + 30
    col_x = [56, 80]   # leftmost col header position
    col_widths = [220, 130, 130, 140, 130, 130, 220, 140, 140]
    cols = ["A", "B", "C", "D", "E", "F", "G", "H", "I"]
    # Top-left blank corner
    d.rectangle((0, grid_top, 56, grid_top + 28), fill=BG)
    d.line((56, grid_top, 56, H - 38), fill=BORDER, width=1)
    # Column headers
    cx = 56
    for c, w_ in zip(cols, col_widths):
        d.rectangle((cx, grid_top, cx + w_, grid_top + 28), fill=BG, outline=BORDER, width=1)
        text(d, (cx + w_ // 2, grid_top + 14), c, font=f(12, bold=True), fill=INK_SECOND, anchor="mm")
        cx += w_
    # Row headers
    row_h = 30
    row_top = grid_top + 28
    for r in range(1, 28):
        ry_ = row_top + (r - 1) * row_h
        if ry_ > H - 38:
            break
        d.rectangle((0, ry_, 56, ry_ + row_h), fill=BG, outline=BORDER, width=1)
        text(d, (28, ry_ + row_h // 2), str(r), font=f(12), fill=INK_SECOND, anchor="mm")

    # Helper to write a cell
    def cell(rr, cc, val, *, bold=False, fill=None, color=INK):
        cx_ = 56 + sum(col_widths[:cc])
        cy_ = row_top + (rr - 1) * row_h
        if fill:
            d.rectangle((cx_, cy_, cx_ + col_widths[cc], cy_ + row_h), fill=fill)
        d.rectangle((cx_, cy_, cx_ + col_widths[cc], cy_ + row_h), outline=BORDER, width=1)
        text(d, (cx_ + 10, cy_ + row_h // 2), val, font=f(12, mono=True, bold=bold),
             fill=color, anchor="lm")

    # Row 1 — title (merged-look)
    full_w = sum(col_widths)
    d.rectangle((56, row_top, 56 + full_w, row_top + row_h), fill=ACCENT_SOFT, outline=BORDER, width=1)
    text(d, (66, row_top + row_h // 2), "Order  ·  Acme · Aug 2026", font=f(13, mono=True, bold=True), fill=ACCENT, anchor="lm")

    # Row 2 — order meta
    cell(2, 0, "Advertiser",     bold=True, fill=BG, color=INK_SECOND)
    cell(2, 1, "Acme Co.")
    cell(2, 2, "ADV-3392", color=INK_DIM)
    cell(2, 3, "IO-7421", color=ACCENT, bold=True)
    cell(2, 4, "USD")
    cell(2, 5, "$42,000.00")

    # Row 3 — date range
    cell(3, 0, "Run window",     bold=True, fill=BG, color=INK_SECOND)
    cell(3, 1, "2026-08-01")
    cell(3, 2, "to")
    cell(3, 3, "2026-08-31")
    cell(3, 4, "31 days")

    # Row 4 — blank gap
    # Row 5 — line items header
    headers = ["LI #", "Name", "Type", "Size", "Imp", "CPM", "Run dates", "Cost", "Status"]
    for i, hh in enumerate(headers):
        cell(5, i, hh, bold=True, fill=BG, color=INK_SECOND)

    # Lines starting row 6
    li_rows = [
        ("LI-01", "Premium ATF",   "DISPLAY", "728×90",   "1,200,000", "$8.50",  "Aug 1-31", "$10,200.00", "PAUSED"),
        ("LI-02", "Sidebar BTF",   "DISPLAY", "300×250",  "  800,000", "$6.20",  "Aug 1-31", "$ 4,960.00", "PAUSED"),
        ("LI-03", "Article ATF",   "NATIVE",  "300×250",  "  600,000", "$11.00", "Aug 5-25", "$ 6,600.00", "PAUSED"),
        ("LI-04", "Mobile Banner", "DISPLAY", "320×50",   "  900,000", "$5.40",  "Aug 1-31", "$ 4,860.00", "PAUSED"),
        ("LI-05", "Pre-roll",      "VIDEO",   "—",        "  150,000", "$28.00", "Aug 8-22", "$ 4,200.00", "PAUSED"),
        ("LI-06", "Billboard",     "DISPLAY", "970×250",  "  400,000", "$14.50", "Aug 1-15", "$ 5,800.00", "PAUSED"),
    ]
    for i, row in enumerate(li_rows):
        r = 6 + i
        for j, v in enumerate(row):
            if j == 8:  # status column
                color = AMBER if v == "PAUSED" else (GREEN if v == "ACTIVE" else INK)
                cell(r, j, v, color=color, bold=True)
            elif j == 0:
                cell(r, j, v, color=ACCENT, bold=True)
            elif j == 7:
                cell(r, j, v, color=GREEN, bold=True)
            else:
                cell(r, j, v)

    # Row 12 — Sum
    cell(13, 0, "Σ Total",        bold=True, fill=BG, color=INK_SECOND)
    cell(13, 4, "4,050,000",      bold=True, color=INK)
    cell(13, 7, "$36,620.00",     bold=True, color=GREEN)
    cell(13, 8, "6 PAUSED",       bold=True, color=AMBER)

    # Row 14 — notes header
    cell(15, 0, "Notes", bold=True, fill=BG, color=INK_SECOND)
    # Row 15 — note text spanning some cols
    full_w_15 = sum(col_widths[1:9])
    y_ = row_top + 14 * row_h
    d.rectangle((56 + col_widths[0], y_, 56 + col_widths[0] + full_w_15, y_ + row_h),
                fill=AMBER_SOFT, outline=BORDER, width=1)
    text(d, (56 + col_widths[0] + 10, y_ + row_h // 2),
         "All line items created in PAUSED state — specialist toggles ACTIVE in GAM after creative review",
         font=f(12, mono=True), fill=AMBER, anchor="lm")

    img.save(OUT / "sheet.png", optimize=True)
    print("✓ sheet.png")


if __name__ == "__main__":
    workflow()
    planner()
    approval()
    executor()
    sheet()
    print(f"\nAll screenshots written to {OUT}")
