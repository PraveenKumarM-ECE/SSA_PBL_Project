
import sqlite3
import os


class GroundStationDatabase:

    def __init__(self, database_path="data/ground_station.db"):

        os.makedirs(os.path.dirname(database_path), exist_ok=True)

        self.connection = sqlite3.connect(database_path)
        self.cursor = self.connection.cursor()

        self.create_table()

        print("Ground Station Database Initialized")

    def create_table(self):

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS received_images (
                image_id TEXT PRIMARY KEY,
                image_path TEXT,
                class_label TEXT,
                predicted_class TEXT,
                confidence REAL,
                capture_time TEXT,
                image_size_bytes INTEGER,
                mission_status TEXT
            )
        """)

        self.connection.commit()

    def store_received_images(self, received_images):

        for image in received_images:

            self.cursor.execute("""
                INSERT OR REPLACE INTO received_images
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                image["image_id"],
                image["image_path"],
                image["class_label"],
                image["predicted_class"],
                image["confidence"],
                image["capture_time"],
                image["image_size_bytes"],
                image["mission_status"]
            ))

        self.connection.commit()

        print(
            f"\n{len(received_images)} images stored "
            "in Ground Station Database."
        )

    def get_received_images(self):

        self.cursor.execute("""
            SELECT * FROM received_images
        """)

        return self.cursor.fetchall()

    def display_received_images(self):

        self.cursor.execute("""
            SELECT image_id, predicted_class, mission_status
            FROM received_images
        """)

        records = self.cursor.fetchall()

        print("\nGROUND STATION RECEIVED IMAGE DATABASE")
        print("---------------------------------------")

        for record in records:

            print(
                f"Image ID: {record[0]} | "
                f"Class: {record[1]} | "
                f"Status: {record[2]}"
            )

    def close(self):

        self.connection.close()
