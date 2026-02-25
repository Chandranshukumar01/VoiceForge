import torch
import sys
from kokoro import KPipeline

def inspect_model_output():
    try:
        print("[*] Initializing Kokoro Pipeline...")
        pipeline = KPipeline(lang_code='a')
        
        text = "Hello"
        print(f"\n[*] Text: {text}")
        
        # Get phonemes
        phonemes = pipeline.g2p(text)
        print(f"[+] Phonemes (repr): {repr(phonemes)}")
        
        # Load a real voice to get real style tensors
        # Based on dir(pipeline): 'load_voice'
        print("[*] Loading voice af_bella...")
        voice_tensors = pipeline.load_voice('af_bella')
        
        # Check structure of voice_tensors
        # Usually it's a torch tensor or a list of tensors
        print(f"[+] Voice tensors type: {type(voice_tensors)}")
        if isinstance(voice_tensors, torch.Tensor):
            print(f"    Shape: {voice_tensors.shape}")
            ref_s = voice_tensors
        elif isinstance(voice_tensors, (list, tuple)):
            print(f"    Length: {len(voice_tensors)}")
            ref_s = voice_tensors[0]
        else:
            # Maybe it's a dict?
            print(f"    Content: {dir(voice_tensors)}")
            # In some versions it returns the tensor directly
            ref_s = voice_tensors
            
        model = pipeline.model
        
        # Make sure ref_s has batch dim if needed
        # forward(phonemes: str, ref_s: torch.FloatTensor, ...)
        if ref_s.dim() == 1:
            ref_s = ref_s.unsqueeze(0)
        if ref_s.dim() == 2:
            ref_s = ref_s.unsqueeze(0)

        print(f"[*] Calling model.forward with ref_s shape: {ref_s.shape}...")
        output = model(phonemes, ref_s=ref_s, return_output=True)
        
        print(f"[+] Output type: {type(output)}")
        # Check attributes of the output object safely
        for attr in dir(output):
            if not attr.startswith('_'):
                try:
                    val = getattr(output, attr)
                    if isinstance(val, torch.Tensor):
                        print(f"    Attribute {attr}: shape {val.shape}")
                    else:
                        print(f"    Attribute {attr}: type {type(val)}")
                except:
                    pass

    except Exception as e:
        print(f"[-] Error during inspection: {repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_model_output()
