import os
import pickle
import torch
import numpy as np
import torch.nn as nn
from transformers import AutoTokenizer, DistilBertModel
from training.generators.common import VALID_SUBTASKS

# Model cache variables
_model = None
_tokenizer = None
_label_encoders = None
_device = None

class MultiTaskDistilBert(nn.Module):
    def __init__(self, model_name, num_labels_dict):
        super().__init__()
        self.distilbert = DistilBertModel.from_pretrained(model_name)
        self.pre_classifier = nn.Linear(self.distilbert.config.hidden_size, self.distilbert.config.hidden_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        
        # Topic, sub_topic, skill_req, mode_selection heads
        self.heads = nn.ModuleDict({
            task: nn.Linear(self.distilbert.config.hidden_size, num_classes)
            for task, num_classes in num_labels_dict.items() if task != "difficulty"
        })
        
        # Deeper difficulty head conditioned on topic + sub-topic logits
        topic_dim = num_labels_dict["topic"]
        sub_topic_dim = num_labels_dict["sub_topic"]
        difficulty_input_dim = self.distilbert.config.hidden_size + topic_dim + sub_topic_dim
        
        # Regression difficulty output (normalized [0, 1] output)
        self.heads["difficulty"] = nn.Sequential(
            nn.Linear(difficulty_input_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 1)
        )
        
    def forward(self, input_ids, attention_mask=None, **kwargs):
        outputs = self.distilbert(input_ids=input_ids, attention_mask=attention_mask)
        hidden_state = outputs[0]
        pooled_output = hidden_state[:, 0]
        pooled_output = self.pre_classifier(pooled_output)
        pooled_output = self.relu(pooled_output)
        pooled_output = self.dropout(pooled_output)
        
        logits_topic = self.heads["topic"](pooled_output)
        logits_sub_topic = self.heads["sub_topic"](pooled_output)
        logits_skill_req = self.heads["skill_req"](pooled_output)
        logits_mode_selection = self.heads["mode_selection"](pooled_output)
        
        # Concatenate topic & sub-topic logits (detached) with pooled_output for difficulty
        diff_input = torch.cat([pooled_output, logits_topic.detach(), logits_sub_topic.detach()], dim=-1)
        raw_difficulty = self.heads["difficulty"](diff_input).squeeze(-1)
        
        # Bounded between 0.0 and 1.0 via Sigmoid
        logits_difficulty = torch.sigmoid(raw_difficulty)
        
        return logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection

def get_model_and_tokenizer():
    global _model, _tokenizer, _label_encoders, _device
    
    if _model is None or _tokenizer is None or _label_encoders is None:
        # Read VERSION
        version_path = os.path.join(os.path.dirname(__file__), "VERSION")
        if os.path.exists(version_path):
            with open(version_path, "r") as f:
                version = f.read().strip()
        else:
            version = "v15"
            
        model_path = os.path.join(os.path.dirname(__file__), "models", "checkpoints", f"distilbert_{version}")
        label_encoders_path = os.path.join(os.path.dirname(__file__), "models", "encoders", "label_encoders.pkl")
        
        # Fallback to general model paths if versioned ones don't exist yet
        if not os.path.exists(model_path):
            if version.startswith("v") and version[1:].isdigit():
                v_num = int(version[1:])
                for check_v in range(v_num - 1, 5, -1):
                    fallback_path = os.path.join(os.path.dirname(__file__), "models", "checkpoints", f"distilbert_v{check_v}")
                    if os.path.exists(fallback_path):
                        model_path = fallback_path
                        break
        if not os.path.exists(model_path):
            model_path = os.path.join(os.path.dirname(__file__), "models", "checkpoints", "distilbert_v15")
        if not os.path.exists(model_path):
            model_path = os.path.join(os.path.dirname(__file__), "models", "checkpoints", "distilbert")
            
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Trained model not found at {model_path}.")
            
        # Load label encoders
        if os.path.exists(label_encoders_path):
            with open(label_encoders_path, "rb") as f:
                _label_encoders = pickle.load(f)
        else:
            fallback_encoders_path = os.path.join(model_path, "label_encoders.pkl")
            if os.path.exists(fallback_encoders_path):
                with open(fallback_encoders_path, "rb") as f:
                    _label_encoders = pickle.load(f)
            else:
                raise FileNotFoundError(f"Label encoders not found.")
        
        print(f"Loading Multi-Task model and encoders from {model_path} into memory...")
        
        # Load tokenizer
        _tokenizer = AutoTokenizer.from_pretrained(model_path)
        
        # Set up model configuration
        num_labels_dict = {task: len(enc.classes_) for task, enc in _label_encoders.items() if task in ["topic", "sub_topic", "skill_req", "mode_selection"]}
        num_labels_dict["difficulty"] = 1
            
        _model = MultiTaskDistilBert("distilbert-base-uncased", num_labels_dict)
        
        # Load state dict if available
        state_dict_path = os.path.join(model_path, "pytorch_model.bin")
        if os.path.exists(state_dict_path):
            _model.load_state_dict(torch.load(state_dict_path, map_location="cpu"))
        
        # Select device
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        _model.to(_device)
        _model.eval()
        
    return _model, _tokenizer, _label_encoders, _device

_translator = None
_translator_tokenizer = None

def get_translator():
    global _translator, _translator_tokenizer
    if _translator is None:
        import ctranslate2
        from transformers import MarianTokenizer
        
        base_dir = os.path.dirname(__file__)
        ct_model_dir = os.path.join(base_dir, "models", "checkpoints", "opus-mt-id-en-ct2")
        
        if not os.path.exists(ct_model_dir):
            print("Converting Helsinki-NLP/opus-mt-id-en NMT model to CTranslate2 format...")
            import subprocess
            import sys
            subprocess.run([
                sys.executable, "-m", "ctranslate2.converters.transformers",
                "--model", "Helsinki-NLP/opus-mt-id-en",
                "--output_dir", ct_model_dir,
                "--force"
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
        _translator_tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-id-en")
        _translator = ctranslate2.Translator(ct_model_dir, device="cpu")
    return _translator, _translator_tokenizer

def translate_id_to_en(text):
    translator, tokenizer = get_translator()
    source_tokens = tokenizer.convert_ids_to_tokens(tokenizer.encode(text))
    results = translator.translate_batch([source_tokens])
    target_tokens = results[0].hypotheses[0]
    return tokenizer.decode(tokenizer.convert_tokens_to_ids(target_tokens), skip_special_tokens=True)

def is_indonesian(text):
    # A simple but highly robust check for common Indonesian words
    id_words = {
        'dan', 'yang', 'dari', 'untuk', 'pada', 'ke', 'dengan', 'saya', 'buatkan', 'tolong',
        'adalah', 'ini', 'itu', 'atau', 'dalam', 'bisa', 'dong', 'sih', 'cuy', 'gua', 'gw',
        'aku', 'kamu', 'mereka', 'kita', 'kami', 'bagaimana', 'gimana', 'cara', 'hitung', 'tulis'
    }
    words = text.lower().replace('?', ' ').replace('!', ' ').replace('.', ' ').replace(',', ' ').split()
    return any(w in id_words for w in words)

def predict_orthogonal_heads(text: str):
    """
    Predicts the topic, sub_topic, skill_req, difficulty, and mode_selection of a given prompt text.
    """
    if is_indonesian(text):
        text = translate_id_to_en(text)
        
    model, tokenizer, label_encoders, device = get_model_and_tokenizer()
    
    # Preprocess
    inputs = tokenizer(
        text, 
        return_tensors="pt", 
        truncation=True, 
        padding=True, 
        max_length=128
    ).to(device)
    
    # Forward pass
    with torch.no_grad():
        if hasattr(model, "heads"):
            logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = model(**inputs)
            
            probs_topic = torch.nn.functional.softmax(logits_topic, dim=-1).cpu().numpy()[0]
            probs_sub_topic = torch.sigmoid(logits_sub_topic).cpu().numpy()[0]
            probs_skill_req = torch.sigmoid(logits_skill_req).cpu().numpy()[0]
            probs_mode_selection = torch.nn.functional.softmax(logits_mode_selection, dim=-1).cpu().numpy()[0]
            
            pred_topic_idx = np.argmax(probs_topic)
            pred_mode_selection_idx = np.argmax(probs_mode_selection)
            
            topic = label_encoders["topic"].classes_[pred_topic_idx]
            mode_selection = label_encoders["mode_selection"].classes_[pred_mode_selection_idx]
            
            # Multi-label prediction for sub_topic (threshold = 0.5)
            pred_sub_topic_indices = np.where(probs_sub_topic >= 0.5)[0]
            if len(pred_sub_topic_indices) == 0:
                pred_sub_topic_indices = [np.argmax(probs_sub_topic)]
            sub_topic_all = [label_encoders["sub_topic"].classes_[i] for i in pred_sub_topic_indices]
            
            # Post-processing filter to enforce VALID_SUBTASKS constraints
            valid_list = VALID_SUBTASKS.get(topic, [])
            sub_topic = [s for s in sub_topic_all if s in valid_list]
            if not sub_topic:
                # Fallback to the single highest probability subtopic that is valid for the predicted topic
                valid_indices = [i for i, name in enumerate(label_encoders["sub_topic"].classes_) if name in valid_list]
                if valid_indices:
                    best_valid_idx = valid_indices[np.argmax(probs_sub_topic[valid_indices])]
                    sub_topic = [label_encoders["sub_topic"].classes_[best_valid_idx]]
                else:
                    sub_topic = [sub_topic_all[0]]
            
            sub_topic_confidence = float(np.mean([probs_sub_topic[i] for i in pred_sub_topic_indices]))
            
            # Multi-label prediction for skill_req (threshold = 0.4)
            pred_skill_indices = np.where(probs_skill_req >= 0.4)[0]
            if len(pred_skill_indices) == 0:
                pred_skill_indices = [np.argmax(probs_skill_req)]
            skill_req = [label_encoders["skill_req"].classes_[i] for i in pred_skill_indices]
            skill_req_confidence = float(np.mean([probs_skill_req[i] for i in pred_skill_indices]))
            
            # Difficulty is predicted in [0.0, 1.0] range; de-normalize to [0.0, 100.0]
            difficulty_val = float(logits_difficulty.cpu().numpy()[0]) * 100.0
            
            return {
                "schema_version": "2.0",
                "topic": topic,
                "topic_confidence": float(probs_topic[pred_topic_idx]),
                "sub_topic": sub_topic,
                "sub_topic_confidence": sub_topic_confidence,
                "sub_topic_probs": probs_sub_topic.tolist(),
                "skill_req": skill_req,
                "skill_req_confidence": skill_req_confidence,
                "skill_req_probs": probs_skill_req.tolist(),
                "difficulty": difficulty_val,
                "difficulty_confidence": 1.0,
                "mode_selection": mode_selection,
                "mode_selection_confidence": float(probs_mode_selection[pred_mode_selection_idx])
            }
        else:
            raise NotImplementedError("Model lacks 5-head classification/regression architecture.")
 
def predict_intent(text: str):
    """
    Backwards-compatible wrapper predicting the intent class of a given prompt text.
    Uses sub_topic as the intent.
    """
    res = predict_orthogonal_heads(text)
    return {
        "intent": res["sub_topic"][0] if res["sub_topic"] else "UNCERTAIN",
        "confidence": round(res["sub_topic_confidence"], 4)
    }

if __name__ == "__main__":
    test_prompts = [
        "hitung 12 persen dari 1500 dong",
        "buatkan deskripsi kota cyberpunk yang dipenuhi drone",
        "bagaimana menghentikan inflasi bank sentral",
        "review UU PDP indonesia terbaru"
    ]
    
    print("Running quick multi-task prediction test...")
    try:
        for prompt in test_prompts:
            res = predict_orthogonal_heads(prompt)
            print(f"Prompt: \"{prompt}\"")
            print(f"  -> Topic:          {res['topic']} (Conf: {res['topic_confidence']:.4f})")
            print(f"  -> Sub-topic:      {res['sub_topic']} (Conf: {res['sub_topic_confidence']:.4f})")
            print(f"  -> Skills:         {res['skill_req']} (Conf: {res['skill_req_confidence']:.4f})")
            print(f"  -> Difficulty:     {res['difficulty']:.2f} (0-100)")
            print(f"  -> Mode Selection: {res['mode_selection']} (Conf: {res['mode_selection_confidence']:.4f})")
            print("-" * 50)
    except Exception as e:
        print(f"Error during prediction: {e}")
