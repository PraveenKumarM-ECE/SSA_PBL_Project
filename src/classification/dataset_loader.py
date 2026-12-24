import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# EuroSAT dataset directory
DATASET_PATH = (
    PROJECT_ROOT / "data" / "raw" / "eurosat" / "EuroSAT_RGB"
)

# Metadata output directory
OUTPUT_PATH = PROJECT_ROOT / "data" / "metadata"

# Create metadata directory if it doesn't exist
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# Collect image paths and labels
image_paths = []
labels = []

for category_folder in sorted(DATASET_PATH.iterdir()):

    if category_folder.is_dir():

        category = category_folder.name

        for image_path in category_folder.glob("*.jpg"):
            image_paths.append(str(image_path))
            labels.append(category)

# Create dataset index
dataset = pd.DataFrame({
    "image_path": image_paths,
    "label": labels
})

# Display dataset information
print("Dataset loading completed!")
print("Total images:", len(dataset))
print("Total categories:", dataset["label"].nunique())

print("\nImages per category:")
print(dataset["label"].value_counts().sort_index())

# Save dataset index
csv_path = OUTPUT_PATH / "eurosat_index.csv"
dataset.to_csv(csv_path, index=False)

print("\nDataset index saved successfully!")
print("Saved at:", csv_path)


# Plot image distribution
class_counts = dataset["label"].value_counts().sort_index()

plt.figure(figsize=(12, 6))
class_counts.plot(kind="bar")

plt.title("EuroSAT Dataset - Class Distribution")
plt.xlabel("Land Cover Categories")
plt.ylabel("Number of Images")
plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.show()