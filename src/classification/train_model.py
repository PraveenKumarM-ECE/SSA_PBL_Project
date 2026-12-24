
import pandas as pd
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split

from src.classification.cnn_model import build_cnn_model
from src.classification.data_pipeline import load_dataset


# Reproducibility
tf.keras.utils.set_random_seed(42)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

METADATA_DIR = PROJECT_ROOT / "data" / "metadata"
MODEL_DIR = PROJECT_ROOT / "models"

TRAIN_CSV = METADATA_DIR / "train_index.csv"
TEST_CSV = METADATA_DIR / "test_index.csv"

MODEL_PATH = MODEL_DIR / "eurosat_cnn.keras"

# Create model directory if it does not exist
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def main():

    # 1. Load the original training index
    dataset_df = pd.read_csv(TRAIN_CSV)

    # 2. Divide training data into training and validation sets
    train_df, validation_df = train_test_split(
        dataset_df,
        test_size=0.10,
        random_state=42,
        stratify=dataset_df["label"]
    )

    # Save temporary split indexes
    train_split_csv = METADATA_DIR / "model_train_index.csv"
    validation_csv = METADATA_DIR / "model_validation_index.csv"

    train_df.to_csv(train_split_csv, index=False)
    validation_df.to_csv(validation_csv, index=False)

    print("Training images:", len(train_df))
    print("Validation images:", len(validation_df))

    # 3. Load datasets
    train_dataset, class_names = load_dataset(
        train_split_csv,
        training=True
    )

    validation_dataset, _ = load_dataset(
        validation_csv,
        training=False
    )

    print("Classes:", class_names)

    # 4. Build CNN model
    model = build_cnn_model(num_classes=len(class_names))

    # 5. Configure training callbacks
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=0.00001
        )
    ]

    # 6. Train the CNN
    print("\nStarting CNN training...\n")

    history = model.fit(
        train_dataset,
        validation_data=validation_dataset,
        epochs=10,
        callbacks=callbacks
    )

    # 7. Save the trained model
    model.save(MODEL_PATH)

    print("\nTraining completed!")
    print("Model saved at:", MODEL_PATH)

    # 8. Display final training metrics
    final_accuracy = history.history["accuracy"][-1]
    final_val_accuracy = history.history["val_accuracy"][-1]

    print(f"Final training accuracy: {final_accuracy:.4f}")
    print(f"Final validation accuracy: {final_val_accuracy:.4f}")


if __name__ == "__main__":
    main()
