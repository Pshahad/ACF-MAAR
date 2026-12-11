"""Draw Figure 1 of the paper (weekly D^2 on the three real streams).

Reads the Part 2b outputs in results/monitoring and writes
results/monitoring/Figure1_weekly_D2.pdf.  Run from the repository root:

    python scripts/make_figure1.py
"""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MON = ROOT / "results" / "monitoring"

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})

changes = pd.read_csv(MON / "R4_self_starting_changes.csv", parse_dates=["change_week"])
streams = [("AEMO_NSW", "AEMO NSW"), ("Household", "Household"), ("ETTm1", "ETTm1")]

fig, axes = plt.subplots(3, 1, figsize=(7.2, 6.2))
for ax, letter, (key, label) in zip(axes, "abc", streams):
    w = pd.read_csv(MON / f"R1_{key}_weekly.csv", parse_dates=["start"])
    ok = ~w["skipped"].astype(bool)
    alert = w["alert@0.01"].astype(bool) & ok
    # control limit at alpha = 0.01 (Table 6); it separates the weeks that signalled from the rest
    limit = {"AEMO_NSW": 40, "Household": 109, "ETTm1": 261}[key]
    ax.plot(w.loc[ok, "start"], w.loc[ok, "D2"], color="0.35", lw=0.7, marker="o", ms=2.2,
            zorder=2, label="weekly $D^2$")
    ax.scatter(w.loc[alert, "start"], w.loc[alert, "D2"], s=22, facecolors="none",
               edgecolors="#C0392B", lw=0.9, zorder=3, label=r"signal at $\alpha$ = 0.01")
    ax.axhline(limit, color="#C0392B", lw=0.9, zorder=1, label="control limit")
    weeks = changes.loc[changes["dataset"] == key, "change_week"]
    for j, d in enumerate(weeks):
        ax.axvline(d, color="#1F4E9C", ls="--", lw=0.9, zorder=1,
                   label="confirmed change (self-starting chart)" if j == 0 else None)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{v:g}"))
    k = len(weeks)
    ax.set_title(f"{label}: {int(alert.sum())} of {int(ok.sum())} weeks signal, "
                 f"{k} confirmed change{'s' if k != 1 else ''}", loc="left")
    ax.set_ylabel("$D^2$ (log scale)")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.margins(x=0.01, y=0.06)
    ax.text(-0.08, 1.02, letter, transform=ax.transAxes, fontweight="bold", fontsize=10)

handles, labels = axes[0].get_legend_handles_labels()
fig.tight_layout(h_pad=0.8, rect=(0, 0.045, 1, 1))
fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0))
fig.savefig(MON / "Figure1_weekly_D2.pdf", bbox_inches="tight")
print("wrote", MON / "Figure1_weekly_D2.pdf")
