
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
DATASET_PATH = (
    PROJECT_ROOT / "data" / "metadata" / "eurosat_index.csv"
)


class SatelliteSimulator:

    def __init__(self, number_of_captures=20):

        self.number_of_captures = number_of_captures
        self.dataset = pd.read_csv(DATASET_PATH)

        self.captured_images = []
        self.priority_results = []

        # Initialize modules
        self.edge_ai = EdgeAIInference()

        self.storage = OnboardStorage(
            capacity_mb=1
        )

        self.priority_engine = MissionPriority()

        self.scheduler = DownlinkScheduler(
            bandwidth_capacity_kb=20
        )

        self.second_pass_scheduler = SecondPassScheduler(
            bandwidth_capacity_kb=20
        )

        self.communication = DownlinkCommunication(
            transmission_rate_kbps=100,
            packet_loss_rate=0.05
        )

        self.ground_station = GroundStationDatabase()
        self.feedback = MissionFeedback()
        self.replanning = ReplanningEngine()

    def capture_images(self):

        try:
            print("\nStarting Satellite Image Acquisition...\n")

            # Select images from dataset
            selected_images = self.dataset.sample(
                n=min(self.number_of_captures, len(self.dataset)),
                random_state=42
            )

            start_time = datetime.now()

            # Satellite image acquisition and Edge AI classification
            for index, row in selected_images.iterrows():

                image_path = Path(row["image_path"])
                image_size = image_path.stat().st_size

                capture_time = start_time + timedelta(
                    minutes=len(self.captured_images) * 5
                )

                classification = self.edge_ai.classify_image(
                    image_path
                )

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

                stored = self.storage.store_image(image_record)

                if stored:
                    self.captured_images.append(image_record)

            print(
                f"\nTotal images captured: {len(self.captured_images)}"
            )

            # Calculate mission priorities
            print("\nCalculating Mission Priorities...")

            stored_images = self.storage.get_stored_images()

            self.priority_results = []

            for image_record in stored_images:

                priority = self.priority_engine.calculate_priority(
                    image_record,
                    stored_images
                )

                self.priority_results.append(priority)

            print("\nMission Priority Results")
            print("-----------------------------------")

            for result in self.priority_results:

                print(
                    f"{result['image_id']} | "
                    f"Priority Score: {result['priority_score']:.3f}"
                )

            # FIRST DOWNLINK PASS
            print("\nStarting Downlink Scheduling...")

            self.schedule_results = self.scheduler.schedule(
                self.captured_images,
                self.priority_results
            )

            self.scheduler.display_schedule(
                self.schedule_results
            )

            # First-pass communication
            print("\nStarting Satellite-Ground Communication...")

            self.communication_results = (
                self.communication.transmit_images(
                    self.schedule_results["selected_images"]
                )
            )

            self.communication.display_results(
                self.communication_results
            )

            # Store first-pass received images
            self.ground_station.store_received_images(
                self.communication_results["received_images"]
            )

            self.ground_station.display_received_images()

            # MISSION FEEDBACK
            print("\nGenerating Mission Feedback...")

            self.feedback_results = self.feedback.generate_feedback(
                self.communication_results,
                self.schedule_results
            )

            self.feedback.display_feedback(
                self.feedback_results
            )

            # FIRST REPLANNING
            self.next_pass_queue = self.replanning.prepare_next_pass(
                self.communication_results,
                self.schedule_results,
                self.captured_images
            )

            # SECOND DOWNLINK PASS
            print("\nStarting Second Downlink Pass...")

            self.second_pass_results = (
                self.second_pass_scheduler.schedule_next_pass(
                    self.next_pass_queue
                )
            )

            print("\nSECOND PASS SCHEDULING RESULTS")
            print("-----------------------------------")

            print(
                "Images Selected:",
                len(self.second_pass_results["selected_images"])
            )

            print(
                "Images Deferred:",
                len(self.second_pass_results["deferred_images"])
            )

            print(
                "Bandwidth Used:",
                round(
                    self.second_pass_results["bandwidth_used_bytes"] / 1024,
                    2
                ),
                "KB"
            )

            # Second-pass communication
            print("\nStarting Second Satellite-Ground Transmission...")

            self.second_pass_communication_results = (
                self.communication.transmit_images(
                    self.second_pass_results["selected_images"]
                )
            )

            self.communication.display_results(
                self.second_pass_communication_results
            )

            # Store second-pass received images
            print("\nUpdating Ground Station Database...")

            self.ground_station.store_received_images(
                self.second_pass_communication_results["received_images"]
            )

            self.ground_station.display_received_images()

            # THIRD PASS REPLANNING
            print("\nPreparing Third Pass...")

            second_pass_failed_ids = (
                self.second_pass_communication_results["failed_images"]
            )

            second_pass_failed_images = [
                image for image in self.captured_images
                if image["image_id"] in second_pass_failed_ids
            ]

            self.third_pass_queue = (
                self.second_pass_results["deferred_images"]
                + second_pass_failed_images
            )

            print("\nTHIRD PASS REPLANNING RESULTS")
            print("-----------------------------------")

            print(
                "Failed Images to Retry:",
                len(second_pass_failed_images)
            )

            print(
                "Deferred Images:",
                len(self.second_pass_results["deferred_images"])
            )

            print(
                "Total Images for Third Pass:",
                len(self.third_pass_queue)
            )

            # THIRD DOWNLINK PASS
            print("\nStarting Third Downlink Pass...")

            self.third_pass_results = (
                self.second_pass_scheduler.schedule_next_pass(
                    self.third_pass_queue
                )
            )

            print("\nTHIRD PASS SCHEDULING RESULTS")
            print("-----------------------------------")

            print(
                "Images Selected:",
                len(self.third_pass_results["selected_images"])
            )

            print(
                "Images Deferred:",
                len(self.third_pass_results["deferred_images"])
            )

            print(
                "Bandwidth Used:",
                round(
                    self.third_pass_results["bandwidth_used_bytes"] / 1024,
                    2
                ),
                "KB"
            )

            # Third-pass communication
            print("\nStarting Third Satellite-Ground Transmission...")

            self.third_pass_communication_results = (
                self.communication.transmit_images(
                    self.third_pass_results["selected_images"]
                )
            )

            self.communication.display_results(
                self.third_pass_communication_results
            )

            # Update Ground Station Database
            print("\nUpdating Ground Station Database...")

            self.ground_station.store_received_images(
                self.third_pass_communication_results["received_images"]
            )

            self.ground_station.display_received_images()

            # FINAL MISSION DELIVERY REPORT
            print("\nFINAL MISSION DELIVERY REPORT")
            print("-----------------------------------")

            # Count successful deliveries in this simulation run
            received_count = sum(
                1 for image in self.captured_images
                if image["mission_status"] == "RECEIVED"
            )

            # Convert third-pass failed IDs into complete image records
            third_pass_failed_ids = (
                self.third_pass_communication_results["failed_images"]
            )

            third_pass_failed_images = [
                image for image in self.captured_images
                if image["image_id"] in third_pass_failed_ids
            ]

            # Images remaining after the third pass
            remaining_images = (
                self.third_pass_results["deferred_images"]
                + third_pass_failed_images
            )

            print(
                "Total Images Captured:",
                len(self.captured_images)
            )

            print(
                "Total Images Received:",
                received_count
            )

            print(
                "Images Still Pending:",
                len(remaining_images)
            )

            print(
                "Remaining Image IDs:",
                [image["image_id"] for image in remaining_images]
            )

            print(
                "Successful Delivery Rate:",
                f"{(received_count / len(self.captured_images) * 100):.2f}%"
                if self.captured_images else "0.00%"
            )

            return self.captured_images

        finally:
            # Close database connection
            self.ground_station.close()

    def display_captured_images(self):

        print("\nCaptured Satellite Images:\n")

        for image in self.captured_images:

            print("-----------------------------------")
            print("Image ID:", image["image_id"])
            print("Class:", image["class_label"])
            print("AI Prediction:", image["predicted_class"])
            print(
                "AI Confidence:",
                f"{image['confidence'] * 100:.2f}%"
            )
            print("Capture Time:", image["capture_time"])
            print("Image Size:", image["image_size_bytes"], "bytes")
            print("Mission Status:", image["mission_status"])


if __name__ == "__main__":

    satellite = SatelliteSimulator(
        number_of_captures=20
    )

    captured_data = satellite.capture_images()

    satellite.display_captured_images()

    satellite.storage.display_storage_status()
