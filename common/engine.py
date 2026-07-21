import abc
import os
import numpy as np

class BaseInferenceEngine(abc.ABC):
    @abc.abstractmethod
    def forward(self, encoded_inputs: dict) -> dict:
        """
        Executes model forward pass and returns raw logits dict:
        {
          "topic": ndarray,
          "sub_topic": ndarray,
          "skill_req": ndarray,
          "difficulty": ndarray,
          "mode_selection": ndarray
        }
        """
        pass

class PyTorchEngine(BaseInferenceEngine):
    def __init__(self, model_dir: str):
        import sys
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from predict import get_model_and_tokenizer
        import torch
        
        print(f"Initializing PyTorchEngine from {model_dir}...")
        self.model, _, _, self.device = get_model_and_tokenizer()
        self.model.eval()
        self.torch = torch

    def forward(self, encoded_inputs: dict) -> dict:
        input_ids = encoded_inputs["input_ids"]
        attention_mask = encoded_inputs["attention_mask"]
        
        if not isinstance(input_ids, self.torch.Tensor):
            input_ids = self.torch.tensor(input_ids, dtype=self.torch.long)
            attention_mask = self.torch.tensor(attention_mask, dtype=self.torch.long)
            
        input_ids = input_ids.to(self.device)
        attention_mask = attention_mask.to(self.device)
        
        with self.torch.no_grad():
            logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = self.model(
                input_ids=input_ids,
                attention_mask=attention_mask
            )
            
        return {
            "topic": logits_topic.cpu().numpy()[0],
            "sub_topic": logits_sub_topic.cpu().numpy()[0],
            "skill_req": logits_skill_req.cpu().numpy()[0],
            "difficulty": logits_difficulty.cpu().numpy()[0],
            "mode_selection": logits_mode_selection.cpu().numpy()[0]
        }

class ONNXEngine(BaseInferenceEngine):
    def __init__(self, model_path: str):
        import onnxruntime as ort
        print(f"Initializing ONNXEngine from {model_path}...")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"ONNX model file not found at {model_path}")
            
        self.session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        self.input_names = [inp.name for inp in self.session.get_inputs()]

    def forward(self, encoded_inputs: dict) -> dict:
        input_ids = encoded_inputs["input_ids"]
        attention_mask = encoded_inputs["attention_mask"]
        
        if not isinstance(input_ids, np.ndarray):
            input_ids = np.array(input_ids, dtype=np.int64)
            attention_mask = np.array(attention_mask, dtype=np.int64)
            
        ort_inputs = {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        }
        
        outputs = self.session.run(None, ort_inputs)
        
        return {
            "topic": outputs[0][0],
            "sub_topic": outputs[1][0],
            "skill_req": outputs[2][0],
            "difficulty": outputs[3][0],
            "mode_selection": outputs[4][0]
        }
