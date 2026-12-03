import os
from Entrenamiento import train_network, identify_earthquake

# Project paths
PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(PROJECT_FOLDER, "data")
MODEL_FOLDER = os.path.join(PROJECT_FOLDER, "models")
CSV_FILE = os.path.join(
    DATA_FOLDER,
    "earthquake_alert_balanced_dataset.csv"
)
MODEL_FILE = os.path.join(
    MODEL_FOLDER,
    "neurocore.pth"
)

# Prepare the neural network
def prepare_network():
    if not os.path.isfile(MODEL_FILE):
        print("\nTraining neural network...")
        print("------------------------------")
        if os.path.isfile(CSV_FILE):
            train_network(
                CSV_FILE,
                MODEL_FOLDER,
                epochs=100
            )
        else:
            print("Dataset not found.")
            return False
    return os.path.isfile(MODEL_FILE)

# Identify a new earthquake
def test_earthquake():
    print("\nEarthquake Data")
    print("------------------------------")
    try:
        magnitude = float(input("Magnitude: "))
        depth = float(input("Depth: "))
        cdi = float(input("CDI: "))
        mmi = float(input("MMI: "))
        sig = float(input("SIG: "))
        values = [magnitude, depth, cdi, mmi, sig]
        identify_earthquake(values, MODEL_FILE)
    except ValueError:
        print("Invalid input.")


# Main program
def main():
    print("\n================================")
    print("           NeuroCore")
    print("     Earthquake Prediction")
    print("================================")
    if not prepare_network():
        return
    while True:
        print("\n================================")
        print("           NeuroCore")
        print("================================")
        print("1. Identify earthquake alert")
        print("2. Exit")
        print("================================")
        option = input("Select an option: ")
        if option == "1":
            test_earthquake()
        elif option == "2":
            print("\nThank you for using NeuroCore.")
            break
        else:
            print("\nInvalid option.")

if __name__ == "__main__":
    main()
