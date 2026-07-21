import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def quantize_onnx():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_dir = os.path.join(base_dir, "models", "runtime")
    fp32_path = os.path.join(model_dir, "model-fp32.onnx")
    int8_path = os.path.join(model_dir, "model-int8.onnx")
    
    if not os.path.exists(fp32_path):
        print(f"Error: FP32 model not found at {fp32_path}. Please run export_onnx.py first.")
        return
        
    try:
        from onnxruntime.quantization import quantize_dynamic, QuantType
        print(f"Applying Dynamic 8-bit Quantization on {fp32_path}...")
        
        quantize_dynamic(
            model_input=fp32_path,
            model_output=int8_path,
            weight_type=QuantType.QUInt8
        )
        
        fp32_size = os.path.getsize(fp32_path) / (1024 * 1024)
        int8_size = os.path.getsize(int8_path) / (1024 * 1024)
        print(f"Quantization completed successfully!")
        print(f"  -> FP32 model size: {fp32_size:.2f} MB")
        print(f"  -> INT8 model size: {int8_size:.2f} MB")
        print(f"  -> Compression ratio: {(1 - int8_size/fp32_size)*100:.2f}% reduction")
    except ImportError:
        print("[NOTICE] onnxruntime.quantization not available. Skipping quantization.")

if __name__ == "__main__":
    quantize_onnx()
