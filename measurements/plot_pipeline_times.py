import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("measurements/pipeline_times.csv", skipinitialspace=True)

fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(df["timesheet_rows"], df["total_s"],   marker="o", linewidth=2, markersize=7, color="#1f4e79", label="Total")
ax.plot(df["timesheet_rows"], df["dbt_s"],     marker="s", linewidth=2, markersize=7, color="#c55a11", label="dbt build")
ax.plot(df["timesheet_rows"], df["extract_s"], marker="^", linewidth=2, markersize=8, color="#548235", label="Extract")

ax.set_xscale("log")
ticks = [25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000]
ax.set_xticks(ticks, labels=["25k", "50k", "100k", "250k", "500k", "1M"])
ax.minorticks_off()

ax.set_ylim(0, 9)
ax.set_title("Pipeline run time vs data size")
ax.set_xlabel("Timesheet rows in Postgres (log scale)")
ax.set_ylabel("Time (seconds)")
ax.grid(alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False, loc="upper center", ncol=3)

fig.tight_layout()
fig.savefig("measurements/pipeline_times_log.png", dpi=200)
print("Saved measurements/pipeline_times.png")