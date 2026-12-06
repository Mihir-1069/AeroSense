"""Publication-ready IEEE Two-Column Conference/Journal Research Paper builder (PDF + Markdown)."""
from __future__ import annotations

import html
from pathlib import Path
from typing import List

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    Image,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from src.config import settings
from src.reporting.academic_references import get_ieee_references

# A4 = 21.0 x 29.7 cm; margins = 1.5 cm left/right, 1.6 cm top/bottom; gutter = 0.6 cm
PAGE_W, PAGE_H = A4
MARGIN_X = 1.5 * cm
MARGIN_TOP = 1.6 * cm
MARGIN_BOT = 1.5 * cm
GUTTER = 0.6 * cm
FULL_W = PAGE_W - 2 * MARGIN_X          # 18.0 cm
COL_W = (FULL_W - GUTTER) / 2.0         # 8.7 cm per IEEE column


def _ieee_styles() -> dict[str, ParagraphStyle]:
    return {
        "Title": ParagraphStyle(
            "IEEETitle", fontName="Times-Bold", fontSize=17.5, leading=21.5,
            alignment=TA_CENTER, textColor=colors.black, spaceAfter=8,
        ),
        "AuthName": ParagraphStyle(
            "IEEEAuthName", fontName="Times-Roman", fontSize=10.0, leading=12.5,
            alignment=TA_CENTER, textColor=colors.black,
        ),
        "AuthAffil": ParagraphStyle(
            "IEEEAuthAffil", fontName="Times-Italic", fontSize=8.4, leading=11.0,
            alignment=TA_CENTER, textColor=colors.HexColor("#1E293B"),
        ),
        "AuthMail": ParagraphStyle(
            "IEEEAuthMail", fontName="Times-Roman", fontSize=8.0, leading=10.5,
            alignment=TA_CENTER, textColor=colors.HexColor("#0369A1"),
        ),
        "Abstract": ParagraphStyle(
            "IEEEAbstract", fontName="Times-Roman", fontSize=9.0, leading=11.8,
            alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=4,
        ),
        "Keywords": ParagraphStyle(
            "IEEEKeywords", fontName="Times-Roman", fontSize=8.8, leading=11.5,
            alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=6,
        ),
        "H1": ParagraphStyle(
            "IEEEH1", fontName="Times-Bold", fontSize=10.0, leading=13.0,
            alignment=TA_CENTER, textColor=colors.black,
            spaceBefore=9, spaceAfter=4, keepWithNext=True,
        ),
        "H2": ParagraphStyle(
            "IEEEH2", fontName="Times-Italic", fontSize=9.5, leading=12.2,
            alignment=TA_LEFT, textColor=colors.black,
            spaceBefore=6, spaceAfter=2.5, keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "IEEEBody", fontName="Times-Roman", fontSize=9.5, leading=12.2,
            alignment=TA_JUSTIFY, textColor=colors.black,
            firstLineIndent=11, spaceAfter=3.5,
        ),
        "BodyNoIndent": ParagraphStyle(
            "IEEEBodyNoIndent", fontName="Times-Roman", fontSize=9.5, leading=12.2,
            alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=3.5,
        ),
        "Formula": ParagraphStyle(
            "IEEEFormula", fontName="Times-Italic", fontSize=8.8, leading=12.0,
            alignment=TA_CENTER, textColor=colors.black,
            spaceBefore=3, spaceAfter=4,
        ),
        "Caption": ParagraphStyle(
            "IEEECaption", fontName="Times-Roman", fontSize=8.0, leading=10.5,
            alignment=TA_JUSTIFY, textColor=colors.black, spaceBefore=2, spaceAfter=6,
        ),
        "TblLabel": ParagraphStyle(
            "IEEETblLabel", fontName="Times-Roman", fontSize=8.0, leading=10.5,
            alignment=TA_CENTER, textColor=colors.black,
            spaceBefore=6, spaceAfter=2, keepWithNext=True,
        ),
        "Ref": ParagraphStyle(
            "IEEERef", fontName="Times-Roman", fontSize=8.0, leading=10.5,
            alignment=TA_JUSTIFY, textColor=colors.black,
            leftIndent=16, firstLineIndent=-16, spaceAfter=2.0,
        ),
    }


def _ieee_table(
    data: List[List[str]],
    col_widths: List[float],
    right_align_cols: set[int] | None = None,
    font_pt: float = 7.2,
) -> Table:
    right_cols = right_align_cols or set()
    h_st = ParagraphStyle("ITH", fontName="Times-Bold", fontSize=font_pt, leading=font_pt + 2.0, alignment=TA_CENTER, textColor=colors.black)
    c_l = ParagraphStyle("ITL", fontName="Times-Roman", fontSize=font_pt, leading=font_pt + 2.0, alignment=TA_LEFT, textColor=colors.black)
    c_r = ParagraphStyle("ITR", fontName="Times-Roman", fontSize=font_pt, leading=font_pt + 2.0, alignment=TA_RIGHT, textColor=colors.black)
    c_b = ParagraphStyle("ITB", fontName="Times-Bold", fontSize=font_pt, leading=font_pt + 2.0, alignment=TA_RIGHT, textColor=colors.black)

    rows = []
    for r_i, row in enumerate(data):
        if r_i == 0:
            rows.append([Paragraph(html.escape(str(c)), h_st) for c in row])
        else:
            row_cells = []
            for c_i, cell in enumerate(row):
                s = str(cell)
                if r_i == 1 and c_i in right_cols:
                    st = c_b
                elif c_i in right_cols:
                    st = c_r
                else:
                    st = c_l
                row_cells.append(Paragraph(html.escape(s), st))
            rows.append(row_cells)

    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
    ]))
    return t


def _add_col_figure(el: list, fig_dir: Path, fig_name: str, caption: str, styles: dict, width_cm: float = 8.5) -> None:
    p = fig_dir / fig_name
    if not p.exists():
        return
    with PILImage.open(p) as im:
        w, h = im.size
    aspect = h / float(w)
    w_pts = min(width_cm * cm, COL_W - 0.1 * cm)
    h_pts = min(w_pts * aspect, 8.2 * cm)
    if h_pts < w_pts * aspect:
        w_pts = h_pts / aspect
    img = Image(str(p), width=w_pts, height=h_pts)
    img.hAlign = "CENTER"
    el.append(Spacer(1, 3))
    el.append(img)
    el.append(Paragraph(html.escape(caption), styles["Caption"]))


def _ieee_page_canvas(canvas, doc) -> None:
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Times-Italic", 8.0)
        canvas.setFillColor(colors.HexColor("#475569"))
        canvas.drawString(MARGIN_X, PAGE_H - 1.05 * cm, "SAINI ET AL.: AEROSENSE AI — AIR POLLUTION PATTERN ANALYSIS AND AQI FORECASTING")
        canvas.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 1.05 * cm, f"{doc.page}")
    else:
        canvas.setFont("Times-Roman", 8.0)
        canvas.setFillColor(colors.HexColor("#475569"))
        canvas.drawCentredString(PAGE_W / 2.0, 0.95 * cm, "Quantum School of Technology, Quantum University, Roorkee — B.Tech CSE-DS Research Manuscript (2026)")
    canvas.restoreState()


def _author_cell(name: str, line1: str, line2: str, email: str, styles: dict) -> Paragraph:
    txt = (
        f"<b>{html.escape(name)}</b><br/>"
        f"<i>{html.escape(line1)}</i><br/>"
        f"<i>{html.escape(line2)}</i><br/>"
        f"{html.escape(email)}"
    )
    return Paragraph(txt, styles["AuthAffil"])


def build_qu_research_paper(team_members: list, meta: dict) -> tuple[Path, Path]:
    """Build publication-ready IEEE two-column research paper PDF and Markdown companion."""
    styles = _ieee_styles()
    pdf_path = settings.REPORTS_DIR / "AeroSense_Research_Paper.pdf"
    md_path = settings.REPORTS_DIR / "AeroSense_Research_Paper.md"
    fig_dir = settings.REPORTS_DIR / "figures"
    ieee_refs = get_ieee_references()

    # Frame geometry for IEEE two-column layout
    header_h = 6.6 * cm
    p1_col_h = PAGE_H - MARGIN_TOP - MARGIN_BOT - header_h - 0.3 * cm
    p1_header_frame = Frame(
        MARGIN_X, PAGE_H - MARGIN_TOP - header_h, FULL_W, header_h,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_header",
    )
    p1_left = Frame(
        MARGIN_X, MARGIN_BOT, COL_W, p1_col_h,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_left",
    )
    p1_right = Frame(
        MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, p1_col_h,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_right",
    )

    col_h = PAGE_H - MARGIN_TOP - MARGIN_BOT
    p2_left = Frame(
        MARGIN_X, MARGIN_BOT, COL_W, col_h,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p2_left",
    )
    p2_right = Frame(
        MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, col_h,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p2_right",
    )

    doc = BaseDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOT,
    )
    doc.addPageTemplates([
        PageTemplate(id="FirstPage", frames=[p1_header_frame, p1_left, p1_right], onPage=_ieee_page_canvas),
        PageTemplate(id="TwoCol", frames=[p2_left, p2_right], onPage=_ieee_page_canvas),
    ])

    el: list = []

    # Full-width IEEE Title + 4-Author Grid (Page 1 Top Frame)
    el.append(Paragraph(
        "AeroSense AI: Leakage-Free Machine Learning, Deep Sequence Modeling, and Explainable Air Pollution Pattern Analysis and AQI Forecasting",
        styles["Title"],
    ))
    authors_grid = Table(
        [
            [
                _author_cell(
                    "Aryan Saini",
                    "Dept. of CSE (Data Science), Quantum School of Technology",
                    "Quantum University, Roorkee, India",
                    "aaryanhitek277@gmail.com",
                    styles,
                ),
                _author_cell(
                    "Kawalpreet Kaur",
                    "Dept. of CSE (Data Science), Quantum School of Technology",
                    "Quantum University, Roorkee, India",
                    "kirtisadana2005@gmail.com",
                    styles,
                ),
            ],
            [
                _author_cell(
                    "Mihir Kumar",
                    "Dept. of CSE (Data Science), Quantum School of Technology",
                    "Quantum University, Roorkee, India",
                    "mihirk240768singh@gmail.com",
                    styles,
                ),
                _author_cell(
                    "Abhishek Kumar",
                    "Assistant Professor, Department of Computer Science & Engineering",
                    "Quantum School of Technology, Quantum University, Roorkee, India",
                    "abhishekkumar.cse@quantumeducation.in",
                    styles,
                ),
            ],
        ],
        colWidths=[FULL_W / 2.0, FULL_W / 2.0],
    )
    authors_grid.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    el.append(authors_grid)
    el.append(NextPageTemplate("TwoCol"))
    el.append(FrameBreak())

    # Column 1 Start: Abstract & Index Terms
    el.append(Paragraph(
        "<b><i>Abstract</i>—Rapid urbanization and winter boundary-layer temperature inversions across South Asia generate acute fine "
        "particulate matter (PM<sub>2.5</sub>) episodes requiring accurate short-term forecasting and transparent Air Quality Index (AQI) "
        "analytics. Yet applied air quality studies frequently suffer from temporal data leakage introduced by randomized cross-validation "
        "and omit partial-sensor disclosures when computing regulatory indices. This paper presents AeroSense AI, a modular environmental "
        "analytics and forecasting platform coupling authenticated OpenAQ API v3 telemetry, physical bounds validation, Tukey IQR outlier "
        "filtering, bounded 6-hour temporal interpolation, dual Indian CPCB (2014) and US EPA (2018) AQI calculators, 34 leakage-free "
        "engineered features, and strict chronological (70/15/15) benchmarking across 3 naive baselines, 6 tabular ML regressors, and 4 "
        "PyTorch deep sequence architectures (LSTM, GRU, Dilated Causal TCN, and Encoder-only Transformer). Live 30-day Indian telemetry "
        "across Delhi R K Puram, Lucknow Talkatora, and Hyderabad Zoo Park (2,157 hourly observations) reveals WHO 24-hour exceedance "
        "rates of 92.2%–98.6%. On controlled 90-day evaluation (<i>n</i> = 2,161), Linear Regression (9.449 &mu;g/m<sup>3</sup> MAE, "
        "<i>R</i><sup>2</sup> = 0.906) and PyTorch Transformer (9.580 &mu;g/m<sup>3</sup> MAE, <i>R</i><sup>2</sup> = 0.903) outperform "
        "Seasonal Naive (30.966 &mu;g/m<sup>3</sup> MAE). On live Delhi R K Puram surges reaching 501.00 &mu;g/m<sup>3</sup> (<i>n</i> = 639), "
        "Linear Regression achieves 23.803 &mu;g/m<sup>3</sup> MAE (<i>R</i><sup>2</sup> = 0.854; 57.1% improvement), demonstrating why "
        "unbounded linear slopes outperform bounded decision-tree ensembles under non-stationary smog spikes. TreeSHAP confirms lag<sub>1</sub> "
        "(26.91 &mu;g/m<sup>3</sup>) and diurnal harmonics govern short-term variance, verified by 46 passing automated tests.</b>",
        styles["Abstract"],
    ))
    el.append(Paragraph(
        "<b><i>Index Terms</i>—Air Quality Index (AQI), Chronological Validation, Deep Sequence Modeling, Explainable AI (SHAP), "
        "OpenAQ API v3, PM<sub>2.5</sub> Forecasting, Transformer.</b>",
        styles["Keywords"],
    ))

    # I. INTRODUCTION
    el.append(Paragraph("I. INTRODUCTION", styles["H1"]))
    el.append(Paragraph(
        "Ambient fine particulate matter (PM<sub>2.5</sub>, aerodynamic diameter &le; 2.5 &mu;m) penetrates beyond upper respiratory "
        "defenses into pulmonary alveoli and systemic vascular circulation, elevating ischemic heart disease, stroke, COPD, and pediatric "
        "respiratory morbidity [1], [8], [23]. Across northern India and the Indo-Gangetic Plain (IGP), winter radiative cooling compresses "
        "nocturnal planetary boundary layers (PBL) below 150 m, trapping vehicular exhaust, industrial aerosols, and biomass smoke to produce "
        "acute haze episodes breaching both World Health Organization (WHO 2021) 24-hour guidelines (15 &mu;g/m<sup>3</sup>) and Indian "
        "National Ambient Air Quality Standards (60 &mu;g/m<sup>3</sup>) [11], [21].",
        styles["Body"],
    ))
    el.append(Paragraph(
        "Although OpenAQ API v3 aggregates regulatory ground monitors globally [18], transforming raw telemetry into reliable forecasting "
        "remains hindered by four gaps: (1) broken v1/v2 scripts, (2) unbounded multi-day interpolation fabricating diurnal cycles, "
        "(3) temporal look-ahead leakage from shuffled k-fold cross-validation [3], and (4) silent partial-panel AQI reporting. AeroSense AI "
        "resolves all four gaps in an extensible Python and Streamlit platform verified by 46 automated tests.",
        styles["Body"],
    ))

    # II. RELATED WORK AND RESEARCH GAPS
    el.append(Paragraph("II. RELATED WORK AND RESEARCH GAPS", styles["H1"]))
    el.append(Paragraph(
        "Classical forecasting relies on ARIMA [4] and L2-regularized Ridge regression [13], whereas modern tabular benchmarks favor "
        "Random Forests [5], Extra Trees [10], Gradient Boosting [9], XGBoost [6], and LightGBM/HistGB [15]. Sequence deep learning "
        "introduces LSTM [12], GRU [7], Dilated Causal TCN [2], [17], hybrid CNN-LSTM [22], and Transformer attention [24], [25]. "
        "Indian urban studies [16], [19], [20] show strong accuracy; however, Bergmeir and Benitez [3] prove randomized shuffling leaks "
        "autocorrelated targets, and Lundberg and Lee [18] emphasize game-theoretic SHAP attribution for high-stakes deployment. AeroSense AI "
        "unifies 14 models under identical chronological splits and diagnoses tree leaf saturation during extreme Indian winter smog.",
        styles["Body"],
    ))

    # III. SYSTEM ARCHITECTURE AND OPENAQ V3 PIPELINE
    el.append(Paragraph("III. SYSTEM ARCHITECTURE AND OPENAQ V3 PIPELINE", styles["H1"]))
    el.append(Paragraph(
        "AeroSense AI enforces a six-layer modular architecture decoupling configuration, OpenAQ v3 ingestion, data hygiene, AQI math, "
        "ML/DL training, SHAP attribution, and a 10-page Streamlit UI. Live extraction authenticates via X-API-Key against "
        "GET /v3/locations (ISO filter + parameters_id = 2 for PM<sub>2.5</sub>) and paginates GET /v3/sensors/{id}/hours with "
        "exponential backoff (1.5 s &times; 1.5<sup>k-1</sup>) on HTTP 429/5xx faults.",
        styles["Body"],
    ))
    el.append(Paragraph(
        "Validation enforces physical bounds (PM<sub>2.5</sub> &isin; [0, 1000] &mu;g/m<sup>3</sup>) and deduplicates (location_id, "
        "parameter, datetime_utc). Cleaning applies a Tukey IQR &times; 3 outlier fence and bounds linear interpolation strictly to gaps "
        "&le; 6 hours tagged via is_imputed = True in Snappy Apache Parquet, never fabricating multi-day blackouts.",
        styles["Body"],
    ))
    el.append(Paragraph("TABLE I. LIVE OPENAQ V3 INDIAN STATION TELEMETRY (OCT–NOV 2026)", styles["TblLabel"]))
    el.append(_ieee_table(
        [
            ["Station (ID)", "Hrs", "Mean ± Std", "Max", "WHO>15", "CPCB>60"],
            ["R K Puram, Delhi (17)", "639", "177.8 ± 95.7", "501.0", "98.6%", "92.3%"],
            ["Talkatora, Lucknow (407)", "641", "85.6 ± 50.8", "265.0", "92.2%", "68.3%"],
            ["Zoo Park, Hyderabad (2456)", "627", "52.7 ± 19.4", "87.0", "97.4%", "36.0%"],
        ],
        [3.4 * cm, 0.75 * cm, 1.65 * cm, 0.85 * cm, 1.0 * cm, 1.05 * cm],
        right_align_cols={1, 2, 3, 4, 5},
        font_pt=6.8,
    ))
    _add_col_figure(el, fig_dir, "fig1_live_station_profiles.png", "Fig. 1. Live OpenAQ v3 daily mean PM2.5 trends (A) and IST diurnal boundary-layer cycle (B) across Delhi, Lucknow, and Hyderabad.", styles)

    # IV. MATHEMATICAL FORMULATION
    el.append(Paragraph("IV. MATHEMATICAL FORMULATION", styles["H1"]))
    el.append(Paragraph("A. Dual-Standard CPCB & US EPA Regulatory AQI", styles["H2"]))
    el.append(Paragraph(
        "Both Indian CPCB (2014) [8] and US EPA (2018) [23] compute sub-index I<sub>p</sub> via piecewise-linear interpolation inside "
        "breakpoint bracket [BP<sub>lo</sub>, BP<sub>hi</sub>] and index tier [I<sub>lo</sub>, I<sub>hi</sub>], outputting AQI = max<sub>p</sub>(I<sub>p</sub>) "
        "alongside statutory flag is_complete = (|P| &ge; 3 &and; PM present):",
        styles["Body"],
    ))
    el.append(Paragraph("I_p = round(((I_hi - I_lo) / (BP_hi - BP_lo)) * (C_p - BP_lo) + I_lo)", styles["Formula"]))

    el.append(Paragraph("B. Leakage-Free Feature Matrix and Deep Sequence Models", styles["H2"]))
    el.append(Paragraph(
        "Periodic hour, day-of-week, and month indices map onto unit-circle harmonics sin(2&pi;t/T), cos(2&pi;t/T). Lags {1,2,3,6,12,24,48} h, "
        "shifted rolling moments (mean, std, min, max over 3..24 h computed strictly on target.shift(1)), and momentum differentials "
        "(diff_1, trend_24) form 34 causal features. PyTorch LSTM, GRU, Dilated Causal TCN (Chomp1d slicing, d &isin; {1,2,4}), and "
        "4-head Transformer Encoder consume (N, 24, 1) tensors scaled solely on the earliest 70% training split, with 15% validation and "
        "15% chronological held-out test evaluation.",
        styles["Body"],
    ))
    el.append(Paragraph("TABLE II. MODEL FAMILIES AND ANTI-LEAKAGE CONFIGURATION", styles["TblLabel"]))
    el.append(_ieee_table(
        [
            ["Family", "Architectures", "Anti-Leakage & Training Control"],
            ["Baselines (3)", "Persistence, Mean, Seas24", "Zero-parameter chronological floor"],
            ["Linear (2)", "OLS, Ridge (alpha=1.0)", "StandardScaler pipeline; unbounded slope"],
            ["Trees (4)", "RF, ET, HistGB, XGBoost", "100–200 trees; bounded [min,max] leaves"],
            ["PyTorch (4)", "LSTM, GRU, TCN, Trans.", "AdamW, grad_clip=1.0, EarlyStop(10)"],
        ],
        [1.9 * cm, 2.9 * cm, 3.9 * cm],
        font_pt=6.9,
    ))

    # V. EXPERIMENTAL RESULTS AND DISCUSSION
    el.append(Paragraph("V. EXPERIMENTAL RESULTS AND DISCUSSION", styles["H1"]))
    el.append(Paragraph(
        "On the controlled 90-day Delhi Anand Vihar benchmark (<i>n</i> = 2,161; N<sub>train</sub>=1,495, N<sub>val</sub>=309, N<sub>test</sub>=309), "
        "every learned model cuts MAE by 61.7%–69.5% relative to Seasonal Naive (30.966 &mu;g/m<sup>3</sup>). OLS Linear Regression "
        "(9.449 MAE, <i>R</i><sup>2</sup> = 0.906) and Encoder Transformer (9.580 MAE, <i>R</i><sup>2</sup> = 0.903) lead overall (Table III, Fig. 2).",
        styles["Body"],
    ))
    el.append(Paragraph("TABLE III. 90-DAY CHRONOLOGICAL TEST BENCHMARK (N = 2,161)", styles["TblLabel"]))
    el.append(_ieee_table(
        [
            ["Rank & Model", "Type (h)", "MAE", "RMSE", "R2", "Time"],
            ["1. LinearRegression", "ML (1)", "9.449", "11.947", "0.906", "0.03s"],
            ["2. Ridge (alpha=1)", "ML (1)", "9.457", "11.948", "0.906", "0.00s"],
            ["3. Transformer", "DL (1)", "9.580", "12.124", "0.903", "12.3s"],
            ["4. RandomForest", "ML (1)", "9.930", "12.402", "0.898", "0.26s"],
            ["5. HistGBDT", "ML (1)", "10.149", "12.534", "0.896", "5.75s"],
            ["6. GRU", "DL (1)", "10.161", "12.976", "0.889", "9.30s"],
            ["7. XGBoost", "ML (1)", "10.319", "13.023", "0.888", "3.82s"],
            ["8. ExtraTrees", "ML (1)", "10.575", "13.139", "0.886", "0.15s"],
            ["9. LSTM", "DL (1)", "10.838", "13.579", "0.878", "4.20s"],
            ["10. Causal TCN", "DL (1)", "11.851", "14.653", "0.858", "4.40s"],
            ["11. LSTM (h=24)", "DL (24)", "30.288", "37.029", "0.094", "9.00s"],
            ["12. Seasonal Naive", "Base", "30.966", "38.726", "0.008", "—"],
            ["13. Persistence", "Base", "40.117", "49.392", "-0.614", "—"],
        ],
        [2.75 * cm, 1.3 * cm, 1.15 * cm, 1.25 * cm, 1.15 * cm, 1.1 * cm],
        right_align_cols={2, 3, 4, 5},
        font_pt=6.8,
    ))
    _add_col_figure(el, fig_dir, "fig2_model_benchmark.png", "Fig. 2. Chronological held-out test MAE and R2 across tabular ML and PyTorch deep sequence architectures.", styles)

    el.append(Paragraph("A. Non-Stationary Smog Extrapolation on Live Delhi Telemetry", styles["H2"]))
    el.append(Paragraph(
        "On live Delhi R K Puram data (<i>n</i> = 639), November test concentrations surge to 501.00 &mu;g/m<sup>3</sup> above October "
        "training maxima. Because regression tree leaves output bounded averages inside [min(y<sub>train</sub>), max(y<sub>train</sub>)], "
        "tree ensembles saturate under extreme smog, whereas Linear Regression (23.803 MAE, <i>R</i><sup>2</sup> = 0.854) extrapolates "
        "smoothly along lag<sub>1</sub> and trend<sub>24</sub> slopes (Table IV, Fig. 3).",
        styles["Body"],
    ))
    el.append(Paragraph("TABLE IV. LIVE DELHI R K PURAM EVALUATION (N = 639, PEAK = 501 UG/M3)", styles["TblLabel"]))
    el.append(_ieee_table(
        [
            ["Model", "MAE", "RMSE", "R2", "Gain vs Seas24"],
            ["1. LinearRegression", "23.803", "30.540", "0.854", "+57.1%"],
            ["2. Ridge", "24.714", "32.074", "0.839", "+55.5%"],
            ["3. RandomForest", "26.534", "35.573", "0.802", "+52.2%"],
            ["4. ExtraTrees", "31.829", "41.481", "0.731", "+42.7%"],
            ["5. HistGradientBoosting", "32.799", "40.471", "0.744", "+40.9%"],
            ["6. XGBoost", "33.479", "42.794", "0.714", "+39.7%"],
            ["7. Seasonal Naive (24h)", "55.515", "71.767", "0.165", "Baseline"],
        ],
        [3.15 * cm, 1.35 * cm, 1.45 * cm, 1.1 * cm, 1.65 * cm],
        right_align_cols={1, 2, 3, 4},
        font_pt=6.8,
    ))
    _add_col_figure(el, fig_dir, "fig3_forecast_residuals.png", "Fig. 3. Held-out test trajectory (A) and residual error histogram (B).", styles)

    # VI. EXPLAINABILITY, COMPLIANCE, AND SYSTEM DEPLOYMENT
    el.append(Paragraph("VI. EXPLAINABILITY, AQI AUDIT, AND DEPLOYMENT", styles["H1"]))
    el.append(Paragraph(
        "Unwrapping StandardScaler pipelines for TreeSHAP across 120 test instances (Fig. 4) verifies physically coherent drivers: "
        "lag<sub>1</sub> dominates (mean |SHAP| = 26.91 &mu;g/m<sup>3</sup>, 74.4% share), followed by diurnal boundary-layer harmonics "
        "hour<sub>sin</sub> (2.58 &mu;g/m<sup>3</sup>), hour (2.09 &mu;g/m<sup>3</sup>), and trend<sub>24</sub> (1.39 &mu;g/m<sup>3</sup>). "
        "Live CPCB auditing reveals 52.0% Very Poor and 18.9% Severe hourly exposures in Delhi (Fig. 5). All 46 automated pytest "
        "unit, Cloud bootstrap, MapLibre, and headless AppTest UI checks pass.",
        styles["Body"],
    ))
    _add_col_figure(el, fig_dir, "fig4_shap_importance.png", "Fig. 4. Top-10 Mean |SHAP| feature attributions on held-out PM2.5 test predictions.", styles, width_cm=8.2)
    _add_col_figure(el, fig_dir, "fig5_aqi_exceedance.png", "Fig. 5. Live CPCB category shares (A) and WHO / NAAQS breach rates (B).", styles)

    # VII. CONCLUSION AND FUTURE WORK
    el.append(Paragraph("VII. CONCLUSION AND FUTURE WORK", styles["H1"]))
    el.append(Paragraph(
        "AeroSense AI delivers an end-to-end, leakage-free air quality monitoring and forecasting framework uniting OpenAQ v3 telemetry, "
        "bounded 6-hour cleaning, dual CPCB/EPA AQI indexing, 14-model chronological benchmarking, and SHAP attribution. Future Phase 2 "
        "extensions will integrate Copernicus ERA5 boundary-layer height and wind vectors with Spatio-Temporal Graph Neural Networks "
        "(ST-GNNs) and split conformal prediction intervals across global monitoring networks.",
        styles["Body"],
    ))

    # REFERENCES
    el.append(Paragraph("REFERENCES", styles["H1"]))
    for r in ieee_refs:
        el.append(Paragraph(html.escape(r), styles["Ref"]))

    doc.build(el)

    md_refs = "\n".join(f"- {r}" for r in ieee_refs)
    md_text = f"""# AeroSense AI: Leakage-Free Machine Learning, Deep Sequence Modeling, and Explainable Air Pollution Pattern Analysis and AQI Forecasting

**Authors:**  
- **Aryan Saini** — Dept. of CSE (Data Science), Quantum School of Technology, Quantum University, Roorkee, India (`aaryanhitek277@gmail.com`)  
- **Kawalpreet Kaur** — Dept. of CSE (Data Science), Quantum School of Technology, Quantum University, Roorkee, India (`kirtisadana2005@gmail.com`)  
- **Mihir Kumar** — Dept. of CSE (Data Science), Quantum School of Technology, Quantum University, Roorkee, India (`mihirk240768singh@gmail.com`)  
- **Abhishek Kumar** — Assistant Professor, Department of Computer Science & Engineering, Quantum University, Roorkee, India (`abhishekkumar.cse@quantumeducation.in`)  

---

## Abstract
AeroSense AI unifies OpenAQ API v3 live telemetry, bounded validation/imputation, dual Indian CPCB & US EPA AQI transparency, 34 engineered time-series features, strict chronological (70/15/15) benchmarking across 3 naive baselines, 6 ML algorithms, and 4 PyTorch deep learning architectures (LSTM, GRU, TCN, Transformer), plus SHAP interpretability. Live 30-day Indian telemetry (`n = 2,157` rows across Delhi R K Puram, Lucknow Talkatora, Hyderabad Zoo Park) documents WHO exceedance rates of `92.2%–98.6%`. Chronological testing achieves `9.449 µg/m³` MAE (`R² = 0.906`) for LinearRegression and `9.580 µg/m³` (`R² = 0.903`) for Transformer on controlled data, and `23.803 µg/m³` MAE (`R² = 0.854`, 57.1% improvement over Seasonal Naive) on live Delhi R K Puram measurements.

## Observed Live OpenAQ v3 Station Statistics (Oct–Nov 2026)
| Station | Valid Hours | Mean ± Std (µg/m³) | Min - Max | WHO Breach (>15) | NAAQS Breach (>60) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| R K Puram, Delhi - DPCC | 639 | 177.81 ± 95.74 | 1.00 - 501.00 | 98.6% | 92.3% |
| Talkatora, Lucknow - CPCB | 641 | 85.64 ± 50.82 | 4.34 - 265.00 | 92.2% | 68.3% |
| Zoo Park, Hyderabad - TSPCB | 627 | 52.71 ± 19.43 | 9.50 - 87.00 | 97.4% | 36.0% |

## Controlled Benchmark Comparison (90-Day Delhi Anand Vihar, n=2,161)
- **Top ML (1-step)**: `LinearRegression` (`MAE=9.449`, `RMSE=11.947`, `R²=0.906`), `Ridge` (`9.457`, `0.906`), `RandomForest` (`9.930`, `0.898`), `HistGradientBoosting` (`10.149`, `0.896`), `XGBoost` (`10.319`, `0.888`), `ExtraTrees` (`10.575`, `0.886`).
- **PyTorch DL (1-step)**: `Transformer` (`MAE=9.580`, `RMSE=12.124`, `R²=0.903`), `GRU` (`10.161`, `0.889`), `LSTM` (`10.838`, `0.878`), `TCN` (`11.851`, `0.858`).
- **PyTorch DL (24-step Multi-Horizon)**: `LSTM` (`MAE=30.288`, `RMSE=37.029`, `R²=0.094`).
- **Baselines**: `Seasonal Naive` (`30.966`, `R²=0.008`), `Historical Mean` (`32.139`, `R²=-0.016`), `Persistence` (`40.117`, `R²=-0.614`).

## Live Delhi R K Puram Evaluation (n=639)
- **LinearRegression**: `MAE=23.803`, `RMSE=30.540`, `R²=0.854`
- **Ridge**: `MAE=24.714`, `RMSE=32.074`, `R²=0.839`
- **RandomForest**: `MAE=26.534`, `RMSE=35.573`, `R²=0.802`
- **Seasonal Naive Baseline**: `MAE=55.515`, `RMSE=71.767`, `R²=0.165`

![Live Stations](figures/fig1_live_station_profiles.png)
![Model Benchmark](figures/fig2_model_benchmark.png)
![Forecast Residuals](figures/fig3_forecast_residuals.png)
![SHAP Attribution](figures/fig4_shap_importance.png)
![AQI Exceedance](figures/fig5_aqi_exceedance.png)

## References
{md_refs}
"""
    md_path.write_text(md_text, encoding="utf-8")
    return pdf_path, md_path
