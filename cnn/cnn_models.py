"""Định nghĩa kiến trúc mạng tích chập một chiều (1D-CNN) cho dữ liệu bảng đái tháo đường."""

import torch
import torch.nn as nn


# Kiến trúc 1D-CNN 3 tầng cố định (1 Conv1d + 2 Linear, 18.754 tham số) dùng chung cho 3 tập dữ liệu
class TabularCNN1D_3Layer(nn.Module):
    def __init__(self, input_dim: int = 18, num_classes: int = 2, dropout: float = 0.3):
        super().__init__()
        self.input_dim = input_dim
        self.num_classes = num_classes
        self.conv_block = nn.Sequential(
            nn.Conv1d(1, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool1d(kernel_size=2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * (input_dim // 2), 64),
            nn.ReLU(),
            nn.Dropout(p=dropout),
            nn.Linear(64, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.dim() == 2:
            x = x.unsqueeze(1)
        return self.classifier(self.conv_block(x))


# Kiến trúc 1D-CNN 5 tầng (3 Conv1d + 2 Linear, 104.962 tham số) phục vụ đối chứng độ sâu
class TabularCNN1D_5Layer(nn.Module):
    def __init__(self, input_dim: int = 18, num_classes: int = 2, dropout: float = 0.3):
        super().__init__()
        self.input_dim = input_dim
        self.num_classes = num_classes
        self.conv_block = nn.Sequential(
            nn.Conv1d(1, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv1d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool1d(kernel_size=2),
            nn.Conv1d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * (input_dim // 2), 64),
            nn.ReLU(),
            nn.Dropout(p=dropout),
            nn.Linear(64, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.dim() == 2:
            x = x.unsqueeze(1)
        return self.classifier(self.conv_block(x))
