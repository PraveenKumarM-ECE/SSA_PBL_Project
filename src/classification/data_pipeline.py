
import pandas as pd
import tensorflow as tf
from pathlib import Path


# Dataset configuration
IMAGE_SIZE = (64, 64)
BATCH_SIZE = 32
NUM_CLASSES = 10


def load_dataset(csv_path, training=False):
    """
    Loads satellite images from a CSV index using tf.data.
    Images are decoded and normalized in batches.
    """

    dataset_df = pd.read_csv(csv_path)

    # Create a consistent mapping for the 10 classes
    class_names = sorted(dataset_df["label"].unique())
    class_to_index = {
        name: index for index, name in enumerate(class_names)
    }

    image_paths = dataset_df["image_path"].astype(str).values
    labels = dataset_df["label"].map(class_to_index).values

    dataset = tf.data.Dataset.from_tensor_slices(
        (image_paths, labels)
    )

    def process_image(image_path, label):
        image = tf.io.read_file(image_path)
        image = tf.io.decode_jpeg(image, channels=3)
        image = tf.image.resize(image, IMAGE_SIZE)
        image = tf.cast(image, tf.float32) / 255.0

        return image, label

    dataset = dataset.map(
        process_image,
        num_parallel_calls=tf.data.AUTOTUNE
    )

    if training:
        dataset = dataset.shuffle(
            buffer_size=1000,
            reshuffle_each_iteration=True
        )

    dataset = dataset.batch(BATCH_SIZE)
    dataset = dataset.prefetch(tf.data.AUTOTUNE)

    return dataset, class_names


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]

    train_csv = project_root / "data" / "metadata" / "train_index.csv"
    test_csv = project_root / "data" / "metadata" / "test_index.csv"

    train_dataset, class_names = load_dataset(
        train_csv,
        training=True
    )

    test_dataset, _ = load_dataset(
        test_csv,
        training=False
    )

    print("Classes:", class_names)
    print("Number of classes:", len(class_names))

    for images, labels in train_dataset.take(1):
        print("Training batch image shape:", images.shape)
        print("Training batch label shape:", labels.shape)
        print("Image data type:", images.dtype)
        print("Minimum pixel value:", tf.reduce_min(images).numpy())
        print("Maximum pixel value:", tf.reduce_max(images).numpy())

    for images, labels in test_dataset.take(1):
        print("Testing batch image shape:", images.shape)
        print("Testing batch label shape:", labels.shape)
