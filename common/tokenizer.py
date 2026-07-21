import os

class RouterTokenizer:
    def __init__(self, model_dir: str):
        tokenizer_json = os.path.join(model_dir, "tokenizer.json")
        self.use_native_tokenizers = False
        
        if os.path.exists(tokenizer_json):
            try:
                from tokenizers import Tokenizer
                self.tokenizer = Tokenizer.from_file(tokenizer_json)
                self.tokenizer.enable_truncation(max_length=128)
                self.tokenizer.enable_padding(length=128, pad_id=0, pad_token="[PAD]")
                self.use_native_tokenizers = True
                print("Loaded lightweight native 'tokenizers' engine.")
            except ImportError:
                pass
                
        if not self.use_native_tokenizers:
            from transformers import AutoTokenizer
            print(f"Loading HF AutoTokenizer from {model_dir}...")
            self.tokenizer = AutoTokenizer.from_pretrained(model_dir)

    def encode(self, text: str):
        if self.use_native_tokenizers:
            encoded = self.tokenizer.encode(text)
            return {
                "input_ids": [encoded.ids],
                "attention_mask": [encoded.attention_mask]
            }
        else:
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                padding="max_length",
                max_length=128
            )
            return {
                "input_ids": inputs["input_ids"],
                "attention_mask": inputs["attention_mask"]
            }
