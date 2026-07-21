import time
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.tokenizer import RouterTokenizer
from common.engine import PyTorchEngine, ONNXEngine
from common.postprocessor import PostProcessor
from common.metrics import record_metrics, MODEL_LOAD_TIME

class Predictor:
    def __init__(self, engine_type: str = None, model_path: str = None):
        t0 = time.time()
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.engine_type = engine_type or os.getenv("ENGINE_TYPE", "onnx_fp32")
        
        # 1. Initialize Tokenizer
        tokenizer_dir = os.path.join(base_dir, "models", "runtime")
        if not os.path.exists(os.path.join(tokenizer_dir, "tokenizer.json")):
            tokenizer_dir = os.path.join(base_dir, "models", "checkpoints", "distilbert_v15")
        self.tokenizer = RouterTokenizer(tokenizer_dir)
        
        # 2. Initialize Inference Engine
        if self.engine_type == "pytorch":
            pytorch_dir = os.path.join(base_dir, "models", "checkpoints", "distilbert_v15")
            self.engine = PyTorchEngine(pytorch_dir)
        elif self.engine_type == "onnx_fp32":
            onnx_path = model_path or os.path.join(base_dir, "models", "runtime", "model-fp32.onnx")
            self.engine = ONNXEngine(onnx_path)
        elif self.engine_type == "onnx_int8":
            onnx_path = model_path or os.path.join(base_dir, "models", "runtime", "model-int8.onnx")
            self.engine = ONNXEngine(onnx_path)
        else:
            raise ValueError(f"Unknown ENGINE_TYPE: {self.engine_type}")
            
        # 3. Initialize PostProcessor
        encoders_path = os.path.join(base_dir, "models", "encoders", "label_encoders.pkl")
        self.postprocessor = PostProcessor(encoders_path)
        
        # 4. Initialize Translator (Helsinki-NLP/opus-mt-id-en via CTranslate2)
        self.translator = None
        self.translator_tokenizer = None
        try:
            import ctranslate2
            from transformers import MarianTokenizer
            ct_model_dir = os.path.join(base_dir, "models", "checkpoints", "opus-mt-id-en-ct2")
            if os.path.exists(ct_model_dir):
                self.translator_tokenizer = MarianTokenizer.from_pretrained(ct_model_dir)
                self.translator = ctranslate2.Translator(ct_model_dir, device="cpu")
                print("CTranslate2 translator loaded successfully.")
            else:
                print(f"[WARNING] CTranslate2 model dir not found at {ct_model_dir}. Translation disabled.")
        except Exception as e:
            print(f"[WARNING] CTranslate2 translator load failed: {e}. Translation disabled.")
        
        self.load_duration = time.time() - t0
        if MODEL_LOAD_TIME:
            MODEL_LOAD_TIME.labels(engine=self.engine_type).set(self.load_duration)
            
        print(f"Predictor initialized ({self.engine_type}) in {self.load_duration:.3f}s.")
        
        # 5. Perform Warmup Phase (100 requests)
        self._warmup(num_requests=100)

    def _warmup(self, num_requests: int = 100):
        print(f"Executing Warmup Phase ({num_requests} requests for {self.engine_type})...")
        dummy_prompt = "buatkan deskripsi sistem router llm yang cepat dan hemat biaya"
        t_start = time.time()
        for _ in range(num_requests):
            _ = self.predict(dummy_prompt, protocol="warmup", record=False)
        warmup_ms = (time.time() - t_start) * 1000
        print(f"Warmup Phase completed in {warmup_ms:.2f} ms ({warmup_ms/num_requests:.2f} ms/req). Service READY!")

    def is_indonesian(self, text: str) -> bool:
        id_words = {
            'dan', 'yang', 'dari', 'untuk', 'pada', 'ke', 'dengan', 'saya', 'buatkan', 'tolong',
            'adalah', 'ini', 'itu', 'atau', 'dalam', 'bisa', 'dong', 'sih', 'cuy', 'gua', 'gw',
            'aku', 'kamu', 'mereka', 'kita', 'kami', 'bagaimana', 'gimana', 'cara', 'hitung', 'tulis'
        }
        words = text.lower().replace('?', ' ').replace('!', ' ').replace('.', ' ').replace(',', ' ').split()
        return any(w in id_words for w in words)

    def translate_id_to_en(self, text: str) -> str:
        if not self.translator or not self.translator_tokenizer:
            return text
        try:
            source_tokens = self.translator_tokenizer.convert_ids_to_tokens(self.translator_tokenizer.encode(text))
            results = self.translator.translate_batch([source_tokens])
            target_tokens = results[0].hypotheses[0]
            return self.translator_tokenizer.decode(self.translator_tokenizer.convert_tokens_to_ids(target_tokens), skip_special_tokens=True)
        except Exception as e:
            print(f"[WARNING] Translation failed: {e}")
            return text

    def predict(self, text: str, protocol: str = "rest", record: bool = True) -> dict:
        t_start = time.time()
        
        translated_text = text
        if protocol != "warmup" and self.is_indonesian(text):
            translated_text = self.translate_id_to_en(text)
            
        encoded = self.tokenizer.encode(translated_text)
        
        t_inf_start = time.time()
        logits_dict = self.engine.forward(encoded)
        inf_duration_sec = time.time() - t_inf_start
        
        result = self.postprocessor.process(logits_dict, self.engine_type, inf_duration_sec * 1000.0)
        total_duration_sec = time.time() - t_start
        
        if record:
            record_metrics(self.engine_type, protocol, total_duration_sec)
            
        return result
