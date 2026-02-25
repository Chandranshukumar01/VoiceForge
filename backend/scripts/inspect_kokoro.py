import torch
import sys
from kokoro import KPipeline

def inspect_kokoro():
    try:
        print("[*] Initializing Kokoro Pipeline...")
        pipeline = KPipeline(lang_code='a')
        
        if hasattr(pipeline, 'model'):
            model = pipeline.model
            print(f"[+] Found KModel: {type(model)}")
            
            print("\n--- Model Architecture ---")
            for name, child in model.named_children():
                print(f"Child: {name} ({type(child)})")
            
            import inspect
            sig = inspect.signature(model.forward)
            print(f"\n[+] Forward signature: {sig}")
            
            # If it's a torch model, we can check its parameters
            if isinstance(model, torch.nn.Module):
                print(f"[+] Total parameters: {sum(p.numel() for p in model.parameters())}")
            
        else:
            print("[-] Pipeline has no 'model' attribute despite dir() saying so. This is strange.")
            
    except Exception as e:
        print(f"[-] Error during inspection: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_kokoro()
