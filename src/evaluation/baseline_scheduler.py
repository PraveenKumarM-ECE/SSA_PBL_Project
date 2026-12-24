
class BaselineScheduler:

    def __init__(self, bandwidth_capacity_kb=20):

        self.bandwidth_capacity_bytes = (
            bandwidth_capacity_kb * 1024
        )

        print("Baseline FIFO Scheduler Initialized")
        print(
            "Available Bandwidth:",
            bandwidth_capacity_kb,
            "KB"
        )

    
    def schedule_fifo(self, images):

        selected_images = []
        deferred_images = []

        remaining_bandwidth = self.bandwidth_capacity_bytes

        for index, image in enumerate(images):

            image_size = image["image_size_bytes"]

            if image_size <= remaining_bandwidth:

                selected_images.append(image)
                remaining_bandwidth -= image_size

            else:

                # Defer this image and all remaining images
                deferred_images = images[index:]
                break

        results = {

            "selected_images": selected_images,

            "deferred_images": deferred_images,

            "bandwidth_used_bytes": (
                self.bandwidth_capacity_bytes
                - remaining_bandwidth
            ),

            "bandwidth_capacity_bytes": (
                self.bandwidth_capacity_bytes
            )
        }

        return results


    
    def schedule_smallest_first(self, images):

        selected_images = []
        deferred_images = []

        remaining_bandwidth = self.bandwidth_capacity_bytes

        # Sort images by size (smallest first)
        sorted_images = sorted(
            images,
            key=lambda image: image["image_size_bytes"]
        )

        for image in sorted_images:

            image_size = image["image_size_bytes"]

            if image_size <= remaining_bandwidth:

                selected_images.append(image)
                remaining_bandwidth -= image_size

            else:

                deferred_images.append(image)

        results = {

            "selected_images": selected_images,

            "deferred_images": deferred_images,

            "bandwidth_used_bytes": (
                self.bandwidth_capacity_bytes
                - remaining_bandwidth
            ),

            "bandwidth_capacity_bytes": (
                self.bandwidth_capacity_bytes
            )
        }

        return results

