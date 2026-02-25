import torch
import sys
from kokoro import KPipeline

def find_mapping():
    try:
        print("[*] Initializing Kokoro Pipeline...")
        pipeline = KPipeline(lang_code='a')
        
        # Look for tokenizer or mapping
        # We saw dir(pipeline) includes 'en_tokenize'
        # Let's see what it does
        text = "Hello"
        print(f"[*] Text: {text}")
        
        # Check if tokenizer exists on pipeline
        for attr in ['tokenizer', 'tokenizer_en', 'tok']:
            if hasattr(pipeline, attr):
                obj = getattr(pipeline, attr)
                print(f"[+] Found {attr}: {type(obj)}")
                if hasattr(obj, 'vocab'):
                    print(f"    Vocab size: {len(obj.vocab)}")
        
        # Test generate_from_tokens
        # if pipeline.tokens_to_ps is available
        if hasattr(pipeline, 'tokens_to_ps'):
            # ...
            pass

        # Try to find where the string to IDs happens
        # It might be in model.forward?
        import inspect
        src = inspect.getsource(pipeline.model.forward)
        print("\n--- KModel.forward Source ---")
        print(src)

    except Exception as e:
        print(f"[-] Error: {repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    find_mapping()
