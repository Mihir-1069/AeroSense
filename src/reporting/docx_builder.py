"""Word (.docx) deliverable builders for IEEE Research Paper, Final Project Report, and Synopsis."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

from src.config import settings
from src.reporting.academic_references import get_ieee_references


def _set_two_columns(section, space_twips: int = 340) -> None:
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), str(space_twips))
    cols.set(qn("w:equalWidth"), "1")


def _set_cell_margins(cell, top: int = 40, bottom: int = 40, left: int = 60, right: int = 60) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _remove_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def _style_ieee_table(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def _style_grid_table(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def _shade_cell(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_formatted_runs(p, text: str, font_size_pt: float = 10.5, font_name: str = "Times New Roman") -> None:
    tokens = re.split(r"(\*\*.*?\*\*|`[^`]+`|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.bold = True
            r.font.name = font_name
            r.font.size = Pt(font_size_pt)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(8.5, font_size_pt - 1.0))
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.italic = True
            r.font.name = font_name
            r.font.size = Pt(font_size_pt)
        else:
            r = p.add_run(tok)
            r.font.name = font_name
            r.font.size = Pt(font_size_pt)


def build_ieee_research_paper_docx() -> Path:
    """Build publication-ready IEEE Two-Column Word (.docx) research manuscript."""
    doc = Document()
    out_path = settings.REPORTS_DIR / "AeroSense_Research_Paper.docx"
    fig_dir = settings.REPORTS_DIR / "figures"

    sec0 = doc.sections[0]
    sec0.page_width = Cm(21.0)
    sec0.page_height = Cm(29.7)
    sec0.left_margin = Cm(1.5)
    sec0.right_margin = Cm(1.5)
    sec0.top_margin = Cm(1.5)
    sec0.bottom_margin = Cm(1.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.5)

    # Full-width Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run(
        "AeroSense AI: Leakage-Free Machine Learning, Deep Sequence Modeling, and Explainable "
        "Air Pollution Pattern Analysis and AQI Forecasting"
    )
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(17)

    # Full-width 2x2 Author Grid (No Roll Nos. or IDs)
    authors = [
        ("Aryan Saini", "Dept. of CSE (Data Science), Quantum School of Technology", "Quantum University, Roorkee, India", "aaryanhitek277@gmail.com"),
        ("Kawalpreet Kaur", "Dept. of CSE (Data Science), Quantum School of Technology", "Quantum University, Roorkee, India", "kirtisadana2005@gmail.com"),
        ("Mihir Kumar", "Dept. of CSE (Data Science), Quantum School of Technology", "Quantum University, Roorkee, India", "mihirk240768singh@gmail.com"),
        ("Abhishek Kumar", "Assistant Professor, Department of Computer Science & Engineering", "Quantum School of Technology, Quantum University, Roorkee, India", "abhishekkumar.cse@quantumeducation.in"),
    ]
    a_tbl = doc.add_table(rows=2, cols=2)
    a_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(a_tbl)
    for idx, (name, l1, l2, email) in enumerate(authors):
        cell = a_tbl.cell(idx // 2, idx % 2)
        cell.width = Cm(9.0)
        _set_cell_margins(cell, top=30, bottom=50, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        rn = p.add_run(name + "\n")
        rn.bold = True
        rn.font.size = Pt(10)
        rl1 = p.add_run(l1 + "\n")
        rl1.italic = True
        rl1.font.size = Pt(8.5)
        rl2 = p.add_run(l2 + "\n")
        rl2.italic = True
        rl2.font.size = Pt(8.5)
        rm = p.add_run(email)
        rm.font.size = Pt(8.2)
        rm.font.color.rgb = RGBColor(0x03, 0x69, 0xA1)

    # Switch to Two-Column IEEE Body
    sec_cols = doc.add_section(WD_SECTION.CONTINUOUS)
    sec_cols.left_margin = Cm(1.5)
    sec_cols.right_margin = Cm(1.5)
    sec_cols.top_margin = Cm(1.5)
    sec_cols.bottom_margin = Cm(1.5)
    _set_two_columns(sec_cols, space_twips=340)

    def _add_abs():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        r_lead = p.add_run("Abstract—")
        r_lead.bold = True
        r_lead.italic = True
        r_lead.font.size = Pt(9)
        r_body = p.add_run(
            "Rapid urbanization and winter boundary-layer temperature inversions across South Asia generate acute fine particulate "
            "matter (PM2.5) episodes requiring accurate short-term forecasting and transparent Air Quality Index (AQI) analytics. "
            "Yet applied air quality studies frequently suffer from temporal data leakage introduced by randomized cross-validation "
            "and omit partial-sensor disclosures when computing regulatory indices. This paper presents AeroSense AI, a modular "
            "environmental analytics and forecasting platform coupling authenticated OpenAQ API v3 telemetry, physical bounds "
            "validation, Tukey IQR outlier filtering, bounded 6-hour temporal interpolation, dual Indian CPCB (2014) and US EPA "
            "(2018) AQI calculators, 34 leakage-free engineered features, and strict chronological (70/15/15) benchmarking across "
            "3 naive baselines, 6 tabular ML regressors, and 4 PyTorch deep sequence architectures (LSTM, GRU, Dilated Causal TCN, "
            "and Encoder-only Transformer). Live 30-day Indian telemetry across Delhi R K Puram, Lucknow Talkatora, and Hyderabad "
            "Zoo Park (2,157 hourly observations) reveals WHO 24-hour exceedance rates of 92.2%–98.6%. On controlled 90-day "
            "evaluation (n = 2,161), Linear Regression (9.449 ug/m3 MAE, R2 = 0.906) and PyTorch Transformer (9.580 ug/m3 MAE, "
            "R2 = 0.903) outperform Seasonal Naive (30.966 ug/m3 MAE). On live Delhi R K Puram surges reaching 501.00 ug/m3 (n = 639), "
            "Linear Regression achieves 23.803 ug/m3 MAE (R2 = 0.854; 57.1% improvement), demonstrating why unbounded linear slopes "
            "outperform bounded decision-tree ensembles under non-stationary smog spikes. TreeSHAP confirms lag_1 (26.91 ug/m3) "
            "and diurnal harmonics govern short-term variance, verified by 46 passing automated tests."
        )
        r_body.bold = True
        r_body.font.size = Pt(9)

        pk = doc.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pk.paragraph_format.space_after = Pt(6)
        rk_l = pk.add_run("Index Terms—")
        rk_l.bold = True
        rk_l.italic = True
        rk_l.font.size = Pt(9)
        rk_b = pk.add_run(
            "Air Quality Index (AQI), Chronological Validation, Deep Sequence Modeling, Explainable AI (SHAP), "
            "OpenAQ API v3, PM2.5 Forecasting, Transformer."
        )
        rk_b.bold = True
        rk_b.font.size = Pt(9)

    def _h1(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(10)

    def _h2(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.italic = True
        r.font.size = Pt(9.5)

    def _body(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Pt(11)
        p.paragraph_format.space_after = Pt(3.5)
        r = p.add_run(text)
        r.font.size = Pt(9.5)

    def _formula(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        r.italic = True
        r.font.size = Pt(9)

    def _tbl(title: str, data: List[List[str]], col_widths_cm: List[float]):
        pt = doc.add_paragraph()
        pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pt.paragraph_format.space_before = Pt(5)
        pt.paragraph_format.space_after = Pt(2)
        pt.paragraph_format.keep_with_next = True
        rt = pt.add_run(title)
        rt.font.size = Pt(8)
        t = doc.add_table(rows=len(data), cols=len(data[0]))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _style_ieee_table(t)
        for r_i, row in enumerate(data):
            for c_i, val in enumerate(row):
                cell = t.cell(r_i, c_i)
                cell.width = Cm(col_widths_cm[c_i])
                _set_cell_margins(cell, top=25, bottom=25, left=35, right=35)
                cp = cell.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                run = cp.add_run(str(val))
                run.font.size = Pt(7.2)
                run.bold = (r_i == 0)

    def _fig(fig_name: str, caption: str):
        p_img = fig_dir / fig_name
        if not p_img.exists():
            return
        pf = doc.add_paragraph()
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.paragraph_format.space_before = Pt(3)
        pf.paragraph_format.space_after = Pt(2)
        pf.add_run().add_picture(str(p_img), width=Cm(8.3))
        pc = doc.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pc.paragraph_format.space_after = Pt(5)
        rc = pc.add_run(caption)
        rc.font.size = Pt(8)

    _add_abs()
    _h1("I. INTRODUCTION")
    _body(
        "Ambient fine particulate matter (PM2.5, aerodynamic diameter <= 2.5 micrometers) penetrates beyond upper respiratory "
        "defenses into pulmonary alveoli and systemic vascular circulation, elevating ischemic heart disease, stroke, COPD, and "
        "pediatric respiratory morbidity [1], [8], [23]. Across northern India and the Indo-Gangetic Plain (IGP), winter radiative "
        "cooling compresses nocturnal planetary boundary layers (PBL) below 150 m, trapping vehicular exhaust, industrial aerosols, "
        "and biomass smoke to produce acute haze episodes breaching both World Health Organization (WHO 2021) 24-hour guidelines "
        "(15 ug/m3) and Indian National Ambient Air Quality Standards (60 ug/m3) [11], [21]."
    )
    _body(
        "Although OpenAQ API v3 aggregates regulatory ground monitors globally [18], transforming raw telemetry into reliable "
        "forecasting remains hindered by four gaps: (1) broken v1/v2 scripts, (2) unbounded multi-day interpolation fabricating "
        "diurnal cycles, (3) temporal look-ahead leakage from shuffled k-fold cross-validation [3], and (4) silent partial-panel "
        "AQI reporting. AeroSense AI resolves all four gaps in an extensible Python and Streamlit platform verified by 46 automated tests."
    )

    _h1("II. RELATED WORK AND RESEARCH GAPS")
    _body(
        "Classical forecasting relies on ARIMA [4] and L2-regularized Ridge regression [13], whereas modern tabular benchmarks "
        "favor Random Forests [5], Extra Trees [10], Gradient Boosting [9], XGBoost [6], and LightGBM/HistGB [15]. Sequence deep "
        "learning introduces LSTM [12], GRU [7], Dilated Causal TCN [2], [17], hybrid CNN-LSTM [22], and Transformer attention [24], "
        "[25]. Indian urban studies [16], [19], [20] show strong accuracy; however, Bergmeir and Benitez [3] prove randomized "
        "shuffling leaks autocorrelated targets, and Lundberg and Lee [18] emphasize game-theoretic SHAP attribution for high-stakes "
        "deployment. AeroSense AI unifies 14 models under identical chronological splits and diagnoses tree leaf saturation during "
        "extreme Indian winter smog."
    )

    _h1("III. SYSTEM ARCHITECTURE AND OPENAQ V3 PIPELINE")
    _body(
        "AeroSense AI enforces a six-layer modular architecture decoupling configuration, OpenAQ v3 ingestion, data hygiene, AQI "
        "math, ML/DL training, SHAP attribution, and a 10-page Streamlit UI. Live extraction authenticates via X-API-Key against "
        "GET /v3/locations (ISO filter + parameters_id = 2 for PM2.5) and paginates GET /v3/sensors/{id}/hours with exponential "
        "backoff (1.5 s * 1.5^(k-1)) on HTTP 429/5xx faults."
    )
    _body(
        "Validation enforces physical bounds (PM2.5 in [0, 1000] ug/m3) and deduplicates (location_id, parameter, datetime_utc). "
        "Cleaning applies a Tukey IQR x 3 outlier fence and bounds linear interpolation strictly to gaps <= 6 hours tagged via "
        "is_imputed = True in Snappy Apache Parquet, never fabricating multi-day blackouts."
    )
    _tbl(
        "TABLE I. LIVE OPENAQ V3 INDIAN STATION TELEMETRY (OCT–NOV 2026)",
        [
            ["Station (ID)", "Hrs", "Mean +- Std", "Max", "WHO>15", "CPCB>60"],
            ["R K Puram, Delhi (17)", "639", "177.8 +- 95.7", "501.0", "98.6%", "92.3%"],
            ["Talkatora, Lucknow (407)", "641", "85.6 +- 50.8", "265.0", "92.2%", "68.3%"],
            ["Zoo Park, Hyderabad (2456)", "627", "52.7 +- 19.4", "87.0", "97.4%", "36.0%"],
        ],
        [3.3, 0.7, 1.7, 0.9, 1.0, 1.0],
    )
    _fig("fig1_live_station_profiles.png", "Fig. 1. Live OpenAQ v3 daily mean PM2.5 trends (A) and IST diurnal boundary-layer cycle (B) across Delhi, Lucknow, and Hyderabad.")

    _h1("IV. MATHEMATICAL FORMULATION")
    _h2("A. Dual-Standard CPCB & US EPA Regulatory AQI")
    _body(
        "Both Indian CPCB (2014) [8] and US EPA (2018) [23] compute sub-index I_p via piecewise-linear interpolation inside "
        "breakpoint bracket [BP_lo, BP_hi] and index tier [I_lo, I_hi], outputting AQI = max_p(I_p) alongside statutory flag "
        "is_complete = (|P| >= 3 and PM present):"
    )
    _formula("I_p = round(((I_hi - I_lo) / (BP_hi - BP_lo)) * (C_p - BP_lo) + I_lo)")
    _h2("B. Leakage-Free Feature Matrix and Deep Sequence Models")
    _body(
        "Periodic hour, day-of-week, and month indices map onto unit-circle harmonics sin(2*pi*t/T), cos(2*pi*t/T). Lags {1,2,3,6,12,24,48} h, "
        "shifted rolling moments (mean, std, min, max over 3..24 h computed strictly on target.shift(1)), and momentum differentials "
        "(diff_1, trend_24) form 34 causal features. PyTorch LSTM, GRU, Dilated Causal TCN (Chomp1d slicing, d in {1,2,4}), and "
        "4-head Transformer Encoder consume (N, 24, 1) tensors scaled solely on the earliest 70% training split, with 15% validation "
        "and 15% chronological held-out test evaluation."
    )
    _tbl(
        "TABLE II. MODEL FAMILIES AND ANTI-LEAKAGE CONFIGURATION",
        [
            ["Family", "Architectures", "Anti-Leakage & Training Control"],
            ["Baselines (3)", "Persistence, Mean, Seas24", "Zero-parameter chronological floor"],
            ["Linear (2)", "OLS, Ridge (alpha=1.0)", "StandardScaler pipeline; unbounded slope"],
            ["Trees (4)", "RF, ET, HistGB, XGBoost", "100–200 trees; bounded [min,max] leaves"],
            ["PyTorch (4)", "LSTM, GRU, TCN, Trans.", "AdamW, grad_clip=1.0, EarlyStop(10)"],
        ],
        [1.9, 2.9, 3.8],
    )

    _h1("V. EXPERIMENTAL RESULTS AND DISCUSSION")
    _body(
        "On the controlled 90-day Delhi Anand Vihar benchmark (n = 2,161; N_train=1,495, N_val=309, N_test=309), every learned model "
        "cuts MAE by 61.7%–69.5% relative to Seasonal Naive (30.966 ug/m3). OLS Linear Regression (9.449 MAE, R2 = 0.906) and "
        "Encoder Transformer (9.580 MAE, R2 = 0.903) lead overall (Table III, Fig. 2)."
    )
    _tbl(
        "TABLE III. 90-DAY CHRONOLOGICAL TEST BENCHMARK (N = 2,161)",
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
        [2.7, 1.3, 1.15, 1.25, 1.1, 1.1],
    )
    _fig("fig2_model_benchmark.png", "Fig. 2. Chronological held-out test MAE and R2 across tabular ML and PyTorch deep sequence architectures.")
    _h2("A. Non-Stationary Smog Extrapolation on Live Delhi Telemetry")
    _body(
        "On live Delhi R K Puram data (n = 639), November test concentrations surge to 501.00 ug/m3 above October training maxima. "
        "Because regression tree leaves output bounded averages inside [min(y_train), max(y_train)], tree ensembles saturate under "
        "extreme smog, whereas Linear Regression (23.803 MAE, R2 = 0.854) extrapolates smoothly along lag_1 and trend_24 slopes (Table IV, Fig. 3)."
    )
    _tbl(
        "TABLE IV. LIVE DELHI R K PURAM EVALUATION (N = 639, PEAK = 501 UG/M3)",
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
        [3.1, 1.3, 1.4, 1.15, 1.65],
    )
    _fig("fig3_forecast_residuals.png", "Fig. 3. Held-out test trajectory (A) and residual error histogram (B).")

    _h1("VI. EXPLAINABILITY, AQI AUDIT, AND DEPLOYMENT")
    _body(
        "Unwrapping StandardScaler pipelines for TreeSHAP across 120 test instances (Fig. 4) verifies physically coherent drivers: "
        "lag_1 dominates (mean |SHAP| = 26.91 ug/m3, 74.4% share), followed by diurnal boundary-layer harmonics hour_sin (2.58 ug/m3), "
        "hour (2.09 ug/m3), and trend_24 (1.39 ug/m3). Live CPCB auditing reveals 52.0% Very Poor and 18.9% Severe hourly exposures "
        "in Delhi (Fig. 5). All 46 automated pytest unit, Cloud bootstrap, MapLibre, and headless AppTest UI checks pass."
    )
    _fig("fig4_shap_importance.png", "Fig. 4. Top-10 Mean |SHAP| feature attributions on held-out PM2.5 test predictions.")
    _fig("fig5_aqi_exceedance.png", "Fig. 5. Live CPCB category shares (A) and WHO / NAAQS breach rates (B).")

    _h1("VII. CONCLUSION AND FUTURE WORK")
    _body(
        "AeroSense AI delivers an end-to-end, leakage-free air quality monitoring and forecasting framework uniting OpenAQ v3 "
        "telemetry, bounded 6-hour cleaning, dual CPCB/EPA AQI indexing, 14-model chronological benchmarking, and SHAP attribution. "
        "Future Phase 2 extensions will integrate Copernicus ERA5 boundary-layer height and wind vectors with Spatio-Temporal Graph "
        "Neural Networks (ST-GNNs) and split conformal prediction intervals across global monitoring networks."
    )

    _h1("REFERENCES")
    for ref in get_ieee_references():
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pr.paragraph_format.left_indent = Pt(16)
        pr.paragraph_format.first_line_indent = Pt(-16)
        pr.paragraph_format.space_after = Pt(2)
        rr = pr.add_run(ref)
        rr.font.size = Pt(8.0)

    doc.save(str(out_path))
    return out_path


def markdown_to_docx(md_path: Path, docx_path: Path) -> Path:
    """Convert a structured Markdown deliverable (tables, code, figures, headings) into Word .docx."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11.5)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Code block
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            p_code = doc.add_paragraph()
            p_code.paragraph_format.left_indent = Cm(0.5)
            p_code.paragraph_format.space_before = Pt(4)
            p_code.paragraph_format.space_after = Pt(6)
            rc = p_code.add_run("\n".join(code_lines))
            rc.font.name = "Consolas"
            rc.font.size = Pt(8.5)
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.match(r"^:?-+:?$", c) for c in raw_cells if c):
                    tbl_rows.append(raw_cells)
                i += 1
            if tbl_rows:
                ncols = max(len(r) for r in tbl_rows)
                t = doc.add_table(rows=len(tbl_rows), cols=ncols)
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                _style_grid_table(t)
                for r_i, row in enumerate(tbl_rows):
                    for c_i in range(ncols):
                        val = row[c_i] if c_i < len(row) else ""
                        cell = t.cell(r_i, c_i)
                        _set_cell_margins(cell, top=35, bottom=35, left=55, right=55)
                        if r_i == 0:
                            _shade_cell(cell, "E2E8F0")
                        cp = cell.paragraphs[0]
                        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                        _add_formatted_runs(cp, val, font_size_pt=9.0)
                        if r_i == 0:
                            for run in cp.runs:
                                run.bold = True
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # Image: ![caption](rel_path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m_img:
            cap_txt, rel = m_img.groups()
            img_path = settings.REPORTS_DIR / rel
            if img_path.exists():
                pi = doc.add_paragraph()
                pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pi.paragraph_format.space_before = Pt(4)
                pi.paragraph_format.space_after = Pt(2)
                pi.add_run().add_picture(str(img_path), width=Cm(14.8))
                pc = doc.add_paragraph()
                pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pc.paragraph_format.space_after = Pt(6)
                rc = pc.add_run(cap_txt)
                rc.italic = True
                rc.font.size = Pt(9.5)
            i += 1
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(stripped[2:].strip())
            r.bold = True
            r.font.size = Pt(16)
            i += 1
            continue
        if stripped.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[3:].strip())
            r.bold = True
            r.font.size = Pt(13.5)
            i += 1
            continue
        if stripped.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[4:].strip())
            r.bold = True
            r.font.size = Pt(12)
            i += 1
            continue
        if stripped.startswith("#### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[5:].strip())
            r.bold = True
            r.font.size = Pt(11.5)
            i += 1
            continue

        # Bullets & normal paragraphs
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if stripped.startswith("- ") or stripped.startswith("• "):
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_after = Pt(3)
            _add_formatted_runs(p, "• " + stripped[2:].strip(), font_size_pt=11.0)
        else:
            p.paragraph_format.space_after = Pt(5)
            _add_formatted_runs(p, stripped, font_size_pt=11.5)
        i += 1

    doc.save(str(docx_path))
    return docx_path


def build_final_report_docx(story_items: list, docx_path: Path) -> Path:
    """Build exact 50-page page-synchronized Word (.docx) from the compiled ReportLab story."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.5)
    sec.right_margin = Cm(1.8)
    sec.top_margin = Cm(1.7)
    sec.bottom_margin = Cm(1.7)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.8)

    from reportlab.platypus import Image as RLImage, Paragraph as RLParagraph, Table as RLTable

    def _clean_html(txt: str) -> str:
        txt = txt.replace("<br/>", "\n").replace("&nbsp;", " ")
        txt = txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        return re.sub(r"<[^>]+>", "", txt)

    current_page = 1
    for item in story_items:
        pg = getattr(item, "_rendered_pdf_page", None)
        if pg is not None and pg > current_page:
            while current_page < pg:
                doc.add_page_break()
                current_page += 1

        if isinstance(item, RLParagraph):
            sname = item.style.name
            raw_code = getattr(item, "_qu_raw_code", None)
            if raw_code is not None:
                pc = doc.add_paragraph()
                pc.paragraph_format.left_indent = Cm(0.4)
                pc.paragraph_format.space_before = Pt(2)
                pc.paragraph_format.space_after = Pt(3)
                pc.paragraph_format.line_spacing = 1.05
                rc = pc.add_run("\n".join(raw_code))
                rc.font.name = "Consolas"
                rc.font.size = Pt(7.5)
                continue

            txt = _clean_html(item.text).strip()
            if not txt:
                continue

            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.12
            if sname in ("QUTitleMain", "QUCoverCenter", "QUCoverBold", "QUFrontTitle", "QUChapterLabel", "QUChapterTitle"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(txt)
                r.bold = sname in ("QUTitleMain", "QUCoverBold", "QUFrontTitle", "QUChapterLabel", "QUChapterTitle")
                if sname == "QUTitleMain":
                    r.font.size = Pt(16)
                elif sname in ("QUFrontTitle", "QUChapterTitle"):
                    r.font.size = Pt(14)
                elif sname == "QUChapterLabel":
                    r.font.size = Pt(13)
                else:
                    r.font.size = Pt(11)
            elif sname == "QUH1":
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                r = p.add_run(txt)
                r.bold = True
                r.font.size = Pt(11.5)
            elif sname == "QUH2":
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(1.5)
                p.paragraph_format.keep_with_next = True
                r = p.add_run(txt)
                r.bold = True
                r.font.size = Pt(10.5)
            elif sname == "QUFormula":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(3)
                r = p.add_run(txt)
                r.bold = True
                r.font.size = Pt(9.2)
            elif sname in ("QUCaption", "QUTblTitle"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(2.5)
                r = p.add_run(txt)
                r.italic = (sname == "QUCaption")
                r.bold = (sname == "QUTblTitle")
                r.font.size = Pt(8.8)
            elif sname == "QUBib":
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.left_indent = Cm(0.6)
                p.paragraph_format.first_line_indent = Cm(-0.6)
                p.paragraph_format.space_after = Pt(1.5)
                r = p.add_run(txt)
                r.font.size = Pt(8.8)
            elif sname == "QUBullet":
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.left_indent = Cm(0.5)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(txt)
                r.font.size = Pt(9.6)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                if sname == "QUBody":
                    p.paragraph_format.first_line_indent = Cm(0.5)
                p.paragraph_format.space_after = Pt(2.5)
                r = p.add_run(txt)
                r.font.size = Pt(9.8)

        elif isinstance(item, RLImage):
            img_path = Path(str(item.filename))
            if img_path.exists():
                pi = doc.add_paragraph()
                pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pi.paragraph_format.space_after = Pt(2)
                w_cm = min(13.2, (item.drawWidth / 28.3464567))
                pi.add_run().add_picture(str(img_path), width=Cm(w_cm))

        elif isinstance(item, RLTable):
            pair_md = getattr(item, "_qu_pair_md", None)
            if pair_md is not None:
                pt = doc.add_table(rows=2, cols=2)
                pt.alignment = WD_TABLE_ALIGNMENT.CENTER
                _remove_table_borders(pt)
                for c_idx, (rel_p, f_no, f_title) in enumerate(pair_md[:2]):
                    img_p = settings.REPORTS_DIR / rel_p
                    c_img = pt.cell(0, c_idx)
                    c_img.width = Cm(7.4)
                    _set_cell_margins(c_img, top=15, bottom=15, left=25, right=25)
                    p_im = c_img.paragraphs[0]
                    p_im.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    if img_p.exists():
                        p_im.add_run().add_picture(str(img_p), width=Cm(7.0))
                    c_cap = pt.cell(1, c_idx)
                    c_cap.width = Cm(7.4)
                    _set_cell_margins(c_cap, top=10, bottom=20, left=25, right=25)
                    p_cp = c_cap.paragraphs[0]
                    p_cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    rc = p_cp.add_run(f"{f_no}  {f_title}")
                    rc.italic = True
                    rc.font.size = Pt(8.0)
                continue

            raw_tbl = getattr(item, "_qu_raw_data", None)
            if raw_tbl is not None:
                _, _, data = raw_tbl
                if not data:
                    continue
                ncols = max(len(r) for r in data)
                t = doc.add_table(rows=len(data), cols=ncols)
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                _style_grid_table(t)
                for r_i, row in enumerate(data):
                    for c_i in range(ncols):
                        val = str(row[c_i]) if c_i < len(row) else ""
                        cell = t.cell(r_i, c_i)
                        _set_cell_margins(cell, top=18, bottom=18, left=35, right=35)
                        if r_i == 0:
                            _shade_cell(cell, "E2E8F0")
                        cp = cell.paragraphs[0]
                        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                        cp.paragraph_format.line_spacing = 1.05
                        run = cp.add_run(val)
                        run.font.size = Pt(7.6 if len(data) > 14 else 8.2)
                        run.bold = (r_i == 0)
            else:
                # Signature / Declaration borderless layout tables
                rows_raw = getattr(item, "_cellvalues", [])
                if rows_raw:
                    ncols = max(len(r) for r in rows_raw)
                    t = doc.add_table(rows=len(rows_raw), cols=ncols)
                    t.alignment = WD_TABLE_ALIGNMENT.CENTER
                    _remove_table_borders(t)
                    for r_i, row in enumerate(rows_raw):
                        for c_i in range(ncols):
                            cell = t.cell(r_i, c_i)
                            val = row[c_i]
                            txt = _clean_html(val.text) if hasattr(val, "text") else str(val)
                            cp = cell.paragraphs[0]
                            cp.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (c_i == ncols - 1 and ncols == 2) else WD_ALIGN_PARAGRAPH.LEFT
                            run = cp.add_run(txt)
                            run.font.size = Pt(10.0)

    doc.save(str(docx_path))
    return docx_path


def build_all_docx() -> list[Path]:
    """Generate Word .docx versions of Research Paper, Final Project Report, and Synopsis."""
    from src.reporting.build_submission_deliverables import build_project_report
    build_project_report()
    paths = [
        build_ieee_research_paper_docx(),
        settings.REPORTS_DIR / "AeroSense_Final_Project_Report.docx",
        markdown_to_docx(
            settings.REPORTS_DIR / "AeroSense_Project_Synopsis.md",
            settings.REPORTS_DIR / "AeroSense_Project_Synopsis.docx",
        ),
    ]
    return paths


if __name__ == "__main__":
    for p in build_all_docx():
        print(f"Built DOCX: {p} ({p.stat().st_size:,} bytes)")
