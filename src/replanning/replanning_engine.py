class ReplanningEngine:

    def __init__(self):
        print("Mission Replanning Engine Initialized")

    def prepare_next_pass(self, communication_results, schedule_results):

        failed_images = communication_results["failed_images"]
        deferred_images = schedule_results["deferred_images"]

        retry_queue = failed_images.copy()
        deferred_queue = deferred_images.copy()

        next_pass_images = retry_queue + deferred_queue

        print("\nNEXT PASS REPLANNING RESULTS")
        print("-----------------------------------")

        print("Failed Images to Retry:", len(retry_queue))
        print("Deferred Images:", len(deferred_queue))
        print("Total Images for Next Pass:", len(next_pass_images))

        return next_pass_images