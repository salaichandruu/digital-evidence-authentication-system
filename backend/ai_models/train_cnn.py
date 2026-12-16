"""
CNN Image Tampering Detection Training & Evaluation Script
==========================================================
Trains a Convolutional Neural Network (CNN) on a labelled two-class forensic image dataset
organized as:
    dataset_dir/
        authentic/   (Class 0 - Authentic / Unmodified images)
        tampered/    (Class 1 - Manipulated / Spliced / Copy-Move images)

Recommended public datasets:
- CASIA v2.0 (Au -> authentic/, Tp -> tampered/)
- Columbia Uncompressed Image Splicing Detection Dataset

Usage:
    python backend/ai_models/train_cnn.py --data-dir path/to/dataset --epochs 20 --batch-size 32
"""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

os.environ.setdefault("KERAS_HOME", str(Path(__file__).resolve().parent.parent / ".keras"))
import tensorflow as tf


def build_cnn_model(input_shape=(128, 128, 3)) -> tf.keras.Model:
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = True
    # Fine-tune top layers while keeping lower-level feature extractors stable
    for layer in base_model.layers[:-30]:
        layer.trainable = False

    inputs = tf.keras.layers.Input(shape=input_shape)
    x = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1.0)(inputs)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    x = tf.keras.layers.Dense(128, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.2)(x)
    outputs = tf.keras.layers.Dense(1, activation="sigmoid")(x)

    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=2e-4),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )
    return model


def train_and_evaluate(data_dir: str, output_dir: str, epochs: int = 20, batch_size: int = 32):
    data_path = Path(data_dir)
    if not (data_path / "authentic").exists() or not (data_path / "tampered").exists():
        raise FileNotFoundError(
            f"Dataset directory '{data_dir}' must contain 'authentic/' and 'tampered/' subdirectories."
        )

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_path,
        class_names=["authentic", "tampered"],
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=(128, 128),
        batch_size=batch_size,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_path,
        class_names=["authentic", "tampered"],
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=(128, 128),
        batch_size=batch_size,
    )

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.prefetch(buffer_size=AUTOTUNE)

    model = build_cnn_model()
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2),
    ]

    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=callbacks)

    # Evaluate on validation set
    y_true, y_pred = [], []
    for images, labels in val_ds:
        probs = model.predict(images, verbose=0).flatten()
        y_true.extend(labels.numpy().tolist())
        y_pred.extend((probs >= 0.5).astype(int).tolist())

    report = classification_report(y_true, y_pred, target_names=["authentic", "tampered"], output_dict=True)
    cm = confusion_matrix(y_true, y_pred).tolist()

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    model_file = out_path / "tampering_cnn.keras"
    model.save(model_file)

    metadata = {
        "version": f"cnn-v1-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M')}",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_dir": str(data_path.resolve()),
        "epochs_run": len(history.history["loss"]),
        "val_accuracy": float(max(history.history["val_accuracy"])),
        "val_auc": float(max(history.history["val_auc"])),
        "classification_report": report,
        "confusion_matrix": cm,
    }
    (out_path / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Model saved to {model_file}")
    print("Validation Accuracy:", metadata["val_accuracy"])
    print("Confusion Matrix:", cm)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train CNN image tampering detection model.")
    parser.add_argument("--data-dir", required=True, help="Path to dataset directory with authentic/ and tampered/")
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parent / "weights"),
        help="Directory to save tampering_cnn.keras and model_metadata.json",
    )
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()
    train_and_evaluate(args.data_dir, args.output_dir, args.epochs, args.batch_size)
