"""
xformers stub - makes imports work without actual xformers
"""
import sys
import types
import torch

xformers = types.ModuleType('xformers')
xformers.__version__ = "0.0.22"

ops = types.ModuleType('xformers.ops')

class LowerTriangularMask:
    def __init__(self, *args, **kwargs): pass
    def to(self, device): return self

def memory_efficient_attention(query, key, value, attn_bias=None, p=0.0, scale=None):
    scale = scale or (query.shape[-1] ** -0.5)
    scores = torch.matmul(query, key.transpose(-2, -1)) * scale
    if attn_bias is not None:
        scores = scores + attn_bias
    attn = torch.softmax(scores, dim=-1)
    return torch.matmul(attn, value)

ops.memory_efficient_attention = memory_efficient_attention
ops.LowerTriangularMask = LowerTriangularMask
xformers.ops = ops
xformers.triton = types.ModuleType('xformers.triton')

sys.modules['xformers'] = xformers
sys.modules['xformers.ops'] = ops
sys.modules['xformers.triton'] = xformers.triton

print("xformers stub ready")
