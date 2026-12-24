class ReplanningEngine:

    def __init__(self):
        print("Mission Replanning Engine Initialized")

    def prepare_next_pass(
        self,
        communication_results,
        schedule_results,
        all_images
    ):

        failed_ids = communication_results["failed_images"]

        deferred_images = schedule_results["deferred_images"]

        failed_images = [
            image for image in all_images
            if image["image_id"] in failed_ids
        ]

        next_pass_images = failed_images + deferred_images

        print("\nNEXT PASS REPLANNING RESULTS")
        print("-----------------------------------")

        print("Failed Images to Retry:", len(failed_images))
        print("Deferred Images:", len(deferred_images))
        print("Total Images for Next Pass:", len(next_pass_images))

        return next_pass_images