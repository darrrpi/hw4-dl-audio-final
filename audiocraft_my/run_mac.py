# run_mac.py
import disable_xformers  # ставим заглушку первой
import os
import sys

os.environ['USER'] = os.environ.get('USER', 'unknown')

print("🚀 Запуск обучения на Mac...")
from audiocraft.train import main
sys.argv = ['train.py', '--config-name=experiment/musiccaps_mac']
main()