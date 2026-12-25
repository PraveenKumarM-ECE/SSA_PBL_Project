
import pandas as pd
from pathlib import Path

from src.evaluation.baseline_scheduler import BaselineScheduler
from src.evaluation.performance_metrics import PerformanceMetrics
from src.scheduler.downlink_scheduler import DownlinkScheduler
from src.classification.edge_inference import EdgeAIInference
from src.prioritization.mission_priority import MissionPriority


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT / "data" / "metadata" / "eurosat_index.csv"
)

SAMPLE_SIZE = 20
NUMBER_OF_RUNS = 5
BANDWIDTH_KB = 20


def evaluate_sample(sample, run_number):

    images = []

    inference_engine = EdgeAIInference()
    priority_engine = MissionPriority()

    print(f"\nProcessing sample {run_number}...")

    for _, row in sample.iterrows():

        image_path = Path(row["image_path"])

        prediction = inference_engine.classify_image(
            str(image_path)
        )

        image_record = {
            "image_id": f"RUN{run_number}_IMG{len(images) + 1:04d}",
            "image_path": str(image_path),
            "image_size_bytes": image_path.stat().st_size,
            "predicted_class": prediction["predicted_class"],
            "confidence": prediction["confidence"]
        }

        images.append(image_record)

    priority_results = [
        priority_engine.calculate_priority(image, images)
        for image in images
    ]

    baseline = BaselineScheduler(
        bandwidth_capacity_kb=BANDWIDTH_KB
    )

    intelligent = DownlinkScheduler(
        bandwidth_capacity_kb=BANDWIDTH_KB
    )

    metrics_engine = PerformanceMetrics()

    results = {}

    schedules = {
        "FIFO": baseline.schedule_fifo(images),
        "SMALLEST_FIRST": baseline.schedule_smallest_first(images),
        "INTELLIGENT": intelligent.schedule(images, priority_results)
    }

    for name, schedule in schedules.items():

        metrics = metrics_engine.calculate_metrics(
            schedule,
            priority_results
        )

        results[name] = metrics

    return results


def run_multiple_evaluations():

    print("\nMULTI-SAMPLE SCHEDULER EVALUATION")
    print("=" * 55)

    dataset = pd.read_csv(DATASET_PATH)

    all_results = []

    for run in range(NUMBER_OF_RUNS):

        sample = dataset.sample(
            n=min(SAMPLE_SIZE, len(dataset)),
            random_state=42 + run
        )

        results = evaluate_sample(sample, run + 1)

        for algorithm, metrics in results.items():

            all_results.append({
                "Run": run + 1,
                "Algorithm": algorithm,
                "Images_Selected": metrics["images_selected"],
                "Bandwidth_Utilization": metrics["bandwidth_utilization_percent"],
                "Mission_Priority": metrics["total_priority"]
            })

    results_df = pd.DataFrame(all_results)

    output_dir = PROJECT_ROOT / "data" / "evaluation"
    output_dir.mkdir(parents=True, exist_ok=True)

    results_path = output_dir / "multi_sample_results.csv"

    results_df.to_csv(results_path, index=False)

    print("\nINDIVIDUAL RUN RESULTS")
    print(results_df.to_string(index=False))

    print("\nAVERAGE PERFORMANCE")
    summary = results_df.groupby("Algorithm")[
        [
            "Images_Selected",
            "Bandwidth_Utilization",
            "Mission_Priority"
        ]
    ].mean()

    print(summary.round(3))

    print("\nResults saved to:")
    print(results_path)


if __name__ == "__main__":
    run_multiple_evaluations()
