import random


class DownlinkCommunication:

    def __init__(
        self,
        transmission_rate_kbps=100,
        packet_loss_rate=0.05
    ):
        self.transmission_rate_kbps = transmission_rate_kbps
        self.packet_loss_rate = packet_loss_rate

        print("Satellite-Ground Communication Module Initialized")

    def transmit_images(self, selected_images):

        received_images = []
        failed_images = []

        total_data_transmitted = 0

        print("\nStarting Satellite-to-Ground Transmission...")
        print("-------------------------------------------")

        for image in selected_images:

            image_id = image["image_id"]
            image_size = image["image_size_bytes"]

            # Simulate communication failure
            if random.random() < self.packet_loss_rate:

                image["mission_status"] = "TRANSMISSION_FAILED"
                failed_images.append(image_id)

                print(f"{image_id}: Transmission Failed")

            else:

                image["mission_status"] = "RECEIVED"
                received_images.append(image)

                total_data_transmitted += image_size

                print(f"{image_id}: Successfully Received")

        results = {
            "received_images": received_images,
            "failed_images": failed_images,
            "total_received": len(received_images),
            "total_failed": len(failed_images),
            "total_data_transmitted_bytes": total_data_transmitted
        }

        return results

    def display_results(self, results):

        print("\nDownlink Communication Results")
        print("--------------------------------")

        print("Successfully Received:",
              results["total_received"])

        print("Transmission Failed:",
              results["total_failed"])

        print(
            "Total Data Transmitted:",
            round(
                results["total_data_transmitted_bytes"] / 1024,
                2
            ),
            "KB"
        )