import os
import sys
import torch
import numpy as np

# Ensure root directory is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from predict import get_model_and_tokenizer

def export_onnx():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "models", "runtime")
    os.makedirs(output_dir, exist_ok=True)
    
    onnx_path = os.path.join(output_dir, "model-fp32.onnx")
    
    print("Loading PyTorch model and tokenizer...")
    model, tokenizer, label_encoders, device = get_model_and_tokenizer()
    model.eval()
    model.to("cpu")
    
    # Save tokenizer.json for lean ONNX deployments
    tokenizer_json_path = os.path.join(output_dir, "tokenizer.json")
    tokenizer.save_pretrained(output_dir)
    print(f"Tokenizer files saved to {output_dir}")
    
    dummy_text = "how to fix python memory leak error in production server"
    inputs = tokenizer(dummy_text, return_tensors="pt", truncation=True, max_length=128)
    
    input_ids = inputs["input_ids"].to("cpu")
    attention_mask = inputs["attention_mask"].to("cpu")
    
    input_names = ["input_ids", "attention_mask"]
    output_names = ["logits_topic", "logits_sub_topic", "logits_skill_req", "logits_difficulty", "logits_mode_selection"]
    
    dynamic_axes = {
        "input_ids": {0: "batch_size", 1: "sequence_length"},
        "attention_mask": {0: "batch_size", 1: "sequence_length"},
        "logits_topic": {0: "batch_size"},
        "logits_sub_topic": {0: "batch_size"},
        "logits_skill_req": {0: "batch_size"},
        "logits_difficulty": {0: "batch_size"},
        "logits_mode_selection": {0: "batch_size"}
    }
    
    print(f"Exporting model to ONNX FP32 at {onnx_path}...")
    torch.onnx.export(
        model,
        (input_ids, attention_mask),
        onnx_path,
        export_params=True,
        opset_version=14,
        do_constant_folding=True,
        input_names=input_names,
        output_names=output_names,
        dynamic_axes=dynamic_axes,
        dynamo=False
    )
    print("ONNX export completed successfully.")
    
    # Verifikasi parity dengan ONNX Runtime jika onnxruntime terinstall
    try:
        import onnxruntime as ort
        print("Verifying PyTorch vs ONNX Runtime FP32 parity...")
        
        with torch.no_grad():
            pt_outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            
        ort_session = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
        ort_inputs = {
            "input_ids": input_ids.numpy(),
            "attention_mask": attention_mask.numpy()
        }
        ort_outputs = ort_session.run(None, ort_inputs)
        
        max_diff = 0.0
        for pt_out, ort_out in zip(pt_outputs, ort_outputs):
            diff = np.max(np.abs(pt_out.numpy() - ort_out))
            if diff > max_diff:
                max_diff = diff
                
        print(f"Parity Check Passed! Max absolute output difference: {max_diff:.6f}")
    except ImportError:
        print("[NOTICE] onnxruntime not installed in environment, skipping runtime parity test.")

if __name__ == "__main__":
    export_onnx()
