class SecondPassScheduler:

    def __init__(self, bandwidth_capacity_kb=20):

        self.bandwidth_capacity_bytes = bandwidth_capacity_kb * 1024

        print("Second Pass Scheduler Initialized")
        print("Available Bandwidth:",
              bandwidth_capacity_kb, "KB")

    def schedule_next_pass(self, next_pass_queue):

        selected_images = []
        deferred_images = []

        remaining_bandwidth = self.bandwidth_capacity_bytes

        for image in next_pass_queue:

            image_size = image["image_size_bytes"]

            if image_size <= remaining_bandwidth:

                selected_images.append(image)
                remaining_bandwidth -= image_size

            else:

                deferred_images.append(image)

        results = {
            "selected_images": selected_images,
            "deferred_images": deferred_images,
            "bandwidth_used_bytes":
                self.bandwidth_capacity_bytes - remaining_bandwidth,
            "bandwidth_capacity_bytes":
                self.bandwidth_capacity_bytes
        }

        return results