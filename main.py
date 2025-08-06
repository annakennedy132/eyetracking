import time
import csv
from datetime import datetime
from rich.prompt import Prompt, Confirm
import matplotlib.pyplot as plt
import tobii_research as tr

def run():
    PRINT_INIT_INFO = True

    eyetrackers = tr.find_all_eyetrackers()
    if not eyetrackers:
        print("No Tobii eye tracker found.")
        return

    tobii_spark = eyetrackers[0]

    if PRINT_INIT_INFO:
        print("Address: " + tobii_spark.address)
        print("Model: " + tobii_spark.model)
        print("Name: " + tobii_spark.device_name)
        print("Serial number: " + tobii_spark.serial_number)

    # Choose which eye(s) to record
    mode = Prompt.ask("Record gaze from which eye?", choices=["left", "right", "both"], default="both")

    # List to store gaze data
    gaze_data_list = []

    def gaze_data_callback(gaze_data):
        # Extract gaze points
        left = gaze_data.get('left_gaze_point_on_display_area')
        right = gaze_data.get('right_gaze_point_on_display_area')

        timestamp = time.time()

        if mode == "left":
            print(f"Left: {left}")
            gaze_data_list.append([timestamp, left[0] if left else None, left[1] if left else None, None, None])
        elif mode == "right":
            print(f"Right: {right}")
            gaze_data_list.append([timestamp, None, None, right[0] if right else None, right[1] if right else None])
        else:  # both
            print(f"Left: {left} \t Right: {right}")
            gaze_data_list.append([
                timestamp,
                left[0] if left else None,
                left[1] if left else None,
                right[0] if right else None,
                right[1] if right else None
            ])

    # Confirm start
    begin = Confirm.ask("Ready to begin gaze data acquisition?")
    assert begin

    # Subscribe to data
    tobii_spark.subscribe_to(tr.EYETRACKER_GAZE_DATA, gaze_data_callback, as_dictionary=True)

    input("Press Enter to stop recording...")

    # Unsubscribe
    tobii_spark.unsubscribe_from(tr.EYETRACKER_GAZE_DATA, gaze_data_callback)

    # Save to CSV
    filename = f"gaze_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "left_x", "left_y", "right_x", "right_y"])
        writer.writerows(gaze_data_list)

    print(f"Gaze data saved to {filename}")

    # Plot
    plot_gaze(gaze_data_list, mode)


def plot_gaze(data, mode):
    fig, ax = plt.subplots()

    if mode in ["left", "both"]:
        left_x = [row[1] for row in data if row[1] is not None]
        left_y = [row[2] for row in data if row[2] is not None]
        ax.scatter(left_x, left_y, label="Left Eye", alpha=0.6)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    if mode in ["right", "both"]:
        right_x = [row[3] for row in data if row[3] is not None]
        right_y = [row[4] for row in data if row[4] is not None]
        ax.scatter(right_x, right_y, label="Right Eye", alpha=0.6)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    ax.set(xlim=(0, 1), ylim=(0, 1))
    plt.gca().invert_yaxis()
    plt.title("Gaze Points")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    plt.show()

if __name__ == '__main__':
    run()
