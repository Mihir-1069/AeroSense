# AeroSense AI — Complete Project Explanation & Master Documentation (What, Why & How)

> **Project Title:** Air Pollution Pattern Analysis and AQI Forecasting (*AeroSense AI*)  
> **Tagline:** *Understand Pollution. Predict Tomorrow. Build a Cleaner Future.*  
> **Institution:** Department of Computer Science & Engineering (CSE-DS), Quantum School of Technology, Quantum University, Roorkee  
> **Batch / Semester:** 2023 – 2027 | 7th Semester  
> **Faculty Guide:** Mr. Abhishek Kumar (`QU0125261068`)  
> **Project Team:** Aryan Saini (`23030173` / `2301315012`), Ayaan Ali (`23030175` / `2301315013`), Kawalpreet Kaur (`23030255` / `2301315019`), Mihir Kumar (`23030268` / `2301315022`)

---

## 1. The 30-Second Elevator Pitch (How to Introduce It to Anyone)

> *"AeroSense AI is an end-to-end air quality monitoring, analysis, and forecasting platform built in Python and Streamlit. It pulls real-time government sensor data from OpenAQ API v3, cleans and validates it without fabricating missing days, calculates both Indian CPCB and US EPA Air Quality Index scores transparently, and benchmarks 14 forecasting models—spanning naive baselines, traditional Machine Learning, and PyTorch Deep Learning—under strict chronological evaluation with SHAP explainability."*

---

## 2. WHAT Is This Project?

AeroSense AI is a modular **6-layer Data Science & Deep Learning platform** (`app.py` + `10` interactive Streamlit pages in `pages/`, `9` automated test suites with `46` passing tests in `tests/`, core backend modules in `src/`, and interactive technical report exporting in `src/reporting/`).

- **Geographical Strategy:**
  - **Phase 1 (India-First):** Tuned and validated on Indian cities (Delhi, Lucknow, Hyderabad, Mumbai) with Indian CPCB National AQI (2014) and Indian NAAQS (`60 µg/m³` 24-hour PM2.5).
  - **Phase 2 (Global-Ready):** Every API query, map, and pipeline is parameterized by ISO-3166 country code (supporting `159` countries indexed on OpenAQ v3) without changing a single line of source code.
- **Primary Pollutant:** **PM2.5** (fine particulate matter $\le 2.5\,\mu\text{m}$), with multi-pollutant support for **PM10, NO2, SO2, CO, and O3**.

---

## 3. WHY Did We Build It? (The 5 Problems We Solved)

Most student projects and public air quality dashboards suffer from five critical flaws. Every design choice in AeroSense AI directly solves one of these flaws:

| # | The Problem in Existing Systems | Why It Matters | How AeroSense AI Solves It |
| :--- | :--- | :--- | :--- |
| **1** | **Retired APIs or Fake Demo Data** | OpenAQ permanently retired unauthenticated v1/v2 APIs; many apps crash or silently fake readings. | Built a resilient **OpenAQ API v3** client (`X-API-Key` header, exponential backoff, sensor pagination) + honest **Reference Calibration Benchmarks** clearly labeled separately from live data. |
| **2** | **Blind Multi-Day Interpolation** | Sensors go offline for days; calling `.interpolate()` blindly invents fake pollution curves across blackouts. | Enforces **physical bounds**, **Tukey `3.0 × IQR`** spike filtering, and caps linear interpolation strictly to **$\le 6$ consecutive hours** tagged with `is_imputed = True`. |
| **3** | **Temporal Data Leakage** | Random `train_test_split(shuffle=True)` or k-fold CV leaks future hours ($t+1$) into training folds predicting $t$; unshifted `.rolling()` leaks $y_t$ into $X_t$. | Enforces strict **70% / 15% / 15% chronological splitting** and computes all 12 rolling features strictly on `target.shift(1)`. |
| **4** | **Silent Partial-Panel AQI** | Official CPCB AQI needs $\ge 3$ pollutants (including PM2.5/PM10). Showing a 1-pollutant index as "official AQI" is misleading. | Computes both **CPCB (India)** and **US EPA** AQI and sets `is_complete = False` with an explicit UI disclaimer whenever co-pollutants are missing. |
| **5** | **Black-Box Models & Smog Saturation** | Decision trees cannot extrapolate past training maxima; deep models are hard to trust without explanations. | Proves empirically why linear autoregressive slopes beat tree ensembles on `501 µg/m³` Delhi smog spikes, and explains predictions via **TreeSHAP / LinearSHAP**. |

---

## 4. HOW Does Everything Work? (End-to-End Pipeline)

### Stage 1: Real-Time Data Acquisition (`src/api/openaq_client.py`, `src/data/ingestion.py`)
1. **Authentication & Security:** Reads `OPENAQ_API_KEY` from `.env` locally or `st.secrets` on Streamlit Cloud (`src/data/bootstrap.py`). Keys are masked (`0f3c********bf66`) in logs and UI.
2. **Two-Hop OpenAQ v3 Protocol:**
   - **Hop 1 (`GET /v3/locations`):** Finds active monitoring stations for a country (`iso="IN"`) and pollutant (`parameters_id=2` for PM2.5), extracting coordinates and building a `sensors_map` linking each pollutant to its `sensor_id`.
   - **Hop 2 (`GET /v3/sensors/{id}/hours`):** Paginates UTC-bounded hourly measurements (`limit=1000`, up to `20` pages).
3. **Fault Tolerance:** Handles `401/403` (auth error), `404` (missing station), `429` (rate limit), and `5xx` (server errors) with bounded exponential backoff (`1.5s × 1.5^(k-1)`, max 3 retries).

### Stage 2: Validation, Cleaning & Parquet Storage (`validation.py`, `cleaning.py`, `storage.py`, `bootstrap.py`)
1. **Raw Preservation:** Raw API payloads are saved untouched in `data/raw/` before any cleaning.
2. **Schema & Physical Bounds Validation:** Rejects impossible readings (e.g. PM2.5 outside `[0, 2000] µg/m³`) and drops duplicate `(location_id, parameter, datetime_utc)` records.
3. **Unit Normalization:** Converts gaseous `ppm`/`ppb` into `µg/m³` (or `mg/m³` for CO) at 25°C, 1 atm using molecular weights.
4. **Tukey `3.0 × IQR` Outlier Rejection:** Why `3.0` instead of `1.5`? Indian winter PM2.5 is heavily right-skewed—`1.5 × IQR` clips real severe smog (`300–500 µg/m³`), whereas `3.0 × IQR` removes only electronic sensor glitches.
5. **Bounded Imputation ($\le 6$h) & Snappy Parquet:** Resamples onto a monotonic hourly UTC grid, linearly fills gaps $\le 6$ hours (`is_imputed = True`), leaves longer outages untouched, and saves to Snappy-compressed **Apache Parquet** (`data/processed/`).
6. **Self-Healing Cloud Bootstrap (`src/data/bootstrap.py`):** `ensure_ready()` runs once per session via `@st.cache_resource`—syncing `st.secrets`, seeding Delhi & Mumbai 90-day reference benchmarks if `data/processed/` is empty, and training fast baseline ML models if `models/ml/*.pkl` is missing.

### Stage 3: Dual-Standard AQI Engine (`src/aqi/cpcb.py`, `src/aqi/us_epa.py`)
Both standards use piecewise-linear interpolation over official breakpoint brackets $[BP_{\text{lo}}, BP_{\text{hi}}]$ and index bounds $[I_{\text{lo}}, I_{\text{hi}}]$:
$$I_p = \text{round}\!\left(\frac{I_{\text{hi}} - I_{\text{lo}}}{BP_{\text{hi}} - BP_{\text{lo}}} (C_p - BP_{\text{lo}}) + I_{\text{lo}}\right), \qquad \text{AQI} = \max_{p}(I_p)$$
- **Why Both?** A PM2.5 concentration of `60 µg/m³` is **Satisfactory (`AQI 100`)** under Indian CPCB (2014) but **Unhealthy (`AQI 153`)** under US EPA (2018), and **4× above** the WHO 24-hour guideline (`15 µg/m³`).
- **Epistemic Honesty:** `is_complete` is `True` only if $\ge 3$ pollutants are monitored including PM2.5 or PM10.

### Stage 4: Leakage-Free Feature & Sequence Engineering (`feature_engineering.py`, `sequence_builder.py`)
Transforms raw hourly series into **34 strictly causal features** (and `(N, 24, 1)` PyTorch sliding-window tensors):
1. **Calendar & Cyclical Harmonics (`11` features):** `hour`, `day_of_week`, `day_of_month`, `month`, `is_weekend`, plus `sin`/`cos` pairs (`hour_sin`, `hour_cos`, `dow_sin`, `dow_cos`, `month_sin`, `month_cos`) so `23:00` and `00:00` sit adjacent on the unit circle.
2. **Autoregressive Lags (`7` features):** `lag_1`, `lag_2`, `lag_3`, `lag_6`, `lag_12`, `lag_24`, `lag_48`.
3. **Shifted Rolling Moments (`12` features):** `rolling_mean`, `rolling_std`, `rolling_min`, `rolling_max` over `3, 6, 12, 24` hours—computed strictly on `target.shift(1)` so zero information from $y_t$ leaks into $X_t$.
4. **Momentum & Ratios (`4` features):** `diff_1` ($y_{t-1} - y_{t-2}$), `trend_24` ($y_{t-1} - y_{t-25}$), `pct_change_1`, `ratio_to_rolling_24`.

### Stage 5: 14-Model Chronological Benchmarking (`src/ml/`, `src/dl/`)
Every model uses the exact same chronological split (**70% earliest Train / 15% middle Val / 15% latest Test**, scalers fitted strictly on Train):
- **3 Naive Baselines:** `Persistence` ($\hat{y}_t = y_{t-1}$), `Historical Mean`, `Seasonal Naive (24h)` ($\hat{y}_t = y_{t-24}$).
- **6 Tabular ML Models (`sklearn` + `xgboost`):** `LinearRegression`, `Ridge (alpha=1.0)`, `RandomForest`, `ExtraTrees`, `HistGradientBoosting`, `XGBoost`.
- **4 PyTorch Deep Sequence Models:**
  - `LSTMForecaster` (2-layer LSTM, `hidden=64`)
  - `GRUForecaster` (2-layer GRU, `hidden=64`, 25% fewer parameters)
  - `TCNForecaster` (3-block Dilated Causal Conv1d with `Chomp1d` slicing and dilations `1, 2, 4`, receptive field = `29h > 24h` lookback)
  - `TransformerForecaster` (2-layer Encoder-only Transformer, `d_model=64`, `nhead=4`, sinusoidal positional encoding)

### Stage 6: Key Empirical Results (Real Data, Zero Fabrication)
1. **Live OpenAQ v3 Indian Stations (Oct–Nov 2026, `2,157` raw / `1,907` valid hourly rows):**
   - **R K Puram, Delhi (ID `17`):** `639` valid hrs | Mean `177.81 ± 95.74 µg/m³` | Peak `501.00 µg/m³` | WHO breach `98.6%` | Indian NAAQS breach `92.3%`
   - **Talkatora, Lucknow (ID `407`):** `641` valid hrs | Mean `85.64 ± 50.82 µg/m³` | Peak `265.00 µg/m³` | WHO breach `92.2%` | NAAQS breach `68.3%`
   - **Zoo Park, Hyderabad (ID `2456`):** `627` valid hrs | Mean `52.71 ± 19.43 µg/m³` | Peak `87.00 µg/m³` | WHO breach `97.4%` | NAAQS breach `36.0%`
2. **Controlled 90-Day Benchmark (`n = 2,161`, Delhi Anand Vihar):**
   - **Top ML (1-step):** `LinearRegression` (`MAE = 9.449`, `RMSE = 11.947`, `R² = 0.906`), `Ridge` (`9.457`, `0.906`), `RandomForest` (`9.930`, `0.898`), `HistGradientBoosting` (`10.149`, `0.896`), `XGBoost` (`10.319`, `0.888`), `ExtraTrees` (`10.575`, `0.886`).
   - **PyTorch DL (1-step):** `Transformer` (`MAE = 9.580`, `RMSE = 12.124`, `R² = 0.903`), `GRU` (`10.161`, `0.889`), `LSTM` (`10.838`, `0.878`), `TCN` (`11.851`, `0.858`).
   - **Multi-Step (`h=24`):** `LSTM` (`MAE = 30.288`, `R² = 0.094`) vs `Seasonal Naive` (`30.966`, `R² = 0.008`) — proving univariate models need meteorological covariates (wind, mixing height) for multi-day horizons.
3. **Key Scientific Finding — Live Delhi Non-Stationarity (`n = 639`):**
   - `LinearRegression` (`MAE = 23.803`, `R² = 0.854`) and `Ridge` (`24.714`, `0.839`) beat `RandomForest` (`26.534`), `ExtraTrees` (`31.829`), `HistGB` (`32.799`), and `XGBoost` (`33.479`) by `10%–29%` (`57.1%` better than `Seasonal Naive` `55.515`).
   - **Why?** Regression tree leaves can only output weighted averages inside $[\min(y_{\text{train}}), \max(y_{\text{train}})]$, so they saturate during unseen November `501 µg/m³` smog spikes; linear slopes on `lag_1` and `diff_1` extrapolate smoothly.

### Stage 7: Explainable AI, Spatial Hotspots, Health & Automated Reporting
- **Explainable AI (`src/explainability/feature_importance.py`):** Unwraps `StandardScaler` pipelines before running `TreeExplainer`/`LinearExplainer`. TreeSHAP confirms `lag_1` (`26.91 µg/m³` mean `|SHAP|`, `74.4%` share), `hour_sin` (`2.58`), `hour` (`2.09`), and `trend_24` (`1.39`) match diurnal boundary-layer physics.
- **Spatial Hotspots (`Page 07`):** MapLibre `px.scatter_map` (`carto-darkmatter`), automatic geographic zone classification, and exact great-circle Haversine distance matrix ($R = 6371\text{ km}$).
- **11-Entrypoint Streamlit UI (`app.py` + `pages/01..10`):** Full interactive dashboard covering Data Explorer, Pollution Analytics, AQI Intelligence, Forecasting Studio, Model Benchmarking, Explainable AI, Spatial Hotspots, Health Risk & Advisory, Research Reports, and System Diagnostics.
- **Quality Assurance (`tests/`):** `46 / 46` automated `pytest` tests passing (AQI boundaries, validation/cleaning, 34-feature/tensor shapes, ML/DL training, OpenAQ v3 mocks, SHAP, reporting exports, Cloud bootstrap, MapLibre charts, and headless `AppTest` rendering of all 11 UI files).
