import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("measurements/pipeline_times.csv")


fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(df["timesheet_rows"], df["total_s"], marker="o", linewidth=2, markersize=8)
#ax.set_xscale("log")
ticks = [25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000]
ax.set_xticks(ticks, labels=["25k", "50k", "100k", "250k", "500k", "1M"])
ax.minorticks_off()

ax.set_title("Pipeline run time vs data size")
ax.set_xlabel("Timesheet rows in Postgres")
ax.set_ylabel("Total pipeline time (seconds)")
ax.set_ylim(bottom=0)        # y-axis starts at 0, so differences aren't exaggerated
ax.grid(alpha=0.3)           # faint grid lines, easy to read but not distracting

fig.tight_layout()
fig.savefig("measurements/pipeline_times.png", dpi=150)
print("Saved measurements/pipeline_times.png")