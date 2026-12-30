# HSBC_project

## Temat:
„Europa Środkowo-Wschodnia i sąsiedzi pod presją geopolityki”

Dobór indeksów: WIG20 (Polska), PX (Czechy), BUX (Węgry) oraz dla punktu odniesienia DAX (Niemcy) lub Euro Stoxx 50.

Główny motyw (angle): Analiza reakcji modeli VaR na wybuch wojny w Ukrainie (luty 2022) oraz kolejne napięcia energetyczne i polityczne w regionie. Zbadanie, jak szybko klasyczny VaR Historyczny „zapomina” szok wojenny (porównanie okna 250-dniowego i 500-dniowego) w porównaniu do modelu z korektą zmienności GARCH.

Element dodatkowy do sekcji „Enhancements”: Omówienie problemu niestacjonarności (test ADF) i tzw. ghost effects (efektu ducha) w VaR Historycznym, gdy ekstremalne spadki z 2022 r. wypadają z okna 250- lub 500-dniowego.

## Indeksy:

 - WIG20
 - PX
 - BUX
 - DAX

## Wybrane zdażenia, można coś dodać jak bedzie potrzeba:
 - "Ukraine War": "2022-02-24"
 -  "Energy Crisis": "2022-08-26"
 -  "US Tariffs": "2025-04-02"

## Workflow i przypisanie pracy

### Data Acquisition & Descriptive Analysis (OLGIERD ZYGMUNT)
 - Obtain financial data, compute log-returns rt = ln(Pt/Pt−1)
 - Visualize returns with time series plots; discuss structural breaks linked to real events (COVID-19, geopolitical crises)
 - Test IID property: Ljung-Box test, autocorrelation plots, volatility clustering analysis

### VaR Estimator Development (MICHAL KRZYWICKI)
 - Propose 1% daily VaR models: parametric (Gaussian, GARCH), non-parametric (Historical Simulation)
 - Compare estimators: VaRα = {µt−zασt,F−1(α),etc.}
 - Discuss assumptions, window sizes (1yr vs 5yr), estimation tradeoffs (stability vs responsiveness)

### Model Implementation & Risk Computation (DANIIL VERTEHEL)
 - Calculate rolling VaR estimates {VaRt}^T_{t=1}
 - Visualize VaR vs actual returns; highlight exceedances

### Backtesting & Performance Evaluation (MATEUSZ BRYLSKI)
 - Implement tests: Kupiec POF, Christoffersen’s conditional coverage, or other tests mentioned earlier
 - Compare the performance of the models and relate it back to the major events that influence financial markets; analyze lookback period impact
 - Quantify accuracy: Mean Quantile Score

### Model Comparison & Enhancement (ROBERT STAŃCZAK)
 - Select best performer via loss functions & regulatory tests
 - Discuss limitations (non-stationarity handling, tail underestimation)
 - Suggest improvements: EVT integration, regime-switching models, hybrid approaches


## PowerPoint
Every Team member should prepare 1-2 pages about their project part in the shared presentation below:

Link: [Prezentacja](https://docs.google.com/presentation/d/1HiQgCbswczgQVYRwIk408wucRXA_rwM0-ZaXv-1ziVw/edit?usp=sharing)

## Important Note:

Please add all libraries used in the project into requirementx.txt file
