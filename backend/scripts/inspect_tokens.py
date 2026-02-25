import torch
import sys
from kokoro import KPipeline

def inspect_tokens():
    try:
        print("[*] Initializing Kokoro Pipeline...")
        pipeline = KPipeline(lang_code='a')
        
        text = "Hello"
        print(f"\n[*] Text: {text}")
        
        # Test g2p
        if hasattr(pipeline, 'g2p'):
            try:
                phonemes = pipeline.g2p(text)
                # print repr to avoid encoding error
                print(f"[+] G2P output (repr): {repr(phonemes)}")
            except Exception as e:
                print(f"[-] G2P failed: {e}")
            
        # Inspect BERT forward
        if hasattr(pipeline, 'model'):
            bert = pipeline.model.bert
            print(f"\n[+] BERT type: {type(bert)}")
            import inspect
            print(f"    BERT forward signature: {inspect.signature(bert.forward)}")
            
            # Check for embedding layer in BERT
            for name, child in bert.named_children():
                print(f"    BERT Child: {name} ({type(child)})")

    except Exception as e:
        print(f"[-] Error during inspection: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_tokens()
