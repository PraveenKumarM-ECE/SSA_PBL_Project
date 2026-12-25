
from src.scheduler.downlink_scheduler import DownlinkScheduler
from src.evaluation.baseline_scheduler import BaselineScheduler
from src.evaluation.performance_metrics import PerformanceMetrics
from src.classification.edge_inference import EdgeAIInference
from src.prioritization.mission_priority import MissionPriority

import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT / "data" / "metadata" / "eurosat_index.csv"
)


def run_evaluation():

    print("\nSATELLITE DOWNLINK SCHEDULER EVALUATION")
    print("=" * 55)

    # Load dataset
    dataset = pd.read_csv(DATASET_PATH)

    selected_dataset = dataset.sample(
        n=min(20, len(dataset)),
        random_state=42
    )

    images = []

    # Initialize CNN and mission priority modules
    inference_engine = EdgeAIInference()
    priority_engine = MissionPriority()

    print("\nRunning Edge AI classification...")

    # Classify all selected images
    for index, row in selected_dataset.iterrows():

        image_path = Path(row["image_path"])

        prediction = inference_engine.classify_image(
            str(image_path)
        )

        image_record = {
            "image_id": f"SAT_IMG_{len(images) + 1:04d}",
            "image_path": str(image_path),
            "image_size_bytes": image_path.stat().st_size,
            "predicted_class": prediction["predicted_class"],
            "confidence": prediction["confidence"]
        }

        images.append(image_record)

    print("Classification completed.")
    print("\nTotal Images:", len(images))

    # Calculate mission priority after all images are classified
    priority_results = [
        priority_engine.calculate_priority(image, images)
        for image in images
    ]

    print("Mission priority calculation completed.")

    # Initialize evaluation modules
    baseline_scheduler = BaselineScheduler(
        bandwidth_capacity_kb=20
    )

    intelligent_scheduler = DownlinkScheduler(
        bandwidth_capacity_kb=20
    )

    metrics_engine = PerformanceMetrics()

    # -----------------------------------------
    # 1. FIFO BASELINE
    # -----------------------------------------
    fifo_results = baseline_scheduler.schedule_fifo(images)

    fifo_metrics = metrics_engine.calculate_metrics(
    fifo_results,
    priority_results
)

    metrics_engine.display_metrics(
        "FIFO",
        fifo_metrics
    )

    # -----------------------------------------
    # 2. SMALLEST IMAGE FIRST BASELINE
    # -----------------------------------------
    smallest_results = baseline_scheduler.schedule_smallest_first(
        images
    )

    smallest_metrics = metrics_engine.calculate_metrics(
    smallest_results,
    priority_results
)

    metrics_engine.display_metrics(
        "SMALLEST IMAGE FIRST",
        smallest_metrics
    )

    # -----------------------------------------
    # 3. PROPOSED INTELLIGENT SCHEDULER
    # -----------------------------------------
    intelligent_results = intelligent_scheduler.schedule(
        images,
        priority_results
    )

    intelligent_metrics = metrics_engine.calculate_metrics(
    intelligent_results,
    priority_results
)

    metrics_engine.display_metrics(
        "PROPOSED INTELLIGENT SCHEDULER",
        intelligent_metrics
    )


if __name__ == "__main__":

    run_evaluation()
