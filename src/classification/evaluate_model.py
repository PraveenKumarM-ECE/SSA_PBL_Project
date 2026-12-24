
import tensorflow as tf
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)

from src.classification.data_pipeline import load_dataset


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEST_CSV = PROJECT_ROOT / "data" / "metadata" / "test_index.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "eurosat_cnn.keras"


def main():

    # Load trained model
    model = tf.keras.models.load_model(MODEL_PATH)

    print("Trained CNN model loaded successfully!")

    # Load independent test dataset
    test_dataset, class_names = load_dataset(
        TEST_CSV,
        training=False
    )

    print("Number of test classes:", len(class_names))

    # Generate predictions
    true_labels = []
    predicted_labels = []

    for images, labels in test_dataset:
        predictions = model.predict(images, verbose=0)

        predicted_labels.extend(
            np.argmax(predictions, axis=1)
        )

        true_labels.extend(labels.numpy())

    # Calculate accuracy
    test_accuracy = accuracy_score(
        true_labels,
        predicted_labels
    )

    print("\nTest Accuracy:", round(test_accuracy * 100, 2), "%")

    # Classification report
    print("\nClassification Report:\n")

    print(
        classification_report(
            true_labels,
            predicted_labels,
            target_names=class_names,
            digits=4
        )
    )

    # Confusion matrix
    matrix = confusion_matrix(
        true_labels,
        predicted_labels
    )

    print("Confusion Matrix:\n")
    print(matrix)


if __name__ == "__main__":
    main()
