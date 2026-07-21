import os
import pickle
import numpy as np

class PostProcessor:
    def __init__(self, label_encoders_path: str):
        if not os.path.exists(label_encoders_path):
            raise FileNotFoundError(f"Label encoders file not found at {label_encoders_path}")
            
        with open(label_encoders_path, "rb") as f:
            self.label_encoders = pickle.load(f)
            
        from training.generators.common import VALID_SUBTASKS
        self.valid_subtasks = VALID_SUBTASKS

    def process(self, logits_dict: dict, engine_type: str, inference_ms: float) -> dict:
        topic_logits = logits_dict["topic"]
        sub_topic_logits = logits_dict["sub_topic"]
        skill_req_logits = logits_dict["skill_req"]
        difficulty_logits = logits_dict["difficulty"]
        mode_selection_logits = logits_dict["mode_selection"]
        
        # Softmax for single-label topics
        probs_topic = np.exp(topic_logits) / np.sum(np.exp(topic_logits))
        pred_topic_idx = np.argmax(probs_topic)
        topic = self.label_encoders["topic"].classes_[pred_topic_idx]
        topic_confidence = float(probs_topic[pred_topic_idx])
        
        # Softmax for mode selection
        probs_mode = np.exp(mode_selection_logits) / np.sum(np.exp(mode_selection_logits))
        pred_mode_idx = np.argmax(probs_mode)
        mode_selection = self.label_encoders["mode_selection"].classes_[pred_mode_idx]
        mode_confidence = float(probs_mode[pred_mode_idx])
        
        # Sigmoid for multi-label sub-topics (threshold 0.5)
        probs_sub_topic = 1.0 / (1.0 + np.exp(-sub_topic_logits))
        pred_sub_indices = np.where(probs_sub_topic >= 0.5)[0]
        if len(pred_sub_indices) == 0:
            pred_sub_indices = [np.argmax(probs_sub_topic)]
            
        sub_topic_all = [self.label_encoders["sub_topic"].classes_[i] for i in pred_sub_indices]
        valid_list = self.valid_subtasks.get(topic, [])
        sub_topic = [s for s in sub_topic_all if s in valid_list]
        if not sub_topic:
            valid_indices = [i for i, name in enumerate(self.label_encoders["sub_topic"].classes_) if name in valid_list]
            if valid_indices:
                best_valid_idx = valid_indices[np.argmax(probs_sub_topic[valid_indices])]
                sub_topic = [self.label_encoders["sub_topic"].classes_[best_valid_idx]]
            else:
                sub_topic = [sub_topic_all[0]]
                
        sub_topic_confidence = float(np.mean([probs_sub_topic[i] for i in pred_sub_indices]))
        
        # Sigmoid for multi-label skill_req (threshold 0.4)
        probs_skill = 1.0 / (1.0 + np.exp(-skill_req_logits))
        pred_skill_indices = np.where(probs_skill >= 0.4)[0]
        if len(pred_skill_indices) == 0:
            pred_skill_indices = [np.argmax(probs_skill)]
            
        skill_req = [self.label_encoders["skill_req"].classes_[i] for i in pred_skill_indices]
        skill_req_confidence = float(np.mean([probs_skill[i] for i in pred_skill_indices]))
        
        # Difficulty scaled [0, 1] to [0, 100]
        difficulty_val = float(difficulty_logits) * 100.0 if np.ndim(difficulty_logits) == 0 else float(difficulty_logits[0]) * 100.0
        
        return {
            "topic": topic,
            "topic_confidence": topic_confidence,
            "sub_topic": sub_topic,
            "sub_topic_confidence": sub_topic_confidence,
            "skill_req": skill_req,
            "skill_req_confidence": skill_req_confidence,
            "difficulty": difficulty_val,
            "mode_selection": mode_selection,
            "mode_selection_confidence": mode_confidence,
            "confidence": topic_confidence,
            "engine_type": engine_type,
            "inference_ms": round(inference_ms, 3)
        }
