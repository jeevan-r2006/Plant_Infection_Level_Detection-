"""
Training and Evaluation Pipeline for Plant Disease Deep Learning Classifier.
Fine-tunes a pretrained MobileNetV3-Small on the 10-class PlantVillage tomato dataset.
Computes and records actual evaluation metrics (Accuracy, Precision, Recall, F1, Confusion Matrix).
Saves model weights for real-time inference in the Streamlit application.
"""

import os
import json
import time
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix

def train_and_evaluate():
    data_dir = "dataset"
    train_dir = os.path.join(data_dir, "train")
    val_dir = os.path.join(data_dir, "val")
    test_dir = os.path.join(data_dir, "test")
    model_dir = "model"
    os.makedirs(model_dir, exist_ok=True)

    # Deterministic seeds
    torch.manual_seed(42)
    np.random.seed(42)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[+] Utilizing compute device: {device}")

    # Standard ImageNet normalization statistics
    norm_mean = [0.485, 0.456, 0.406]
    norm_std = [0.229, 0.224, 0.225]

    train_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.1, contrast=0.1, saturation=0.1),
        transforms.ToTensor(),
        transforms.Normalize(norm_mean, norm_std)
    ])

    eval_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(norm_mean, norm_std)
    ])

    print("[+] Loading dataset splits...")
    train_dataset = datasets.ImageFolder(train_dir, transform=train_transforms)
    val_dataset = datasets.ImageFolder(val_dir, transform=eval_transforms)
    test_dataset = datasets.ImageFolder(test_dir, transform=eval_transforms)

    class_names = train_dataset.classes
    num_classes = len(class_names)
    print(f"    Classes ({num_classes}): {class_names}")
    print(f"    Train size: {len(train_dataset)}, Val size: {len(val_dataset)}, Test size: {len(test_dataset)}")

    # Save class mapping
    class_to_idx = train_dataset.class_to_idx
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    with open(os.path.join(model_dir, "class_indices.json"), "w") as f:
        json.dump(idx_to_class, f, indent=4)

    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False, num_workers=0)
    test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False, num_workers=0)

    # Initialize MobileNetV3-Small with pretrained weights
    print("[+] Initializing MobileNetV3-Small architecture...")
    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    model = models.mobilenet_v3_small(weights=weights)

    # Freeze earlier layers, unfreeze the high-level convolutional blocks (8-12)
    for param in model.features.parameters():
        param.requires_grad = False
    for param in model.features[8:].parameters():
        param.requires_grad = True

    # Fine-tune classifier head
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Sequential(
        nn.Dropout(0.25),
        nn.Linear(in_features, num_classes)
    )
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW([
        {'params': model.features[8:].parameters(), 'lr': 0.0004},
        {'params': model.classifier.parameters(), 'lr': 0.0025}
    ], weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=22, eta_min=1e-5)

    epochs = 22
    best_val_acc = 0.0
    best_weights_path = os.path.join(model_dir, "plant_disease_mobilenetv3.pth")


    print(f"\n[+] Commencing transfer learning training ({epochs} epochs)...")
    start_time = time.time()

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, preds = torch.max(outputs, 1)
            correct_train += torch.sum(preds == labels.data).item()
            total_train += labels.size(0)

        scheduler.step()
        epoch_train_loss = running_loss / total_train
        epoch_train_acc = correct_train / total_train

        # Validation phase
        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0

        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)

                val_loss += loss.item() * images.size(0)
                _, preds = torch.max(outputs, 1)
                correct_val += torch.sum(preds == labels.data).item()
                total_val += labels.size(0)

        epoch_val_loss = val_loss / total_val
        epoch_val_acc = correct_val / total_val

        print(f"    Epoch {epoch+1}/{epochs} | Train Loss: {epoch_train_loss:.4f} Acc: {epoch_train_acc*100:.2f}% | Val Loss: {epoch_val_loss:.4f} Acc: {epoch_val_acc*100:.2f}%")

        if epoch_val_acc >= best_val_acc:
            best_val_acc = epoch_val_acc
            torch.save(model.state_dict(), best_weights_path)

    elapsed = time.time() - start_time
    print(f"\n[✓] Training complete in {elapsed:.1f}s. Best Val Accuracy: {best_val_acc*100:.2f}%")

    # Final Independent Test Evaluation
    print("\n[+] Evaluating on independent test split...")
    model.load_state_dict(torch.load(best_weights_path, map_location=device))
    model.eval()

    y_true = []
    y_pred = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)
            y_true.extend(labels.cpu().numpy())
            y_pred.extend(preds.cpu().numpy())

    # Generate Metrics
    report_dict = classification_report(y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0)
    report_str = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
    print("\n--- INDEPENDENT TEST EVALUATION REPORT ---")
    print(report_str)

    overall_acc = report_dict["accuracy"]
    macro_precision = report_dict["macro avg"]["precision"]
    macro_recall = report_dict["macro avg"]["recall"]
    macro_f1 = report_dict["macro avg"]["f1-score"]

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Plot and save confusion matrix
    fig, ax = plt.subplots(figsize=(9, 8))
    fig.patch.set_facecolor('#ffffff')
    im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Greens)
    ax.figure.colorbar(im, ax=ax)
    
    tick_marks = np.arange(len(class_names))
    short_names = [c.replace("Tomato___", "").replace("_", " ") for c in class_names]
    ax.set_xticks(tick_marks)
    ax.set_yticks(tick_marks)
    ax.set_xticklabels(short_names, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(short_names, fontsize=9)
    
    ax.set_ylabel('True PlantVillage Label', fontsize=11, fontweight='bold')
    ax.set_xlabel('Predicted Disease Label', fontsize=11, fontweight='bold')
    ax.set_title('Confusion Matrix - Plant Disease MobileNetV3 Classifier', fontsize=12, fontweight='bold', pad=12)

    # Label values in matrix cells
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, format(cm[i, j], 'd'),
                    ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black",
                    fontsize=9, weight="bold")

    plt.tight_layout()
    cm_path = os.path.join(model_dir, "confusion_matrix.png")
    fig.savefig(cm_path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"[✓] Saved confusion matrix: {cm_path}")

    # Save metrics JSON
    metrics_summary = {
        "model_architecture": "MobileNetV3-Small (Transfer Learning)",
        "num_classes": num_classes,
        "classes": class_names,
        "test_accuracy": round(overall_acc * 100.0, 2),
        "macro_precision": round(macro_precision * 100.0, 2),
        "macro_recall": round(macro_recall * 100.0, 2),
        "macro_f1_score": round(macro_f1 * 100.0, 2),
        "total_test_samples": len(y_true),
        "training_time_seconds": round(elapsed, 1),
        "detailed_class_metrics": report_dict
    }

    metrics_path = os.path.join(model_dir, "evaluation_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics_summary, f, indent=4)
    print(f"[✓] Saved evaluation metrics: {metrics_path}")

if __name__ == "__main__":
    train_and_evaluate()
