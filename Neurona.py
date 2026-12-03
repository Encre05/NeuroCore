import torch
import torch.nn as nn

class Neuron(nn.Module):
    def __init__(self, num_classes=4):
        super().__init__()

        # Neural network layers
        self.network = nn.Sequential(
            nn.Linear(5, 32),
            nn.ReLU(),
            nn.Linear(32, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )

    # Calculate the network output
    def forward(self, data):
        output = self.network(data)
        return output
