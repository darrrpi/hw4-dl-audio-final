# create_final_manifest.py
import json
import gzip
from pathlib import Path
import random
import torchaudio

print("Создание финальных манифестов")

AUDIO_DIR = Path("./dataset/musiccaps/audio")
JSON_DIR = Path("./dataset/musiccaps/json")
OUTPUT_DIR = Path("./dataset/musiccaps")

def get_audio_duration(audio_path):
    try:
        info = torchaudio.info(audio_path)
        return info.num_frames / info.sample_rate
    except:
        return 10.0

# Получаем все JSON файлы
json_files = list(JSON_DIR.glob("*.json"))
print(f"Найдено JSON: {len(json_files)}")

# Проверяем соответствие аудио
valid_pairs = []
for json_path in json_files:
    audio_path = AUDIO_DIR / f"{json_path.stem}.wav"
    if audio_path.exists():
        valid_pairs.append((audio_path, json_path))

print(f"Валидных пар (аудио+json): {len(valid_pairs)}")

# Перемешиваем и разделяем
random.seed(42)
random.shuffle(valid_pairs)
split_idx = int(len(valid_pairs) * 0.9)
train_pairs = valid_pairs[:split_idx]
valid_pairs = valid_pairs[split_idx:]

def create_manifest(pairs, output_path):
    """Создает манифест из пар (audio_path, json_path)"""
    count = 0
    with gzip.open(output_path, 'wt', encoding='utf-8') as f:
        for audio_path, json_path in pairs:
            with open(json_path, 'r', encoding='utf-8') as jf:
                metadata = json.load(jf)
            
            # Собираем текст из ВСЕХ 8 полей
            text_parts = [
                f"Description: {metadata.get('description', '')}",
                f"Mood: {metadata.get('general_mood', '')}",
                f"Genre: {', '.join(metadata.get('genre_tags', []))}",
                f"Lead: {metadata.get('lead_instrument', '')}",
                f"Accompaniment: {metadata.get('accompaniment', '')}",
                f"Tempo: {metadata.get('tempo_and_rhythm', '')}",
                f"Vocals: {metadata.get('vocal_presence', '')}",
                f"Production: {metadata.get('production_quality', '')}"
            ]
            full_text = '. '.join(text_parts)
            
            # Получаем длительность
            duration = get_audio_duration(audio_path)
            
            # Относительный путь для манифеста
            rel_path = f"dataset/musiccaps/audio/{audio_path.name}"
            
            entry = {
                "path": rel_path,
                "text": full_text,
                "duration": duration,
                "sample_rate": 44100
            }
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            count += 1
    return count

print(f"\nTrain: {len(train_pairs)} файлов")
print(f"Valid: {len(valid_pairs)} файлов")

train_count = create_manifest(train_pairs, OUTPUT_DIR / "train.jsonl.gz")
valid_count = create_manifest(valid_pairs, OUTPUT_DIR / "valid.jsonl.gz")

print(f"\nСозданы манифесты:")
print(f"  train.jsonl.gz: {train_count} записей")
print(f"  valid.jsonl.gz: {valid_count} записей")

# Показываем пример
print("\nПример записи из train.jsonl.gz:")
with gzip.open(OUTPUT_DIR / "train.jsonl.gz", 'rt', encoding='utf-8') as f:
    first = json.loads(f.readline())
    print(f"Path: {first['path']}")
    print(f"Text: {first['text'][:200]}...")
    print(f"Duration: {first['duration']} сек")