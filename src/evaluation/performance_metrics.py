
class PerformanceMetrics:

    
    def calculate_metrics(self, schedule_results, priority_results=None):

        selected_images = schedule_results["selected_images"]
        deferred_images = schedule_results["deferred_images"]

        total_images = len(selected_images) + len(deferred_images)

        bandwidth_used = schedule_results.get(
            "bandwidth_used_bytes",
            schedule_results.get("total_bytes", 0)
        )

        bandwidth_capacity = schedule_results["bandwidth_capacity_bytes"]

        images_selected = len(selected_images)
        images_deferred = len(deferred_images)

        bandwidth_used_kb = bandwidth_used / 1024
        bandwidth_capacity_kb = bandwidth_capacity / 1024

        delivery_rate = (
            (images_selected / total_images) * 100
            if total_images > 0 else 0
        )

        bandwidth_utilization = (
            (bandwidth_used / bandwidth_capacity) * 100
            if bandwidth_capacity > 0 else 0
        )

        metrics = {
            "total_images": total_images,
            "images_selected": images_selected,
            "images_deferred": images_deferred,
            "bandwidth_used_kb": bandwidth_used_kb,
            "bandwidth_capacity_kb": bandwidth_capacity_kb,
            "delivery_rate_percent": delivery_rate,
            "bandwidth_utilization_percent": bandwidth_utilization
        }

        # Calculate mission priority delivered by selected images
        if priority_results is not None:

            priority_map = {
                result["image_id"]: result["priority_score"]
                for result in priority_results
            }

            total_priority = sum(
                priority_map.get(image["image_id"], 0)
                for image in selected_images
            )

            metrics["total_priority"] = total_priority

        elif "total_priority" in schedule_results:

            metrics["total_priority"] = schedule_results["total_priority"]

        return metrics


    def display_metrics(self, algorithm_name, metrics):

        print("\n" + "=" * 45)
        print(f"{algorithm_name} PERFORMANCE REPORT")
        print("=" * 45)

        print("Total Images:", metrics["total_images"])
        print("Images Selected:", metrics["images_selected"])
        print("Images Deferred:", metrics["images_deferred"])

        print(
            f"Bandwidth Used: "
            f"{metrics['bandwidth_used_kb']:.2f} KB"
        )

        print(
            f"Bandwidth Utilization: "
            f"{metrics['bandwidth_utilization_percent']:.2f}%"
        )

        print(
            f"Image Selection Rate: "
            f"{metrics['delivery_rate_percent']:.2f}%"
        )

        if "total_priority" in metrics:
            print(
                f"Total Mission Priority: "
                f"{metrics['total_priority']:.3f}"
            )
