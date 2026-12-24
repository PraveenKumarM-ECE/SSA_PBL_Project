
class MissionPriority:

    def __init__(self, relevance_weights=None):

        # Mission importance for each image category
        self.relevance_weights = relevance_weights or {
            "AnnualCrop": 0.8,
            "Forest": 0.9,
            "HerbaceousVegetation": 0.7,
            "Highway": 0.6,
            "Industrial": 0.7,
            "Pasture": 0.6,
            "PermanentCrop": 0.8,
            "Residential": 0.9,
            "River": 1.0,
            "SeaLake": 0.9
        }

        print("Mission Priority Engine Initialized")

    def calculate_relevance(self, image_record):

        predicted_class = image_record["predicted_class"]

        return self.relevance_weights.get(predicted_class, 0.5)

    def calculate_novelty(self, image_record, stored_images):

        predicted_class = image_record["predicted_class"]

        # Count previously stored images from the same category
        similar_images = sum(
            1 for image in stored_images
            if image["image_id"] != image_record["image_id"]
            and image["predicted_class"] == predicted_class
        )

        # More images from the same category means lower novelty
        novelty = 1 / (1 + similar_images)

        return novelty

    def calculate_urgency(self, image_record):

        confidence = image_record["confidence"]

        # Lower-confidence predictions receive additional review urgency
        urgency = 1 - confidence

        return urgency

    def calculate_priority(self, image_record, stored_images):

        relevance = self.calculate_relevance(image_record)

        novelty = self.calculate_novelty(
            image_record,
            stored_images
        )

        urgency = self.calculate_urgency(image_record)

        # Configurable scoring weights
        relevance_weight = 0.5
        novelty_weight = 0.3
        urgency_weight = 0.2

        priority_score = (
            relevance_weight * relevance
            + novelty_weight * novelty
            + urgency_weight * urgency
        )

        return {
            "image_id": image_record["image_id"],
            "relevance": relevance,
            "novelty": novelty,
            "urgency": urgency,
            "priority_score": priority_score
        }


if __name__ == "__main__":

    priority_engine = MissionPriority()

    sample_image = {
        "image_id": "SAT_IMG_0001",
        "predicted_class": "Forest",
        "confidence": 0.95
    }

    sample_images = [
        sample_image,
        {
            "image_id": "SAT_IMG_0002",
            "predicted_class": "Forest",
            "confidence": 0.80
        }
    ]

    result = priority_engine.calculate_priority(
        sample_image,
        sample_images
    )

    print("\nMission Priority Result")
    print("-----------------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
