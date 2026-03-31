# test_music_dataset.py
from pathlib import Path
from audiocraft.data.music_dataset import MusicDataset

# Пробуем загрузить датасет
dataset = MusicDataset.from_meta("dataset/musiccaps/train.jsonl.gz")

print(f"Датасет загружен: {len(dataset)} примеров")
sample = dataset[0]
print(f"Поля MusicInfo: {dir(sample[1])}")
print(f"Description: {sample[1].description}")
print(f"General mood: {getattr(sample[1], 'general_mood', 'N/A')}")