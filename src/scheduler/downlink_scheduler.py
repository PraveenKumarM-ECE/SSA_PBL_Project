
class DownlinkScheduler:

    def __init__(self, bandwidth_capacity_kb=20):

        self.bandwidth_capacity_bytes = bandwidth_capacity_kb * 1024

        print("Downlink Scheduler Initialized")
        print(
            f"Available Bandwidth: {bandwidth_capacity_kb} KB"
        )

    def schedule(self, images, priority_results):

        # Map priority scores using image IDs
        priority_map = {
            result["image_id"]: result["priority_score"]
            for result in priority_results
        }

        # Dynamic programming table
        capacity = self.bandwidth_capacity_bytes

        dp_values = [float("-inf")] * (capacity + 1)
        dp_items = [None] * (capacity + 1)

        dp_values[0] = 0
        dp_items[0] = ()

        # Process each image
        for index, image in enumerate(images):

            image_size = image["image_size_bytes"]
            image_id = image["image_id"]

            priority = priority_map.get(image_id, 0)

            if image_size <= 0 or image_size > capacity:
                continue

            # Update DP table backwards to prevent selecting
            # the same image more than once
            for used in range(capacity, image_size - 1, -1):

                previous_value = dp_values[used - image_size]

                if previous_value == float("-inf"):
                    continue

                new_value = previous_value + priority

                if new_value > dp_values[used]:

                    dp_values[used] = new_value
                    dp_items[used] = (
                        dp_items[used - image_size] + (index,)
                    )

        # Find the best combination
        best_capacity = max(
            range(capacity + 1),
            key=lambda x: dp_values[x]
        )

        selected_indices = dp_items[best_capacity] or ()

        selected_images = [
            images[index] for index in selected_indices
        ]

        selected_ids = {
            image["image_id"] for image in selected_images
        }

        deferred_images = [
            image for image in images
            if image["image_id"] not in selected_ids
        ]

        total_bytes = sum(
            image["image_size_bytes"]
            for image in selected_images
        )

        total_priority = sum(
            priority_map.get(image["image_id"], 0)
            for image in selected_images
        )

        return {
            "selected_images": selected_images,
            "deferred_images": deferred_images,
            "total_bytes": total_bytes,
            "total_priority": total_priority,
            "bandwidth_capacity_bytes": capacity
        }

    def display_schedule(self, result):

        print("\nDOWNLINK SCHEDULING RESULTS")
        print("-----------------------------------")

        print(
            "Images selected:",
            len(result["selected_images"])
        )

        print(
            "Images deferred:",
            len(result["deferred_images"])
        )

        print(
            f"Bandwidth used: "
            f"{result['total_bytes'] / 1024:.2f} KB"
        )

        print(
            f"Bandwidth available: "
            f"{result['bandwidth_capacity_bytes'] / 1024:.2f} KB"
        )

        print(
            f"Total priority value: "
            f"{result['total_priority']:.3f}"
        )

        print("\nSelected Images:")

        for image in result["selected_images"]:
            print(
                f"{image['image_id']} | "
                f"{image['image_size_bytes']} bytes"
            )

        print("\nDeferred Images:")

        for image in result["deferred_images"]:
            print(image["image_id"])
