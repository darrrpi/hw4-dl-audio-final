# create_musiccaps_manifest.py
import json
import gzip
from pathlib import Path
import random
import torchaudio

print("Создание манифестов для MusicCaps")
print("=" * 60)

AUDIO_DIR = Path("./dataset/musiccaps/audio")
JSON_DIR = Path("./dataset/musiccaps/json")
OUTPUT_DIR = Path("./dataset/musiccaps")

def get_audio_duration(audio_path):
    """Получает длительность аудиофайла в секундах"""
    try:
        info = torchaudio.info(audio_path)
        return info.num_frames / info.sample_rate
    except Exception as e:
        print(f"Ошибка при чтении {audio_path}: {e}")
        return 10.0  # дефолтное значение

# Получаем все аудиофайлы
all_audio = list(AUDIO_DIR.glob("*.wav"))
print(f"Всего аудиофайлов: {len(all_audio)}")

# Фильтруем только те, для которых есть JSON
valid_pairs = []
missing_json = []

for audio_path in all_audio:
    json_path = JSON_DIR / f"{audio_path.stem}.json"
    if json_path.exists():
        valid_pairs.append(audio_path)
    else:
        missing_json.append(audio_path.name)

print(f"Валидных пар (аудио+json): {len(valid_pairs)}")
print(f"Аудио без JSON: {len(missing_json)}")

if len(valid_pairs) == 0:
    print("ОШИБКА: Нет валидных пар файлов!")
    exit(1)

# Перемешиваем и разделяем
random.seed(42)
random.shuffle(valid_pairs)
split_idx = int(len(valid_pairs) * 0.9)
train_files = valid_pairs[:split_idx]
valid_files = valid_pairs[split_idx:]

print(f"\nTrain: {len(train_files)} файлов")
print(f"Valid: {len(valid_files)} файлов")

def create_manifest(file_list, output_path):
    """Создает манифест в формате .jsonl.gz"""
    count = 0
    with gzip.open(output_path, 'wt', encoding='utf-8') as f:
        for audio_path in file_list:
            json_path = JSON_DIR / f"{audio_path.stem}.json"
            
            with open(json_path, 'r', encoding='utf-8') as jf:
                metadata = json.load(jf)
            
            # Получаем длительность аудио
            duration = get_audio_duration(audio_path)
            
            # Собираем текст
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
            
            # Относительный путь
            rel_path = f"dataset/musiccaps/audio/{audio_path.name}"
            
            # ВАЖНО: добавляем duration и sample_rate
            entry = {
                "path": rel_path,
                "text": full_text,
                "duration": duration,
                "sample_rate": 32000  # MusicGen ожидает 32kHz
            }
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            count += 1
    
    return count

print("\nСоздание манифестов...")
train_count = create_manifest(train_files, OUTPUT_DIR / "train.jsonl.gz")
valid_count = create_manifest(valid_files, OUTPUT_DIR / "valid.jsonl.gz")

print(f"\nГОТОВО!")
print(f"  train.jsonl.gz: {train_count} записей")
print(f"  valid.jsonl.gz: {valid_count} записей")
print(f"  ВСЕГО: {train_count + valid_count} / {len(valid_pairs)}")

# Показываем пример
print("\nПример записи из train.jsonl.gz:")
with gzip.open(OUTPUT_DIR / "train.jsonl.gz", 'rt', encoding='utf-8') as f:
    first_line = f.readline().strip()
    example = json.loads(first_line)
    print(f"Path: {example['path']}")
    print(f"Duration: {example['duration']} сек")
    print(f"Sample rate: {example['sample_rate']}")
    print(f"Text: {example['text'][:150]}...")

print("\n" + "=" * 60)