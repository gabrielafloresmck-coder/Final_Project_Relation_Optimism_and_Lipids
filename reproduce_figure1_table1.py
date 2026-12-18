"""
Preliminary analysis: Relation Between Optimism and Lipids in Midlife
Creates a preliminary Figure 1 and Table 1 from the ICPSR datasets.

Important:
- This is an intermediate analysis using participants with optimism scores
  from 6 to 30 (n=1,050), not an exact reproduction of the article's n=990.
- Update the two input paths below if the datasets are stored elsewhere.
- Special lipid codes 998, 999 and 9999 are treated as missing, following
  the cleaning steps used in the project.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------
# 1. File locations
# ---------------------------------------------------------------------
PSYCHOSOCIAL_FILE = Path(
    r"C:\Users\Eli\Downloads\ICPSR_04652-V8\ICPSR_04652\DS0001\04652-0001-Data.tsv"
)
BIOMARKER_FILE = Path(
    r"C:\Users\Eli\Downloads\ICPSR_29282-V11\ICPSR_29282\DS0001\29282-0001-Data.tsv"
)

# Save outputs in a "results" folder at the repository root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------
# 2. Load the required variables
# ---------------------------------------------------------------------
psychosocial = pd.read_csv(
    PSYCHOSOCIAL_FILE,
    sep="\t",
    usecols=[
        "M2ID", "B1SORIEN", "B1PAGE_M2", "B1PRSEX",
        "B1SCHRON", "B1SRXMED", "B1SBMI"
    ]
)

biomarkers = pd.read_csv(
    BIOMARKER_FILE,
    sep="\t",
    usecols=["M2ID", "B4BCHOL", "B4BTRIGL", "B4BHDL", "B4BLDL"]
)

# ---------------------------------------------------------------------
# 3. Merge datasets and prepare the preliminary analysis sample
# ---------------------------------------------------------------------
data = psychosocial.merge(biomarkers, on="M2ID", how="inner")

# Keep valid optimism scores used in the preliminary project analysis.
data = data[data["B1SORIEN"].between(6, 30)].copy()

# Treat special lipid values as missing.
lipid_variables = ["B4BCHOL", "B4BTRIGL", "B4BHDL", "B4BLDL"]
for variable in lipid_variables:
    data.loc[data[variable].isin([998, 999, 9999]), variable] = float("nan")

# Classify optimism using the cutoffs applied in the project.
data["optimism_group"] = pd.cut(
    data["B1SORIEN"],
    bins=[5, 22, 26, 30],
    labels=["Low", "Medium", "High"]
)

print(f"Preliminary sample size: {len(data)}")
print("Participants by optimism group:")
print(data["optimism_group"].value_counts(sort=False))

# ---------------------------------------------------------------------
# 4. Generate Figure 1: distribution of optimism scores
# ---------------------------------------------------------------------
score_counts = data["B1SORIEN"].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(score_counts.index.astype(int), score_counts.values, width=0.8)
ax.set_title("Figure 1. Distribution of optimism scores")
ax.set_xlabel("Optimism score")
ax.set_ylabel("Frequency")
ax.set_xticks(range(6, 31))
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(RESULTS_DIR / "figure1_optimism_distribution_preliminary.png",
            dpi=300)
plt.close(fig)

score_counts.rename_axis("optimism_score").reset_index(
    name="frequency"
).to_csv(RESULTS_DIR / "figure1_optimism_distribution_preliminary.csv",
         index=False)

# ---------------------------------------------------------------------
# 5. Generate numerical Table 1
# ---------------------------------------------------------------------
numeric_variables = [
    "B1PAGE_M2", "B1SCHRON", "B1SBMI",
    "B4BCHOL", "B4BTRIGL", "B4BHDL", "B4BLDL"
]

table1_numeric = (
    data.groupby("optimism_group", observed=True)[numeric_variables]
    .agg(["count", "mean", "std"])
    .round(2)
)

table1_numeric.to_csv(RESULTS_DIR / "table1_numeric_preliminary.csv")

# ---------------------------------------------------------------------
# 6. Generate categorical frequency tables
# ---------------------------------------------------------------------
table1_sex = pd.crosstab(
    data["optimism_group"], data["B1PRSEX"], margins=True
)
table1_medication = pd.crosstab(
    data["optimism_group"], data["B1SRXMED"], margins=True
)

table1_sex.to_csv(RESULTS_DIR / "table1_sex_preliminary.csv")
table1_medication.to_csv(
    RESULTS_DIR / "table1_medication_preliminary.csv"
)

# Combined descriptive CSV retained from the project work.
# This file contains the numeric descriptive results.
table1_numeric.to_csv(
    RESULTS_DIR / "table1_descriptives_preliminary.csv"
)

print("\nFiles created in:", RESULTS_DIR)
print("- figure1_optimism_distribution_preliminary.png")
print("- figure1_optimism_distribution_preliminary.csv")
print("- table1_numeric_preliminary.csv")
print("- table1_sex_preliminary.csv")
print("- table1_medication_preliminary.csv")
print("\nNote: This is a preliminary analysis (n=1,050), not an exact "
      "reproduction of the article (n=990).")
