import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import jarque_bera
from statsmodels.tsa.stattools import acf, adfuller
from statsmodels.stats.diagnostic import acorr_ljungbox
from pathlib import Path


def download_index_data(
    tickers: dict[str, Path],
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    data = {}
    for name, path in tickers.items():
        df = pd.read_csv(path, usecols=["Data", "Zamkniecie"])
        df = df.rename(columns={"Data": "Date", "Zamkniecie": "Close"})
        df["Date"] = pd.to_datetime(df["Date"])
        data[name] = df.set_index("Date")["Close"]

    prices = pd.DataFrame(data).sort_index()
    prices.index.name = "Date"
    if start is not None:
        prices = prices.loc[prices.index >= pd.Timestamp(start)]
    if end is not None:
        prices = prices.loc[prices.index <= pd.Timestamp(end)]
    return prices


def compute_log_returns(prices: pd.DataFrame, in_percent: bool = True) -> pd.DataFrame:
    returns = np.log(prices / prices.shift(1))
    if in_percent:
        returns = returns * 100
    return returns.dropna()


def run_descriptive_and_stationarity_tests(returns: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in returns.columns:
        s = returns[col].dropna()
        jb_stat, jb_p = jarque_bera(s)
        adf_result = adfuller(s, autolag="AIC", result_object=True)

        rows.append({
            "Index": col,
            "N": len(s),
            "Mean (%)": s.mean(),
            "Std (%)": s.std(),
            "Min (%)": s.min(),
            "Max (%)": s.max(),
            "Skewness": s.skew(),
            "Excess Kurtosis": s.kurt(),
            "JB p-val": jb_p,
            "ADF stat": adf_result.statistic,
            "ADF p-val": adf_result.pvalue,
        })
    return pd.DataFrame(rows).set_index("Index")


def plot_returns_with_events(
        returns: pd.DataFrame,
        events: dict[str, str],
        figsize: tuple[int, int] = (14, 8),
        ncols: int = 2,
):
    sns.set_theme(style="whitegrid", context="notebook")
    palette = sns.color_palette("deep", n_colors=len(returns.columns))

    n_assets = len(returns.columns)
    nrows = (n_assets + ncols - 1) // ncols

    fig, axes = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=figsize,
        sharex=True,
        sharey=True,
    )
    axes = axes.flatten() if n_assets > 1 else [axes]

    y_min = returns.min().min()
    y_max = returns.max().max()
    y_pad = (y_max - y_min) * 0.12
    ylim = (y_min - y_pad, y_max + y_pad)

    for i, col in enumerate(returns.columns):
        ax = axes[i]
        sns.lineplot(
            x=returns.index,
            y=returns[col],
            ax=ax,
            color=palette[i],
            linewidth=0.75,
            alpha=0.9,
        )
        ax.axhline(0, color="#333333", linewidth=0.8, linestyle="-", alpha=0.6)
        ax.set_ylim(ylim)

        for label, date in events.items():
            dt = pd.to_datetime(date)
            ax.axvline(dt, color="#d62728", linestyle="--", linewidth=1, alpha=0.75)
            if i < ncols:
                ax.text(
                    dt,
                    ylim[1] * 0.96,
                    f" {label}",
                    color="#d62728",
                    fontsize=8,
                    fontweight="bold",
                    rotation=90,
                    va="top",
                    ha="left",
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.7),
                    )

        ax.set_title(col, fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel("")
        ax.set_ylabel("Log-Return (%)" if i % ncols == 0 else "")
        sns.despine(ax=ax, top=True, right=True)

    for j in range(n_assets, len(axes)):
        axes[j].set_visible(False)

    fig.suptitle("Daily Log-Returns with Major Market Events", fontsize=15, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.show()


def test_iid_ljung_box(returns: pd.DataFrame, lags: list[int] = [10, 20]) -> pd.DataFrame:
    rows = []
    for col in returns.columns:
        s = returns[col].dropna()
        lb_ret = acorr_ljungbox(s, lags=lags, return_df=True)
        lb_sq = acorr_ljungbox(s ** 2, lags=lags, return_df=True)

        row = {"Index": col}
        for lag in lags:
            row[f"LB r_t (lag {lag}) p-val"] = lb_ret.loc[lag, "lb_pvalue"]
            row[f"LB r_t^2 (lag {lag}) p-val"] = lb_sq.loc[lag, "lb_pvalue"]
        rows.append(row)
    return pd.DataFrame(rows).set_index("Index")


def plot_acf_diagnostics(returns: pd.DataFrame, lags: int = 30):
    if lags < 1:
        raise ValueError("lags must be at least 1 to display lag 1.")

    sns.set_theme(style="whitegrid", context="notebook")
    palette = sns.color_palette("deep", n_colors=len(returns.columns))

    for squared, title, ylabel in (
        (False, "Autocorrelation of Returns", "ACF"),
        (True, "Autocorrelation of Squared Returns", "ACF"),
    ):
        fig, axes = plt.subplots(
            nrows=2,
            ncols=2,
            figsize=(14, 8),
            sharex=True,
            sharey=True,
        )
        axes = axes.flatten()

        for ax, color, col in zip(axes, palette, returns.columns):
            series = returns[col].dropna()
            if squared:
                series = series ** 2
            acf_result = acf(series, nlags=lags, alpha=0.05, fft=True, result_object=True)
            values = acf_result.acf
            confidence = acf_result.confint
            displayed_lags = np.arange(1, len(values))
            if len(displayed_lags):
                lower = confidence[displayed_lags, 0]
                upper = confidence[displayed_lags, 1]
                sns.lineplot(
                    x=displayed_lags,
                    y=values[displayed_lags],
                    ax=ax,
                    color=color,
                    marker="o",
                    linewidth=1.8,
                    markersize=5,
                )
                ax.vlines(
                    displayed_lags,
                    lower,
                    upper,
                    color=color,
                    alpha=0.45,
                    linewidth=0.8,
                )

            ax.axhline(0, color="#333333", linewidth=0.9)
            ax.set(
                title=col,
                xlabel="Lag (trading days)",
                ylabel=ylabel,
                xlim=(0.5, lags + 0.5),
            )
            ax.set_xticks(np.arange(1, lags + 1, 4))
            ax.grid(axis="y", alpha=0.3)
            sns.despine(ax=ax, top=True, right=True)

        for ax in axes[len(returns.columns):]:
            ax.set_visible(False)

        fig.suptitle(title, fontsize=14, fontweight="bold")
        fig.tight_layout()
        plt.show()