# evaluate_python.py

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import matplotlib.pyplot as plt


# -------------------- YOUR DATA --------------------
y_true = ["class1", "class2", "class1", "class3", "class2", "class1"]
y_pred = ["class1", "class2", "class3", "class3", "class1", "class1"]
# ---------------------------------------------------


# ---------------- PERFORMANCE METRICS ----------------
def evaluate_model(y_true, y_pred):
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="macro", zero_division=0)
    rec = recall_score(y_true, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)

    print("\n=========== MODEL PERFORMANCE ===========")
    print(f"Accuracy           : {acc:.4f}")
    print(f"Precision (macro)  : {prec:.4f}")
    print(f"Recall (macro)     : {rec:.4f}")
    print(f"F1-score (macro)   : {f1:.4f}")
    print("==========================================\n")

    return acc, prec, rec, f1


# ---------------- CONFUSION MATRIX PLOT ----------------
def plot_conf_matrix(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    labels = sorted(list(set(y_true)))

    plt.figure(figsize=(6, 4))
    plt.imshow(cm, interpolation="nearest")
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted Labels")
    plt.ylabel("Actual Labels")

    plt.xticks(range(len(labels)), labels)
    plt.yticks(range(len(labels)), labels)

    for i in range(len(cm)):
        for j in range(len(cm[i])):
            plt.text(j, i, cm[i][j], ha="center", va="center", fontsize=12)

    plt.colorbar()
    plt.tight_layout()
    plt.show()


# ---------------- BAR GRAPH FOR PRECISION, F1 ----------------
def plot_precision_f1(precision, recall, f1):
    plt.figure(figsize=(6, 4))

    metrics = ["Precision", "Recall", "F1-score"]
    values = [precision, recall, f1]

    plt.bar(metrics, values)
    plt.ylim(0, 1)
    plt.title("Model Performance Metrics")
    plt.ylabel("Score")

    for i, v in enumerate(values):
        plt.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=12)

    plt.tight_layout()
    plt.show()


# ----------------- MAIN RUN BLOCK -----------------
if __name__ == "__main__":
    print("Running model evaluation...\n")

    acc, prec, rec, f1 = evaluate_model(y_true, y_pred)

    print("Opening Confusion Matrix...")
    plot_conf_matrix(y_true, y_pred)

    print("Opening Precision–F1 Graph...")
    plot_precision_f1(prec, rec, f1)

    print("\nDone!")
