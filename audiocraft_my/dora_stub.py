# dora_stub_fixed.py
import sys
import types
from pathlib import Path

# Создаем модуль dora
dora = types.ModuleType('dora')

# ===== КЛАСС xp (именно маленькими буквами!) =====
class xp:
    """Experiment class stub (note: lowercase to match AudioCraft expectations)"""
    def __init__(self, *args, **kwargs):
        self.dir = Path("./outputs")
        self.sig = {}
        self._cached_load = {}
    
    @classmethod
    def get(cls, *args, **kwargs):
        """Get or create experiment"""
        return cls(*args, **kwargs)
    
    @property
    def root(self):
        return self.dir
    
    def __repr__(self):
        return f"xp(dir={self.dir})"

# ===== ФУНКЦИИ =====
def git_save(*args, **kwargs):
    return None

def hydra_main(*args, **kwargs):
    from hydra.main import main
    return main(*args, **kwargs)

def get_xp(*args, **kwargs):
    return xp.get(*args, **kwargs)

# ===== РЕГИСТРИРУЕМ ВСЁ (обрати внимание - xp, а не XP) =====
dora.xp = xp  # ← вот это ключевое изменение!
dora.git_save = git_save
dora.hydra_main = hydra_main
dora.get_xp = get_xp

# Для обратной совместимости добавим и XP
dora.XP = xp

# Добавляем в sys.modules
sys.modules['dora'] = dora

print("✅ dora stub с классом xp (маленькими) установлен")
print("   - dora.xp доступен", hasattr(dora, 'xp'))
print("   - dora.get_xp доступен")
print("   - dora.git_save доступен")
print("   - dora.hydra_main доступен")