import torch
import torch.nn as nn
from typing import Optional

class SurrogateDraftModel(nn.Module):
    """
    A lightweight 2-layer ALBERT-style draft model for Kokoro Speculative TTS.
    Vocab size matches Kokoro (178).
    """
    def __init__(self, vocab_size: int = 178, hidden_size: int = 128, num_layers: int = 2):
        super().__init__()
        self.embeddings = nn.Embedding(vocab_size, hidden_size)
        
        # Simple Transformer Encoder layers (Draft version)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_size,
            nhead=4,
            dim_feedforward=512,
            batch_first=True
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        self.lm_head = nn.Linear(hidden_size, vocab_size)
        self.vocab_size = vocab_size

    def forward(self, input_ids: torch.Tensor, attention_mask: Optional[torch.Tensor] = None):
        # input_ids: (batch, seq)
        x = self.embeddings(input_ids)
        
        if attention_mask is not None:
            # nn.TransformerEncoder expects bool mask or additive mask
            # If attention_mask is source mask (1 for keep, 0 for mask), we convert
            src_key_padding_mask = (attention_mask == 0)
        else:
            src_key_padding_mask = None
            
        x = self.encoder(x, src_key_padding_mask=src_key_padding_mask)
        logits = self.lm_head(x)
        
        return logits # (batch, seq, vocab)

def get_surrogate_draft(device: str = "cpu") -> SurrogateDraftModel:
    model = SurrogateDraftModel()
    model.to(device)
    model.eval()
    return model
