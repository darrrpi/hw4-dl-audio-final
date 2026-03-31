# run_simple.py
import os
import sys
from pathlib import Path

# Отключаем xformers
os.environ['XFORMERS_DISABLED'] = '1'
os.environ['USER'] = os.environ.get('USER', 'unknown')

# Добавляем наш путь, если нужно
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("ЗАПУСК ОБУЧЕНИЯ (ПРЯМОЙ ВЫЗОВ)")
print("=" * 60)

# Импортируем функцию main напрямую из audiocraft.train
from audiocraft.train import main

# Формируем аргументы командной строки так, как их ожидает Hydra
sys.argv = [
    'train.py',
    '--config-name=experiment/musiccaps_mac',  # используем ваш конфиг
]

# Запускаем
main()