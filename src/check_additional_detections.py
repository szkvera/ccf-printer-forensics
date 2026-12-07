from pathlib import Path
import pandas as pd

# Load the new detections, mismatches and dataset metadata
new = pd.read_csv("results/deda/new_detections.csv")
wrong = pd.read_csv("results/deda/pattern_mismatches.csv")
metadata = pd.read_csv("data/original/CombinedSet/DataSet.csv", dtype={"Nr": str})

def compare_patterns(df):
    # Get the printer folder number from the original image path
    df["Nr"] = df["original"].apply(lambda path: Path(path).parts[0])

    df = df.merge(metadata[["Nr", "Pattern"]], on="Nr", how="left")

    df["pattern"] = pd.to_numeric(df["pattern"], errors="coerce")
    df["Pattern"] = pd.to_numeric(df["Pattern"], errors="coerce")

    # Only a known label can be used to confirm a matching pattern
    df["matches_dataset"] = (df["Pattern"].notna() & (df["pattern"] == df["Pattern"]))

    return df


new = compare_patterns(new)
wrong = compare_patterns(wrong)

print("NEW DETECTIONS")
print("Total:", len(new))
print("Matching dataset:", new["matches_dataset"].sum())
print("Not matching or unlabeled:", (~new["matches_dataset"]).sum())

print("\nNew detections by expected pattern:")
print(pd.crosstab(new["Pattern"], new["matches_dataset"], dropna=False))

print("\nPATTERN MISMATCHES")
print("Total:", len(wrong))
print("Matching dataset:", wrong["matches_dataset"].sum())
print("Not matching or unlabeled:", (~wrong["matches_dataset"]).sum())

print("\nPattern comparison:")
print(pd.crosstab(wrong["original_pattern"], wrong["pattern"]))
