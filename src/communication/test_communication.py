from src.communication.downlink_communication import DownlinkCommunication


# Create sample selected images
selected_images = [
    {
        "image_id": "SAT_IMG_0001",
        "image_size_bytes": 5000,
        "mission_status": "PENDING"
    },
    {
        "image_id": "SAT_IMG_0002",
        "image_size_bytes": 7000,
        "mission_status": "PENDING"
    },
    {
        "image_id": "SAT_IMG_0003",
        "image_size_bytes": 4000,
        "mission_status": "PENDING"
    }
]


# Initialize communication module
communication = DownlinkCommunication(
    transmission_rate_kbps=100,
    packet_loss_rate=0.05
)


# Simulate transmission
results = communication.transmit_images(selected_images)


# Display results
communication.display_results(results)