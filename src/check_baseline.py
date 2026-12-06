from pathlib import Path
import pandas as pd


# Load DEDA results and the TU Dresden printer info
results = pd.read_csv("results/deda/original_results.csv")
metadata = pd.read_csv("data/original/CombinedSet/DataSet.csv", dtype={"Nr": str})

# Each image is inside a numbered printer folder (0001, 0002, etc.)
results["Nr"] = results["original"].apply(lambda path: Path(path).parts[0])

# Add printer metadata to each scan
df = results.merge(metadata[["Nr", "Manufacturer", "Model", "Pattern"]], on="Nr", how="left")

# Convert the pattern columns to numbers for comparison
df["pattern"] = pd.to_numeric(df["pattern"], errors="coerce")
df["Pattern"] = pd.to_numeric(df["Pattern"], errors="coerce")

print("Total scans:", len(df))
print("Detected:", (df["status"] == "detected").sum())
print("Not detected:", (df["status"] == "not_detected").sum())
print("Errors:", (df["status"] == "error").sum())

print("\nDEDA detection by manufacturer:")
print(pd.crosstab(df["Manufacturer"], df["status"]))

# Compare pattern numbers only when both sides contain a value
detected = df[(df["status"] == "detected") & df["Pattern"].notna() & df["pattern"].notna()].copy()

detected["match"] = detected["pattern"] == detected["Pattern"]

print("\nPattern comparison:")
print(pd.crosstab(detected["Pattern"], detected["pattern"]))

print("\nMatching pattern numbers:")
print(detected["match"].value_counts())

print("\nScans without matching printer metadata:")
print(df["Manufacturer"].isna().sum())

# Check the expected patterns for scans where DEDA found nothing
not_detected = df[df["status"] == "not_detected"]

print("\nDataset patterns among undetected scans:")
print(not_detected["Pattern"].value_counts(dropna=False).sort_index())

print("\nDetection rate by expected pattern:")
print(pd.crosstab(df["Pattern"], df["status"], normalize="index").round(3))

# Detection rate among scans with a recorded pattern label
labeled = df[df["Pattern"].notna()]
detected_labeled = (labeled["status"] == "detected").sum()

print("\nDetection among labeled scans:")
print(f"{detected_labeled}/{len(labeled)}")
print(f"{detected_labeled / len(labeled) * 100:.2f}%")
