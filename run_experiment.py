import json
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

OUT = Path("out")
OUT.mkdir(exist_ok=True)
FIG = OUT / "fig"
FIG.mkdir(exist_ok=True)
np.random.seed(42)

AIR_PASSENGERS = [
    112, 118, 132, 129, 121, 135, 148, 148, 136, 119, 104, 118,
    115, 126, 141, 135, 125, 149, 170, 170, 158, 133, 114, 140,
    145, 150, 178, 163, 172, 178, 199, 199, 184, 162, 146, 166,
    171, 180, 193, 181, 183, 218, 230, 242, 209, 191, 172, 194,
    196, 196, 236, 235, 229, 243, 264, 272, 237, 211, 180, 201,
    204, 188, 235, 227, 234, 264, 302, 293, 259, 229, 203, 229,
    242, 233, 267, 269, 270, 315, 364, 347, 312, 274, 237, 278,
    284, 277, 317, 313, 318, 374, 413, 405, 355, 306, 271, 306,
    315, 301, 356, 348, 355, 422, 465, 467, 404, 347, 305, 336,
    340, 318, 362, 348, 363, 435, 491, 505, 404, 359, 310, 337,
    360, 342, 406, 396, 420, 472, 548, 559, 463, 407, 362, 405,
    417, 391, 419, 461, 472, 535, 622, 606, 508, 461, 390, 432,
]


def load_series():
    s = pd.Series(
        AIR_PASSENGERS,
        index=pd.date_range("1949-01-01", periods=len(AIR_PASSENGERS), freq="MS"),
        name="AirPassengers",
    )
    s.index.freq = "MS"
    print("Loaded AirPassengers (hardcoded), n =", len(s))
    return s


s = load_series()

# ---------- EDA ----------
fig, axes = plt.subplots(3, 1, figsize=(12, 8))
axes[0].plot(s.index, s.values, color="steelblue")
axes[0].set_title(f"Временной ряд: {s.name}")
axes[0].set_ylabel("Значение")
axes[0].grid(alpha=0.3)
decomp = seasonal_decompose(s, model="multiplicative", period=12)
axes[1].plot(s.index, decomp.trend, color="darkorange")
axes[1].set_title("Тренд")
axes[1].grid(alpha=0.3)
axes[2].plot(s.index, decomp.seasonal, color="green")
axes[2].set_title("Сезонная компонента")
axes[2].grid(alpha=0.3)
plt.tight_layout()
fig.savefig(FIG / "eda.png", dpi=150)
plt.close(fig)

adf = adfuller(s.dropna(), autolag="AIC")
print("ADF stat:", adf[0], "p-value:", adf[1])

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
plot_acf(s, lags=36, ax=axes[0])
plot_pacf(s, lags=36, ax=axes[1], method="ywm")
plt.tight_layout()
fig.savefig(FIG / "acf_pacf.png", dpi=150)
plt.close(fig)

# ---------- split ----------
n_test = 24
train = s.iloc[:-n_test]
test = s.iloc[-n_test:]
print("train:", len(train), "test:", len(test))


def mape(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100)


def evaluate(name, y_true, y_pred):
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {"model": name, "MAE": round(mae, 3),
            "RMSE": round(rmse, 3), "MAPE": round(mape(y_true, y_pred), 3)}


results = []
preds = {}

# ---------- baselines ----------
naive = np.full(len(test), train.iloc[-1])
preds["Naive"] = naive
results.append(evaluate("Naive", test.values, naive))

season_vals = []
for idx in test.index:
    try:
        season_vals.append(float(s.loc[idx - pd.DateOffset(months=12)]))
    except KeyError:
        season_vals.append(float(train.iloc[-12]))
season_vals = np.array(season_vals)
preds["Seasonal Naive"] = season_vals
results.append(evaluate("Seasonal Naive", test.values, season_vals))

# ---------- ARIMA ----------
arima_pred = None
arima_ci_lower = arima_ci_upper = None
try:
    arima_fit = ARIMA(train, order=(2, 1, 2)).fit()
    fc = arima_fit.get_forecast(steps=len(test))
    arima_pred = fc.predicted_mean.values
    preds["ARIMA(2,1,2)"] = arima_pred
    results.append(evaluate("ARIMA(2,1,2)", test.values, arima_pred))
    ci = fc.conf_int(alpha=0.05)
    arima_ci_lower = ci.iloc[:, 0].values
    arima_ci_upper = ci.iloc[:, 1].values
except Exception as e:
    print("ARIMA failed:", e)


# ---------- ML ----------
def make_features(series, lags=(1, 2, 3, 12)):
    df = pd.DataFrame(index=series.index)
    df["y"] = series.values
    for L in lags:
        df[f"lag_{L}"] = series.shift(L).values
    df["month_sin"] = np.sin(2 * np.pi * series.index.month / 12)
    df["month_cos"] = np.cos(2 * np.pi * series.index.month / 12)
    df["roll_mean_3"] = series.shift(1).rolling(3).mean().values
    df["roll_mean_12"] = series.shift(1).rolling(12).mean().values
    return df.dropna()


full = make_features(s)
train_df = full.loc[full.index < test.index[0]]
test_df = full.loc[full.index >= test.index[0]]
X_train = train_df.drop(columns=["y"])
y_train = train_df["y"]
X_test = test_df.drop(columns=["y"])
y_test = test_df["y"]

for name, model in [
    ("Linear Regression", LinearRegression()),
    ("Random Forest", RandomForestRegressor(n_estimators=300, max_depth=6,
                                            random_state=42, n_jobs=-1)),
    ("Gradient Boosting", HistGradientBoostingRegressor(max_iter=300, max_depth=4,
                                                       learning_rate=0.05,
                                                       random_state=42)),
]:
    model.fit(X_train, y_train)
    yp = model.predict(X_test)
    preds[name] = yp
    results.append(evaluate(name, y_test.values, yp))

res_df = pd.DataFrame(results).sort_values("MAE")
res_df.to_csv(OUT / "metrics.csv", index=False)
print(res_df.to_string(index=False))

# ---------- forecast plot ----------
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(train.index[-48:], train.values[-48:], label="train", color="steelblue")
ax.plot(test.index, test.values, label="true", color="black", linewidth=2)
for name, p in preds.items():
    ax.plot(test.index, p, label=name, alpha=0.75)
if arima_ci_lower is not None:
    ax.fill_between(test.index, arima_ci_lower, arima_ci_upper,
                    color="orange", alpha=0.15, label="ARIMA 95% CI")
ax.legend(loc="upper left", fontsize=8)
ax.set_title("Прогнозы на тестовом периоде")
ax.grid(alpha=0.3)
plt.tight_layout()
fig.savefig(FIG / "forecasts.png", dpi=150)
plt.close(fig)

# ---------- feature importance ----------
rf = RandomForestRegressor(n_estimators=300, max_depth=6,
                           random_state=42, n_jobs=-1).fit(X_train, y_train)
imp = pd.Series(rf.feature_importances_, index=X_train.columns).sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(8, 4))
imp.plot.bar(ax=ax, color="teal")
ax.set_title("Feature importance (Random Forest)")
plt.tight_layout()
fig.savefig(FIG / "feature_importance.png", dpi=150)
plt.close(fig)

meta = {
    "dataset": s.name,
    "n_total": int(len(s)),
    "n_train": int(len(train)),
    "n_test": int(len(test)),
    "start": str(s.index.min().date()),
    "end": str(s.index.max().date()),
    "adf_stat": float(adf[0]),
    "adf_pvalue": float(adf[1]),
    "results": results,
}
with open(OUT / "results.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("Done. Results in out/")
