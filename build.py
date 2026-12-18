"""Builds Singh_Bonus_BusinessCase.pdf (SLATE submission) + index.html (GitHub Pages analytics app).
Usage: python build.py
"""
import base64, html, json, pathlib, re
import duckdb, pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).parent
CFG = {
    "student": "Satnam Singh", "student_id": "991859997",
    "bucket": "info50954-991859997-analytics",
    "download_date": "10 December 2026",
    "source_url": "https://data.ontario.ca/dataset/college-enrolment",
    "out_pdf": "Singh_Bonus_BusinessCase.pdf",
}
CSV = ROOT / "data" / "ontario_college_enrolment_status.csv"
SQL = (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8")
ASSETS = ROOT / "assets"; ASSETS.mkdir(exist_ok=True)
ICONS = ASSETS / "icons"
PUB_SHOTS = ASSETS / "public_shots"; PUB_SHOTS.mkdir(exist_ok=True)


def queries() -> dict:
    blocks = re.split(r"\n(?=-- Query )", SQL)
    out = {}
    for b in blocks:
        m = re.match(r"-- Query (\d+)[^:]*: (.*)", b)
        if m:
            out[int(m.group(1))] = {"title": m.group(2).strip(), "sql": b.split("\n", 1)[1].strip()}
    return out


def run(qs: dict) -> dict:
    con = duckdb.connect()
    con.register("bonus", pd.read_csv(CSV))
    return {k: con.execute(v["sql"].replace("info50954_glue.bonus", "bonus").rstrip(";")).df() for k, v in qs.items()}


def b64(p: pathlib.Path) -> str:
    ext = p.suffix.lower()
    mime = "image/svg+xml" if ext == ".svg" else ("image/png" if ext == ".png" else "image/jpeg")
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def redact_public_screenshots() -> list[str]:
    """Creates GitHub-safe screenshots with AWS Account ID & user string masked."""
    out = []
    for n in range(5):
        src = ROOT / "screenshots" / f"query{n}.png"
        if not src.exists():
            continue
        im = Image.open(src).convert("RGB")
        w, h = im.size
        # Mask top-right AWS console account dropdown (Account ID + voclabs/user)
        x0, y0, x1, y1 = int(w * 0.875), int(h * 0.075), int(w * 0.992), int(h * 0.132)
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill="#111311", outline="#CEFA4D", width=2)
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 19)
        except Exception:
            font = ImageFont.load_default()
        draw.text((x0 + 18, y0 + 14), "AWS Account ID redacted", fill="#CEFA4D", font=font)
        draw.text((x0 + 18, y0 + 42), "Learner Lab (public repo)", fill="#C8CEC2", font=font)
        # Resize to crisp 1600px wide for fast web loading on GitHub Pages
        nw = 1600
        nh = int(h * (nw / w))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        dst = PUB_SHOTS / f"query{n}.png"
        im.save(dst, optimize=True)
        out.append(f"assets/public_shots/query{n}.png")
    return out


def architecture_svg() -> pathlib.Path:
    """Pure-vector architecture diagram using official full-color AWS Architecture SVG icons."""
    s3 = b64(ICONS / "aws-s3.svg")
    glue = b64(ICONS / "aws-glue.svg")
    athena = b64(ICONS / "aws-athena.svg")
    iam = b64(ICONS / "aws-iam.svg")
    bucket = html.escape(CFG["bucket"])
    svg = f"""<svg viewBox="0 0 1160 470" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Instrument Sans, Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#111311"/>
    </marker>
    <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#4B5246"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="1160" height="470" rx="16" fill="#F4F5F1"/>
  <text x="24" y="34" font-size="18" font-weight="800" fill="#111311" letter-spacing="-0.3">Architecture · Ontario College Enrolment Analytics Pipeline</text>
  <text x="24" y="54" font-size="11.5" fill="#5B6156">Official full-color AWS Architecture Icons · Arrows follow data movement inside AWS Academy Learner Lab (no Amazon Redshift used)</text>

  <!-- AWS Cloud Boundary -->
  <rect x="248" y="74" width="664" height="376" rx="16" fill="#EBEDE6" stroke="#111311" stroke-width="1.6" stroke-dasharray="7,5"/>
  <rect x="264" y="62" width="248" height="24" rx="12" fill="#111311"/>
  <text x="388" y="78" text-anchor="middle" font-size="11" font-weight="700" fill="#CEFA4D">AWS Cloud · AWS Academy Learner Lab</text>

  <!-- Step 1: Data Source -->
  <rect x="24" y="122" width="186" height="122" rx="12" fill="#FFFFFF" stroke="#111311" stroke-width="1.4"/>
  <rect x="38" y="136" width="84" height="19" rx="9.5" fill="#111311"/>
  <text x="80" y="149" text-anchor="middle" font-size="9.5" font-weight="700" fill="#CEFA4D">OPEN DATA</text>
  <text x="38" y="176" font-size="13" font-weight="800" fill="#111311">Ontario Data Catalogue</text>
  <text x="38" y="195" font-size="10.5" fill="#4B5246">College Enrolment 2024-25</text>
  <text x="38" y="210" font-size="10.5" fill="#4B5246">XLSX · Open Gov Licence</text>
  <text x="38" y="225" font-size="10.5" fill="#4B5246">24 colleges · 13 intakes</text>

  <!-- Step 2: Local Python -->
  <rect x="24" y="294" width="186" height="122" rx="12" fill="#FFFFFF" stroke="#D5DACD" stroke-width="1.4"/>
  <rect x="38" y="308" width="96" height="19" rx="9.5" fill="#EBEDE6"/>
  <text x="86" y="321" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">OUTSIDE AWS</text>
  <text x="38" y="348" font-size="13" font-weight="800" fill="#111311">Python (pandas)</text>
  <text x="38" y="367" font-size="10.5" fill="#4B5246">Extracts "Status" sheet</text>
  <text x="38" y="382" font-size="10.5" fill="#4B5246">1 clean CSV · 624 rows</text>
  <text x="38" y="397" font-size="10.5" fill="#4B5246">27.7 KB · zero PII</text>

  <!-- Arrow 1 -->
  <line x1="117" y1="244" x2="117" y2="288" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="125" y="257" width="76" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="163" y="269.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">1 download</text>

  <!-- AWS S3 Input -->
  <rect x="272" y="122" width="194" height="132" rx="12" fill="#FFFFFF" stroke="#D5DACD" stroke-width="1.4"/>
  <image href="{s3}" x="345" y="132" width="48" height="48"/>
  <text x="369" y="198" text-anchor="middle" font-size="13" font-weight="800" fill="#111311">Amazon S3</text>
  <text x="369" y="215" text-anchor="middle" font-size="9.8" font-family="IBM Plex Mono, Consolas, monospace" fill="#3D4239">s3://{bucket}</text>
  <text x="369" y="230" text-anchor="middle" font-size="10" fill="#5B6156">/bonus/ (CSV only)</text>

  <!-- Arrow 2 -->
  <path d="M 210 345 L 234 345 L 234 188 L 266 188" fill="none" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="197" y="257" width="66" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="230" y="269.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">2 upload</text>

  <!-- AWS IAM Governance Card -->
  <rect x="272" y="330" width="194" height="86" rx="12" fill="#FFFFFF" stroke="#D5DACD" stroke-width="1.4"/>
  <image href="{iam}" x="284" y="349" width="44" height="44"/>
  <text x="338" y="362" font-size="12" font-weight="800" fill="#111311">AWS IAM</text>
  <text x="338" y="378" font-size="9.8" fill="#4B5246">Learner Lab role grants</text>
  <text x="338" y="392" font-size="9.8" fill="#4B5246">S3, Glue &amp; Athena access</text>

  <!-- AWS Glue Data Catalog -->
  <rect x="494" y="294" width="184" height="122" rx="12" fill="#FFFFFF" stroke="#D5DACD" stroke-width="1.4"/>
  <image href="{glue}" x="562" y="304" width="48" height="48"/>
  <text x="586" y="369" text-anchor="middle" font-size="12.5" font-weight="800" fill="#111311">AWS Glue Data Catalog</text>
  <text x="586" y="386" text-anchor="middle" font-size="10" font-family="IBM Plex Mono, Consolas, monospace" fill="#3D4239">info50954_glue.bonus</text>
  <text x="586" y="401" text-anchor="middle" font-size="10" fill="#5B6156">external table schema</text>

  <!-- Amazon Athena -->
  <rect x="706" y="122" width="186" height="132" rx="12" fill="#111311" stroke="#111311" stroke-width="1.4"/>
  <image href="{athena}" x="775" y="132" width="48" height="48"/>
  <text x="799" y="198" text-anchor="middle" font-size="13" font-weight="800" fill="#FFFFFF">Amazon Athena</text>
  <text x="799" y="215" text-anchor="middle" font-size="9.8" font-family="IBM Plex Mono, Consolas, monospace" fill="#CEFA4D">CREATE EXTERNAL TABLE</text>
  <text x="799" y="230" text-anchor="middle" font-size="10" fill="#C8CEC2">Queries 0–4 · primary · v3</text>

  <!-- Arrows 3 & 4 (Athena <-> Glue Data Catalog) -->
  <path d="M 706 182 L 570 182 L 570 288" fill="none" stroke="#111311" stroke-width="1.9" marker-end="url(#arr)"/>
  <rect x="528" y="173" width="106" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="581" y="185.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">3 register schema</text>

  <path d="M 604 294 L 604 222 L 700 222" fill="none" stroke="#4B5246" stroke-width="1.9" marker-end="url(#arr-muted)"/>
  <rect x="598" y="213" width="96" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="646" y="225.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">4 table metadata</text>

  <!-- Arrow 5 (S3 -> Athena direct read) -->
  <path d="M 369 122 L 369 102 L 799 102 L 799 116" fill="none" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="498" y="92" width="234" height="20" rx="10" fill="#CEFA4D"/>
  <text x="615" y="105.5" text-anchor="middle" font-size="10" font-weight="700" fill="#111311">5 Athena reads CSV at query time (27.70 KB)</text>

  <!-- AWS S3 Query Results -->
  <rect x="706" y="294" width="186" height="122" rx="12" fill="#FFFFFF" stroke="#D5DACD" stroke-width="1.4"/>
  <image href="{s3}" x="775" y="304" width="48" height="48"/>
  <text x="799" y="369" text-anchor="middle" font-size="13" font-weight="800" fill="#111311">Amazon S3</text>
  <text x="799" y="386" text-anchor="middle" font-size="10" font-family="IBM Plex Mono, Consolas, monospace" fill="#3D4239">athena-results/</text>
  <text x="799" y="401" text-anchor="middle" font-size="10" fill="#5B6156">query output CSVs</text>

  <!-- Arrow 6 -->
  <line x1="799" y1="254" x2="799" y2="288" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="807" y="264" width="64" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="839" y="276.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">6 results</text>

  <!-- Step 7: AI Verification -->
  <rect x="944" y="122" width="192" height="122" rx="12" fill="#111311" stroke="#111311" stroke-width="1.4"/>
  <rect x="958" y="136" width="96" height="19" rx="9.5" fill="#252922"/>
  <text x="1006" y="149" text-anchor="middle" font-size="9.5" font-weight="700" fill="#CEFA4D">AI AUDIT · Q4</text>
  <text x="958" y="176" font-size="13" font-weight="800" fill="#FFFFFF">Google Gemini</text>
  <text x="958" y="195" font-size="10.5" fill="#C8CEC2">Via Antigravity agent</text>
  <text x="958" y="210" font-size="10.5" fill="#C8CEC2">Drafts insights · numeric</text>
  <text x="958" y="225" font-size="10.5" fill="#C8CEC2">claim verified by Query 4</text>

  <!-- Arrow 7 -->
  <path d="M 892 355 L 922 355 L 922 183 L 938 183" fill="none" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="886" y="264" width="74" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="923" y="276.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">7 result CSV</text>

  <!-- Step 8: Deliverables -->
  <rect x="944" y="294" width="192" height="122" rx="12" fill="#CEFA4D" stroke="#111311" stroke-width="1.4"/>
  <rect x="958" y="308" width="110" height="19" rx="9.5" fill="#111311"/>
  <text x="1013" y="321" text-anchor="middle" font-size="9.5" font-weight="700" fill="#CEFA4D">DELIVERABLES</text>
  <text x="958" y="348" font-size="13" font-weight="800" fill="#111311">Decision Outputs</text>
  <text x="958" y="367" font-size="10.5" fill="#1E211C">1-page Business Case PDF</text>
  <text x="958" y="382" font-size="10.5" fill="#1E211C">+ Interactive GitHub Pages</text>
  <text x="958" y="397" font-size="10.5" fill="#1E211C">Analytics Workbench</text>

  <!-- Arrow 8 -->
  <line x1="1040" y1="244" x2="1040" y2="288" stroke="#111311" stroke-width="2" marker-end="url(#arr)"/>
  <rect x="1048" y="257" width="96" height="18" rx="9" fill="#FFFFFF" stroke="#D5DACD"/>
  <text x="1096" y="269.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="#111311">8 verified figures</text>
</svg>"""
    p = ASSETS / "architecture.svg"
    p.write_text(svg, encoding="utf-8")
    return p


def hero_svg(q1: pd.DataFrame) -> str:
    vals = list(q1.intl_share_pct)
    yrs = [y[2:4] for y in q1.fiscal_year]
    W, H, pad_l, pad_r, pad_t, pad_b = 260, 108, 6, 6, 16, 16
    n = len(vals); step = (W - pad_l - pad_r) / n; bw = step * 0.56; mx = 54.0
    parts = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for gv in (20, 40):
        gy = pad_t + (1 - gv / mx) * (H - pad_t - pad_b)
        parts.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="#2A2E27" stroke-dasharray="2,3" stroke-width="0.8"/>')
    pts = []
    for i, (v, yr) in enumerate(zip(vals, yrs)):
        cx = pad_l + i * step + step / 2
        bh = max(4.0, (v / mx) * (H - pad_t - pad_b))
        by = H - pad_b - bh
        fill = "#CEFA4D" if i >= n - 2 else ("#84A82B" if i >= n - 5 else "#343930")
        parts.append(f'<rect x="{cx - bw/2:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3.5" fill="{fill}"/>')
        pts.append((cx, by - 4))
        if i in (0, 4, 8, n - 1):
            parts.append(f'<text x="{cx:.1f}" y="{H - 3}" text-anchor="middle" font-size="6.8" font-family="IBM Plex Mono,Consolas,monospace" fill="#8C9286">\'{yr}</text>')
    d = " ".join((f"M{x:.1f},{y:.1f}" if i == 0 else f"L{x:.1f},{y:.1f}") for i, (x, y) in enumerate(pts))
    parts.append(f'<path d="{d}" fill="none" stroke="#CEFA4D" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    for i, (x, y) in enumerate(pts):
        if i in (0, n - 1):
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#111311" stroke="#CEFA4D" stroke-width="1.6"/>')
    parts.append(f'<text x="{pts[0][0] + 2:.1f}" y="{pts[0][1] - 5:.1f}" text-anchor="start" font-size="7.2" font-weight="700" font-family="IBM Plex Mono,Consolas,monospace" fill="#C7CCC2">{vals[0]:.1f}%</text>')
    parts.append(f'<text x="{pts[-1][0]:.1f}" y="{pts[-1][1] - 5:.1f}" text-anchor="end" font-size="7.6" font-weight="700" font-family="IBM Plex Mono,Consolas,monospace" fill="#CEFA4D">{vals[-1]:.1f}%</text>')
    parts.append("</svg>")
    return "".join(parts)


def sector_svg(q2: pd.DataFrame) -> str:
    df = q2.sort_values("change_pct", ascending=True).reset_index(drop=True)
    W, H, pad_l, pad_r, pad_t, pad_b = 310, 74, 4, 4, 10, 14
    n = len(df); step = (W - pad_l - pad_r) / n; bw = step * 0.66; mn, mx = -34.0, 38.0
    y0 = pad_t + (mx / (mx - mn)) * (H - pad_t - pad_b)
    parts = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<line x1="{pad_l}" x2="{W-pad_r}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="#111311" stroke-width="0.9"/>')
    for i, row in df.iterrows():
        v = float(row.change_pct)
        cx = pad_l + i * step + step / 2
        yv = pad_t + ((mx - v) / (mx - mn)) * (H - pad_t - pad_b)
        top, h = min(y0, yv), max(2.0, abs(yv - y0))
        is_sh = row.college_name == "Sheridan College"
        fill = "#111311" if is_sh else ("#A3D918" if v > 0 else "#C8CCC2")
        parts.append(f'<rect x="{cx - bw/2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="2" fill="{fill}"/>')
        if is_sh:
            parts.append(f'<circle cx="{cx:.1f}" cy="{top - 3.5:.1f}" r="2.5" fill="#CEFA4D" stroke="#111311" stroke-width="1"/>')
            parts.append(f'<text x="{cx - 3:.1f}" y="{top - 7:.1f}" text-anchor="end" font-size="6.8" font-weight="800" font-family="IBM Plex Mono,Consolas,monospace" fill="#111311">Sheridan +{v:.1f}%</text>')
    parts.append(f'<text x="{pad_l}" y="{H - 2}" font-size="6.4" font-family="IBM Plex Mono,Consolas,monospace" fill="#666B60">19 colleges down (to -31.3%)</text>')
    parts.append(f'<text x="{W - pad_r}" y="{H - 2}" text-anchor="end" font-size="6.4" font-family="IBM Plex Mono,Consolas,monospace" fill="#111311" font-weight="700">5 up (incl. Sheridan)</text>')
    parts.append("</svg>")
    return "".join(parts)


def table(df: pd.DataFrame, hl: str = "Sheridan College", maxrows: int = 30) -> str:
    def f(v):
        return f"{v:,.1f}" if isinstance(v, float) and not v.is_integer() else (f"{int(v):,}" if isinstance(v, (int, float)) else html.escape(str(v)))
    head = "".join(f"<th>{html.escape(c)}</th>" for c in df.columns)
    body = ""
    for _, r in df.head(maxrows).iterrows():
        body += ("<tr class='hl'>" if hl in list(r.values) else "<tr>") + "".join(f"<td>{f(v)}</td>" for v in r.values) + "</tr>"
    return f"<table class='res'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def shot(n: int, style: str = "") -> str:
    for ext in ("png", "jpg", "jpeg"):
        p = ROOT / "screenshots" / f"query{n}.{ext}"
        if p.exists():
            st = f" style='{style}'" if style else ""
            return f"<img class='shot'{st} src='{b64(p)}'>"
    return f"<div class='missing'>Missing screenshots/query{n}.png</div>"


def report(qs, r, dia) -> str:
    q1, q2, q3, q4 = r[1], r[2], r[3], r[4]
    sh = q1.set_index("fiscal_year")
    q2i = q2.set_index("college_name")
    s2 = q2i.loc["Sheridan College"]
    s3 = q3.set_index("college_name").loc["Sheridan College"]
    losers = int((q2.change < 0).sum()); n = len(q2)
    dom_a, dom_z = sh.loc["2012-2013", "domestic"], sh.loc["2024-2025", "domestic"]
    dom_prev = sh.loc["2023-2024", "domestic"]
    intl_z = sh.loc["2024-2025", "international"]
    forecast_loss = round(intl_z * 0.10)
    rows = int(r[0].row_count.iloc[0])
    css = (ROOT / "assets" / "report.css").read_text(encoding="utf-8")

    conestoga = float(q2i.loc["Conestoga College", "change_pct"])
    seneca = float(q2i.loc["Seneca College", "change_pct"])
    niagara = float(q2i.loc["Niagara College", "change_pct"])
    radar_items = [
        ("Sheridan College", s2.change_pct, 26, "lime", f"+{s2.change_pct:.1f}%"),
        ("Seneca College", seneca, abs(seneca) / 35 * 100, "mid", f"{seneca:.1f}%"),
        ("Conestoga College", conestoga, abs(conestoga) / 35 * 100, "", f"{conestoga:.1f}%"),
        ("Niagara (steepest drop)", niagara, abs(niagara) / 35 * 100, "", f"{niagara:.1f}%"),
    ]
    radar_html = "".join(
        f"<div class='rrow'><span class='rlabel'>{lbl}</span>"
        f"<div class='rtrack'><div class='rfill {cls}' style='width:{min(100, pct):.0f}%'></div></div>"
        f"<span class='rbadge {'lime' if cls == 'lime' else ''}'>{val}</span></div>"
        for lbl, _, pct, cls, val in radar_items
    )

    page1 = f"""
<section class="page one">
  <div class="topbar">
    <div class="brand">
      <div class="brand-mark"><svg width="15" height="15" viewBox="0 0 24 24" fill="none"><path d="M3 14h4l3-7 4 12 3-5h4" stroke="#CEFA4D" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
      <div><div class="brand-name">Sheridan Enrolment Analytics</div><div class="brand-sub">INFO50954 · Business Case · Amazon S3 → Glue Data Catalog → Athena</div></div>
    </div>
    <div class="meta-pills">
      <span class="pill">{CFG['student']} · {CFG['student_id']}</span>
      <span class="pill dark">PDAVN · Dec 2026</span>
    </div>
  </div>

  <div class="bento-top">
    <div class="hero-card">
      <h1>Sheridan's enrolment rests on international students. Rebalance before the cap catches up.</h1>
      <div class="hero-chips">
        <span class="hchip on">Query 1 · 13-yr trend</span>
        <span class="hchip">Query 2 · {losers}/{n} colleges down</span>
        <span class="hchip">Query 3 · Rank #{int(s3.share_rank)} of {n}</span>
      </div>
      <div class="hero-well">
        <div>
          <div class="hero-big">{sh.loc['2024-2025','intl_share_pct']:.1f}%</div>
          <div class="hero-substats">
            <div><div class="sv">{intl_z:,.0f}</div><div class="sl">intl fall FT</div></div>
            <div><div class="sv">−{dom_a-dom_z:,.0f}</div><div class="sl">dom vs 12-13</div></div>
          </div>
          <div class="hero-cap">Up from {sh.loc['2012-2013','intl_share_pct']:.1f}% in 2012-13 · {intl_z:,.0f} of {intl_z+dom_z:,.0f} total FT students (Query 1)</div>
        </div>
        <div class="hero-chart-box">
          <span class="hero-chart-tag">Q1 · Sheridan intl share 2012–25</span>
          {hero_svg(q1)}
        </div>
      </div>
    </div>

    <div class="action-card">
      <div class="action-inner">
        <div class="action-head">
          <div class="action-ico"><svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M12 19V5m0 0l-6 6m6-6l6 6" stroke="#CEFA4D" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
          <h2>Recommended action</h2>
        </div>
        <p><b>Shift part of the 2026-27 international recruitment budget</b> into domestic recruitment and first-year retention, capping international share at or below <b>{sh.loc['2024-2025','intl_share_pct']:.1f}%</b>.</p>
        <p>Grounded in <b>Key insight 2</b>: {losers} of {n} Ontario colleges already lost international students under the federal cap, so Sheridan's 2024-25 gain is unlikely to hold. Domestic growth has begun (<b>+{dom_z-dom_prev:,.0f}</b> in 2024-25, Query 1).</p>
        <div class="action-pills">
          <span class="apill">Target ≤ 47.1%</span>
          <span class="apill">Reallocate budget</span>
          <span class="apill">Insight 2</span>
        </div>
        <div class="fc-box"><span class="fc-tag">Forecast, not measured</span>A 10% international drop would cost <b>~{forecast_loss:,}</b> full-time students — nearly 3× last year's domestic gain.</div>
      </div>
    </div>
  </div>

  <div class="bento-mid">
    <div class="card">
      <div class="card-head"><h2>Key insights</h2><span class="card-tag">MEASURED IN ATHENA</span></div>
      <div class="ins-list">
        <div class="ins-item">
          <div class="ins-top"><span class="ins-stat">{sh.loc['2012-2013','intl_share_pct']:.1f}% → {sh.loc['2024-2025','intl_share_pct']:.1f}% intl share</span><span class="qbadge">Query 1</span></div>
          <p><b>Nearly half of Sheridan's full-time students are now international.</b> International share climbed from {sh.loc['2012-2013','intl_share_pct']:.1f}% in 2012-13 to {sh.loc['2024-2025','intl_share_pct']:.1f}% in 2024-25 ({intl_z:,.0f} of {intl_z+dom_z:,.0f} students), while domestic headcount fell from {dom_a:,.0f} to {dom_z:,.0f} (−{dom_a-dom_z:,.0f}).</p>
        </div>
        <div class="ins-item">
          <div class="ins-top"><span class="ins-stat">+{s2.change_pct:.1f}% vs {losers} of {n} down</span><span class="qbadge">Queries 2 &amp; 3</span></div>
          <p><b>Sheridan grew against the provincial cap shock.</b> In 2024-25 (first fall under the federal study-permit cap), {losers} of {n} colleges lost international students — including Conestoga ({conestoga:.1f}%) and Seneca ({seneca:.1f}%). Sheridan gained {s2.change:+,.0f} ({s2.change_pct:+.1f}%) and ranks <b>#{int(s3.share_rank)} of {n}</b> on international share ({s3.intl_share_pct:.1f}%).</p>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head"><h2>Cap shock radar · 2024-25</h2><span class="card-tag">QUERY 2 · ALL 24 COLLEGES</span></div>
      <div class="radar-rows">{radar_html}</div>
      <div class="radar-foot">{sector_svg(q2)}</div>
    </div>
  </div>

  <div class="bento-bot">
    <div class="card">
      <div class="card-head"><h2>Business question</h2><span class="card-tag">MANAGER &amp; DECISION</span></div>
      <p class="kv-mini"><b>Manager:</b> Vice-President, Enrolment Management, Sheridan College.<br><b>Decision:</b> How to split the 2026-27 recruitment budget and first-year seat targets between international and domestic students.</p>
      <div class="bq-quote">“Should Sheridan's Vice-President, Enrolment Management move part of the 2026-27 recruitment budget from international to domestic students, given how much of Sheridan's full-time enrolment now depends on international students?”</div>
    </div>

    <div class="card">
      <div class="card-head"><h2>Data source &amp; governance</h2><span class="card-tag">OPEN GOV · ZERO PII</span></div>
      <div class="data-pills">
        <span class="dpill">{rows} rows (Athena)</span>
        <span class="dpill">{n} colleges</span>
        <span class="dpill">2012-13 → 2024-25</span>
        <span class="dpill">DL {CFG['download_date']}</span>
      </div>
      <p class="kv-mini"><b>College Enrolment (headcount) 2024-25</b>, Ontario Ministry of Colleges and Universities, Ontario Data Catalogue (<span class="url">{CFG['source_url']}</span>), Open Government Licence – Ontario. “Status” sheet (full-time fall headcount, domestic &amp; international) saved as one 28 KB CSV. Counts only, no personal information; three suppressed cells (“*”, &lt;10) left blank.</p>
    </div>
  </div>

  <div class="p1-foot">
    <span>Figures measured in Amazon Athena on Ontario Data Catalogue data (s3://{CFG['bucket']}/bonus/).</span>
    <span>Appendices A–E follow and do not count toward page 1.</span>
  </div>
</section>"""

    qhtml = ""
    for k in (1, 2, 3):
        qhtml += f"""<div class="q"><h3>Query {k} · {html.escape(qs[k]['title'])}</h3><pre>{html.escape(qs[k]['sql'])}</pre>{shot(k)}
        <details open><summary>Result (same figures as the screenshot)</summary>{table(r[k])}</details></div>"""
    top = q4.iloc[0]
    appendix = f"""
<section class="page">
  <div class="ah-bar"><h1>Appendix A · Architecture diagram</h1><span class="atag">OFFICIAL AWS ICONS · S3 · GLUE · ATHENA · IAM</span></div>
  <div class="app-card">
    <img class="dia" src="{b64(dia)}">
    <p class="note">Data source → Python (outside AWS) → Amazon S3 → Amazon Athena (<code>CREATE EXTERNAL TABLE</code> registers schema in AWS Glue Data Catalog, <code>info50954_glue.bonus</code>) → Amazon Athena (Queries 0–4) → Athena results in Amazon S3 → AI verification and outputs. Official full-color AWS Architecture Icons; AWS IAM (Learner Lab role) governs access. No Amazon Redshift cluster was used.</p>
  </div>
  <div class="app-card">
    <h3>Check query · rows loaded (Query 0)</h3>
    <pre>{html.escape(qs[0]['sql'])}</pre>
    {shot(0, "width:82%;margin:3px auto 5px")}
    {table(r[0])}
  </div>
</section>

<section class="page">
  <div class="ah-bar"><h1>Appendix B · Queries and Athena screenshots</h1><span class="atag">QUERIES 1–3 · DATA SCANNED 27.70 KB</span></div>
  {qhtml}
</section>

<section class="page">
  <div class="ah-bar"><h1>Appendix C · AI claim verification</h1><span class="atag">QUERY 4 · VERIFIED IN ATHENA</span></div>
  <table class="kv">
    <tr><th>AI tool</th><td>Google Gemini (Flash model), used through the Antigravity agent. I gave it the results of Query 1 and Query 2 and asked for five insights for the VP, Enrolment Management.</td></tr>
    <tr><th>Claim, in the tool's words</th><td>“While 19 of 24 Ontario colleges lost international students in 2024-25, Sheridan posted the province's largest absolute gain (+676; +6.2%)”</td></tr>
    <tr><th>Query that settles it</th><td><b>Query 4 · {html.escape(qs[4]['title'])}</b><pre>{html.escape(qs[4]['sql'])}</pre>{shot(4)}{table(q4)}</td></tr>
    <tr><th>Result</th><td>{top.college_name} has the largest absolute gain, <b>{top.intl_change:+,.0f}</b>, ahead of {q4.iloc[1].college_name} ({q4.iloc[1].intl_change:+,.0f}). Query 2 confirms the +6.2% figure and that {losers} of {n} colleges declined. Note: +6.2% is the largest <i>absolute</i> gain but only the third-largest <i>percentage</i> gain, after Collège Boréal (+35.7%) and Durham (+7.6%).</td></tr>
    <tr><th>Verdict</th><td><span class="verdict">CONFIRMED</span></td></tr>
  </table>
  <p class="note">I also checked the tool's other four numeric claims against Queries 1 and 2: the 411% rise since 2012-13, 3rd-largest international headcount, the 3,743 → 679 gap with Seneca, and +75.2% in 2023-24. All four match.</p>
</section>

<section class="page">
  <div class="ah-bar"><h1>Appendix D · AI-use note</h1><span class="atag">ACADEMIC INTEGRITY DISCLOSURE</span></div>
  <div class="app-card">
    <p class="note" style="margin:0">I used <b>Antigravity</b>, an AI coding agent, to find the Ontario dataset, convert the XLSX sheet to CSV with Python, write the Athena SQL, check every query locally before running it in Athena, design the PDF layout, architecture diagram and interactive analytics web app, and draft the text. I used <b>Google Gemini</b> for the insights checked in Appendix C. I chose the business, the manager and the decision. I ran the S3 upload, <code>CREATE EXTERNAL TABLE</code> statement and all Athena queries (Queries 0–4) in my own AWS Academy Learner Lab account and took every screenshot myself. Changes I made: I rejected the AI's framing of “sector-leading” growth, because Sheridan is third by percentage; I labelled the 10% scenario and tuition-weighting multiplier as Forecast; and I removed a sector-wide total that none of my queries measured. No other person did any part of this work.</p>
  </div>
  <div class="ah-bar" style="margin-top:14px"><h1>Appendix E · Next steps &amp; interactive web workbench</h1><span class="atag">GITHUB PAGES · ONE PIPELINE</span></div>
  <div class="app-card">
    <p class="note" style="margin:0">This case applies the “program view” idea at college level: the same governed data that serves students can also tell leaders how enrolment is moving at each stage. Next steps on the same S3 → Glue Data Catalog → Athena pipeline: add the “Program” sheet (47,239 rows) to find which Sheridan programs carry the most international enrolment; connect Amazon QuickSight for a refreshed dashboard; and partition by <code>fiscal_year</code> once yearly files arrive. <b>Live interactive workbench:</b> <a href="https://probotisop.github.io/sheridan-enrolment-analytics/">https://probotisop.github.io/sheridan-enrolment-analytics/</a> (24-college quadrant scatter, 13-year peer comparator, tuition-weighted budget simulator, 624-row data explorer, and redacted AWS proof) · <b>GitHub repo:</b> <a href="https://github.com/ProbotisOP/sheridan-enrolment-analytics">github.com/ProbotisOP/sheridan-enrolment-analytics</a>.</p>
  </div>
</section>"""
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{CFG['student']} – Bonus Business Case</title><style>{css}</style></head><body>{page1}{appendix}</body></html>"


def build_site(qs: dict, r: dict) -> str:
    raw_df = pd.read_csv(CSV)
    raw_records = [
        {
            "college_name": str(row.college_name),
            "fiscal_year": str(row.fiscal_year),
            "student_origin": str(row.student_origin),
            "headcount_ft_fall": None if pd.isna(row.headcount_ft_fall) else int(row.headcount_ft_fall),
        }
        for row in raw_df.itertuples(index=False)
    ]
    data = {
        "cfg": CFG,
        "raw": raw_records,
        "q0": r[0].to_dict("records"),
        "q1": r[1].to_dict("records"),
        "q2": r[2].to_dict("records"),
        "q3": r[3].to_dict("records"),
        "q4": r[4].to_dict("records"),
        "sql": {str(k): {"title": qs[k]["title"], "sql": qs[k]["sql"]} for k in (0, 1, 2, 3, 4)},
    }
    tpl = (ROOT / "assets" / "app_template.html").read_text(encoding="utf-8")
    return tpl.replace("/*DATA*/", json.dumps(data, allow_nan=False))


def main():
    qs = queries(); r = run(qs)
    dia = architecture_svg()
    pub_shots = redact_public_screenshots()
    (ROOT / "report.html").write_text(report(qs, r, dia), encoding="utf-8")
    (ROOT / "index.html").write_text(build_site(qs, r), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto((ROOT / "report.html").resolve().as_uri()); pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        h = pg.evaluate("document.querySelector('.one').scrollHeight")
        ch = pg.evaluate("document.querySelector('.one').clientHeight")
        pg.pdf(path=str(ROOT / CFG["out_pdf"]), format="Letter", print_background=True,
               margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"})
        b.close()
    missing = [n for n in (1, 2, 3, 4) if not any((ROOT / "screenshots" / f"query{n}.{e}").exists() for e in ("png", "jpg", "jpeg"))]
    print(f"page-1 scrollHeight={h} clientHeight={ch} (overflow={max(0, h-ch)}px)")
    print(f"built {CFG['out_pdf']} + index.html + {dia.name}; redacted public shots: {len(pub_shots)}; missing: {missing or 'none'}")


if __name__ == "__main__":
    main()
