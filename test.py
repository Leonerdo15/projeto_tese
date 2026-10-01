import matplotlib.pyplot as plt

# ----- Data -----
years  = [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
values = [27305, 26595, 27005, 26713, 26483, 29498, 27637, 26520, 30488, 30461]
pct_changes = [None, -2.6, 1.5, -1.1, -0.9, 11.4, -6.3, -4.0, 15.0, -0.1]

# ----- Plot -----
fig, ax = plt.subplots(figsize=(12, 6.5))

ax.plot(years, values, marker='o', linewidth=2, label="Domestic Violence")

# Annotate case values (just below the point)
for x, y in zip(years, values):
    ax.text(
        x, y - 400,       # closer to point
        f"{y:,}",
        ha="center", va="top",
        fontsize=9
    )

# Annotate % changes (just above the value, closer than before)
for x, y, pct in zip(years, values, pct_changes):
    if pct is not None:
        ax.text(
            x, y + 250,     # reduced distance above value
            f"{pct:.1f}%",
            ha="center", va="bottom",
            fontsize=10, color="orange"
        )

# Labels, grid, legend
ax.set_title("Domestic Violence Cases per Year", fontsize=16)
ax.set_xlabel("Year")
ax.set_ylabel("Number of Cases")
ax.grid(True, linestyle="--", alpha=0.5)
ax.legend()

plt.tight_layout()
plt.savefig("domestic_violence_cases_clean.png", dpi=300)
plt.show()
