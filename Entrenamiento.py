import os
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch.utils.data import TensorDataset, DataLoader
from Neurona import Neuron

# Dataset configuration
FEATURES = ["magnitude", "depth", "cdi", "mmi", "sig"]
ALERTS = ["green", "yellow", "orange", "red"]

# Prepare the dataset
def prepare_data(csv_file):
    data = pd.read_csv(csv_file)
    data = data[FEATURES + ["alert"]].copy()
    for column in FEATURES:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data["alert"] = (data["alert"].astype(str).str.strip().str.lower() )
    data = data.dropna()
    data = data[data["alert"].isin(ALERTS)]
    if len(data) < 10: 
        raise ValueError("Not enough valid records.")
    X = data[FEATURES].values
    y = data["alert"].map({alert: i for i, alert in enumerate(ALERTS)}).values
    # Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    return X_train, X_test, y_train, y_test

# Train the neural network
def train_network(csv_file, model_folder, epochs=100):
    X_train, X_test, y_train, y_test = prepare_data(csv_file)
    # Normalize the input data
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    # Convert data into tensors
    X_train = torch.tensor(X_train, dtype=torch.float32)
    X_test = torch.tensor(X_test, dtype=torch.float32)
    y_train = torch.tensor(y_train, dtype=torch.long)
    y_test = torch.tensor(y_test, dtype=torch.long)
    # Create data loaders
    train_dataset = TensorDataset(X_train, y_train)
    train_loader = DataLoader(
        train_dataset,
        batch_size=32,
        shuffle=True
    )

    # Select the device
    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )
    print(f"Device: {device}")

    # Create the neural network
    model = Neuron(len(ALERTS)).to(device)
    loss_function = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    # Start training
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for inputs, labels in train_loader:
            inputs = inputs.to(device)
            labels = labels.to(device)
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = loss_function(outputs, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        if (epoch + 1) % 10 == 0:
            print(
                f"Epoch {epoch + 1}/{epochs} | "
                f"Loss: {total_loss / len(train_loader):.4f}"
            )

    # Evaluate the network
    model.eval()
    with torch.no_grad():
        X_test = X_test.to(device)
        y_test = y_test.to(device)
        outputs = model(X_test)
        predictions = torch.argmax(outputs, dim=1)
        accuracy = (
            (predictions == y_test).sum().item()
            / len(y_test)
        ) * 100

    # Save the model and scaler information
    os.makedirs(model_folder, exist_ok=True)
    torch.save({
        "model": model.state_dict(),
        "scaler_mean": scaler.mean_.tolist(),
        "scaler_scale": scaler.scale_.tolist(),
        "features": FEATURES,
        "alerts": ALERTS
    }, os.path.join(model_folder, "neurocore.pth"))
    print("\nTraining completed.")
    print(f"Validation accuracy: {accuracy:.2f}%")
    return accuracy

# Load the trained network
def load_predictor(model_path):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(
        model_path,
        map_location=device,
        weights_only=True
    )

    model = Neuron(len(checkpoint["alerts"])).to(device)
    model.load_state_dict(checkpoint["model"])
    model.eval()
    predictor = {
        "model": model,
        "mean": torch.tensor(
            checkpoint["scaler_mean"],
            dtype=torch.float32,
            device=device
        ),
        "scale": torch.tensor(
            checkpoint["scaler_scale"],
            dtype=torch.float32,
            device=device
        ),
        "alerts": checkpoint["alerts"],
        "device": device
    }
    return predictor

# Predict several earthquake records
def predict_batch(values, predictor):
    values = torch.tensor(
        values,
        dtype=torch.float32,
        device=predictor["device"]
    )
    # Normalize the input data
    values = (
        values - predictor["mean"]
    ) / predictor["scale"]
    # Get the predictions
    with torch.no_grad():
        outputs = predictor["model"](values)
        predictions = torch.argmax(outputs, dim=1)
    return [
        predictor["alerts"][index]
        for index in predictions.cpu().tolist()
    ]

# Load the test records for performance evaluation
def load_test_data(csv_file):
    X_train, X_test, y_train, y_test = prepare_data(csv_file)
    return X_test, y_test

# Identify an individual earthquake
def identify_earthquake(values, model_path):
    if not os.path.isfile(model_path):
        print("You must train the network first.")
        return
    predictor = load_predictor(model_path)
    prediction = predict_batch([values], predictor)[0]
    print("\nEarthquake Alert")
    print("------------------------------")
    print(f"Predicted alert: {prediction.upper()}")