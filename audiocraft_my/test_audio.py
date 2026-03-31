# inspect_one_file.py
import subprocess
from pathlib import Path

# Возьмем первый пустой файл из списка
test_file = Path("./dataset/musiccaps/audio/-1OlgJWehn8_30.wav")

print(f"Проверка файла: {test_file}")
print(f"Размер: {test_file.stat().st_size} байт")

# Проверим через ffprobe
cmd = ['ffprobe', '-v', 'error', '-show_entries', 
       'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', 
       str(test_file)]
try:
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(f"Длительность по ffprobe: {result.stdout.strip()}")
except Exception as e:
    print(f"Ошибка ffprobe: {e}")