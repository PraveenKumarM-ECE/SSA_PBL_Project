
import numpy as np
import tensorflow as tf
import cv2
from pathlib import Path


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Trained CNN model
MODEL_PATH = PROJECT_ROOT / "models" / "eurosat_cnn.keras"


class EdgeAIInference:

    def __init__(self):

        print("Loading Edge AI classification model...")

        self.model = tf.keras.models.load_model(MODEL_PATH)

        self.class_names = [
            "AnnualCrop",
            "Forest",
            "HerbaceousVegetation",
            "Highway",
            "Industrial",
            "Pasture",
            "PermanentCrop",
            "Residential",
            "River",
            "SeaLake"
        ]

        print("Edge AI model loaded successfully!")

    def classify_image(self, image_path):

        # Read image
        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(f"Unable to read image: {image_path}")

        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Resize image
        image = cv2.resize(image, (64, 64))

        # Normalize pixel values
        image = image.astype("float32") / 255.0

        # Add batch dimension
        image = np.expand_dims(image, axis=0)

        # Run CNN prediction
        predictions = self.model.predict(image, verbose=0)

        # Find predicted class
        predicted_index = int(np.argmax(predictions[0]))

        predicted_class = self.class_names[predicted_index]

        # Calculate confidence
        confidence = float(predictions[0][predicted_index])

        return {
            "predicted_class": predicted_class,
            "confidence": confidence
        }


if __name__ == "__main__":

    edge_ai = EdgeAIInference()

    sample_image = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "eurosat"
        / "EuroSAT_RGB"
        / "Forest"
        / "Forest_1.jpg"
    )

    result = edge_ai.classify_image(sample_image)

    print("\nEdge AI Classification Result")
    print("-----------------------------------")
    print("Predicted Class:", result["predicted_class"])
    print("Confidence:", f"{result['confidence'] * 100:.2f}%")
