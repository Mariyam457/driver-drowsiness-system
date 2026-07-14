"""
OPTIONAL: Train a lightweight CNN to classify eye state (open vs. closed)
as a deep-learning alternative/supplement to the geometric EAR method.

Expects a dataset directory structured as:
    dataset/
        train/
            open/   *.jpg
            closed/ *.jpg
        val/
            open/   *.jpg
            closed/ *.jpg

A suitable public dataset is the MRL Eye Dataset or CEW dataset.
Usage:
    python models/train_eye_state_model.py --data_dir ./dataset --epochs 15
"""
import argparse
import os

import tensorflow as tf
from tensorflow.keras import layers, models


def build_model(input_shape=(64, 64, 1)):
    model = models.Sequential([
        layers.Input(shape=input_shape),
        layers.Conv2D(16, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Conv2D(32, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Conv2D(64, 3, activation="relu", padding="same"),
        layers.MaxPooling2D(),
        layers.Flatten(),
        layers.Dense(64, activation="relu"),
        layers.Dropout(0.3),
        layers.Dense(1, activation="sigmoid"),  # 0 = closed, 1 = open
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", required=True)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--img_size", type=int, default=64)
    parser.add_argument("--out", default="models/eye_state_model.h5")
    args = parser.parse_args()

    train_dir = os.path.join(args.data_dir, "train")
    val_dir = os.path.join(args.data_dir, "val")

    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir, image_size=(args.img_size, args.img_size),
        color_mode="grayscale", batch_size=args.batch_size, label_mode="binary",
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir, image_size=(args.img_size, args.img_size),
        color_mode="grayscale", batch_size=args.batch_size, label_mode="binary",
    )

    normalization = layers.Rescaling(1.0 / 255)
    train_ds = train_ds.map(lambda x, y: (normalization(x), y))
    val_ds = val_ds.map(lambda x, y: (normalization(x), y))

    model = build_model((args.img_size, args.img_size, 1))
    model.fit(train_ds, validation_data=val_ds, epochs=args.epochs)

    model.save(args.out)
    print(f"Model saved to {args.out}")


if __name__ == "__main__":
    main()
