import os
import tokenize
from io import BytesIO
import sys

# Add parent directory to path to import generators
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from generators.translator import translate_to_english

def translate_string_literal(s_lit):
    # s_lit is a raw string literal, e.g., "'kopi susu kekinian'" or 'f"buat cerita fiksi"'
    # We need to preserve the quotes and prefix (like f, r, u, b)
    # Let's find where the quote starts
    quote_chars = ["'", '"']
    start_idx = -1
    for i, c in enumerate(s_lit):
        if c in quote_chars:
            start_idx = i
            break
            
    if start_idx == -1:
        return s_lit
        
    prefix = s_lit[:start_idx]
    quote_part = s_lit[start_idx:]
    
    # Determine the quote type (triple or single)
    if quote_part.startswith("'''") or quote_part.startswith('"""'):
        quote_symbol = quote_part[:3]
    else:
        quote_symbol = quote_part[0]
        
    # Extract the actual content
    content = quote_part[len(quote_symbol):-len(quote_symbol)]
    
    # If it is a bytes literal, don't translate
    if 'b' in prefix.lower():
        return s_lit
        
    # Translate the content
    translated_content = translate_to_english(content)
    
    # Reconstruct the string literal
    return f"{prefix}{quote_symbol}{translated_content}{quote_symbol}"

def translate_file(filepath):
    print(f"Translating: {filepath}")
    with open(filepath, 'rb') as f:
        content = f.read()
        
    tokens = list(tokenize.tokenize(BytesIO(content).readline))
    new_tokens = []
    
    for tok in tokens:
        if tok.type == tokenize.STRING:
            # Translate the string token value
            new_val = translate_string_literal(tok.string)
            new_tokens.append((tok.type, new_val, tok.start, tok.end, tok.line))
        else:
            new_tokens.append((tok.type, tok.string, tok.start, tok.end, tok.line))
            
    try:
        translated_code = tokenize.untokenize(new_tokens)
        with open(filepath, 'wb') as f:
            f.write(translated_code)
        print(f"Successfully translated {filepath}")
    except Exception as e:
        print(f"Error untokenizing {filepath}: {e}")

def main():
    generators_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "generators")
    for filename in os.listdir(generators_dir):
        if filename.endswith(".py") and filename not in ["__init__.py", "common.py", "translator.py"]:
            filepath = os.path.join(generators_dir, filename)
            translate_file(filepath)

if __name__ == "__main__":
    main()
