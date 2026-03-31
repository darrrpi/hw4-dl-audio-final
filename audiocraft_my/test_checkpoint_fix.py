# generate_no_xformers_fixed.py
import torch
import torchaudio
from pathlib import Path
import warnings
warnings.filterwarnings("ignore", message="xFormers is not available")

# Отключаем xformers
import os
os.environ['XFORMERS_DISABLED'] = '1'

# ПАТЧ: модифицируем модуль transformer ДО импорта MusicGen
import sys
import types

xformers = types.ModuleType('xformers')
xformers.__version__ = "0.0.22"
xformers._is_functorch_available = False

ops = types.ModuleType('xformers.ops')
triton = types.ModuleType('xformers.triton')

class LowerTriangularMask:
    def __init__(self, *args, **kwargs): pass
    def to(self, device): return self

def memory_efficient_attention(query, key, value, attn_bias=None, p=0.0, scale=None):
    scale = scale or (query.shape[-1] ** -0.5)
    scores = torch.matmul(query, key.transpose(-2, -1)) * scale
    if attn_bias is not None:
        if hasattr(attn_bias, 'to_tensor'):
            attn_bias = attn_bias.to_tensor()
        scores = scores + attn_bias
    attn = torch.softmax(scores, dim=-1)
    return torch.matmul(attn, value)

ops.memory_efficient_attention = memory_efficient_attention
ops.LowerTriangularMask = LowerTriangularMask
ops.unbind = lambda tensor, dim: torch.unbind(tensor, dim=dim)
ops.reshape = lambda tensor, shape: tensor.reshape(shape)

xformers.ops = ops
xformers.triton = triton

# Регистрируем модули
sys.modules['xformers'] = xformers
sys.modules['xformers.ops'] = ops
sys.modules['xformers.triton'] = triton

# ПАТЧ: заменяем функцию проверки в модуле transformer
from audiocraft.modules import transformer
def patched_verify():
    return True  # всегда говорим, что xformers совместим
transformer._verify_xformers_memory_efficient_compat = patched_verify

print(" xformers fully stubbed and patched")

# Теперь импортируем MusicGen
from audiocraft.models import MusicGen
from audiocraft.data.audio import audio_write

# Путь к чекпоинту
checkpoint_path = "/Users/darpi/Desktop/unik/HW4_DLA/audiocraft/outputs_full_cpu/xps/7a2d19bc/model.th"

# Загружаем чекпоинт
print(f"Loading checkpoint from {checkpoint_path}...")
checkpoint = torch.load(checkpoint_path, map_location='cpu')

# Создаем модель
print("Loading base model...")
model = MusicGen.get_pretrained('facebook/musicgen-small')

# Загружаем веса
if 'best_state' in checkpoint and 'model' in checkpoint['best_state']:
    state_dict = checkpoint['best_state']['model']
else:
    state_dict = checkpoint['model']
model.lm.load_state_dict(state_dict, strict=False)
print(" Weights loaded")

# Настройки генерации
model.set_generation_params(
    duration=10,
    temperature=1.0,
    cfg_coef=3.0
)

# Тестовые промпты из задания
prompts = [
    {
        "description": "An epic and triumphant orchestral soundtrack featuring powerful brass and a sweeping string ensemble, driven by a fast march-like rhythm and an epic background choir, recorded with massive stadium reverb.",
        "general_mood": "Epic, heroic, triumphant, building tension",
        "genre_tags": ["Cinematic", "Orchestral", "Soundtrack"],
        "lead_instrument": "Powerful brass section (horns, trombones)",
        "accompaniment": "Sweeping string ensemble, heavy cinematic percussion, timpani",
        "tempo_and_rhythm": "Fast, driving, march-like rhythm",
        "vocal_presence": "Epic choir in the background (wordless chanting)",
        "production_quality": "High fidelity, wide stereo image, massive stadium reverb"
    },
    {
        
    "description": "A relaxing lo-fi hip-hop instrumental with a muffled electric piano playing jazz chords over a dusty vinyl crackle, deep sub-bass, and a slow boom-bap drum loop.",
    "general_mood": "Relaxing, nostalgic, chill, melancholic",
    "genre_tags": ["Lo-Fi Hip Hop", "Chillhop", "Instrumental"],
    "lead_instrument": "Muffled electric piano (Rhodes) playing jazz chords",
    "accompaniment": "Dusty vinyl crackle, deep sub-bass, soft boom-bap drum loop",
    "tempo_and_rhythm": "Slow, laid-back, swinging groove",
    "vocal_presence": "None",
    "production_quality": "Lo-Fi, vintage, warm tape saturation, slightly muffled high frequencies"
    },
    {
    "description": "An energetic progressive house dance track with a bright detuned synthesizer lead, pumping sidechain bass, and chopped vocal samples over a fast four-on-the-floor beat.",
    "general_mood": "Energetic, uplifting, party vibe, euphoric",
    "genre_tags": ["EDM", "Progressive House", "Dance"],
    "lead_instrument": "Bright, detuned synthesizer lead",
    "accompaniment": "Pumping sidechain bass, risers, crash cymbals",
    "tempo_and_rhythm": "Fast, driving, strict four-on-the-floor beat",
    "vocal_presence": "Chopped vocal samples used as a rhythmic instrument",
    "production_quality": "Modern, extremely loud, punchy, club-ready mix"
    },


    {
    "description": "An intimate acoustic folk instrumental featuring a fingerpicked acoustic guitar, light tambourine, and subtle upright bass, played in a gentle waltz-like rhythm.",
    "general_mood": "Intimate, warm, acoustic, peaceful",
    "genre_tags": ["Folk", "Acoustic", "Indie"],
    "lead_instrument": "Fingerpicked acoustic guitar",
    "accompaniment": "Light tambourine, subtle upright bass, distant ambient room sound",
    "tempo_and_rhythm": "Mid-tempo, gentle, waltz-like triple meter",
    "vocal_presence": "None",
    "production_quality": "Raw, organic, close-mic recording, natural room acoustics"
    },

    {
    "description": "A dark cyberpunk synthwave instrumental driven by an aggressive distorted analog bass synthesizer, arpeggiated synth plucks, and a retro 80s drum machine.",
    "general_mood": "Dark, futuristic, gritty, mysterious",
    "genre_tags": ["Synthwave", "Cyberpunk", "Darkwave"],
    "lead_instrument": "Aggressive, distorted analog bass synthesizer",
    "accompaniment": "Arpeggiated synth plucks, retro 80s drum machine (gated snare)",
    "tempo_and_rhythm": "Driving, mid-tempo, robotic precision",
    "vocal_presence": "None",
    "production_quality": "Retro-futuristic, heavy compression, synthetic, 80s aesthetic"
    }
        # ... остальные промпты
    ]

# Создаем папку
output_dir = Path("generated_prompts")
output_dir.mkdir(exist_ok=True)

# Генерируем
for i, prompt_data in enumerate(prompts[:5]):  # только первые 5
    text_prompt = f"Description: {prompt_data['description']}. Mood: {prompt_data['general_mood']}. Genre: {', '.join(prompt_data['genre_tags'])}. Lead: {prompt_data['lead_instrument']}. Accompaniment: {prompt_data['accompaniment']}. Tempo: {prompt_data['tempo_and_rhythm']}. Vocals: {prompt_data['vocal_presence']}. Production: {prompt_data['production_quality']}."
    
    print(f"\n🎵 Generating prompt {i+1}/5...")
    
    with torch.no_grad():
        wav = model.generate([text_prompt], progress=True)
    
    filename = output_dir / f'prompt_{i+1}'
    audio_write(
        filename,
        wav[0].cpu(),
        model.sample_rate,
        strategy="loudness",
        loudness_compressor=True
    )
    print(f"✅ Saved to {filename}.wav")

print(f"\n🎉 Done! Check {output_dir}")