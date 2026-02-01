
"""
Train Sign Language LSTM Model
Script to train the SignLSTM model on a dataset (e.g., ASL Alphabet or Custom Gestures).

Usage:
1. Prepare your dataset in numpy arrays (sequences of landmarks)
2. Run this script to generate 'sign_lstm_model.pth'
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from sklearn.model_selection import train_test_split

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from sklearn.model_selection import train_test_split

# --- Model Definition (Embedded for Standalone Execution) ---
class SignLSTM(nn.Module):
    def __init__(self, input_size=63, hidden_size=128, num_layers=2, num_classes=26):
        super(SignLSTM, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=0.2)
        self.fc = nn.Linear(hidden_size, num_classes)
        self.softmax = nn.Softmax(dim=1)

    def forward(self, x):
        # x: (batch, seq, feature)
        out, _ = self.lstm(x)
        out = self.fc(out[:, -1, :])
        return out

# --- Config ---
EPOCHS = 50
BATCH_SIZE = 32
LEARNING_RATE = 0.001
MODEL_PATH = "backend/app/models/weights/sign_lstm_model.pth"
DATA_PATH = "data/sign_language_data" # Placeholder

class SignDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.FloatTensor(X)
        self.y = torch.LongTensor(y)
        
    def __len__(self):
        return len(self.X)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

def load_data():
    """
    Placeholder data loader.
    In reality, you would load .npy files saved from MediaPipe extraction.
    X shape should be: (num_samples, sequence_length, 63)
    y shape should be: (num_samples,)
    """
    print("⚠️ No dataset found. Generating dummy data for demonstration...")
    # Dummy data: 100 samples, 30 frames each, 63 landmarks
    X = np.random.randn(100, 30, 63) 
    y = np.random.randint(0, 26, 100)
    return X, y

def train():
    # 1. Prepare Data
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    
    train_dataset = SignDataset(X_train, y_train)
    test_dataset = SignDataset(X_test, y_test)
    
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE)
    
    # 2. Init Model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = SignLSTM(input_size=63, hidden_size=128, num_classes=26).to(device)
    
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    
    print(f"🚀 Starting training on {device}")
    
    # 3. Training Loop
    for epoch in range(EPOCHS):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        for i, (inputs, labels) in enumerate(train_loader):
            inputs, labels = inputs.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
        print(f"Epoch {epoch+1}/{EPOCHS} | Loss: {running_loss/len(train_loader):.4f} | Acc: {100 * correct / total:.2f}%")
        
    # 4. Save Model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    torch.save(model.state_dict(), MODEL_PATH)
    print(f"✅ Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train()
