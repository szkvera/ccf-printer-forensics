from pathlib import Path
import pandas as pd


# Load the DEDA results
df = pd.read_csv("results/deda/full_results.csv")

# Convert pattern numbers and decoding results
df["pattern"] = pd.to_numeric(df["pattern"], errors="coerce")
df["decoded"] = df["decoded"].astype(str).str.lower() == "true"

# Separate original scans from degraded versions
originals = df[df["method"] == "original"].copy()
degraded = df[df["method"] != "original"].copy()

print("Total evaluations:", len(df))
print("Original scans:", len(originals))
print("Degraded scans:", len(degraded))

print("\nEvaluation statuses:")
print(df["status"].value_counts())

# Add the original scan's detection result to each degraded image
baseline = originals[["original", "status", "pattern", "decoded"]].rename(
    columns={
        "status": "original_status",
        "pattern": "original_pattern",
        "decoded": "original_decoded"
    }
)

degraded = degraded.merge(baseline, on="original", how="left")

# Only compare images whose originals were successfully detected and decoded
positive = degraded[(degraded["original_status"] == "detected") & (degraded["original_decoded"])].copy()

# Exclude missing files and processing errors from the success-rate denominator
positive["evaluated"] = positive["status"].isin(["detected", "not_detected"])

# Check whether DEDA detected the same pattern as in the original
positive["same_pattern"] = ((positive["status"] == "detected") & (positive["pattern"] == positive["original_pattern"]))

positive["decoded_same_pattern"] = (positive["same_pattern"] & positive["decoded"])

# Calculate the results for each degradation setting
summary = positive.groupby(["method", "parameter"]).agg(
    total=("original", "count"),
    evaluated=("evaluated", "sum"),
    detected=("same_pattern", "sum"),
    decoded=("decoded_same_pattern", "sum")
).reset_index()

summary["detection_rate"] = (summary["detected"] / summary["evaluated"] * 100).round(2)

summary["decoding_rate"] = (summary["decoded"] / summary["evaluated"] * 100).round(2)

print("\nRobustness results:")
print(summary.to_string(index=False))

# Save the summary
output = Path("results/deda/robustness_summary.csv")
summary.to_csv(output, index=False)

print(f"\nSummary saved to {output}")


# Find degraded images detected when their original was not detected
new_detections = degraded[
    (degraded["original_status"] == "not_detected") &
    (degraded["status"] == "detected")
]

# Find images where DEDA detected a different pattern after degradation
wrong_pattern = degraded[
    (degraded["original_status"] == "detected") &
    (degraded["status"] == "detected") &
    (degraded["pattern"] != degraded["original_pattern"])
]

print("\nNew detections:", len(new_detections))
print("Different pattern detected:", len(wrong_pattern))

print("\nNew detections by degradation:")
print(new_detections.groupby(["method", "parameter"]).size())

print("\nPattern mismatches by degradation:")
print(wrong_pattern.groupby(["method", "parameter"]).size())

# Save the results for further analysis
new_detections.to_csv("results/deda/new_detections.csv", index=False)
wrong_pattern.to_csv("results/deda/pattern_mismatches.csv", index=False)

