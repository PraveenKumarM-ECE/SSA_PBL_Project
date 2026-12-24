
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.metrics import confusion_matrix
from src.classification.data_pipeline import load_dataset


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEST_CSV = PROJECT_ROOT / "data" / "metadata" / "test_index.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "eurosat_cnn.keras"

RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def main():

    # Load trained model
    model = tf.keras.models.load_model(MODEL_PATH)

    # Load test dataset
    test_dataset, class_names = load_dataset(
        TEST_CSV,
        training=False
    )

    true_labels = []
    predicted_labels = []

    # Generate predictions
    for images, labels in test_dataset:
        predictions = model.predict(images, verbose=0)

        predicted_labels.extend(np.argmax(predictions, axis=1))
        true_labels.extend(labels.numpy())

    # Generate confusion matrix
    matrix = confusion_matrix(
        true_labels,
        predicted_labels
    )

    # Plot confusion matrix
    plt.figure(figsize=(12, 9))

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names
    )

    plt.title("EuroSAT CNN - Confusion Matrix")
    plt.xlabel("Predicted Class")
    plt.ylabel("Actual Class")
    plt.xticks(rotation=45)
    plt.yticks(rotation=0)
    plt.tight_layout()

    confusion_path = RESULTS_DIR / "confusion_matrix.png"
    plt.savefig(confusion_path, dpi=300)
    plt.show()

    print("Confusion matrix saved:", confusion_path)

    # Training history recorded during the 10 epochs
    epochs = range(1, 11)

    training_accuracy = [
        0.3537, 0.5127, 0.5981, 0.6691, 0.7015,
        0.7136, 0.7320, 0.7431, 0.7513, 0.7576
    ]

    validation_accuracy = [
        0.4648, 0.4991, 0.6296, 0.6685, 0.6718,
        0.6935, 0.7523, 0.7514, 0.7644, 0.7694
    ]

    training_loss = [
        1.6239, 1.2767, 1.0776, 0.9215, 0.8375,
        0.7881, 0.7593, 0.7200, 0.7015, 0.6720
    ]

    validation_loss = [
        1.3271, 1.2820, 0.9623, 0.8953, 0.8664,
        0.7879, 0.6625, 0.6627, 0.6189, 0.6122
    ]

    # Plot accuracy
    plt.figure(figsize=(9, 5))
    plt.plot(epochs, training_accuracy, marker="o", label="Training Accuracy")
    plt.plot(epochs, validation_accuracy, marker="o", label="Validation Accuracy")

    plt.title("CNN Training and Validation Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    accuracy_path = RESULTS_DIR / "accuracy_graph.png"
    plt.savefig(accuracy_path, dpi=300)
    plt.show()

    # Plot loss
    plt.figure(figsize=(9, 5))
    plt.plot(epochs, training_loss, marker="o", label="Training Loss")
    plt.plot(epochs, validation_loss, marker="o", label="Validation Loss")

    plt.title("CNN Training and Validation Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    loss_path = RESULTS_DIR / "loss_graph.png"
    plt.savefig(loss_path, dpi=300)
    plt.show()

    print("Accuracy graph saved:", accuracy_path)
    print("Loss graph saved:", loss_path)


if __name__ == "__main__":
    main()
