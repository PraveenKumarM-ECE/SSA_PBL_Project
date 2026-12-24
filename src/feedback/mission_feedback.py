class MissionFeedback:

    def generate_feedback(self, communication_results, schedule_results):

        received_images = communication_results["received_images"]
        failed_images = communication_results["failed_images"]
        deferred_images = schedule_results["deferred_images"]

        feedback = {
            "successfully_received": len(received_images),
            "transmission_failed": len(failed_images),
            "deferred_images": len(deferred_images),
            "total_received_data_bytes":
                communication_results["total_data_transmitted_bytes"],
            "retransmission_required": failed_images
        }

        return feedback

    def display_feedback(self, feedback):

        print("\nMISSION FEEDBACK REPORT")
        print("-----------------------------------")

        print(
            "Successfully Received:",
            feedback["successfully_received"]
        )

        print(
            "Transmission Failed:",
            feedback["transmission_failed"]
        )

        print(
            "Deferred Images:",
            feedback["deferred_images"]
        )

        print(
            "Data Received:",
            round(
                feedback["total_received_data_bytes"] / 1024,
                2
            ),
            "KB"
        )

        print(
            "Images Requiring Retransmission:",
            feedback["retransmission_required"]
        )