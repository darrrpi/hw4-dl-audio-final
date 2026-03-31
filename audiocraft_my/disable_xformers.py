# disable_xformers.py
import sys
import types

# Создаем заглушку для xformers, чтобы импорт не падал
xformers_stub = types.ModuleType('xformers')
xformers_stub.ops = types.ModuleType('xformers.ops')

# Заглушки для основных операций
class AttentionOp:
    def __init__(self, *args, **kwargs):
        pass
    
    def __call__(self, *args, **kwargs):
        return args[0] if args else None

xformers_stub.ops.MemoryEfficientAttentionOp = AttentionOp
xformers_stub.ops.memory_efficient_attention = AttentionOp()
xformers_stub.ops.fmha = types.ModuleType('xformers.ops.fmha')

# Регистрируем модуль
sys.modules['xformers'] = xformers_stub
sys.modules['xformers.ops'] = xformers_stub.ops

print("✅ xformers stub installed")