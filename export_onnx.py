"""
Export trained MLX model to ONNX format for ANE inference via ONNX Runtime.
"""

import json
import os

import mlx.core as mx
import mlx.nn as nn
import numpy as np
from mlx.utils import tree_flatten

from train import GPT, GPTConfig


def load_model(model_path="saved_models/model.safetensors", config_path="saved_models/config.json"):
    """Load trained model from safetensors."""
    from safetensors.numpy import load_file
    
    with open(config_path, "r") as f:
        config_dict = json.load(f)
    
    config = GPTConfig(
        block_size=config_dict["block_size"],
        vocab_size=config_dict["vocab_size"],
        n_layer=config_dict["n_layer"],
        n_head=config_dict["n_head"],
        n_embd=config_dict["n_embd"],
    )
    
    model = GPT(config)
    
    # Load weights
    weights = load_file(model_path)
    params = {}
    for k, v in weights.items():
        params[k] = mx.array(v)
    
    model.load_weights(list(params.items()))
    mx.eval(model.parameters())
    
    return model, config


def export_to_onnx(model, config, output_path="saved_models/model.onnx"):
    """Export model to ONNX format."""
    try:
        import torch
        import torch.nn as nn
        
        # Create a PyTorch wrapper (simplified)
        class ONNXWrapper(nn.Module):
            def __init__(self, model, config):
                super().__init__()
                self.model = model
                self.config = config
                
            def forward(self, input_ids):
                """Forward pass."""
                logits = self.model(input_ids)
                return logits
        
        # This is a placeholder - actual conversion requires careful mapping
        print("ONNX export requires converting MLX model to PyTorch first.")
        print("This is a complex process due to architecture differences.")
        print("\nAlternative: Use MLX for inference on GPU (infer.py)")
        print("Or wait for direct MLX-to-CoreML support.")
        
    except ImportError:
        print("PyTorch not available. Install with: uv add torch")
        print("\nAlternative: Use MLX for inference on GPU (infer.py)")


def generate_with_ane_onnx(model_path="saved_models/model.onnx", prompt="Once upon a time", max_tokens=100):
    """Generate text using ANE via ONNX Runtime."""
    try:
        import onnxruntime as ort
        
        # Create session with CoreML execution provider
        sess = ort.InferenceSession(model_path, providers=["CoreMLExecutionProvider"])
        
        print("Model loaded with CoreML execution provider (ANE)")
        
        # Simple generation loop
        # This is a placeholder - full implementation needed
        print("\nNote: Full text generation requires additional setup.")
        
    except ImportError:
        print("ONNX Runtime not available. Install with: uv add onnxruntime")
    except Exception as e:
        print(f"Error: {e}")
        print("\nAlternative: Use MLX for inference on GPU (infer.py)")


if __name__ == "__main__":
    print("Loading model...")
    model, config = load_model()
    
    print(f"Model config: {config.n_layer} layers, {config.n_head} heads, {config.n_embd} embd")
    
    print("\nExporting to ONNX...")
    export_to_onnx(model, config)
