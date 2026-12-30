from data_analysis import download_index_data, compute_log_returns, run_descriptive_and_stationarity_tests, plot_returns_with_events, test_iid_ljung_box, plot_acf_diagnostics
from pathlib import Path

stooq_tickers = {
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

prices = download_index_data(stooq_tickers, start="2021-01-01", end="2026-01-01")
returns = compute_log_returns(prices, in_percent=True)

returns.to_csv("cee_log_returns.csv")

print(run_descriptive_and_stationarity_tests(returns))
plot_returns_with_events(returns, events)
print(test_iid_ljung_box(returns, lags=[10, 20]))
plot_acf_diagnostics(returns, lags=30)
