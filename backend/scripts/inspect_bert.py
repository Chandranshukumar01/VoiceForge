import torch
import sys
from kokoro import KPipeline

def inspect_bert():
    try:
        print("[*] Initializing Kokoro Pipeline...")
        pipeline = KPipeline(lang_code='a')
        model = pipeline.model
        bert = model.bert
        
        # Determine device
        # Check one parameter
        device = next(bert.parameters()).device
        print(f"[*] Model is on device: {device}")
        
        # Dummy input_ids on the same device
        input_ids = torch.randint(0, 10, (1, 10)).long().to(device)
        print(f"[*] Calling bert(input_ids) with shape {input_ids.shape}...")
        
        with torch.no_grad():
            outputs = bert(input_ids)
            
        print(f"[+] BERT output type: {type(outputs)}")
        if hasattr(outputs, 'last_hidden_state'):
            print(f"    last_hidden_state shape: {outputs.last_hidden_state.shape}")
        
        # Check model.predictor
        if hasattr(model, 'predictor'):
            print(f"[+] Found predictor: {type(model.predictor)}")
            # If we pass hidden state to predictor, what do we get?
            # predictor expects BERT output
            try:
                # predictor often takes (last_hidden_state, prosody_labels=None)
                # but let's see its signature
                import inspect
                print(f"    Predictor forward signature: {inspect.signature(model.predictor.forward)}")
            except:
                pass

    except Exception as e:
        print(f"[-] Error: {repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_bert()
