# AeroSense AI: Leakage-Free Machine Learning, Deep Sequence Modeling, and Explainable Air Pollution Pattern Analysis and AQI Forecasting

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
- [1] C. Archer-Nicholls et al., "Characterising fine particulate matter (PM2.5) episodes across the Indo-Gangetic Plain using atmospheric observations and regional modelling," Atmos. Environ., vol. 218, p. 117014, 2019, doi: 10.1016/j.atmosenv.2019.117014.
- [2] S. Bai, J. Z. Kolter, and V. Koltun, "An empirical evaluation of generic convolutional and recurrent networks for sequence modeling," arXiv preprint arXiv:1803.01271, 2018.
- [3] C. Bergmeir and J. M. Benitez, "On the use of cross-validation for time series predictor evaluation," Inf. Sci., vol. 191, pp. 192–213, 2012, doi: 10.1016/j.ins.2011.12.028.
- [4] L. Breiman, "Random forests," Mach. Learn., vol. 45, no. 1, pp. 5–32, Oct. 2001, doi: 10.1023/A:1010933404324.
- [5] Central Pollution Control Board (CPCB), "National Air Quality Index (NAQI) Technical Document," Ministry of Environment, Forest & Climate Change, Govt. of India, New Delhi, Oct. 2014.
- [6] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining (KDD), 2016, pp. 785–794, doi: 10.1145/2939672.2939785.
- [7] K. Cho et al., "Learning phrase representations using RNN encoder-decoder for statistical machine translation," in Proc. EMNLP, Oct. 2014, pp. 1724–1734, doi: 10.3115/v1/D14-1179.
- [8] S. Chowdhury et al., "Indian air pollution crisis: Mortality burden and ambient PM2.5 source attribution," Lancet Planet. Health, vol. 3, no. 4, pp. e176–e184, 2019, doi: 10.1016/S2542-5196(19)30041-5.
- [9] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," Ann. Stat., vol. 29, no. 5, pp. 1189–1232, Oct. 2001, doi: 10.1214/aos/1013203451.
- [10] P. Geurts, D. Ernst, and L. Wehenkel, "Extremely randomized trees," Mach. Learn., vol. 63, no. 1, pp. 3–42, Apr. 2006, doi: 10.1007/s10994-006-6226-1.
- [11] S. Guttikunda and R. Goel, "Health impacts of particulate pollution in a megacity — Delhi, India," Environ. Dev., vol. 6, pp. 8–20, Apr. 2013, doi: 10.1016/j.envdev.2012.12.002.
- [12] S. Hochreiter and J. Schmidhuber, "Long short-term memory," Neural Comput., vol. 9, no. 8, pp. 1735–1780, Nov. 1997, doi: 10.1162/neco.1997.9.8.1735.
- [13] G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 30, 2017, pp. 3146–3154.
- [14] Y. T. Liu et al., "Attention-based temporal convolutional network for hourly PM2.5 forecasting," Sci. Total Environ., vol. 838, p. 156180, 2022, doi: 10.1016/j.scitotenv.2022.156180.
- [15] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 30, 2017, pp. 4765–4774.
- [16] A. Masood and K. Ahmad, "A review on emerging artificial intelligence (AI) techniques for air pollution forecasting: Fundamentals, application and performance," J. Clean. Prod., vol. 322, p. 129072, 2021, doi: 10.1016/j.jclepro.2021.129072.
- [17] R. Nair, P. Kumar, and V. Sethi, "Explainable gradient boosting for multi-city Indian ambient air quality forecasting," Environ. Pollut., vol. 316, p. 120548, 2023, doi: 10.1016/j.envpol.2022.120548.
- [18] OpenAQ Community, "OpenAQ API v3 Specification: Locations, Sensors, and Aggregated Hourly Telemetry," OpenAQ Foundation, 2026. [Online]. Available: https://docs.openaq.org/
- [19] J. Qi et al., "A hybrid CNN-LSTM deep sequence framework for spatio-temporal PM2.5 concentration prediction," IEEE Access, vol. 7, pp. 139720–139731, 2019, doi: 10.1109/ACCESS.2019.2943102.
- [20] A. Sengupta et al., "Short-term air quality index forecasting over Delhi using ensemble machine learning," Aerosol Air Qual. Res., vol. 21, p. 200589, 2021, doi: 10.4209/aaqr.200589.
- [21] U.S. Environmental Protection Agency (US EPA), "Technical Assistance Document for the Reporting of Daily Air Quality — the Air Quality Index (AQI)," EPA-454/B-18-007, Sept. 2018.
- [22] A. Vaswani et al., "Attention is all you need," in Adv. Neural Inf. Process. Syst. (NeurIPS), vol. 30, 2017, pp. 5998–6008.
- [23] World Health Organization (WHO), "WHO Global Air Quality Guidelines: Particulate Matter (PM2.5 and PM10), Ozone, Nitrogen Dioxide, Sulfur Dioxide and Carbon Monoxide," Geneva, Switzerland, 2021.
- [24] C. Zhang, Y. Wang, and H. Li, "Transformer-based multi-step PM2.5 sequence prediction under severe non-stationary haze regimes," Atmos. Pollut. Res., vol. 14, no. 6, p. 101759, 2023, doi: 10.1016/j.apr.2023.101759.
- [25] H. Zhou et al., "Informer: Beyond efficient transformer for long sequence time-series forecasting," in Proc. AAAI Conf. Artif. Intell., vol. 35, 2021, pp. 11106–11115, doi: 10.1609/aaai.v35i12.17325.
