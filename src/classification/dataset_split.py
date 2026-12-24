
import pandas as pd
from sklearn.model_selection import train_test_split
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load dataset index
csv_path = PROJECT_ROOT / "data" / "metadata" / "eurosat_index.csv"
dataset = pd.read_csv(csv_path)

# Split dataset into training and testing sets
train_data, test_data = train_test_split(
    dataset,
    test_size=0.20,
    random_state=42,
    stratify=dataset["label"]
)

# Save the split datasets
train_path = PROJECT_ROOT / "data" / "metadata" / "train_index.csv"
test_path = PROJECT_ROOT / "data" / "metadata" / "test_index.csv"

train_data.to_csv(train_path, index=False)
test_data.to_csv(test_path, index=False)

# Display results
print("Dataset splitting completed!")
print("Training images:", len(train_data))
print("Testing images:", len(test_data))

print("\nTraining distribution:")
print(train_data["label"].value_counts().sort_index())

print("\nTesting distribution:")
print(test_data["label"].value_counts().sort_index())
