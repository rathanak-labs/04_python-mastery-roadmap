# Requires: pip install matplotlib
import matplotlib.pyplot as plt


months = ["Jan", "Feb", "Mar"]
revenue = [12, 15, 14]
fig, ax = plt.subplots()
ax.plot(months, revenue, marker="o")
ax.set(title="Monthly revenue", xlabel="Month", ylabel="Revenue (USD)")
fig.tight_layout()
fig.savefig("monthly-revenue.png", dpi=150)
