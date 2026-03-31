# filter_json.py
from pathlib import Path
import shutil
import json

print("Фильтрация обогащенных JSON под новые аудиофайлы")
print("=" * 60)

# Старые обогащенные JSON (от предыдущего запуска LLM)
OLD_JSON_DIR = Path("../musiccaps_json")  # из HW4_DLA/musiccaps_json

# Новые аудиофайлы (свежескачанные)
NEW_AUDIO_DIR = Path("./dataset/musiccaps/audio")

# Куда копировать отфильтрованные JSON
TARGET_JSON_DIR = Path("./dataset/musiccaps/json")
TARGET_JSON_DIR.mkdir(exist_ok=True)

# Получаем список ID новых аудиофайлов
new_audio_ids = {f.stem for f in NEW_AUDIO_DIR.glob("*.wav")}
print(f"Новых аудиофайлов: {len(new_audio_ids)}")

# Получаем список старых JSON
old_json_files = list(OLD_JSON_DIR.glob("*.json"))
print(f"Старых обогащенных JSON: {len(old_json_files)}")

# Фильтруем и копируем
copied = 0
skipped = 0

for json_path in old_json_files:
    file_id = json_path.stem
    
    if file_id in new_audio_ids:
        # Копируем JSON в рабочую папку
        target_path = TARGET_JSON_DIR / json_path.name
        shutil.copy2(json_path, target_path)
        copied += 1
    else:
        skipped += 1

print(f"\nРезультат:")
print(f"✅ Скопировано JSON: {copied}")
print(f"⏭️  Пропущено (нет аудио): {skipped}")

# Проверяем, что все аудио имеют JSON
missing_json = new_audio_ids - {f.stem for f in TARGET_JSON_DIR.glob("*.json")}
if missing_json:
    print(f"\n⚠️ Внимание: для {len(missing_json)} аудио нет JSON")
    print("Первые 5:", list(missing_json)[:5])
else:
    print(f"\n✅ У всех {copied} аудио есть обогащенные JSON!")

# Покажем пример одного JSON
if copied > 0:
    example_json = list(TARGET_JSON_DIR.glob("*.json"))[0]
    with open(example_json, 'r') as f:
        example = json.load(f)
    print(f"\nПример JSON ({example_json.name}):")
    print(json.dumps(example, indent=2, ensure_ascii=False)[:500])