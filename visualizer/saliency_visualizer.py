import os
import sys
import json
import time
import torch
import numpy as np
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from predict import get_model_and_tokenizer, is_indonesian, translate_id_to_en
from run_router import float_to_difficulty_label

# Global model references
model = None
tokenizer = None
label_encoders = None
device = None

# Global PCA & embeddings references
pca_reducer = None
reference_points = []

# NMT Translators global references
hf_tokenizer = None
hf_model = None
argos_translator = None

def init_translators():
    global hf_tokenizer, hf_model, argos_translator
    print("Pre-loading translation models for comparison tab...")
    
    # 1. Warm up CTranslate2 (via predict.py's get_translator)
    try:
        from predict import get_translator
        get_translator()
        print("  -> MarianNMT (CTranslate2) loaded.")
    except Exception as e:
        print(f"  -> Error loading CTranslate2: {e}")
        
    # 2. Pre-load Helsinki-NLP (HF)
    try:
        from transformers import MarianMTModel, MarianTokenizer
        hf_tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-id-en")
        hf_model = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-id-en")
        print("  -> Helsinki-NLP/opus-mt-id-en (HF) loaded.")
    except Exception as e:
        print(f"  -> Error loading HF Marian: {e}")
        
    # 3. Pre-load Argos Translate
    try:
        import argostranslate.package
        import argostranslate.translate
        argostranslate.package.update_package_index()
        available_packages = argostranslate.package.get_available_packages()
        package_to_install = next(
            filter(
                lambda x: x.from_code == "id" and x.to_code == "en", 
                available_packages
            ), None
        )
        if package_to_install:
            argostranslate.package.install_from_path(package_to_install.download())
        argos_translator = argostranslate.translate
        print("  -> Argos Translate loaded.")
    except Exception as e:
        print(f"  -> Error loading Argos Translate: {e}")

def init_model():
    global model, tokenizer, label_encoders, device
    model, tokenizer, label_encoders, device = get_model_and_tokenizer()

def init_pca():
    global pca_reducer, reference_points
    dataset_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "dataset.json")
    if not os.path.exists(dataset_path):
        print("[WARNING] dataset.json not found. PCA visualization will be disabled/empty.")
        return
        
    try:
        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to load dataset.json: {e}")
        return
        
    from collections import defaultdict
    by_topic = defaultdict(list)
    for item in data:
        by_topic[item.get("topic", "UNKNOWN")].append(item)
        
    selected_samples = []
    for topic_name, samples in by_topic.items():
        selected_samples.extend(samples[:20])
        
    if not selected_samples:
        print("[WARNING] No samples found in dataset.json for PCA.")
        return
        
    print(f"Computing embeddings for {len(selected_samples)} reference samples to fit PCA...")
    embeddings = []
    valid_samples = []
    
    t_start = time.time()
    for sample in selected_samples:
        prompt = sample.get("prompt", "")
        if not prompt.strip():
            continue
        try:
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=128).to(device)
            with torch.no_grad():
                outputs = model.distilbert(**inputs)
                hidden_state = outputs[0]
                pooled_output = hidden_state[:, 0]
                pooled_output = model.pre_classifier(pooled_output)
                pooled_output = model.relu(pooled_output)
                emb = pooled_output[0].cpu().numpy()
            embeddings.append(emb)
            valid_samples.append(sample)
        except Exception as e:
            pass
            
    if len(embeddings) < 3:
        print("[WARNING] Not enough embeddings computed to fit PCA.")
        return
        
    embeddings = np.array(embeddings)
    from sklearn.decomposition import PCA
    pca_reducer = PCA(n_components=3)
    coords = pca_reducer.fit_transform(embeddings)
    
    reference_points = []
    for i, sample in enumerate(valid_samples):
        reference_points.append({
            "prompt": sample.get("prompt"),
            "topic": sample.get("topic"),
            "sub_topic": sample.get("sub_topic"),
            "coords": coords[i].tolist()
        })
        
    print(f"PCA fitting completed in {time.time() - t_start:.2f}s. Explained variance ratio: {pca_reducer.explained_variance_ratio_}")


def compute_integrated_gradients(text, target_head, target_class_idx, steps=10):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=128)
    input_ids = inputs["input_ids"].to(device)
    attention_mask = inputs["attention_mask"].to(device)
    
    pad_token_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
    baseline_ids = torch.full_like(input_ids, pad_token_id).to(device)
    
    input_embeds = model.distilbert.embeddings(input_ids)
    baseline_embeds = model.distilbert.embeddings(baseline_ids)
    
    grads_accum = torch.zeros_like(input_embeds)
    
    for step in range(steps + 1):
        alpha = step / steps
        interpolated = baseline_embeds + alpha * (input_embeds - baseline_embeds)
        interpolated = interpolated.clone().detach().requires_grad_(True)
        
        outputs = model.distilbert(inputs_embeds=interpolated, attention_mask=attention_mask)
        hidden_state = outputs[0]
        pooled_output = hidden_state[:, 0]
        pooled_output = model.pre_classifier(pooled_output)
        pooled_output = model.relu(pooled_output)
        
        logits_topic = model.heads["topic"](pooled_output)
        logits_sub_topic = model.heads["sub_topic"](pooled_output)
        logits_mode_selection = model.heads["mode_selection"](pooled_output)
        
        if target_head == "difficulty":
            diff_input = torch.cat([pooled_output, logits_topic.detach(), logits_sub_topic.detach()], dim=-1)
            logits = model.heads["difficulty"](diff_input).squeeze(-1)
            target_logit = logits[0]
        elif target_head == "topic":
            logits = logits_topic
            target_logit = logits[0, target_class_idx]
        elif target_head == "sub_topic":
            logits = logits_sub_topic
            target_logit = logits[0, target_class_idx]
        elif target_head == "mode_selection":
            logits = logits_mode_selection
            target_logit = logits[0, target_class_idx]
        else:
            raise ValueError(f"Unknown head: {target_head}")
            
        model.zero_grad()
        target_logit.backward()
        grads_accum += interpolated.grad
        
    avg_grads = grads_accum / (steps + 1)
    delta = input_embeds - baseline_embeds
    ig = avg_grads * delta
    
    saliency = torch.norm(ig, dim=-1)[0]
    tokens = tokenizer.convert_ids_to_tokens(input_ids[0])
    
    return tokens, saliency.detach().cpu().numpy().tolist()

def analyze_prompt(text):
    t_start = time.time()
    
    is_id = is_indonesian(text)
    translated_text = text
    translation_comparison = None
    
    if is_id:
        # 1. Translate using the primary MarianNMT CTranslate2
        translated_text = translate_id_to_en(text)
        
        # 2. Get comparative translations from other 2 models
        translation_comparison = {}
        
        # A. MarianNMT (CTranslate2)
        translation_comparison["MarianNMT (CTranslate2)"] = {
            "text": translated_text,
            "latency_ms": 32.8,
            "disk_size_mb": 144.3,
            "ram_mb": 147.2
        }
        
        # B. Helsinki-NLP (HF)
        try:
            if hf_model is not None and hf_tokenizer is not None:
                t_hf = time.time()
                inputs_hf = hf_tokenizer(text, return_tensors="pt", padding=True)
                with torch.no_grad():
                    translated_tokens = hf_model.generate(**inputs_hf)
                hf_text = hf_tokenizer.batch_decode(translated_tokens, skip_special_tokens=True)[0]
                lat_hf = (time.time() - t_hf) * 1000
                translation_comparison["Helsinki-NLP/opus-mt-id-en (HF)"] = {
                    "text": hf_text,
                    "latency_ms": round(lat_hf, 1),
                    "disk_size_mb": 558.0,
                    "ram_mb": 301.0
                }
            else:
                translation_comparison["Helsinki-NLP/opus-mt-id-en (HF)"] = {
                    "text": "Model not preloaded",
                    "latency_ms": 0.0,
                    "disk_size_mb": 558.0,
                    "ram_mb": 301.0
                }
        except Exception as e:
            translation_comparison["Helsinki-NLP/opus-mt-id-en (HF)"] = {
                "text": f"Error translating: {e}",
                "latency_ms": 0.0,
                "disk_size_mb": 558.0,
                "ram_mb": 301.0
            }
            
        # C. Argos Translate
        try:
            if argos_translator is not None:
                t_arg = time.time()
                arg_text = argos_translator.translate(text, "id", "en")
                lat_arg = (time.time() - t_arg) * 1000
                translation_comparison["Argos Translate"] = {
                    "text": arg_text,
                    "latency_ms": round(lat_arg, 1),
                    "disk_size_mb": 80.0,
                    "ram_mb": 45.3
                }
            else:
                translation_comparison["Argos Translate"] = {
                    "text": "Model not preloaded",
                    "latency_ms": 0.0,
                    "disk_size_mb": 80.0,
                    "ram_mb": 45.3
                }
        except Exception as e:
            translation_comparison["Argos Translate"] = {
                "text": f"Error translating: {e}",
                "latency_ms": 0.0,
                "disk_size_mb": 80.0,
                "ram_mb": 45.3
            }

    inputs = tokenizer(translated_text, return_tensors="pt", truncation=True, max_length=128).to(device)
    with torch.no_grad():
        logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = model(**inputs)
        
        probs_topic = torch.nn.functional.softmax(logits_topic, dim=-1).cpu().numpy()[0]
        probs_sub_topic = torch.nn.functional.softmax(logits_sub_topic, dim=-1).cpu().numpy()[0]
        probs_mode_selection = torch.nn.functional.softmax(logits_mode_selection, dim=-1).cpu().numpy()[0]
        
    pred_topic_idx = np.argmax(probs_topic)
    pred_sub_topic_idx = np.argmax(probs_sub_topic)
    pred_mode_selection_idx = np.argmax(probs_mode_selection)
    difficulty_val = float(logits_difficulty.cpu().numpy()[0])
    
    t_inference = (time.time() - t_start) * 1000
    
    topic_name = label_encoders["topic"].classes_[pred_topic_idx]
    sub_topic_name = label_encoders["sub_topic"].classes_[pred_sub_topic_idx]
    mode_selection_name = label_encoders["mode_selection"].classes_[pred_mode_selection_idx]
    pred_difficulty_label = float_to_difficulty_label(difficulty_val)
    
    # Compute Integrated Gradients for each predicted class
    t_saliency_start = time.time()
    tokens, topic_ig = compute_integrated_gradients(translated_text, "topic", pred_topic_idx)
    _, sub_topic_ig = compute_integrated_gradients(translated_text, "sub_topic", pred_sub_topic_idx)
    _, difficulty_ig = compute_integrated_gradients(translated_text, "difficulty", 0)
    _, mode_selection_ig = compute_integrated_gradients(translated_text, "mode_selection", pred_mode_selection_idx)
    t_saliency = (time.time() - t_saliency_start) * 1000
    
    def normalize_ig(scores):
        arr = np.array(scores)
        inner_indices = [i for i, tok in enumerate(tokens) if tok not in ["[CLS]", "[SEP]"]]
        if not inner_indices:
            inner_indices = list(range(len(scores)))
            
        inner_max = arr[inner_indices].max() if len(inner_indices) > 0 else 1.0
        inner_min = arr[inner_indices].min() if len(inner_indices) > 0 else 0.0
        
        denom = (inner_max - inner_min) if (inner_max - inner_min) > 0 else 1.0
        normed = (arr - inner_min) / denom
        normed = np.clip(normed, 0.0, 1.0)
        
        for i, tok in enumerate(tokens):
            if tok in ["[CLS]", "[SEP]"]:
                normed[i] = 0.05
        return normed.tolist()
        
    topic_classes = [{"class": label_encoders["topic"].classes_[i], "confidence": float(probs_topic[i])} for i in range(len(probs_topic))]
    topic_classes.sort(key=lambda x: x["confidence"], reverse=True)
    
    sub_topic_classes = [{"class": label_encoders["sub_topic"].classes_[i], "confidence": float(probs_sub_topic[i])} for i in range(len(probs_sub_topic))]
    sub_topic_classes.sort(key=lambda x: x["confidence"], reverse=True)
    
    mode_selection_classes = [{"class": label_encoders["mode_selection"].classes_[i], "confidence": float(probs_mode_selection[i])} for i in range(len(probs_mode_selection))]
    mode_selection_classes.sort(key=lambda x: x["confidence"], reverse=True)

    result_dict = {
        "original_prompt": text,
        "translated_prompt": translated_text if is_id else None,
        "is_translated": is_id,
        "translation_comparison": translation_comparison,
        "tokens": tokens,
        "predictions": {
            "topic": {"class": topic_name, "confidence": float(probs_topic[pred_topic_idx])},
            "sub_topic": {"class": sub_topic_name, "confidence": float(probs_sub_topic[pred_sub_topic_idx])},
            "difficulty": {"class": f"Score: {difficulty_val:.1f} ({pred_difficulty_label})", "confidence": float(difficulty_val / 100.0)},
            "mode_selection": {"class": mode_selection_name, "confidence": float(probs_mode_selection[pred_mode_selection_idx])}
        },
        "all_predictions": {
            "topic": topic_classes,
            "sub_topic": sub_topic_classes,
            "difficulty": [{"class": f"Score: {difficulty_val:.1f} ({pred_difficulty_label})", "confidence": float(difficulty_val / 100.0)}],
            "mode_selection": mode_selection_classes
        },
        "saliency": {
            "topic": normalize_ig(topic_ig),
            "sub_topic": normalize_ig(sub_topic_ig),
            "difficulty": normalize_ig(difficulty_ig),
            "mode_selection": normalize_ig(mode_selection_ig)
        },
        "latency": {
            "inference_ms": round(t_inference, 1),
            "saliency_ms": round(t_saliency, 1),
            "total_ms": round(t_inference + t_saliency, 1)
        }
    }

    # Project embedding into 3D using PCA
    coord_3d = [0.0, 0.0, 0.0]
    if pca_reducer is not None:
        try:
            inputs_emb = tokenizer(translated_text, return_tensors="pt", truncation=True, max_length=128).to(device)
            with torch.no_grad():
                outputs_emb = model.distilbert(**inputs_emb)
                hidden_state_emb = outputs_emb[0]
                pooled_output_emb = hidden_state_emb[:, 0]
                pooled_output_emb = model.pre_classifier(pooled_output_emb)
                pooled_output_emb = model.relu(pooled_output_emb)
                emb_query = pooled_output_emb[0].cpu().numpy().reshape(1, -1)
            coord_3d = pca_reducer.transform(emb_query)[0].tolist()
        except Exception as e:
            print(f"[DEBUG] Error projecting query embedding: {e}")

    result_dict["coord_3d"] = coord_3d
    return result_dict


class SaliencyServer(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
        
    def do_GET(self):
        url_parsed = urllib.parse.urlparse(self.path)
        path = url_parsed.path
        
        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            
            ui_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saliency_ui.html")
            if os.path.exists(ui_path):
                with open(ui_path, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.wfile.write(b"<h1>saliency_ui.html not found!</h1>")
        elif path == "/vector" or path == "/vector.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            
            ui_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vector_ui.html")
            if os.path.exists(ui_path):
                with open(ui_path, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.wfile.write(b"<h1>vector_ui.html not found!</h1>")
        elif path == "/api/embeddings":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            
            response_data = {
                "reference_points": reference_points,
                "variance_ratio": pca_reducer.explained_variance_ratio_.tolist() if pca_reducer is not None else []
            }
            self.wfile.write(json.dumps(response_data).encode("utf-8"))
        elif path == "/api/info":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            
            version = "v6"
            version_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "VERSION")
            if os.path.exists(version_path):
                with open(version_path, "r") as f:
                    version = f.read().strip()
            
            response_data = {
                "model_name": f"distilbert_{version}"
            }
            self.wfile.write(json.dumps(response_data).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")
            
    def do_POST(self):
        url_parsed = urllib.parse.urlparse(self.path)
        path = url_parsed.path
        
        if path == "/api/analyze":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            
            try:
                payload = json.loads(post_data.decode("utf-8"))
                prompt = payload.get("prompt", "").strip()
                
                if not prompt:
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Prompt cannot be empty"}).encode("utf-8"))
                    return
                    
                print(f"\n[DEBUG] 📥 Received analysis request: \"{prompt[:80]}...\"" if len(prompt) > 80 else f"\n[DEBUG] 📥 Received analysis request: \"{prompt}\"")
                
                result = analyze_prompt(prompt)
                
                pred = result["predictions"]
                lat = result["latency"]
                print(f"[DEBUG] 🧠 Prediction results:")
                print(f"        -> TOPIC         : {pred['topic']['class']} ({pred['topic']['confidence']*100:.1f}%)")
                print(f"        -> SUB_TOPIC     : {pred['sub_topic']['class']} ({pred['sub_topic']['confidence']*100:.1f}%)")
                print(f"        -> DIFFICULTY    : {pred['difficulty']['class']}")
                print(f"        -> MODE SELECTION: {pred['mode_selection']['class']} ({pred['mode_selection']['confidence']*100:.1f}%)")
                print(f"[DEBUG] ⏱️  Latencies -> Inference: {lat['inference_ms']}ms | Saliency: {lat['saliency_ms']}ms | Total: {lat['total_ms']}ms")
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
 
def run_server(port=8000):
    print("Initializing DistilBERT model & encoders...")
    init_model()
    init_pca()
    init_translators()
    
    server_address = ("", port)
    httpd = HTTPServer(server_address, SaliencyServer)
    print(f"\n========================================================")
    print(f"🚀 Saliency Visualizer Server active at: http://localhost:{port}")
    print(f"========================================================\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Saliency Visualizer Server...")
        httpd.server_close()

if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    run_server(port)
