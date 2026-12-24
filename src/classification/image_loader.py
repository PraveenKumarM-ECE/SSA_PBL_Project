
import cv2
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Path to EuroSAT dataset
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "eurosat" / "EuroSAT_RGB"

# Select one sample image
sample_image = DATASET_PATH / "AnnualCrop" / "AnnualCrop_1.jpg"

# Load satellite image
image = cv2.imread(str(sample_image))

if image is None:
    print("Error: Could not load satellite image.")
else:

    # Convert BGR image to RGB
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Normalize pixel values between 0 and 1
    normalized_image = rgb_image.astype("float32") / 255.0

    # Display image information
    print("Original image shape:", image.shape)
    print("Image data type:", image.dtype)
    print("Normalized image shape:", normalized_image.shape)
    print("Normalized data type:", normalized_image.dtype)
    print("Minimum pixel value:", normalized_image.min())
    print("Maximum pixel value:", normalized_image.max())



# Enlarge image for better visualization
resized_image = cv2.resize(
    image,
    (640, 640),
    interpolation=cv2.INTER_NEAREST
)

# Display enlarged satellite image
cv2.imshow("EuroSAT Satellite Image", resized_image)
cv2.waitKey(0)
cv2.destroyAllWindows()

