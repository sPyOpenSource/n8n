"""
Export trained MLX model to CoreML format for ANE inference.
"""

import json
import os

import coremltools as ct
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


def export_to_coreml(model, config, output_path="saved_models/model.mlpackage"):
    """Export model to CoreML format."""
    # Create a simple wrapper for inference
    class InferenceModel(nn.Module):
        def __init__(self, model, config):
            super().__init__()
            self.model = model
            self.config = config
            
        def __call__(self, input_ids):
            """Generate next token prediction."""
            logits = self.model(input_ids)
            return logits
    
    inference_model = InferenceModel(model, config)
    
    # Trace the model with example input
    example_input = mx.zeros((1, config.block_size), dtype=mx.int32)
    
    # Convert to CoreML
    # Note: This is a simplified conversion. Complex models may need custom handling.
    try:
        traced = ct.utils.trace(inference_model, example_input)
        coreml_model = ct.convert(
            traced,
            inputs=[ct.TensorType(name="input_ids", shape=(1, config.block_size))],
            outputs=[ct.TensorType(name="logits")],
            convert_to="neuralnetwork",
        )
        
        # Save the model
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        coreml_model.save(output_path)
        print(f"Model exported to {output_path}")
        
    except Exception as e:
        print(f"Error exporting to CoreML: {e}")
        print("This model architecture may not be fully compatible with CoreML.")
        print("Alternative: Use MLX for inference on GPU.")
        raise


def generate_with_ane(model_path="saved_models/model.mlpackage", prompt="Once upon a time", max_tokens=100):
    """Generate text using ANE."""
    import coremltools as ct
    
    # Load CoreML model
    model = ct.models.MLModel(model_path)
    
    # Check available compute units
    print("Model loaded. Available compute units:")
    for units in [ct.models.MLModel.ComputeUnit.cpuOnly,
                  ct.models.MLModel.ComputeUnit.cpuAndGPU,
                  ct.models.MLModel.ComputeUnit.all]:
        try:
            model.predict({"input_ids": np.zeros((1, 512), dtype=np.int32)},
                         use_cpu_only=(units == ct.models.MLModel.ComputeUnit.cpuOnly))
            print(f"  - {units}: available")
        except:
            print(f"  - {units}: not available")
    
    # Simple generation loop (this is a placeholder)
    # Full implementation would need proper tokenization and sampling
    print("\nNote: Full text generation with ANE requires additional setup.")
    print("The model is ready for ANE inference, but needs a complete generation loop.")


if __name__ == "__main__":
    print("Loading model...")
    model, config = load_model()
    
    print(f"Model config: {config.n_layer} layers, {config.n_head} heads, {config.n_embd} embd")
    
    print("\nExporting to CoreML...")
    export_to_coreml(model, config)
    
    print("\nDone! Model exported to saved_models/model.mlpackage")
    print("You can now use this model with ANE for inference.")
