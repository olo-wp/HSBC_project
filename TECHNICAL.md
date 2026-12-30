# Technical Documentation: Data Acquisition & Descriptive Analysis

## Overview

This module handles descriptive analysis of daily index prices stored in local CSV files. It computes logarithmic returns, runs Jarque-Bera, Augmented Dickey-Fuller (ADF), and Ljung-Box tests, and plots returns and autocorrelation diagnostics.

The visualization script saves the computed returns to `cee_log_returns.csv` for downstream analysis.

### Index and CSV Mapping

| Index name used in output | CSV path |
| :--- | :--- |
| **WIG20TR** | `data/wig20tr_d.csv` |
| **PX** | `data/^px_d.csv` |
| **BUX** | `data/^bux_d.csv` |
| **DAX** | `data/^dax_d.csv` |

Each input CSV must contain `Data` and `Zamkniecie` columns. The loader uses these as the date and closing-price fields.

## Setup & Installation

1. **Create a virtual environment (`.venv`)**

   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     ```
   * **Windows:**
     ```bash
     python -m venv .venv
     ```

2. **Activate the virtual environment**

   * **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     ```
   * **Windows (Command Prompt / CMD):**
     ```bash
     .venv\Scripts\activate.bat
     ```
   * **Windows (PowerShell):**
     ```bash
     .venv\Scripts\Activate.ps1
     ```

   *(To deactivate the environment later, run `deactivate`.)*

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

## Function Reference

### 1. `download_index_data(tickers, start=None, end=None)`

Reads the `Data` and `Zamkniecie` fields from each index CSV and combines closing prices into a date-indexed table. Dates are parsed as pandas datetimes; the output index is named `Date`.

* **Parameters:**

  * `tickers` (`dict[str, Path]`): Mapping of readable index names to CSV file paths, e.g., `{"WIG20": Path("data/wig20_d.csv")}`.

  * `start` (`str`, optional): Inclusive start date in `YYYY-MM-DD` format.

  * `end` (`str`, optional): Inclusive end date in `YYYY-MM-DD` format.

* **Returns:** `pd.DataFrame` indexed by `Date`, with one closing-price column per mapping key, sorted by date. Missing values are retained where a CSV has no observation for a date.

### 2. `compute_log_returns(prices, in_percent=True)`

Computes daily logarithmic returns using:

$$
r_t = \ln\left(\frac{P_t}{P_{t-1}}\right)
$$

* **Parameters:**

  * `prices` (`pd.DataFrame`): Output DataFrame from `download_index_data`.

  * `in_percent` (`bool`, default=`True`): If `True`, multiplies returns by `100` (recommended for numerical stability when fitting GARCH models with the `arch` library).

* **Returns:** `pd.DataFrame` containing log-returns, with rows containing any missing return removed (including the initial `NaN` row).

### 3. `run_descriptive_and_stationarity_tests(returns)`

Generates a summary table of descriptive statistics and **normality** and **stationarity** tests for each index. Missing values are dropped separately for each index before testing.

* **Parameters:**

  * `returns` (`pd.DataFrame`): Log-returns DataFrame.

* **Returns:** `pd.DataFrame` indexed by index name containing:

  * `N`: Number of valid observations.

  * `Mean (%)`, `Std (%)`, `Min (%)`, `Max (%)`: Basic distributional metrics.

  * `Skewness` & `Excess Kurtosis`: Asymmetry and tail heaviness (`Excess Kurtosis > 0` indicates fat tails).

  * `JB p-val`: **Jarque-Bera** test p-value ($H_0$: normality).

  * `ADF stat` & `ADF p-val`: **Augmented Dickey-Fuller (ADF)** test statistic and p-value ($H_0$: unit root / non-stationarity).

The ADF test selects the lag length using AIC (`autolag="AIC"`).

### 4. `plot_returns_with_events(returns, events, figsize=(14, 8), ncols=2)`

Plots daily log-returns with a separate subplot per index, using a shared y-axis and a Seaborn `whitegrid` theme. Vertical dashed lines mark the supplied events. With four indices and the default `ncols=2`, the result is a 2-by-2 grid.

* **Parameters:**

  * `returns` (`pd.DataFrame`): Log-returns DataFrame.

  * `events` (`dict[str, str]`): Dictionary of event labels and dates (`YYYY-MM-DD`), e.g., `{"Ukraine War": "2022-02-24", "Energy Crisis": "2022-08-26"}`.

  * `figsize` (`tuple[int, int]`, default=`(14, 8)`): Figure dimensions.

  * `ncols` (`int`, default=`2`): Number of subplot columns.

* **Returns:** `None` (displays plots using `matplotlib`).

### 5. `test_iid_ljung_box(returns, lags=[10, 20])`

Runs the **Ljung-Box test** on both:

* Raw returns ($r_t$) to test for autocorrelation.

* Squared returns ($r_t^2$) to test for autocorrelation in squared returns, which can indicate volatility clustering.

* **Parameters:**

  * `returns` (`pd.DataFrame`): Log-returns DataFrame.

  * `lags` (`list[int]`, default=`[10, 20]`): Lag lengths to evaluate.

* **Returns:** `pd.DataFrame` indexed by index name with Ljung-Box p-values for both $r_t$ and $r_t^2$ at each lag.

### 6. `plot_acf_diagnostics(returns, lags=30)`

Displays two figures: one for raw returns ($r_t$), and one for squared returns ($r_t^2$). Each figure contains a 2-by-2 grid with a separate subplot per index, with shared axes. The plot starts at lag 1; only lag 0 is omitted. Vertical intervals show the 95% confidence intervals returned by `statsmodels` for each displayed ACF estimate; intervals containing zero indicate estimates that are not distinguishable from zero at that nominal level. This is a diagnostic, not by itself proof of a model being appropriate.

* **Parameters:**

  * `returns` (`pd.DataFrame`): Log-returns DataFrame.

  * `lags` (`int`, default=`30`): Maximum number of lags to display.

* **Returns:** `None` (displays two figures using Matplotlib and Seaborn).

* **Raises:** `ValueError` if `lags` is less than 1.

## Quick Usage Example

```python
from pathlib import Path
from data_analysis import (
    download_index_data,
    compute_log_returns,
    run_descriptive_and_stationarity_tests,
    plot_returns_with_events,
    test_iid_ljung_box,
    plot_acf_diagnostics,
)

tickers = {
    "WIG20TR": Path("data/wig20tr_d.csv"),
    "PX": Path("data/^px_d.csv"),
    "BUX": Path("data/^bux_d.csv"),
    "DAX": Path("data/^dax_d.csv"),
}

events = {
    "Ukraine War": "2022-02-24",
    "Energy Crisis": "2022-08-26",
    "US Tariffs": "2025-04-02",
}

# Load local CSV data & compute log-returns
prices = download_index_data(tickers, start="2021-01-01", end="2026-01-01")
returns = compute_log_returns(prices, in_percent=True)

# Export the returns
returns.to_csv("cee_log_returns.csv")

print(run_descriptive_and_stationarity_tests(returns))
plot_returns_with_events(returns, events)
print(test_iid_ljung_box(returns, lags=[10, 20]))
plot_acf_diagnostics(returns, lags=30)
```

### Loading the Exported Returns CSV

```python
import pandas as pd

returns = pd.read_csv("cee_log_returns.csv", index_col=0, parse_dates=True)
```