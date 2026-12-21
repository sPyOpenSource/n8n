# ANE Inference Guide

## Overview

Apple Silicon Macs have a Neural Engine (ANE/NPU) that can accelerate inference. However, MLX doesn't directly support ANE for training - it only supports CPU and GPU.

## Current Setup

### Training (GPU)
- Training uses MLX on GPU (optimal for training)
- Model saved as `saved_models/model.safetensors`

### Inference Options

#### Option 1: MLX GPU Inference (Recommended)
Use the provided `infer.py` script for reliable GPU-based inference:

```bash
uv run infer.py --prompt "Once upon a time" --max-tokens 100 --temperature 0.8
```

This uses MLX on GPU, which is fast and reliable.

#### Option 2: CoreML ANE Inference (Experimental)
Convert the model to CoreML format for ANE acceleration:

```bash
uv run export_coreml.py
```

**Note**: CoreML conversion of GPT models is complex due to:
- Custom attention mechanisms
- RoPE (Rotary Position Embeddings)
- Non-standard operations

The conversion may not work directly. If it fails, use Option 1.

## Using ANE with CoreML

If the CoreML export succeeds, you can use ANE for inference:

```python
import coremltools as ct
import numpy as np

# Load the CoreML model
model = ct.models.MLModel("saved_models/model.mlpackage")

# Configure for ANE
config = ct.models.MLModel.ComputeUnit.all  # Use all available units including ANE

# Run inference
input_data = {"input_ids": np.zeros((1, 512), dtype=np.int32)}
output = model.predict(input_data)
```

## Checking ANE Availability

To check if ANE is being used:

```python
import coremltools as ct

model = ct.models.MLModel("saved_models/model.mlpackage")

# Try different compute units
for units in [ct.models.MLModel.ComputeUnit.cpuOnly,
              ct.models.MLModel.ComputeUnit.cpuAndGPU,
              ct.models.MLModel.ComputeUnit.all]:
    try:
        model.predict({"input_ids": np.zeros((1, 512), dtype=np.int32)},
                     use_cpu_only=(units == ct.models.MLModel.ComputeUnit.cpuOnly))
        print(f"{units}: available")
    except:
        print(f"{units}: not available")
```

## Limitations

1. **ANE is inference-only**: Cannot be used for training
2. **CoreML conversion is complex**: GPT architectures may not convert cleanly
3. **Precision differences**: ANE uses fixed precision (FP16/INT8), which may affect output quality
4. **Model size**: ANE has memory limits for very large models

## Recommendations

- **For training**: Use MLX on GPU (current setup)
- **For inference**: Use `infer.py` for reliable GPU inference
- **For ANE acceleration**: Try CoreML conversion, but be prepared for compatibility issues

## Troubleshooting

If CoreML export fails:
1. Check the error message for unsupported operations
2. Consider simplifying the model architecture
3. Use MLX GPU inference as a fallback
4. Check for MLX/CoreML compatibility updates

## Alternative: ONNX Runtime

Another option is to convert to ONNX and use ONNX Runtime with CoreML execution provider:

```python
import onnxruntime as ort

# Create session with CoreML execution provider
sess = ort.InferenceSession("model.onnx", 
                            providers=["CoreMLExecutionProvider"])
```

This may provide better ANE support than direct CoreML conversion.
