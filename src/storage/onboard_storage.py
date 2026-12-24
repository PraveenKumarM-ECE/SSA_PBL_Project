
from pathlib import Path


class OnboardStorage:

    def __init__(self, capacity_mb=10):

        # Convert storage capacity from MB to bytes
        self.capacity_bytes = capacity_mb * 1024 * 1024

        # Current storage usage
        self.used_bytes = 0

        # Store image metadata
        self.stored_images = []

        print("Onboard Storage Initialized")
        print(f"Storage Capacity: {capacity_mb} MB")

    def store_image(self, image_record):

        image_size = image_record["image_size_bytes"]

        # Check available storage
        if self.used_bytes + image_size > self.capacity_bytes:

            print(
                f"Storage Full! Unable to store "
                f"{image_record['image_id']}"
            )

            return False

        # Store image record
        self.stored_images.append(image_record.copy())

        # Update storage usage
        self.used_bytes += image_size

        print(
            f"Stored: {image_record['image_id']} | "
            f"Size: {image_size} bytes"
        )

        return True

    def display_storage_status(self):

        used_mb = self.used_bytes / (1024 * 1024)
        total_mb = self.capacity_bytes / (1024 * 1024)

        usage_percentage = (
            self.used_bytes / self.capacity_bytes
        ) * 100

        print("\nONBOARD STORAGE STATUS")
        print("-----------------------------------")
        print(f"Total Capacity: {total_mb:.2f} MB")
        print(f"Used Storage: {used_mb:.4f} MB")
        print(f"Free Storage: {total_mb - used_mb:.4f} MB")
        print(f"Storage Usage: {usage_percentage:.2f}%")
        print(f"Stored Images: {len(self.stored_images)}")

    def get_stored_images(self):

        return self.stored_images


if __name__ == "__main__":

    # Simple storage test
    storage = OnboardStorage(capacity_mb=1)

    test_image = {
        "image_id": "SAT_TEST_0001",
        "image_path": "sample.jpg",
        "image_size_bytes": 250000,
        "mission_status": "PENDING"
    }

    storage.store_image(test_image)

    storage.display_storage_status()
