# update_manifest_mp3.py
import json
import gzip
from pathlib import Path
import random
import torchaudio

print("Обновление манифестов для MP3...")

AUDIO_DIR = Path("./dataset/musiccaps/audio")
JSON_DIR = Path("./dataset/musiccaps/json")
OUTPUT_DIR = Path("./dataset/musiccaps")

def get_audio_duration(audio_path):
    try:
        info = torchaudio.info(audio_path)
        return info.num_frames / info.sample_rate
    except:
        return 10.0

# Получаем все MP3 файлы
audio_files = list(AUDIO_DIR.glob("*.mp3"))
print(f"Найдено MP3: {len(audio_files)}")

# Фильтруем по наличию JSON
valid_pairs = []
for audio_path in audio_files:
    json_path = JSON_DIR / f"{audio_path.stem}.json"
    if json_path.exists():
        valid_pairs.append(audio_path)

print(f"Валидных пар (MP3+JSON): {len(valid_pairs)}")

random.seed(42)
random.shuffle(valid_pairs)
split_idx = int(len(valid_pairs) * 0.9)
train_files = valid_pairs[:split_idx]
valid_files = valid_pairs[split_idx:]

def create_manifest(file_list, output_path):
    count = 0
    with gzip.open(output_path, 'wt', encoding='utf-8') as f:
        for audio_path in file_list:
            json_path = JSON_DIR / f"{audio_path.stem}.json"
            with open(json_path, 'r', encoding='utf-8') as jf:
                metadata = json.load(jf)
            
            # Собираем текст из всех полей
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
            
            duration = get_audio_duration(audio_path)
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

print(f"\nTrain: {len(train_files)} файлов")
print(f"Valid: {len(valid_files)} файлов")

train_count = create_manifest(train_files, OUTPUT_DIR / "train.jsonl.gz")
valid_count = create_manifest(valid_files, OUTPUT_DIR / "valid.jsonl.gz")

print(f"\nСозданы манифесты:")
print(f"  train.jsonl.gz: {train_count} записей")
print(f"  valid.jsonl.gz: {valid_count} записей")

# Удаляем старые WAV
print("\nУдаление WAV файлов...")
wav_files = list(AUDIO_DIR.glob("*.wav"))
for wav in wav_files:
    wav.unlink()
print(f"Удалено WAV: {len(wav_files)}")

print(f"\n✅ Готово! Осталось только {len(list(AUDIO_DIR.glob('*.mp3')))} MP3 файлов")