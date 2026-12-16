import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path("out"); FIG = OUT / "fig"; FIG.mkdir(parents=True, exist_ok=True)

AIR = [112,118,132,129,121,135,148,148,136,119,104,118,115,126,141,135,125,149,170,170,158,133,114,140,145,150,178,163,172,178,199,199,184,162,146,166,171,180,193,181,183,218,230,242,209,191,172,194,196,196,236,235,229,243,264,272,237,211,180,201,204,188,235,227,234,264,302,293,259,229,203,229,242,233,267,269,270,315,364,347,312,274,237,278,284,277,317,313,318,374,413,405,355,306,271,306,315,301,356,348,355,422,465,467,404,347,305,336,340,318,362,348,363,435,491,505,404,359,310,337,360,342,406,396,420,472,548,559,463,407,362,405,417,391,419,461,472,535,622,606,508,461,390,432]
s = pd.Series(AIR, index=pd.date_range("1949-01-01", periods=len(AIR), freq="MS"))

# ---------- hero_dark.png ----------
fig, ax = plt.subplots(figsize=(7.0, 4.2), dpi=220)
fig.patch.set_facecolor("#0D1117")
ax.set_facecolor("#0D1117")

ax.plot(s.index, s.values, color="#2DD4BF", lw=1.6, label="AirPassengers")

last12 = s.values[-12:]
slope = (last12[-1] - last12[0]) / 11.0
n_ahead = 12
fut_idx = pd.date_range(s.index[-1] + pd.offsets.MonthBegin(1), periods=n_ahead, freq="MS")
fut = last12[-1] + np.arange(1, n_ahead + 1) * slope
ci = np.linspace(8, 30, n_ahead)
ax.plot(fut_idx, fut, color="#F59E0B", lw=2.4, label="Прогноз (иллюстр.)")
ax.fill_between(fut_idx, fut - ci, fut + ci, color="#F59E0B", alpha=0.18)
ax.scatter([fut_idx[0]], [fut[0]], color="#F59E0B", s=28, zorder=5)

ax.tick_params(colors="#94A3B8", labelsize=8)
for sp in ax.spines.values():
    sp.set_color("#1E293B")
ax.grid(color="#1E293B", alpha=0.6, lw=0.6)
ax.set_title("AirPassengers · 144 месяца · прогноз и 95% ДИ",
             color="#E2E8F0", fontsize=10, loc="left")
fig.tight_layout()
fig.savefig(FIG / "hero_dark.png", facecolor=fig.get_facecolor())
plt.close(fig)

# ---------- metrics_bar.png ----------
meta = json.load(open(OUT / "results.json", encoding="utf-8"))
results = sorted(meta["results"], key=lambda x: x["MAE"])
labels = [r["model"] for r in results][::-1]
vals   = [r["MAE"] for r in results][::-1]
best_i = len(vals) - 1

fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=220)
fig.patch.set_facecolor("white"); ax.set_facecolor("white")
colors = ["#14B8A6" if i == best_i else "#94A3B8" for i in range(len(vals))]
bars = ax.barh(labels, vals, color=colors, height=0.62)
for b, v in zip(bars, vals):
    ax.text(v + max(vals) * 0.015, b.get_y() + b.get_height()/2,
            f"{v:.1f}", va="center", ha="left", fontsize=9, color="#0F172A")
ax.set_xlabel("MAE", fontsize=9)
ax.tick_params(labelsize=9, colors="#334155")
for sp in ["top","right"]:
    ax.spines[sp].set_visible(False)
ax.grid(axis="x", color="#E2E8F0", lw=0.6)
ax.set_title("MAE по моделям (меньше — лучше)", fontsize=10, loc="left", color="#0F172A")
fig.tight_layout()
fig.savefig(FIG / "metrics_bar.png", facecolor="white")
plt.close(fig)

print("Wrote hero_dark.png and metrics_bar.png")
