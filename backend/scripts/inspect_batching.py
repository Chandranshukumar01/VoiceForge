import torch
import sys
from kokoro import KPipeline

def inspect_batching():
    try:
        pipeline = KPipeline(lang_code='a')
        model = pipeline.model
        
        import inspect
        if hasattr(model, 'forward_with_tokens'):
            sig = inspect.signature(model.forward_with_tokens)
            print(f"[+] forward_with_tokens signature: {sig}")
            
            # Try a small batch
            device = next(model.parameters()).device
            input_ids = torch.randint(0, 50, (2, 20)).long().to(device)
            # Add padding tokens (zeros) as per forward() logic
            input_ids[:, 0] = 0
            input_ids[:, -1] = 0
            
            ref_s = torch.randn(2, 1, 256).to(device)
            
            print(f"[*] Calling forward_with_tokens with batch size 2...")
            with torch.no_grad():
                audio, pred_dur = model.forward_with_tokens(input_ids, ref_s)
            
            print(f"[+] Batch output shape: {audio.shape}")
        else:
            print("[-] model has no forward_with_tokens")

    except Exception as e:
        print(f"[-] Error: {repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_batching()
