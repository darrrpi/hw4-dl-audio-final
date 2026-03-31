# run_training_direct.py
import os
import sys
from pathlib import Path

# Устанавливаем переменные окружения (важно для Windows)
os.environ['USER'] = os.environ.get('USERNAME', 'unknown')
os.environ['XFORMERS_DISABLED'] = '1'

# Добавляем путь к проекту, чтобы импорт сработал
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Импортируем функцию обучения
from audiocraft.train import main as train_main

# Формируем аргументы командной строки так, как их ожидает Hydra
# Это самый прямой путь передачи параметров
sys.argv = [
    'train.py',  # имя скрипта
    '--config-name=experiment/musiccaps_train',  # указываем наш конфиг
]

print("=" * 60)
print("ЗАПУСК ОБУЧЕНИЯ")
print("=" * 60)
print(f"USER: {os.environ['USER']}")
print(f"XFORMERS_DISABLED: {os.environ['XFORMERS_DISABLED']}")
print(f"Config: experiment/musiccaps_train")
print("=" * 60)

# Запускаем
train_main()