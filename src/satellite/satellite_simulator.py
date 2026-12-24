
from src.prioritization.mission_priority import MissionPriority
from src.storage.onboard_storage import OnboardStorage
from src.classification.edge_inference import EdgeAIInference
from src.scheduler.downlink_scheduler import DownlinkScheduler
from src.communication.downlink_communication import DownlinkCommunication
from src.ground_station.ground_station_database import GroundStationDatabase
from src.feedback.mission_feedback import MissionFeedback
from src.replanning.replanning_engine import ReplanningEngine
from src.scheduler.second_pass_scheduler import SecondPassScheduler
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset index
DATASET_PATH = PROJECT_ROOT / "data" / "metadata" / "eurosat_index.csv"


class SatelliteSimulator:

    def __init__(self, number_of_captures=20):

        self.number_of_captures = number_of_captures
        self.dataset = pd.read_csv(DATASET_PATH)

        self.captured_images = []
        self.edge_ai = EdgeAIInference()
        self.storage = OnboardStorage(capacity_mb=1)
        self.priority_engine = MissionPriority()
        self.priority_results = []

        self.scheduler = DownlinkScheduler(bandwidth_capacity_kb=20)
        self.ground_station = GroundStationDatabase()
        self.feedback = MissionFeedback()
        self.replanning = ReplanningEngine()

        self.second_pass_scheduler = SecondPassScheduler(
    bandwidth_capacity_kb=20
)
        
        self.communication = DownlinkCommunication(
    transmission_rate_kbps=100,
    packet_loss_rate=0.05
)

    def capture_images(self):

        print("\nStarting Satellite Image Acquisition...\n")

        # Select random images from the dataset
        selected_images = self.dataset.sample(
            n=min(self.number_of_captures, len(self.dataset)),
            random_state=42
        )

        # Simulated starting time
        start_time = datetime.now()

        # Capture and store images
        for index, row in selected_images.iterrows():

            image_path = Path(row["image_path"])

            # Calculate image size
            image_size = image_path.stat().st_size

            # Simulate capture time
            capture_time = start_time + timedelta(
                minutes=len(self.captured_images) * 5
            )

            # Perform onboard Edge AI classification
            classification = self.edge_ai.classify_image(image_path)

            image_record = {
                "image_id": f"SAT_IMG_{len(self.captured_images) + 1:04d}",
                "image_path": str(image_path),
                "class_label": row["label"],
                "predicted_class": classification["predicted_class"],
                "confidence": classification["confidence"],
                "capture_time": capture_time.isoformat(),
                "image_size_bytes": image_size,
                "mission_status": "PENDING"
            }

            # Store the classified image
            stored = self.storage.store_image(image_record)

            if stored:
                self.captured_images.append(image_record)

        print(f"\nTotal images captured: {len(self.captured_images)}")

        # Calculate mission priorities ONCE after all captures
        print("\nCalculating Mission Priorities...")

        stored_images = self.storage.get_stored_images()

        self.priority_results = []

        for image_record in stored_images:

            priority = self.priority_engine.calculate_priority(
                image_record,
                stored_images
            )

            self.priority_results.append(priority)

        # Display priority results
        print("\nMission Priority Results")
        print("-----------------------------------")

        for result in self.priority_results:

            print(
                f"{result['image_id']} | "
                f"Priority Score: {result['priority_score']:.3f}"
            )

        # Perform bandwidth-constrained downlink scheduling
        print("\nStarting Downlink Scheduling...")

        self.schedule_results = self.scheduler.schedule(
            self.captured_images,
            self.priority_results
        )

        # Display scheduling results
        self.scheduler.display_schedule(self.schedule_results)

        # Start satellite-to-ground communication
        print("\nStarting Satellite-Ground Communication...")

        self.communication_results = self.communication.transmit_images(
            self.schedule_results["selected_images"]
        )

        # Display communication results
        self.communication.display_results(self.communication_results)

        # Store successfully received images at Ground Station
        self.ground_station.store_received_images(
            self.communication_results["received_images"]
        )

        # Display Ground Station Database
        self.ground_station.display_received_images()

        print("\nGenerating Mission Feedback...")

        self.feedback_results = self.feedback.generate_feedback(
            self.communication_results,
            self.schedule_results
        )

        self.feedback.display_feedback(self.feedback_results)

        self.next_pass_queue = self.replanning.prepare_next_pass(
    self.communication_results,
    self.schedule_results
)
        # Execute Second Satellite Downlink Pass

        print("\nStarting Second Downlink Pass...")

        self.second_pass_results = self.second_pass_scheduler.schedule_next_pass(
            self.next_pass_queue
        )

        print("\nSECOND PASS SCHEDULING RESULTS")
        print("-----------------------------------")

        print("Images Selected:",
            len(self.second_pass_results["selected_images"]))

        print("Images Deferred:",
            len(self.second_pass_results["deferred_images"]))

        print("Bandwidth Used:",
            round(self.second_pass_results["bandwidth_used_bytes"] / 1024, 2),
            "KB")

        return self.captured_images

    def display_captured_images(self):

        print("\nCaptured Satellite Images:\n")

        for image in self.captured_images:

            print("-----------------------------------")
            print("Image ID:", image["image_id"])
            print("Class:", image["class_label"])
            print("AI Prediction:", image["predicted_class"])
            print("AI Confidence:", f"{image['confidence'] * 100:.2f}%")
            print("Capture Time:", image["capture_time"])
            print("Image Size:", image["image_size_bytes"], "bytes")
            print("Mission Status:", image["mission_status"])


if __name__ == "__main__":

    satellite = SatelliteSimulator(number_of_captures=20)

    captured_data = satellite.capture_images()

    satellite.display_captured_images()

    satellite.storage.display_storage_status()
