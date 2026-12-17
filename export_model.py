"""
Export saved_models/model.pkl to saved_models/model.json so a Java program
can load the trained weights without needing a pickle reader.
"""
import json
import pickle
import os
import sys

SAVE_DIR = "saved_models"


def main():
    model_path = os.path.join(SAVE_DIR, "model.pkl")
    config_path = os.path.join(SAVE_DIR, "config.json")
    out_path = os.path.join(SAVE_DIR, "model.json")

    if not os.path.exists(model_path):
        print(f"ERROR: {model_path} not found. Run train.py first.")
        return
    if not os.path.exists(config_path):
        print(f"ERROR: {config_path} not found. Run train.py first.")
        return

    import mlx.core as mx
    import numpy as np

    with open(model_path, "rb") as f:
        params = pickle.load(f)

    export = {}
    total_params = 0
    for k, v in params.items():
        # MLX array -> numpy -> nested list
        arr = np.asarray(v, dtype=np.float32)
        export[k] = arr.tolist()
        total_params += arr.size

    with open(out_path, "w") as f:
        json.dump(export, f)

    print(f"Exported {len(export)} tensors ({total_params / 1e6:.1f}M params) to {out_path}")


if __name__ == "__main__":
    main()
