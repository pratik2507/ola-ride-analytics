"""Charts used in the README, drawn from reports/tables.   Run:  python src/figures.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
T, OUT = ROOT / "reports" / "tables", ROOT / "reports" / "figures"
RUST, BLUE, QUIET, INK, MUTED = "#b5482a", "#2f6f9f", "#d9c9c0", "#1f1e1a", "#6b675f"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#cfcbc2", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "ytick.left": False, "figure.dpi": 160})


def titled(ax, title, sub):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=26)
    ax.text(0, 1.035, sub, transform=ax.transAxes, color=MUTED, fontsize=9.5)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def demand_by_hour():
    d = pd.read_csv(T / "02_demand_vs_revenue_by_hour.csv")
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 6.2), sharex=True, height_ratios=[1.25, 1])
    a.bar(d.hour, d.bookings, width=.78, color=[RUST if r <= 3 else QUIET for r in d.demand_rank])
    titled(a, "Demand peaks in the evening, 5 to 8 pm", "Bookings by hour of day, 2025 (three busiest hours highlighted)")
    for h, v, r in zip(d.hour, d.bookings, d.demand_rank):
        if r <= 3:
            a.text(h, v + 60, f"{v:,}", ha="center", fontsize=9)
    b.plot(d.hour, d.avg_fare, color=RUST, lw=2)
    titled(b, "The average fare is highest before dawn", "Average fare per completed ride, ₹ (axis starts at ₹120)")
    b.set_ylim(120, 182)
    top = d.loc[d.avg_fare.idxmax()]
    b.plot(top.hour, top.avg_fare, "o", ms=8, color=RUST, mec="white", mew=2)
    b.annotate(f"₹{top.avg_fare:.0f} at {int(top.hour)} am", (top.hour, top.avg_fare), xytext=(8, 2), textcoords="offset points", fontsize=9)
    b.set_xticks(range(0, 24, 2), [f"{h:02d}:00" for h in range(0, 24, 2)])
    for ax in (a, b):
        ax.grid(axis="y", color="#eceae4", lw=.8); ax.set_axisbelow(True)
    save(fig, "demand_by_hour")


def vehicle_mix():
    d = pd.read_csv(T / "05_vehicle_performance.csv").sort_values("revenue_share_pct")
    fig, ax = plt.subplots(figsize=(9, 3.9))
    y = range(len(d))
    ax.hlines(y, d.booking_share_pct, d.revenue_share_pct, color="#cfcbc2", lw=2, zorder=1)
    ax.scatter(d.booking_share_pct, y, s=95, color=BLUE, edgecolor="white", lw=2, label="Share of bookings", zorder=2)
    ax.scatter(d.revenue_share_pct, y, s=95, color=RUST, edgecolor="white", lw=2, label="Share of revenue", zorder=2)
    for i, (bk, rv) in enumerate(zip(d.booking_share_pct, d.revenue_share_pct)):
        left, right = sorted([bk, rv])
        ax.text(left - .55, i, f"{left:.1f}%", ha="right", va="center", fontsize=9)
        ax.text(right + .55, i, f"{right:.1f}%", ha="left", va="center", fontsize=9)
    ax.set_yticks(y, d.vehicle_type, color=INK); ax.set_xlim(5, 34); ax.xaxis.set_major_formatter("{x:.0f}%")
    ax.grid(axis="x", color="#eceae4", lw=.8); ax.set_axisbelow(True)
    titled(ax, "Prime SUV earns almost double its share of bookings", "Share of bookings against share of revenue, by vehicle type")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    save(fig, "vehicle_mix")


def heatmap():
    d = pd.read_csv(T / "03_demand_by_weekday_hour.csv").pivot(index="weekday", columns="hour", values="avg_bookings")
    d = d.loc[["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]]
    fig, ax = plt.subplots(figsize=(9, 3.5))
    im = ax.pcolormesh(d.to_numpy(), cmap=LinearSegmentedColormap.from_list("rust", ["#faf4f0", "#e0a58f", RUST, "#5f1f0f"]), edgecolor="white", lw=1.5)
    ax.invert_yaxis(); ax.set_yticks([i + .5 for i in range(7)], d.index, color=INK)
    ax.set_xticks([h + .5 for h in range(0, 24, 3)], [f"{h:02d}:00" for h in range(0, 24, 3)]); ax.spines["bottom"].set_visible(False); ax.tick_params(length=0)
    titled(ax, "Weekdays have two rush hours, weekends have one long evening", "Average bookings per day, by weekday and hour")
    fig.colorbar(im, ax=ax, pad=.015, shrink=.9).outline.set_visible(False)
    save(fig, "demand_heatmap")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    demand_by_hour(); vehicle_mix(); heatmap()
