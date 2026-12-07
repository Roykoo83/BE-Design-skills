#!/usr/bin/env python3
"""parts — fixed slide layouts and diagram parts for the be-design skill (16:9).

Each function draws one whole slide from plain data. Shapes, positions and sizes
are fixed here; callers only pass content. Limits are enforced: content beyond a
limit raises ValueError so the caller splits the slide instead of shrinking text.

    from be_pptx import Deck
    import parts
    d = Deck("16:9", "vivid-red")
    parts.cover(d, title="Title", subtitle="Subtitle", meta="2027")
    d.save("out/deck.pptx")
"""
M = 90            # left/right margin
TOP = 64          # top of header band
BODY_Y = 236      # top of the content area on a standard slide
FOOT_Y = 846


def _limit(name, items, most, least=1):
    if not (least <= len(items) <= most):
        raise ValueError(f"{name}: 항목은 {least}~{most}개입니다. 지금 {len(items)}개 — 슬라이드를 나누세요.")


def _header(s, eyebrow, title):
    """Slanted tag (brand over ink shadow) + slide title."""
    tag_w = 60 + len(eyebrow) * 19
    s.slant(-30, TOP + 8, tag_w + 46, 46, "ink", lean=0.5)
    s.slant(-30, TOP, tag_w + 30, 46, "brand", lean=0.5)
    s.text(M - 34, TOP, tag_w, 46, eyebrow, "eyebrow", color="on_brand", anchor="middle")
    s.text(M, TOP + 66, s.W - 2 * M, 70, title, "title", color="ink", anchor="middle")


def _footer(s, d, label):
    s.line(M, FOOT_Y, s.W - M, FOOT_Y, color="line", width=1)
    s.text(M, FOOT_Y + 12, 900, 24, label, "caption", color="ink3")
    s.text(s.W - M - 200, FOOT_Y + 12, 200, 24, f"{len(d.prs.slides):02d}", "caption",
           color="ink3", align="right", weight=700)


def cover(d, title, subtitle="", meta="", brand_label="", kicker=""):
    """Brand-colour cover: huge title, big circle motif, small outline circle."""
    s = d.slide(bg="brand")
    s.oval(980, -160, 900, fill="brand_soft")                 # big circle, runs off the canvas
    s.oval(840, 380, 300, fill=None, line="brand_soft", line_w=2)
    s.oval(1320, 560, 420, fill="brand_dark")
    if brand_label:
        s.text(M, 70, 700, 40, brand_label, "heading", color="on_brand", weight=800)
    if kicker:
        s.rect(M, 250, 12, 34, fill="white")
        s.text(M + 28, 246, 900, 42, kicker, "lead", color="on_brand", weight=600, anchor="middle")
    n_lines = title.count("\n") + 1
    big = 150 if n_lines == 1 and len(title) <= 9 else 104
    s.text(M - 6, 310, 1200, big * 1.08 * n_lines, title, "display", color="on_brand", size=big)
    y = 310 + n_lines * big * 1.08 + 18
    if subtitle:
        s.text(M, y, 1100, 80, subtitle, "title", color="on_brand", weight=800, size=60)
        y += 88
    if meta:
        s.rect(M, FOOT_Y - 70, 520, 2, fill="white")
        s.text(M, FOOT_Y - 52, 1000, 36, meta, "lead", color="on_brand", weight=500, size=22)
    return s


def stat_band(d, eyebrow, statement, stats, note="", footer=""):
    """Top brand band with one statement; stat cards straddle the edge. stats: [(value, label)] 3~5."""
    _limit("stat_band", stats, 5, 3)
    s = d.slide(bg="paper")
    s.rect(-2, -2, s.W + 4, 520, fill="brand")
    s.oval(1240, -260, 620, fill="brand_soft")
    s.text(M, 78, 900, 30, eyebrow, "eyebrow", color="on_brand")
    s.text(M, 136, 1150, 240, statement, "title", color="on_brand", size=60, line_spacing=1.2)
    n, gap = len(stats), 22
    cw = (s.W - 2 * M - gap * (n - 1)) / n
    for i, (value, label) in enumerate(stats):
        x = M + i * (cw + gap)
        s.rect(x, 420, cw, 200, fill="paper", radius=24, shadow=True)
        s.text(x, 452, cw, 84, value, "number", color="brand", align="center", anchor="middle",
               size=62 if len(value) <= 7 else 50)
        s.text(x + 10, 544, cw - 20, 44, label, "body", color="ink2", align="center", anchor="middle", size=22)
    if note:
        s.rect(M, 678, 8, 104, fill="brand")
        s.text(M + 34, 672, s.W - 2 * M - 34, 116, note, "lead", color="ink", size=30, weight=600, line_spacing=1.45, anchor="middle")
    _footer(s, d, footer)
    return s


def numbered_list(d, eyebrow, title, items, footer=""):
    """Numbered rows joined by a dashed spine. items: [(name, headline, detail)] 3~5."""
    _limit("numbered_list", items, 5, 3)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n = len(items)
    px_, py, pw, ph = M, BODY_Y, s.W - 2 * M, 586
    s.rect(px_, py, pw, ph, fill="panel", radius=28)
    row = (ph - 36) / n
    cx = px_ + 78
    s.line(cx, py + 18 + row / 2, cx, py + 18 + row * (n - 0.5), color="brand_soft", width=2, dash="dash")
    for i, (name, headline, detail) in enumerate(items):
        y = py + 18 + i * row
        if i:
            s.line(px_ + 44, y, px_ + pw - 44, y, color="line", width=1)
        s.oval(cx - 29, y + row / 2 - 29, 58, fill="brand" if i % 2 == 0 else "ink")
        s.text(cx - 29, y + row / 2 - 29, 58, 58, f"{i + 1:02d}", "heading", color="on_brand",
               align="center", anchor="middle", size=22, weight=800)
        s.text(px_ + 138, y, 420, row, name, "heading", color="ink", anchor="middle", size=30)
        s.text(px_ + 600, y + row / 2 - 46, pw - 650, 42, headline, "heading", color="ink",
               anchor="middle", size=25)
        s.text(px_ + 600, y + row / 2 + 2, pw - 650, 46, detail, "body", color="ink2", size=20,
               line_spacing=1.3)
    _footer(s, d, footer)
    return s


def reason_strip(d, eyebrow, title, items, footer=""):
    """Circles joined by a dashed line, title and note under each. items: [(icon_or_None, title, note)] 3~5."""
    _limit("reason_strip", items, 5, 3)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n = len(items)
    s.rect(M, BODY_Y, s.W - 2 * M, 586, fill="panel", radius=28)
    cw = (s.W - 2 * M - 80) / n
    cy, r = BODY_Y + 168, 78
    s.line(M + 40 + cw / 2, cy, M + 40 + cw * (n - 0.5), cy, color="brand_soft", width=2, dash="dash")
    for i, (icon, head, note) in enumerate(items):
        x = M + 40 + i * cw
        cx = x + cw / 2
        s.oval(cx - r - 12, cy - r - 12, (r + 12) * 2, fill="panel")          # masks the line
        s.oval(cx - r, cy - r, r * 2, fill="brand" if i % 2 == 0 else "ink")
        if not (icon and s.icon(icon, cx - 44, cy - 44, 88, "white")):
            s.text(cx - r, cy - r, r * 2, r * 2, f"{i + 1}", "number", color="on_brand",
                   align="center", anchor="middle", size=48)
        s.text(x + 10, cy + r + 40, cw - 20, 110, head, "heading", color="ink", align="center",
               size=27, line_spacing=1.28)
        s.rect(cx - 22, cy + r + 162, 44, 4, fill="brand")
        s.text(x + 14, cy + r + 188, cw - 28, 120, note, "body", color="ink2", align="center",
               size=21, line_spacing=1.4)
    _footer(s, d, footer)
    return s


def timeline(d, eyebrow, title, steps, footer=""):
    """Horizontal timeline with time labels. steps: [(time, name, detail)] 3~5."""
    _limit("timeline", steps, 5, 3)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n, gap = len(steps), 22
    cw = (s.W - 2 * M - gap * (n - 1)) / n
    for time, name, _ in steps:
        if len(name) > 2 * int((cw - 60) / 36):
            raise ValueError(f"timeline: 이름 '{name}'이 깁니다. 짧게 쓰고 나머지는 설명 칸으로 옮기세요.")
    longest = max(len(str(st[0])) for st in steps)
    tsize = 56 if longest * 31 <= cw else max(30, int(cw / longest / 0.56))
    two = any(len(st[1]) > int((cw - 60) / 36) for st in steps)
    dy = 44 if two else 0
    ch = 250 + dy if all(len(st[2]) <= 40 for st in steps) else 420
    ly = BODY_Y + 112 + (420 - ch) / 2
    s.rect(M, ly - 3, s.W - 2 * M, 6, fill="brand_tint")
    for i, (time, name, detail) in enumerate(steps):
        x = M + i * (cw + gap)
        s.text(x, ly - 106, cw, 72, time, "number", color="brand" if i % 2 == 0 else "ink",
               size=tsize, anchor="middle")
        s.rect(x, ly - 3, cw, 6, fill="brand" if i % 2 == 0 else "ink")
        s.oval(x - 2, ly - 13, 26, fill="paper", line="brand" if i % 2 == 0 else "ink", line_w=6)
        s.rect(x, ly + 44, cw, ch, fill="panel", radius=22)
        s.text(x + 30, ly + 78, cw - 60, 50 + dy, name, "heading", color="ink", size=34, weight=800, line_spacing=1.2)
        s.rect(x + 30, ly + 150 + dy, 48, 5, fill="brand" if i % 2 == 0 else "ink")
        s.text(x + 30, ly + 184 + dy, cw - 60, ch - 190 - dy, detail or "—", "body", color="ink2", size=25, line_spacing=1.5)
    _footer(s, d, footer)
    return s


def closing(d, title, lines, note="", brand_label=""):
    """Brand-colour closing slide. lines: [(label, value)] up to 4."""
    _limit("closing", lines, 4, 0)
    s = d.slide(bg="brand")
    s.oval(-220, 420, 760, fill="brand_dark")
    s.oval(1180, -200, 640, fill="brand_soft")
    if brand_label:
        s.text(M, 70, 700, 40, brand_label, "heading", color="on_brand", weight=800)
    s.text(M, 250, 1300, 130, title, "display", color="on_brand", size=88)
    if note:
        s.text(M, 400, 1100, 90, note, "lead", color="on_brand", line_spacing=1.45)
    y = 540
    for label, value in lines:
        s.rect(M, y, 640, 62, fill="paper", radius=31)
        s.text(M + 30, y, 150, 62, label, "eyebrow", color="brand", anchor="middle", size=17)
        s.text(M + 180, y, 440, 62, value, "heading", color="ink", anchor="middle", size=24)
        y += 78
    return s


# ---------------------------------------------------------------------------
# A4 portrait one-pager (fmt="a4", canvas 794 x 1123)
# ---------------------------------------------------------------------------

def _section_tag(s, y, label, title):
    w = 34 + len(label) * 10
    s.slant(-20, y + 5, w + 30, 26, "ink", lean=0.5)
    s.slant(-20, y, w + 20, 26, "brand", lean=0.5)
    s.text(40, y, w, 26, label, "eyebrow", color="on_brand", anchor="middle", size=10)
    s.text(40 + w + 22, y - 2, 500, 30, title, "heading", color="ink", anchor="middle", size=17, weight=800)


def onepage(d, title, subtitle, stats, program, profile, reasons, contact,
            kicker="", brand_label="", program_title="강의 구성", profile_title="강사 소개",
            reasons_title="왜 이 강의인가", photo=None):
    """One-page proposal / leaflet.
    stats: [(value, label)] 3~5 · program: [(name, headline, detail)] 3~5
    profile: [str] 2~5 · reasons: [(icon, title, note)] 3~5 · contact: [str] 1~3"""
    if d.fmt != "a4":
        raise ValueError("onepage는 Deck('a4', ...)에서만 씁니다.")
    _limit("stats", stats, 5, 3); _limit("program", program, 5, 3)
    _limit("profile", profile, 5, 2); _limit("reasons", reasons, 5, 3); _limit("contact", contact, 3, 1)
    s = d.slide(bg="paper")
    L, R = 40, 40
    CW = s.W - L - R
    # hero
    s.rect(-2, -2, s.W + 4, 318, fill="brand")
    s.oval(500, -150, 430, fill="brand_soft")
    s.oval(430, 150, 150, fill=None, line="brand_soft", line_w=1.5)
    if brand_label:
        s.text(L, 30, 400, 22, brand_label, "heading", color="on_brand", size=14, weight=800)
    if kicker:
        s.rect(L, 84, 5, 18, fill="white")
        s.text(L + 14, 82, 500, 22, kicker, "lead", color="on_brand", size=13, weight=600, anchor="middle")
    big = 78 if len(title) <= 9 else 52
    s.text(L - 3, 110, 620, big * 1.1, title, "display", color="on_brand", size=big)
    s.text(L, 110 + big * 1.1 + 4, 620, 44, subtitle, "title", color="on_brand", size=30, weight=800)
    # stat cards on the edge
    n, gap = len(stats), 10
    cw = (CW - gap * (n - 1)) / n
    for i, (value, label) in enumerate(stats):
        x = L + i * (cw + gap)
        s.rect(x, 270, cw, 88, fill="paper", radius=12, shadow=True)
        s.text(x, 282, cw, 40, value, "number", color="brand", align="center", anchor="middle",
               size=27 if len(value) <= 7 else 22)
        s.text(x + 4, 324, cw - 8, 22, label, "caption", color="ink2", align="center", anchor="middle", size=10)
    # program
    _section_tag(s, 384, "PROGRAM", program_title)
    py, ph = 422, 296
    s.rect(L, py, CW, ph, fill="panel", radius=16)
    row = (ph - 20) / len(program)
    cx = L + 40
    s.line(cx, py + 10 + row / 2, cx, py + 10 + row * (len(program) - 0.5), color="brand_soft", width=1.2, dash="dash")
    for i, (name, headline, detail) in enumerate(program):
        y = py + 10 + i * row
        if i:
            s.line(L + 22, y, L + CW - 22, y, color="line", width=0.75)
        s.oval(cx - 15, y + row / 2 - 15, 30, fill="brand" if i % 2 == 0 else "ink")
        s.text(cx - 15, y + row / 2 - 15, 30, 30, f"{i + 1:02d}", "heading", color="on_brand",
               align="center", anchor="middle", size=11.5, weight=800)
        s.text(L + 72, y, 216, row, name, "heading", color="ink", anchor="middle", size=15, line_spacing=1.2)
        s.text(L + 300, y + row / 2 - 24, CW - 320, 22, headline, "heading", color="ink", anchor="middle", size=12.5)
        s.text(L + 300, y + row / 2, CW - 320, 26, detail, "body", color="ink2", size=10.5, line_spacing=1.3)
    # profile
    _section_tag(s, 740, "PROFILE", profile_title)
    s.image(photo or "", L + 6, 778, 100, 100, circle=True)
    by = 778 + (100 - len(profile) * 21) / 2
    for i, line in enumerate(profile):
        s.oval(L + 138, by + i * 21 + 7, 5, fill="brand")
        s.text(L + 152, by + i * 21, CW - 160, 20, line, "body", color="ink", size=11.5, anchor="middle")
    # reasons
    _section_tag(s, 898, "WHY", reasons_title)
    ry, rh = 938, 130
    m = len(reasons)
    rw = CW / m
    s.line(L + rw / 2, ry + 24, L + rw * (m - 0.5), ry + 24, color="brand_soft", width=1.2, dash="dash")
    for i, (icon, head, note) in enumerate(reasons):
        x = L + i * rw
        cxx = x + rw / 2
        s.oval(cxx - 28, ry - 4, 56, fill="paper")
        s.oval(cxx - 24, ry, 48, fill="brand" if i % 2 == 0 else "ink")
        if not (icon and s.icon(icon, cxx - 14, ry + 10, 28, "white")):
            s.text(cxx - 24, ry, 48, 48, str(i + 1), "number", color="on_brand", align="center", anchor="middle", size=20)
        s.text(x + 4, ry + 56, rw - 8, 36, head, "heading", color="ink", align="center", size=11.5, line_spacing=1.15)
        s.text(x + 4, ry + 100, rw - 8, 24, note, "caption", color="ink2", align="center", size=9, line_spacing=1.25)
    # footer band
    s.rect(-2, 1084, s.W + 4, 42, fill="brand")
    s.text(L, 1084, CW, 39, "   |   ".join(contact), "body", color="on_brand", align="center", anchor="middle", size=11.5, weight=600)
    return s


# ---------------------------------------------------------------------------
# More 16:9 parts
# ---------------------------------------------------------------------------

def section(d, number, title, note=""):
    """Divider slide: big number on brand colour."""
    s = d.slide(bg="brand")
    s.oval(1040, 120, 820, fill="brand_dark")
    s.text(M, 250, 500, 200, f"{number:02d}" if isinstance(number, int) else str(number), "display",
           color="brand_soft", size=190, num_font=True)
    s.rect(M, 480, 90, 8, fill="white")
    s.text(M, 520, 1200, 110, title, "display", color="on_brand", size=84)
    if note:
        s.text(M, 650, 1100, 80, note, "lead", color="on_brand", size=28)
    return s


def statement(d, eyebrow, text, by="", footer=""):
    """One sentence, nothing else. text may contain one '\\n'."""
    if len(text) > 70:
        raise ValueError("statement: 70자를 넘습니다. 문장을 줄이거나 슬라이드를 나누세요.")
    s = d.slide(bg="paper")
    s.rect(M, 250, 14, 300, fill="brand")
    s.text(M + 54, 190, 400, 30, eyebrow, "eyebrow", color="brand")
    s.text(M + 54, 250, s.W - 2 * M - 54, 300, text, "display", color="ink", size=76, anchor="middle",
           line_spacing=1.22)
    if by:
        s.text(M + 54, 590, 1000, 40, by, "lead", color="ink2")
    _footer(s, d, footer)
    return s


def process(d, eyebrow, title, steps, footer=""):
    """Chevron flow. steps: [(name, detail)] 3~5."""
    _limit("process", steps, 5, 3)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n = len(steps)
    total = s.W - 2 * M
    cw = (total + 34 * (n - 1)) / n
    for i, (name, detail) in enumerate(steps):
        x = M + i * (cw - 34)
        s.chevron(x, BODY_Y + 50, cw, 150, "brand" if i % 2 == 0 else "ink", first=(i == 0))
        s.text(x + (36 if i == 0 else 70), BODY_Y + 50, cw - 130, 150, name, "heading", color="on_brand",
               anchor="middle", size=31, weight=800, line_spacing=1.15)
        bx = M + i * (total / n)
        bw = total / n - 22
        s.text(bx + 6, BODY_Y + 240, 100, 70, f"{i + 1:02d}", "number", color="brand" if i % 2 == 0 else "ink", size=56)
        s.rect(bx + 6, BODY_Y + 322, bw - 12, 3, fill="line")
        s.text(bx + 6, BODY_Y + 348, bw - 12, 230, detail, "body", color="ink2", size=26, line_spacing=1.5)
    _footer(s, d, footer)
    return s


def compare(d, eyebrow, title, left, right, footer=""):
    """Two columns; the right one is emphasised. left/right: (label, [points]) with 2~5 points."""
    for side in (left, right):
        _limit("compare", side[1], 5, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    w = (s.W - 2 * M - 110) / 2
    rows = max(len(left[1]), len(right[1]))
    step = 96 if rows <= 4 else 84
    ph = 170 + rows * step
    top = BODY_Y + (586 - ph) / 2
    for i, (label, points) in enumerate((left, right)):
        x = M + i * (w + 110)
        strong = i == 1
        s.rect(x, top, w, ph, fill="brand" if strong else "panel", radius=28, shadow=strong)
        s.text(x + 46, top + 40, w - 92, 60, label, "title", color="on_brand" if strong else "ink", size=40)
        s.rect(x + 46, top + 116, 56, 5, fill="white" if strong else "ink")
        for j, pt in enumerate(points):
            y = top + 158 + j * step
            s.oval(x + 46, y + 12, 14, fill="white" if strong else "ink3")
            s.text(x + 80, y - 6, w - 126, 76, pt, "lead", color="on_brand" if strong else "ink2",
                   size=29, weight=600 if strong else 500, line_spacing=1.3)
    cx = s.W / 2
    s.oval(cx - 44, BODY_Y + 249, 88, fill="ink")
    s.arrow(cx - 24, BODY_Y + 277, 48, 32, "white")
    _footer(s, d, footer)
    return s


def matrix(d, eyebrow, title, cells, x_label="", y_label="", highlight=1, footer=""):
    """2x2. cells: 4 x (title, note) in order top-left, top-right, bottom-left, bottom-right."""
    _limit("matrix", cells, 4, 4)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    gx, gy, gw, gh, gap = M + 70, BODY_Y, s.W - 2 * M - 70, 540, 18
    cw, ch = (gw - gap) / 2, (gh - gap) / 2
    for i, (head, note) in enumerate(cells):
        x, y = gx + (i % 2) * (cw + gap), gy + (i // 2) * (ch + gap)
        hi = i == highlight
        s.rect(x, y, cw, ch, fill="brand" if hi else "panel", radius=24, shadow=hi)
        s.text(x + 40, y + 36, cw - 80, 50, head, "title", color="on_brand" if hi else "ink", size=32)
        s.text(x + 40, y + 100, cw - 80, ch - 130, note, "body", color="on_brand" if hi else "ink2", size=22, line_spacing=1.45)
    if y_label:
        s.text(M, gy, 50, gh, "\n".join(y_label), "eyebrow", color="ink3", align="center", anchor="middle", size=17, line_spacing=1.1)
    if x_label:
        s.text(gx, gy + gh + 12, gw, 30, x_label, "eyebrow", color="ink3", align="center", size=17)
    _footer(s, d, footer)
    return s


def org(d, eyebrow, title, root, children, footer=""):
    """Structure chart. root: (name, role). children: [(name, role, [members])] 2~4, up to 4 members each."""
    _limit("org", children, 4, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n, gap = len(children), 26
    cw = (s.W - 2 * M - gap * (n - 1)) / n
    rx, rw = s.W / 2 - 230, 460
    s.rect(rx, BODY_Y, rw, 104, fill="brand", radius=20, shadow=True)
    s.text(rx, BODY_Y + 14, rw, 44, root[0], "heading", color="on_brand", align="center", anchor="middle", size=30, weight=800)
    s.text(rx, BODY_Y + 58, rw, 32, root[1], "body", color="on_brand", align="center", anchor="middle", size=19)
    jy = BODY_Y + 148
    s.line(s.W / 2, BODY_Y + 104, s.W / 2, jy, color="ink3", width=2)
    s.line(M + cw / 2, jy, M + (n - 1) * (cw + gap) + cw / 2, jy, color="ink3", width=2)
    for i, (name, role, members) in enumerate(children):
        _limit("org.members", members, 4, 0)
        x = M + i * (cw + gap)
        s.line(x + cw / 2, jy, x + cw / 2, jy + 40, color="ink3", width=2)
        s.rect(x, jy + 40, cw, 92, fill="ink", radius=18)
        s.text(x, jy + 50, cw, 40, name, "heading", color="on_brand", align="center", anchor="middle", size=25)
        s.text(x, jy + 90, cw, 30, role, "caption", color="line", align="center", anchor="middle", size=17)
        s.rect(x, jy + 146, cw, 44 + 62 * max(1, max(len(c[2]) for c in children)), fill="panel", radius=18)
        for j, m in enumerate(members):
            s.oval(x + 30, jy + 184 + j * 62, 12, fill="brand")
            s.text(x + 56, jy + 166 + j * 62, cw - 80, 48, m, "body", color="ink", size=21, anchor="middle")
    _footer(s, d, footer)
    return s


def checklist(d, eyebrow, title, groups, footer=""):
    """Check items in 2~3 columns. groups: [(heading, [items])] with up to 6 items each."""
    _limit("checklist", groups, 3, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n, gap = len(groups), 26
    cw = (s.W - 2 * M - gap * (n - 1)) / n
    for i, (head, items) in enumerate(groups):
        _limit("checklist.items", items, 6, 1)
        x = M + i * (cw + gap)
        s.rect(x, BODY_Y, cw, 130 + 76 * max(len(g[1]) for g in groups), fill="panel", radius=24)
        s.rect(x, BODY_Y, cw, 84, fill="brand" if i == 0 else "ink", radius=24)
        s.rect(x, BODY_Y + 50, cw, 34, fill="brand" if i == 0 else "ink")
        s.text(x + 36, BODY_Y, cw - 72, 84, head, "heading", color="on_brand", anchor="middle", size=27, weight=800)
        for j, it in enumerate(items):
            y = BODY_Y + 116 + j * 76
            s.rect(x + 36, y, 34, 34, fill="brand", radius=8)
            s.icon("check", x + 40, y + 4, 26, "white")
            s.text(x + 88, y - 12, cw - 124, 60, it, "body", color="ink", size=24, anchor="middle", line_spacing=1.25)
    _footer(s, d, footer)
    return s


def people(d, eyebrow, title, persons, footer=""):
    """Profile cards. persons: [(name, role, [lines], photo_path_or_None)] 2~4."""
    _limit("people", persons, 4, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n, gap = len(persons), 26
    cw = (s.W - 2 * M - gap * (n - 1)) / n
    for i, (name, role, lines, photo) in enumerate(persons):
        _limit("people.lines", lines, 4, 0)
        x = M + i * (cw + gap)
        s.rect(x, BODY_Y + 70, cw, 250 + 34 * max(1, max(len(q[2]) for q in persons)), fill="panel", radius=24)
        s.oval(x + cw / 2 - 78, BODY_Y - 8, 156, fill="paper")
        s.image(photo or "", x + cw / 2 - 70, BODY_Y, 140, 140, circle=True)
        s.text(x + 20, BODY_Y + 164, cw - 40, 44, name, "heading", color="ink", align="center", size=30, weight=800)
        s.text(x + 20, BODY_Y + 212, cw - 40, 30, role, "eyebrow", color="brand", align="center", size=17)
        s.rect(x + cw / 2 - 24, BODY_Y + 256, 48, 4, fill="ink")
        s.text(x + 30, BODY_Y + 284, cw - 60, 280, [l for l in lines], "body", color="ink2", align="center",
               size=22, line_spacing=1.5)
    _footer(s, d, footer)
    return s


def photo_grid(d, eyebrow, title, photos, footer=""):
    """Photos with captions. photos: [(path, caption)] 2~6. First photo is large when there are 3 or 5."""
    _limit("photo_grid", photos, 6, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    n, gap = len(photos), 18
    X, Y, Wd, Hd = M, BODY_Y, s.W - 2 * M, 586
    if n in (3, 5):
        big_w = Wd * 0.5
        boxes = [(X, Y, big_w, Hd)]
        rest, cols = n - 1, 1 if n == 3 else 2
        rows = rest // cols
        rw, rh = (Wd - big_w - gap * cols) / cols, (Hd - gap * (rows - 1)) / rows
        for k in range(rest):
            boxes.append((X + big_w + gap + (k % cols) * (rw + gap), Y + (k // cols) * (rh + gap), rw, rh))
    else:
        cols = {2: 2, 4: 2, 6: 3}[n]
        rows = n // cols
        bw, bh = (Wd - gap * (cols - 1)) / cols, (Hd - gap * (rows - 1)) / rows
        boxes = [(X + (k % cols) * (bw + gap), Y + (k // cols) * (bh + gap), bw, bh) for k in range(n)]
    for (path, cap), (x, y, w, h) in zip(photos, boxes):
        s.image(path or "", x, y, w, h, radius=20)
        if cap:
            cwid = min(w - 32, 40 + len(cap) * 21)
            s.rect(x + 16, y + h - 62, cwid, 46, fill="brand", radius=23)
            s.text(x + 16, y + h - 62, cwid, 46, cap, "body", color="on_brand", align="center", anchor="middle", size=20, weight=700)
    _footer(s, d, footer)
    return s


def table(d, eyebrow, title, rows, note="", col_widths=None, footer=""):
    """Header row + up to 8 body rows, up to 6 columns."""
    _limit("table.rows", rows, 9, 2)
    _limit("table.cols", rows[0], 6, 2)
    s = d.slide(bg="paper")
    _header(s, eyebrow, title)
    tw = s.W - 2 * M
    if col_widths:
        tot = sum(col_widths)
        col_widths = [tw * c / tot for c in col_widths]
    rh = min(96, 540 / len(rows))
    s.table(M, BODY_Y, tw, rows, col_widths=col_widths, row_h=rh, style="lead")
    if note:
        s.text(M, BODY_Y + rh * len(rows) + 22, tw, 40, note, "caption", color="ink3", size=17)
    _footer(s, d, footer)
    return s


# ---------------------------------------------------------------------------
# Phone screen (fmt="mobile", canvas 540 x 960) — made to be sent as an image
# ---------------------------------------------------------------------------

def schedule_mobile(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """One-day schedule for a phone screen.
    items: [(time, name, detail, icon)] 3~6. time like "08:10" or "09:00~13:00". detail up to 34 chars.
    actions: [(icon, text)] 1~4, each up to 26 chars — what the reader must DO."""
    if d.fmt != "mobile":
        raise ValueError("schedule_mobile은 format이 'mobile'일 때만 씁니다.")
    _limit("items", items, 6, 3); _limit("actions", actions, 4, 1)
    for it in items:
        if len(it[2]) > 34:
            raise ValueError(f"schedule_mobile: '{it[1]}'의 설명이 34자를 넘습니다. 줄이거나 다음 화면으로 나누세요.")
    for a in actions:
        if len(a[1]) > 26:
            raise ValueError(f"schedule_mobile: 할 일 '{a[1]}'이 26자를 넘습니다. 한 가지 행동만 짧게 쓰세요.")
    s = d.slide(bg="paper")
    L, CW = 24, s.W - 48
    # header
    s.rect(-2, -2, s.W + 4, 212, fill="brand")
    s.oval(360, -120, 300, fill="brand_soft")
    s.oval(430, 110, 170, fill="brand_dark")
    s.slant(-20, 196, 260, 16, "ink", lean=0.6)
    if brand_label:
        s.text(L, 26, 300, 20, brand_label, "heading", color="on_brand", size=13, weight=800)
    if kicker:
        s.rect(L, 62, 4, 16, fill="white")
        s.text(L + 12, 59, 320, 22, kicker, "lead", color="on_brand", size=14, weight=700, anchor="middle")
    s.text(L - 2, 84, 380, 66, date, "display", color="on_brand", size=56, num_font=True)
    s.text(L, 152, 400, 32, title, "title", color="on_brand", size=22, weight=800)
    # action block at the bottom
    ah = 58 + 46 * len(actions)
    ay = s.H - 30 - ah - (22 if note else 0)
    s.rect(L, ay, CW, ah, fill="ink", radius=20)
    s.rect(L + 22, ay + 20, 5, 18, fill="brand_soft")
    s.text(L + 36, ay + 16, 300, 26, actions_title, "heading", color="on_brand", size=17, weight=800, anchor="middle")
    for i, (icon, text) in enumerate(actions):
        y = ay + 54 + i * 46
        s.rect(L + 18, y, CW - 36, 38, fill="brand", radius=19)
        s.oval(L + 23, y + 5, 28, fill="paper")
        if not (icon and s.icon(icon, L + 29, y + 11, 16, "ink")):
            s.text(L + 23, y + 5, 28, 28, str(i + 1), "number", color="ink", align="center", anchor="middle", size=15)
        s.text(L + 62, y, CW - 100, 38, text, "lead", color="on_brand", size=15.5, weight=700, anchor="middle")
    if note:
        s.text(L, s.H - 44, CW, 18, note, "caption", color="ink3", size=11, align="center")
    # timeline
    top = 236
    n = len(items)
    row = min(112, (ay - 14 - top) / n)
    rx = L + 118
    s.line(rx, top + row / 2, rx, top + row * (n - 0.5), color="line", width=2.5)
    for i, (time, name, detail, icon) in enumerate(items):
        y = top + i * row
        col = "brand" if i % 2 == 0 else "ink"
        start, _, end = str(time).partition("~")
        s.text(L, y + row / 2 - (26 if end else 16), 92, 32, start.strip(), "number", color=col, size=27, align="right", anchor="middle")
        if end:
            s.text(L, y + row / 2 + 6, 92, 20, "~ " + end.strip(), "number", color="ink3", size=14, align="right", anchor="middle")
        s.oval(rx - 20, y + row / 2 - 20, 40, fill=col)
        if not (icon and s.icon(icon, rx - 11, y + row / 2 - 11, 22, "white")):
            s.oval(rx - 6, y + row / 2 - 6, 12, fill="paper")
        cx = rx + 34
        s.rect(cx, y + 6, s.W - L - cx, row - 12, fill="panel", radius=16)
        if detail:
            s.text(cx + 18, y + row / 2 - 30, s.W - L - cx - 32, 28, name, "heading", color="ink", size=19, weight=800, anchor="middle")
            s.text(cx + 18, y + row / 2 - 2, s.W - L - cx - 32, 40, detail, "body", color="ink2", size=13.5, line_spacing=1.3)
        else:
            s.text(cx + 18, y + 6, s.W - L - cx - 32, row - 12, name, "heading", color="ink", size=19, weight=800, anchor="middle")
    return s


# ---------------------------------------------------------------------------
# Same content, different design. All take the arguments of schedule_mobile,
# so one recipe can be redrawn in another style by changing only "part".
# ---------------------------------------------------------------------------

def _sched_check(d, name, items, actions):
    if d.fmt != "mobile":
        raise ValueError(f"{name}은 format이 'mobile'일 때만 씁니다.")
    _limit("items", items, 6, 3); _limit("actions", actions, 4, 1)
    for it in items:
        if len(it[2]) > 34:
            raise ValueError(f"{name}: '{it[1]}'의 설명이 34자를 넘습니다. 줄이거나 다음 화면으로 나누세요.")
    for a in actions:
        if len(a[1]) > 26:
            raise ValueError(f"{name}: 할 일 '{a[1]}'이 26자를 넘습니다. 한 가지 행동만 짧게 쓰세요.")


def _acc(d):
    return d.theme["colors"].get("accent", d.theme["colors"]["brand"])


def schedule_editorial(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """Editorial: no cards, no icons. Hairlines, big numerals, one accent colour."""
    _sched_check(d, "schedule_editorial", items, actions)
    s = d.slide(bg="paper")
    L, R = 30, s.W - 30
    s.line(L, 34, R, 34, color="ink", width=1)
    s.text(L, 42, 300, 18, kicker, "eyebrow", color="ink", size=11.5, weight=700)
    s.text(R - 200, 42, 200, 18, brand_label, "eyebrow", color="ink3", size=11.5, weight=600, align="right")
    s.text(L - 3, 78, 480, 104, date, "display", color="ink", size=92, weight=900, num_font=False)
    s.rect(L, 192, 44, 7, fill="brand")
    s.text(L, 210, 440, 28, title, "lead", color="ink", size=18, weight=600)
    ah = 50 + 44 * len(actions)
    ay = s.H - 44 - ah
    top = 268
    row = min(128, (ay - 30 - top) / len(items))
    ay = top + row * len(items) + 30
    s.line(L, top, R, top, color="ink", width=2.5)
    for i, (time, name, detail, _icon) in enumerate(items):
        y = top + i * row
        start, _, end = str(time).partition("~")
        s.text(L, y + 12, 130, 40, start.strip(), "number", color="ink", size=36, weight=800)
        if end:
            s.text(L + 2, y + 52, 130, 18, "— " + end.strip(), "number", color="ink3", size=13, weight=500)
        s.text(L + 150, y + 16, R - L - 150, 30, name, "heading", color="ink", size=21, weight=800)
        if detail:
            s.text(L + 150, y + 48, R - L - 150, 40, detail, "body", color="ink2", size=13.5, line_spacing=1.35)
        s.line(L, y + row, R, y + row, color="line", width=1)
    s.line(L, ay, R, ay, color="ink", width=2.5)
    s.text(L, ay + 12, 300, 22, actions_title, "eyebrow", color="brand", size=12.5, weight=800)
    for i, (_icon, text) in enumerate(actions):
        y = ay + 44 + i * 44
        s.text(L, y, 50, 36, f"{i + 1:02d}", "number", color="brand", size=26, weight=800, anchor="middle")
        s.text(L + 58, y, R - L - 58, 36, text, "lead", color="ink", size=17, weight=700, anchor="middle")
        if i < len(actions) - 1:
            s.line(L + 58, y + 40, R, y + 40, color="line", width=1)
    if note:
        s.text(L, s.H - 30, R - L, 16, note, "caption", color="ink3", size=10.5)
    return s


def schedule_pass(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """Boarding pass: dark ground, one paper ticket with a tear line, fields in small caps."""
    _sched_check(d, "schedule_pass", items, actions)
    acc = _acc(d)
    s = d.slide(bg="brand")
    L, CW = 22, s.W - 44
    s.text(L + 6, 30, 300, 18, kicker, "eyebrow", color=acc, size=11.5, weight=800)
    s.text(s.W - L - 206, 30, 200, 18, brand_label, "eyebrow", color="on_brand", size=11.5, weight=600, align="right")
    ty, th = 64, s.H - 64 - 34
    s.rect(L, ty, CW, th, fill="paper")
    # stub
    s.text(L + 26, ty + 26, 200, 14, "DATE", "eyebrow", color="ink3", size=9.5, weight=700)
    s.text(L + 24, ty + 40, 330, 66, date, "display", color="ink", size=58, weight=900, num_font=False)
    s.text(L + 26, ty + 112, 330, 24, title, "lead", color="ink2", size=15, weight=600)
    bx = L + CW - 26                                   # barcode, right aligned
    for k, wd in enumerate((3, 1, 2, 1, 4, 1, 1, 3, 2, 1, 2, 4, 1, 2)):
        bx -= wd + 2
        s.rect(bx, ty + 30, wd, 78, fill="ink")
    s.text(L + CW - 126, ty + 114, 100, 14, f"{len(items):02d} STOPS", "eyebrow", color="ink3", size=9.5, weight=700, align="right")
    hy = ty + 152
    s.rect(L, hy, CW, 4, fill=acc)
    # legs
    ah = 64 + 40 * len(actions)
    tear = ty + th - ah
    top = hy + 4
    row = (tear - top) / len(items)
    s.text(L + 26, top + 12, 80, 12, "TIME", "eyebrow", color="ink3", size=9, weight=700)
    for i, (time, name, detail, _icon) in enumerate(items):
        y = top + i * row
        start, _, end = str(time).partition("~")
        if i:
            s.line(L + 26, y, L + CW - 26, y, color="line", width=1, dash="sysDot")
        s.text(L + 26, y + row / 2 - 22, 110, 34, start.strip(), "number", color="ink", size=30, weight=800, anchor="middle")
        if end:
            s.text(L + 28, y + row / 2 + 12, 110, 16, "→ " + end.strip(), "number", color="ink3", size=12.5, weight=600)
        s.rect(L + 146, y + row / 2 - 22, 3, 44, fill="brand")
        s.text(L + 164, y + row / 2 - (26 if detail else 15), CW - 190, 30, name, "heading", color="ink", size=20, weight=800, anchor="middle")
        if detail:
            s.text(L + 164, y + row / 2 + 6, CW - 190, 36, detail, "body", color="ink2", size=13, line_spacing=1.3)
    # tear line with notches
    s.oval(L - 13, tear - 13, 26, fill="brand")
    s.oval(L + CW - 13, tear - 13, 26, fill="brand")
    s.line(L + 20, tear, L + CW - 20, tear, color="ink3", width=1.5, dash="dash")
    s.text(L + 26, tear + 20, 300, 16, actions_title, "eyebrow", color="brand", size=11.5, weight=800)
    for i, (_icon, text) in enumerate(actions):
        y = tear + 48 + i * 40
        s.rect(L + 26, y + 6, 20, 20, fill=None, line="ink", line_w=2)
        s.text(L + 60, y, CW - 90, 32, text, "lead", color="ink", size=16.5, weight=700, anchor="middle")
    if note:
        s.text(L, s.H - 26, CW, 14, note, "caption", color="on_brand", size=10, align="center")
    return s


def schedule_line(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """Transit map: one thick line, stations, interchange rings; actions as platform signs."""
    _sched_check(d, "schedule_line", items, actions)
    acc = _acc(d)
    s = d.slide(bg="paper")
    L, R = 28, s.W - 28
    bw = 26 + len(kicker) * 11
    if kicker:
        s.rect(L, 34, bw, 26, fill="ink")
        s.text(L, 34, bw, 26, kicker, "eyebrow", color="on_brand", size=11.5, weight=800, align="center", anchor="middle")
    s.text(R - 200, 38, 200, 18, brand_label, "eyebrow", color="ink3", size=11.5, weight=600, align="right")
    s.text(L - 2, 74, 420, 70, date, "display", color="ink", size=60, weight=900, num_font=False)
    s.text(L, 148, 440, 26, title, "lead", color="ink2", size=16, weight=600)
    ah = 30 + 50 * len(actions)
    ay = s.H - 40 - ah
    top, lx = 206, L + 122
    row = min(132, (ay - 30 - top) / len(items))
    ay = top + row * len(items) + 26
    s.rect(lx - 6, top + row / 2, 12, row * (len(items) - 1), fill="brand")
    for i, (time, name, detail, _icon) in enumerate(items):
        cy = top + i * row + row / 2
        start, _, end = str(time).partition("~")
        s.text(L, cy - (24 if end else 16), 96, 32, start.strip(), "number", color="ink", size=27, weight=800, align="right", anchor="middle")
        if end:
            s.text(L, cy + 8, 96, 16, "~" + end.strip(), "number", color="ink3", size=12.5, weight=600, align="right")
        if end:                                         # a stay: interchange ring
            s.oval(lx - 17, cy - 17, 34, fill="paper", line="ink", line_w=5)
            s.oval(lx - 6, cy - 6, 12, fill="ink")
        else:                                           # a moment: plain station
            s.oval(lx - 12, cy - 12, 24, fill="paper", line="brand", line_w=5)
        s.text(lx + 34, cy - (28 if detail else 16), R - lx - 34, 32, name, "heading", color="ink", size=22, weight=800, anchor="middle")
        if detail:
            s.text(lx + 34, cy + 6, R - lx - 34, 36, detail, "body", color="ink2", size=13.5, line_spacing=1.3)
    s.text(L, ay, 300, 18, actions_title, "eyebrow", color="ink", size=12, weight=800)
    for i, (_icon, text) in enumerate(actions):
        y = ay + 28 + i * 50
        s.rect(L, y, R - L, 42, fill="ink")
        s.rect(L, y, 42, 42, fill=acc)
        s.text(L, y, 42, 42, str(i + 1), "number", color="ink", size=22, weight=800, align="center", anchor="middle")
        s.text(L + 58, y, R - L - 70, 42, text, "lead", color="on_brand", size=16.5, weight=700, anchor="middle")
    if note:
        s.text(L, s.H - 28, R - L, 14, note, "caption", color="ink3", size=10.5)
    return s


def schedule_block(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """Poster: hard-edged colour fields, very large numerals, no rounded corners."""
    _sched_check(d, "schedule_block", items, actions)
    acc = _acc(d)
    s = d.slide(bg="paper")
    L = 26
    s.rect(-2, -2, s.W + 4, 238, fill="ink")
    s.text(L, 28, 300, 18, kicker, "eyebrow", color="brand_soft", size=12, weight=800)
    s.text(s.W - L - 200, 28, 200, 18, brand_label, "eyebrow", color="on_brand", size=12, weight=600, align="right")
    s.text(L - 4, 56, 500, 120, date, "display", color="on_brand", size=104, weight=900, num_font=False)
    s.text(L, 188, 480, 28, title, "lead", color="on_brand", size=17, weight=600)
    ah = 56 + 42 * len(actions)
    ay = s.H - ah
    row = (ay - 236) / len(items)
    for i, (time, name, detail, _icon) in enumerate(items):
        y = 236 + i * row
        s.rect(-2, y, s.W + 4, row + 1, fill="panel" if i % 2 else "paper")
        fg, sub = "ink", "ink2"
        s.rect(-2, y, 8, row + 1, fill="brand" if i == 0 else "ink")
        start, _, end = str(time).partition("~")
        s.text(L - 2, y + row / 2 - 30, 190, 56, start.strip(), "number", color=fg, size=52, weight=800, anchor="middle")
        s.text(L + 186, y + row / 2 - (32 if (detail or end) else 16), s.W - L - 200, 32, name, "heading", color="brand" if i == 0 else fg, size=22, weight=900, anchor="middle")
        tail = " · ".join(x for x in (("~" + end.strip()) if end else "", detail) if x)
        if tail:
            s.text(L + 186, y + row / 2 + 2, s.W - L - 200, 36, tail, "body", color=sub, size=13, weight=500, line_spacing=1.3)
    s.rect(-2, ay, s.W + 4, ah + 2, fill="brand")
    s.text(L, ay + 16, 300, 18, actions_title, "eyebrow", color="on_brand", size=12, weight=900)
    for i, (_icon, text) in enumerate(actions):
        y = ay + 44 + i * 42
        s.line(L, y, s.W - L, y, color="brand_soft", width=1)
        s.text(L, y, 40, 42, f"{i + 1:02d}", "number", color="brand_soft", size=17, weight=800, anchor="middle")
        s.text(L + 40, y, s.W - 2 * L - 40, 42, text, "lead", color="on_brand", size=17, weight=800, anchor="middle")
    return s


def keycap(s, x, y, size, legend="esc", fill="paper", fg="ink", edge="ink", legend_size=None):
    """The mark: a keyboard key drawn flat — outlined face, solid offset edge, legend top-left.
    The brand legends come from the theme: "mark" (default "esc") and "mark_end" (default "enter").
    A theme with "mark": "" draws no brand key; numbered and arrow keys are still drawn."""
    if legend in ("esc", "enter"):
        legend = s.d.theme.get("mark" if legend == "esc" else "mark_end", legend)
        if not legend:
            return
    dp = size * 0.085
    r = size * 0.17
    s.rect(x + dp, y + dp, size, size, fill=edge, radius=r)
    s.rect(x, y, size, size, fill=fill, line=edge, line_w=max(1.5, size * 0.04), radius=r)
    s.text(x + size * 0.15, y + size * 0.10, size * 0.8, size * 0.4, legend, "heading", color=fg,
           size=legend_size or size * 0.27, weight=800, num_font=False, line_spacing=1.0)


def _hours(t):
    try:
        h, m = str(t).strip().split(":")
        return int(h) + int(m) / 60
    except ValueError:
        return None


def schedule_esc(d, date, title, items, actions, kicker="", brand_label="", actions_title="꼭 챙길 것", note=""):
    """Brand style 'esc': keycap mark, mono labels, heavy grotesque numerals.
    The rule under each row doubles as a duration bar (length = how long it lasts)."""
    _sched_check(d, "schedule_esc", items, actions)
    s = d.slide(bg="paper")
    L, R = 28, s.W - 28
    keycap(s, L, 28, 44)
    s.text(L + 62, 33, 300, 16, brand_label, "eyebrow", color="ink", size=12, weight=700)
    s.text(L + 62, 53, 300, 16, kicker, "eyebrow", color="ink3", size=11, weight=400)
    s.text(R - 120, 33, 120, 16, f"{len(items):02d} / {len(actions):02d}", "eyebrow", color="ink3", size=11, weight=400, align="right")
    s.text(L - 4, 104, 500, 110, date, "display", color="ink", size=96, weight=800, num_font=False, line_spacing=1.0)
    s.text(L, 222, 440, 24, title, "lead", color="ink2", size=16, weight=500)
    ah = 62 + 50 * len(actions)
    ay = s.H - ah
    top = 272
    row = min(124, (ay - 22 - top) / len(items))
    spans = []
    for it in items:
        a, _, b = str(it[0]).partition("~")
        ha, hb = _hours(a), _hours(b) if b else None
        spans.append((hb - ha) if (ha is not None and hb is not None and hb > ha) else 0)
    longest = max(spans) or 1
    s.line(L, top, R, top, color="ink", width=2)
    for i, (time, name, detail, _icon) in enumerate(items):
        y = top + i * row
        start, _, end = str(time).partition("~")
        s.text(L, y + 12, 30, 14, f"{i + 1:02d}", "eyebrow", color="ink3", size=10.5, weight=400)
        s.text(L, y + 28, 150, 46, start.strip(), "number", color="ink", size=42, weight=800)
        if end:
            s.text(L + 2, y + 76, 150, 16, "→ " + end.strip(), "eyebrow", color="ink3", size=11.5, weight=400, num_font=False)
        s.text(L + 170, y + 30, R - L - 170, 30, name, "heading", color="ink", size=22, weight=800)
        if detail:
            s.text(L + 170, y + 62, R - L - 170, 40, detail, "body", color="ink2", size=13.5, line_spacing=1.35)
        s.line(L, y + row, R, y + row, color="line", width=1)
        if spans[i]:
            s.rect(L, y + row - 3, (R - L) * spans[i] / longest, 5, fill="brand")
            s.text(R - 80, y + 12, 80, 14, f"{spans[i]:g}H", "eyebrow", color="ink2", size=10.5, weight=700, align="right")
        else:
            s.rect(L, y + row - 3, 5, 5, fill="brand")
    s.rect(-2, ay, s.W + 4, ah + 2, fill="brand")
    s.text(L, ay + 20, 300, 16, actions_title, "eyebrow", color="on_brand", size=12, weight=700)
    s.text(R - 120, ay + 20, 120, 16, "CHECK", "eyebrow", color="brand_soft", size=11, weight=400, align="right")
    for i, (_icon, text) in enumerate(actions):
        y = ay + 52 + i * 50
        keycap(s, L, y, 36, legend=str(i + 1), fill="paper", fg="ink", edge="ink", legend_size=14)
        s.text(L + 54, y, R - L - 54, 38, text, "lead", color="on_brand", size=17.5, weight=700, anchor="middle")
    return s


# ---------------------------------------------------------------------------
# 'esc' style, 16:9. Each part takes the same arguments as its plain counterpart
# (cover, statement, stat_band, numbered_list, timeline, closing).
# ---------------------------------------------------------------------------

EL = 80


def _esc_head(s, d, eyebrow, title, dark=False):
    fg = "paper" if dark else "ink"
    keycap(s, EL, 56, 46, fill="paper" if not dark else "ink", fg=fg, edge="ink" if not dark else "paper")
    s.text(EL + 70, 68, 700, 24, eyebrow, "eyebrow", color=fg, size=18, weight=700)
    s.text(s.W - EL - 200, 68, 200, 24, f"{len(d.prs.slides):02d}", "eyebrow", color="ink3", size=17, weight=400, align="right")
    if title:
        s.text(EL - 3, 132, s.W - 2 * EL, 84, title, "title", color=fg, size=62, weight=800, num_font=False)
        s.line(EL, 232, s.W - EL, 232, color=fg, width=2.5)


def _esc_foot(s, d, footer):
    if footer:
        s.text(EL, s.H - 50, 900, 20, footer, "eyebrow", color="ink3", size=14, weight=400)


def esc_cover(d, title, subtitle="", meta="", brand_label="", kicker=""):
    s = d.slide(bg="paper")
    R = s.W - EL
    keycap(s, EL, 56, 46)
    s.text(EL + 70, 58, 600, 22, brand_label or "", "eyebrow", color="ink", size=18, weight=700)
    s.text(EL + 70, 84, 800, 24, kicker, "eyebrow", color="ink2", size=19, weight=500)
    # one line beside the keycap: size from the title's width (Hangul 1.0, Latin and digits 0.6, space 0.3)
    units = sum(1.0 if ord(c) > 0x2E80 else (0.3 if c == " " else 0.6) for c in title)
    if units > 16:
        raise ValueError("esc_cover: 제목이 너무 깁니다. 16자 안팎으로 줄이고 나머지는 subtitle에 넣으세요.")
    big = max(64, min(200, int(1020 / max(units, 1))))
    s.text(EL - 8, 500 - big * 1.14, 1080, big * 1.2, title, "display", color="ink", size=big, weight=800, num_font=False, line_spacing=1.0)
    s.rect(EL, 524, 110, 14, fill="brand")
    s.text(EL, 562, 1000, 64, subtitle, "title", color="ink", size=48, weight=800, num_font=False)
    keycap(s, R - 370, 220, 340, legend_size=92)
    s.line(EL, 790, R, 790, color="ink", width=2.5)
    for i, c in enumerate([c.strip() for c in meta.split("·")][:3] if meta else []):
        s.text(EL + i * 430, 812, 410, 34, c, "eyebrow", color="ink2", size=22, weight=600)
    return s


def esc_statement(d, eyebrow, text, by="", footer=""):
    if len(text) > 70:
        raise ValueError("esc_statement: 70자를 넘습니다. 문장을 줄이거나 슬라이드를 나누세요.")
    s = d.slide(bg="ink")
    _esc_head(s, d, eyebrow, "", dark=True)
    lines = text.split("\n")
    longest = max(len(l) for l in lines)
    size = min(190, int(1380 / max(longest, 1) / 0.92), int(560 / len(lines) / 1.12))
    paras = [[(l, "brand" if (i == len(lines) - 1 and len(lines) > 1) else "paper", None)] for i, l in enumerate(lines)]
    s.text(EL - 6, 190, s.W - 2 * EL, 560, paras, "display", size=size, weight=800, anchor="middle", num_font=False, line_spacing=1.04)
    if by:
        s.text(EL, s.H - 84, 1000, 24, by, "eyebrow", color="ink3", size=17, weight=400)
    return s


def esc_stat_band(d, eyebrow, statement, stats, note="", footer=""):
    _limit("stats", stats, 5, 3)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, "")
    Wd = s.W - 2 * EL
    longest = max(len(l) for l in statement.split("\n"))
    s.text(EL - 3, 140, Wd, 210, statement, "title", color="ink", size=min(72, int(Wd / longest / 0.9)), weight=800,
           num_font=False, line_spacing=1.18, anchor="middle")
    n = len(stats)
    cw = Wd / n
    top = 400
    units = max(sum(1.0 if ord(c) > 0x2E80 else 0.64 for c in v) for v, _ in stats)
    nsize = min(92, int((cw - 44) / units))          # one size for every number, so the row reads as a set
    s.line(EL, top, s.W - EL, top, color="ink", width=2.5)
    for i, (value, label) in enumerate(stats):
        x = EL + i * cw
        last = i == n - 1
        if i:
            s.line(x, top + 26, x, top + 214, color="line", width=1.2)
        s.text(x + (22 if i else 0), top + 30, cw - 30, 110, value, "number", color="brand" if last else "ink",
               size=nsize, weight=800, anchor="middle")
        s.text(x + (22 if i else 0), top + 156, cw - 30, 56, label, "eyebrow", color="ink2", size=21, weight=600, line_spacing=1.3)
    s.line(EL, top + 240, s.W - EL, top + 240, color="line", width=1.2)
    if note:
        s.rect(EL, 700, 12, 76, fill="brand")
        s.text(EL + 34, 700, Wd - 34, 76, note, "lead", color="ink2", size=26, weight=500, line_spacing=1.4, anchor="middle")
    _esc_foot(s, d, footer)
    return s


def esc_list(d, eyebrow, title, items, footer=""):
    _limit("items", items, 5, 3)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    row = min(118, 560 / len(items))
    for i, (name, headline, detail) in enumerate(items):
        y = 234 + i * row
        keycap(s, EL, y + row / 2 - 30, 56, legend=str(i + 1), fill="brand" if i == 0 else "paper", fg="on_brand" if i == 0 else "ink", legend_size=22)
        s.text(EL + 96, y, 520, row, name, "heading", color="ink", size=34, weight=800, anchor="middle")
        s.text(720, y + row / 2 - 38, s.W - EL - 720, 36, headline, "heading", color="ink", size=24, weight=700, anchor="middle")
        s.text(720, y + row / 2 + 2, s.W - EL - 720, 36, detail, "body", color="ink2", size=20, anchor="middle")
        s.line(EL, y + row, s.W - EL, y + row, color="line", width=1.2)
    _esc_foot(s, d, footer)
    return s


def esc_timeline(d, eyebrow, title, steps, footer=""):
    _limit("steps", steps, 5, 3)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    n = len(steps)
    cw = (s.W - 2 * EL) / n
    ks = min(210, cw - 80)
    ky = 286
    ly = ky + ks + 64
    s.line(EL + 14, ly, EL + cw * (n - 1) + 14, ly, color="ink", width=3)
    for i, (time, name, detail) in enumerate(steps):
        x = EL + i * cw
        start, _, end = str(time).partition("~")
        keycap(s, x, ky, ks, legend=start.strip(), fill="brand" if i == 0 else "paper",
               fg="on_brand" if i == 0 else "ink", legend_size=ks * 0.24)
        s.oval(x, ly - 14, 28, fill="brand" if i == 0 else "paper", line="ink", line_w=3.5)
        s.text(x, ly + 36, cw - 30, 48, name, "heading", color="ink", size=36, weight=800)
        if end:
            s.text(x, ly + 90, cw - 30, 22, "→ " + end.strip(), "eyebrow", color="ink3", size=18, weight=400, num_font=False)
        s.text(x, ly + (124 if end else 94), cw - 40, 120, detail, "body", color="ink2", size=22, line_spacing=1.45)
    _esc_foot(s, d, footer)
    return s


def esc_closing(d, title, lines, note="", brand_label=""):
    _limit("lines", lines, 4, 0)
    s = d.slide(bg="brand")
    R = s.W - EL
    keycap(s, EL, 56, 46, fill="brand", fg="on_brand", edge="on_brand")
    s.text(EL + 70, 68, 600, 22, brand_label or "", "eyebrow", color="on_brand", size=18, weight=700)
    size = 170 if len(title) <= 7 else (128 if len(title) <= 11 else 96)
    s.text(EL - 6, 190, 1100, size * 1.2, title, "display", color="on_brand", size=size, weight=800, num_font=False, line_spacing=1.0)
    if note:
        s.text(EL, 200 + size * 1.25, 900, 110, note, "lead", color="on_brand", size=26, weight=500, line_spacing=1.5)
    y0 = s.H - 96 - 64 * len(lines)
    s.line(EL, y0, R, y0, color="on_brand", width=2.5)
    for i, (label, value) in enumerate(lines):
        y = y0 + i * 64
        s.text(EL, y, 300, 64, label, "eyebrow", color="on_brand", size=17, weight=500, anchor="middle")
        s.text(EL + 320, y, R - EL - 320, 64, value, "heading", color="on_brand", size=28, weight=800, anchor="middle")
        s.line(EL, y + 64, R, y + 64, color="on_brand", width=1)
    keycap(s, R - 250, 200, 220, legend="enter", fill="paper", fg="ink", edge="ink", legend_size=46)
    return s


def esc_section(d, number, title, note=""):
    s = d.slide(bg="brand")
    keycap(s, EL, 250, 300, legend=f"{number:02d}" if isinstance(number, int) else str(number), fill="paper", fg="ink", legend_size=96)
    s.text(EL + 400, 270, s.W - 2 * EL - 400, 180, title, "display", color="on_brand", size=118, weight=800, num_font=False, anchor="bottom", line_spacing=1.0)
    s.rect(EL + 404, 474, 110, 12, fill="on_brand")
    if note:
        s.text(EL + 404, 510, s.W - 2 * EL - 404, 90, note, "lead", color="on_brand", size=30, weight=500, line_spacing=1.4)
    return s


def esc_compare(d, eyebrow, title, left, right, footer=""):
    """As-is / to-be in words. Left is plain, right sits on a full colour field."""
    for side in (left, right):
        _limit("compare", side[1], 5, 2)
    s = d.slide(bg="paper")
    split = 800
    s.rect(split, -2, s.W - split + 2, s.H + 4, fill="brand")
    _esc_head(s, d, eyebrow, "")
    s.text(EL - 3, 132, split - EL - 40, 84, title, "title", color="ink", size=min(62, int((split - EL - 40) / max(len(title), 1) / 0.92)), weight=800, num_font=False, anchor="middle")
    for i, (label, points) in enumerate((left, right)):
        x = EL if i == 0 else split + 70
        w = (split - EL - 70) if i == 0 else (s.W - EL - split - 70)
        fg, sub, rule = ("ink", "ink2", "line") if i == 0 else ("on_brand", "on_brand", "on_brand")
        s.text(x, 270, w, 30, "AS-IS" if i == 0 else "TO-BE", "eyebrow", color="ink3" if i == 0 else "on_brand", size=17, weight=700)
        s.text(x, 304, w, 60, label, "title", color=fg, size=44, weight=800, num_font=False)
        s.line(x, 384, x + w, 384, color=fg, width=2.5)
        step = min(84, 400 / len(points))
        for j, pt in enumerate(points):
            y = 384 + j * step
            s.text(x, y, 44, step, f"{j + 1:02d}", "eyebrow", color="ink3" if i == 0 else "on_brand", size=15, weight=400, anchor="middle")
            s.text(x + 52, y, w - 52, step, pt, "lead", color=sub, size=26, weight=500 if i == 0 else 700, anchor="middle", line_spacing=1.25)
            s.line(x, y + step, x + w, y + step, color=rule, width=1)
    keycap(s, split - 46, 300, 76, legend="→", fill="paper", fg="ink", legend_size=30)
    _esc_foot(s, d, footer)
    return s


def _fit(path, bw, bh):
    """Largest size with the picture's own proportions inside bw x bh (no cropping)."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
    except Exception:
        return bw, bh
    k = min(bw / w, bh / h)
    return w * k, h * k


def esc_before_after(d, eyebrow, title, before, after, footer=""):
    """As-is / to-be in pictures. before/after: (label, image_path, caption). Pictures are never cropped."""
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    top, bh = 262, 500
    lw, rw = 560, 780
    for i, (label, path, cap) in enumerate((before, after)):
        x = EL if i == 0 else s.W - EL - rw
        bw = lw if i == 0 else rw
        w, h = _fit(path, bw, bh)
        iy = top + 46 + (bh - h) / 2
        s.text(x, top, 200, 26, "AS-IS" if i == 0 else "TO-BE", "eyebrow", color="ink3" if i == 0 else "brand", size=17, weight=700)
        s.text(x + 90, top - 4, bw - 90, 34, label, "heading", color="ink", size=24, weight=800)
        s.rect(x - 3, iy - 3, w + 6, h + 6, fill="ink" if i else "line")
        s.image(path or "", x, iy, w, h)
        s.text(x, top + 46 + bh + 12, bw, 30, cap, "body", color="ink2", size=19)
    keycap(s, EL + lw + 12, top + 46 + bh / 2 - 38, 76, legend="→", fill="brand", fg="on_brand", legend_size=30)
    _esc_foot(s, d, footer)
    return s


def esc_process(d, eyebrow, title, steps, footer=""):
    _limit("process", steps, 5, 3)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    n = len(steps)
    cw = (s.W - 2 * EL) / n
    ks = min(190, cw - 100)
    ky = 300
    for i, (name, detail) in enumerate(steps):
        x = EL + i * cw
        keycap(s, x, ky, ks, legend=f"{i + 1:02d}", fill="brand" if i == n - 1 else "paper", fg="on_brand" if i == n - 1 else "ink", legend_size=ks * 0.26)
        if i < n - 1:
            s.line(x + ks + 30, ky + ks / 2, x + cw - 22, ky + ks / 2, color="ink", width=3)
            s.text(x + cw - 44, ky + ks / 2 - 20, 30, 40, "›", "heading", color="ink", size=34, weight=800, anchor="middle", num_font=False)
        s.text(x, ky + ks + 44, cw - 34, 48, name, "heading", color="ink", size=32, weight=800)
        s.text(x, ky + ks + 98, cw - 40, 170, detail, "body", color="ink2", size=22, line_spacing=1.45)
    _esc_foot(s, d, footer)
    return s


def esc_checklist(d, eyebrow, title, groups, footer=""):
    _limit("checklist", groups, 3, 2)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    n = len(groups)
    gap = 56
    cw = (s.W - 2 * EL - gap * (n - 1)) / n
    for i, (head, items) in enumerate(groups):
        _limit("checklist.items", items, 6, 1)
        x = EL + i * (cw + gap)
        s.text(x, 268, cw, 24, f"{i + 1:02d}", "eyebrow", color="brand", size=16, weight=700)
        s.text(x, 296, cw, 50, head, "heading", color="ink", size=34, weight=800)
        s.line(x, 360, x + cw, 360, color="ink", width=2.5)
        for j, it in enumerate(items):
            y = 360 + j * 68
            s.rect(x, y + 21, 26, 26, fill=None, line="ink", line_w=2.5)
            s.text(x + 46, y, cw - 46, 68, it, "body", color="ink", size=24, weight=500, anchor="middle", line_spacing=1.2)
            s.line(x, y + 68, x + cw, y + 68, color="line", width=1)
    _esc_foot(s, d, footer)
    return s


def esc_table(d, eyebrow, title, rows, note="", col_widths=None, footer=""):
    _limit("table.rows", rows, 9, 2)
    _limit("table.cols", rows[0], 6, 2)
    s = d.slide(bg="paper")
    _esc_head(s, d, eyebrow, title)
    Wd = s.W - 2 * EL
    cws = col_widths or [1] * len(rows[0])
    tot = sum(cws)
    xs = [EL + Wd * sum(cws[:k]) / tot for k in range(len(cws) + 1)]
    rh = min(84, 520 / len(rows))
    top = 258
    for ri, row in enumerate(rows):
        y = top + ri * rh
        for ci, val in enumerate(row):
            if ri == 0:
                s.text(xs[ci], y, xs[ci + 1] - xs[ci] - 20, rh, str(val), "eyebrow", color="ink3", size=17, weight=700, anchor="middle")
            else:
                s.text(xs[ci], y, xs[ci + 1] - xs[ci] - 20, rh, str(val), "heading" if ci == 0 else "body", color="ink",
                       size=26 if ci == 0 else 23, weight=800 if ci == 0 else 500, anchor="middle", line_spacing=1.2)
        s.line(EL, y + rh, s.W - EL, y + rh, color="ink" if ri == 0 else "line", width=2.5 if ri == 0 else 1)
    if note:
        s.text(EL, top + rh * len(rows) + 20, Wd, 30, note, "eyebrow", color="ink3", size=15, weight=400)
    _esc_foot(s, d, footer)
    return s


def esc_onepage(d, title, subtitle, stats, program, profile, reasons, contact,
                kicker="", brand_label="", program_title="강의 구성", profile_title="강사 소개",
                reasons_title="왜 이 강의인가", photo=None):
    """A4 one-pager in the 'esc' style. Same arguments as onepage()."""
    if d.fmt != "a4":
        raise ValueError("esc_onepage는 format이 'a4'일 때만 씁니다.")
    _limit("stats", stats, 5, 3); _limit("program", program, 5, 3)
    _limit("profile", profile, 5, 2); _limit("reasons", reasons, 5, 3); _limit("contact", contact, 3, 1)
    s = d.slide(bg="paper")
    L = 44
    R = s.W - L
    CW = R - L
    keycap(s, L, 40, 40)
    s.text(L + 58, 42, 400, 16, brand_label or "", "eyebrow", color="ink", size=12, weight=700)
    s.text(L + 58, 62, 500, 16, kicker, "eyebrow", color="ink2", size=11.5, weight=500)
    big = 96 if len(title) <= 9 else 62
    s.text(L - 4, 108, CW, big * 1.15, title, "display", color="ink", size=big, weight=800, num_font=False, line_spacing=1.0)
    s.rect(L, 118 + big * 1.15, 64, 9, fill="brand")
    s.text(L, 138 + big * 1.15, CW, 44, subtitle, "title", color="ink", size=30, weight=800, num_font=False)

    def label(y, text, idx):
        s.text(L, y, 40, 16, idx, "eyebrow", color="brand", size=11, weight=700)
        s.text(L + 30, y - 2, 400, 20, text, "heading", color="ink", size=15, weight=800)

    top = 314
    n = len(stats)
    cw = CW / n
    units = max(sum(1.0 if ord(c) > 0x2E80 else 0.64 for c in v) for v, _ in stats)
    ns = min(40, int((cw - 22) / units))
    s.line(L, top, R, top, color="ink", width=2)
    for i, (value, lab) in enumerate(stats):
        x = L + i * cw
        if i:
            s.line(x, top + 12, x, top + 84, color="line", width=1)
        s.text(x + (12 if i else 0), top + 12, cw - 14, 46, value, "number", color="brand" if i == n - 1 else "ink", size=ns, weight=800, anchor="middle")
        s.text(x + (12 if i else 0), top + 62, cw - 14, 20, lab, "eyebrow", color="ink2", size=10.5, weight=600)
    s.line(L, top + 96, R, top + 96, color="line", width=1)

    label(440, program_title, "01")
    py = 468
    row = min(56, 280 / len(program))
    s.line(L, py, R, py, color="ink", width=2)
    for i, (name, headline, detail) in enumerate(program):
        y = py + i * row
        keycap(s, L, y + row / 2 - 13, 26, legend=str(i + 1), fill="brand" if i == 0 else "paper", fg="on_brand" if i == 0 else "ink", legend_size=10)
        s.text(L + 44, y, 230, row, name, "heading", color="ink", size=15.5, weight=800, anchor="middle")
        s.text(L + 290, y + row / 2 - 20, CW - 290, 20, headline, "heading", color="ink", size=12.5, weight=700, anchor="middle")
        s.text(L + 290, y + row / 2 + 1, CW - 290, 20, detail, "body", color="ink2", size=10.5, anchor="middle")
        s.line(L, y + row, R, y + row, color="line", width=1)

    y2 = py + row * len(program) + 30
    label(y2, profile_title, "02")
    s.line(L, y2 + 28, R, y2 + 28, color="ink", width=2)
    s.image(photo or "", L, y2 + 42, 92, 92)
    for i, line in enumerate(profile):
        s.rect(L + 116, y2 + 50 + i * 22, 6, 6, fill="brand")
        s.text(L + 132, y2 + 42 + i * 22, CW - 132, 22, line, "body", color="ink", size=12, anchor="middle")

    y3 = y2 + 164
    label(y3, reasons_title, "03")
    s.line(L, y3 + 28, R, y3 + 28, color="ink", width=2)
    m = len(reasons)
    rw = CW / m
    for i, (_icon, head, note) in enumerate(reasons):
        x = L + i * rw
        if i:
            s.line(x, y3 + 40, x, y3 + 126, color="line", width=1)
        s.text(x + (12 if i else 0), y3 + 40, rw - 16, 14, f"{i + 1:02d}", "eyebrow", color="ink3", size=10, weight=400)
        s.text(x + (12 if i else 0), y3 + 58, rw - 16, 38, head, "heading", color="ink", size=12.5, weight=800, line_spacing=1.2)
        s.text(x + (12 if i else 0), y3 + 100, rw - 16, 28, note, "body", color="ink2", size=9.5, line_spacing=1.25)

    s.rect(-2, s.H - 50, s.W + 4, 52, fill="brand")
    s.text(L, s.H - 50, CW, 50, "   ·   ".join(contact), "eyebrow", color="on_brand", size=12, weight=700, anchor="middle", align="center")
    return s


def esc_guide(d, number, title, lead, steps, footer="", kicker="", brand_label=""):
    """A4 instruction page in the 'esc' style. steps: [(head, body, prompt)] 2~4.
    prompt is the sentence the reader copies; leave it "" when the step has none."""
    if d.fmt != "a4":
        raise ValueError("esc_guide는 format이 'a4'일 때만 씁니다.")
    _limit("steps", steps, 4, 2)
    s = d.slide(bg="paper")
    L = 44
    R = s.W - L
    CW = R - L
    keycap(s, L, 40, 40)
    s.text(L + 58, 42, 400, 16, brand_label or "", "eyebrow", color="ink", size=12, weight=700)
    s.text(L + 58, 62, 500, 16, kicker, "eyebrow", color="ink2", size=11.5, weight=500)
    s.text(R - 120, 42, 120, 40, str(number), "number", color="brand", size=34, weight=800, align="right")
    s.text(L - 2, 112, CW, 56, title, "title", color="ink", size=40, weight=800, num_font=False)
    s.rect(L, 176, 64, 8, fill="brand")
    s.text(L, 198, CW, 48, lead, "body", color="ink2", size=14.5, line_spacing=1.45)
    top, bottom = 268, s.H - 70
    row = (bottom - top) / len(steps)
    s.line(L, top, R, top, color="ink", width=2)
    for i, (head, body, prompt) in enumerate(steps):
        y = top + i * row
        keycap(s, L, y + 20, 34, legend=str(i + 1), fill="brand" if i == 0 else "paper",
               fg="on_brand" if i == 0 else "ink", legend_size=13)
        s.text(L + 56, y + 16, CW - 56, 30, head, "heading", color="ink", size=19, weight=800)
        s.text(L + 56, y + 50, CW - 56, 62, body, "body", color="ink2", size=13, line_spacing=1.45)
        if prompt:
            ph = min(row - 126, 104)
            py = y + 112
            s.rect(L + 56, py, CW - 56, ph, fill="panel")
            s.rect(L + 56, py, 5, ph, fill="brand")
            s.text(L + 76, py + 8, 200, 14, "붙여 넣을 문장", "eyebrow", color="brand", size=10, weight=700)
            s.text(L + 76, py + 26, CW - 96, ph - 32, prompt, "body", color="ink", size=13 if len(prompt) < 90 else 11.5, weight=600, line_spacing=1.35, anchor="middle")
        s.line(L, y + row, R, y + row, color="line", width=1)
    if footer:
        s.text(L, s.H - 46, CW, 16, footer, "eyebrow", color="ink3", size=10.5, weight=400)
    return s


def esc_prompt(d, number, title, lead, rows, result="", result_caption="", footer="", kicker="", brand_label="", rows_title="붙여 넣을 문장"):
    """A4 page that shows one structured request and what came out of it.
    rows: [(label, text)] 3~10, text may contain line breaks. result: path of a picture (optional, never cropped)."""
    if d.fmt != "a4":
        raise ValueError("esc_prompt는 format이 'a4'일 때만 씁니다.")
    _limit("rows", rows, 10, 3)
    s = d.slide(bg="paper")
    L = 44
    R = s.W - L
    CW = R - L
    keycap(s, L, 40, 40)
    s.text(L + 58, 42, 400, 16, brand_label or "", "eyebrow", color="ink", size=12, weight=700)
    s.text(L + 58, 62, 500, 16, kicker, "eyebrow", color="ink2", size=11.5, weight=500)
    s.text(R - 120, 42, 120, 40, str(number), "number", color="brand", size=34, weight=800, align="right")
    s.text(L - 2, 104, CW, 50, title, "title", color="ink", size=34, weight=800, num_font=False)
    s.rect(L, 160, 64, 8, fill="brand")
    s.text(L, 180, CW, 40, lead, "body", color="ink2", size=13, line_spacing=1.4)
    pic = bool(result)
    PW = CW * 0.60 if pic else CW                 # prompt column
    fs, lh, lab = 13, 20, 78
    per = max(8, int((PW - lab - 22) / (fs * 0.93)))    # Hangul characters per line
    top = 236
    s.text(L, top, 300, 14, rows_title, "eyebrow", color="brand", size=10.5, weight=700)
    y = top + 22
    s.line(L, y, L + PW, y, color="ink", width=2)
    for label, text in rows:
        lines = sum(max(1, -(-len(seg) // per)) for seg in str(text).split("\n"))
        h = lines * lh + 16
        if y + h > s.H - 64:
            raise ValueError("esc_prompt: 문장이 한 쪽을 넘습니다. 줄이지 말고 쪽을 나누세요.")
        s.text(L, y + 8, lab, 18, label, "heading", color="ink", size=12.5, weight=800)
        s.text(L + lab, y + 8, PW - lab - 6, h - 12, text, "body", color="ink", size=fs, line_spacing=1.42)
        y += h
        s.line(L, y, L + PW, y, color="line", width=1)
    if pic:
        x0 = L + PW + 26
        bw, bh = R - x0, s.H - 64 - (top + 22) - 30
        s.text(x0, top, bw, 14, "이렇게 나온다", "eyebrow", color="brand", size=10.5, weight=700)
        w, h = _fit(result, bw, bh)
        s.rect(x0 - 1, top + 21, w + 2, h + 2, fill="paper", line="ink", line_w=1.5)
        s.image(result, x0, top + 22, w, h)
        if result_caption:
            s.text(x0, top + 30 + h, bw, 44, result_caption, "body", color="ink2", size=10.5, line_spacing=1.4)
    if footer:
        s.text(L, s.H - 46, CW, 16, footer, "eyebrow", color="ink3", size=10.5, weight=400)
    return s


PARTS = {f.__name__: f for f in (cover, section, statement, stat_band, numbered_list, reason_strip,
                                 timeline, process, compare, matrix, org, checklist, people,
                                 photo_grid, table, closing, onepage, schedule_mobile,
                                 schedule_editorial, schedule_pass, schedule_line, schedule_block, schedule_esc,
                                 esc_cover, esc_section, esc_statement, esc_stat_band, esc_list, esc_timeline,
                                 esc_process, esc_compare, esc_before_after, esc_checklist, esc_table,
                                 esc_closing, esc_onepage, esc_guide, esc_prompt)}
