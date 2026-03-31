@echo off
set USER=%USERNAME%
set XFORMERS_DISABLED=1
echo Запуск обучения MusicCaps...
echo.
python -m audiocraft.train +model=small dset=audio/musiccaps_train dataset.batch_size=4 optimizer.lr=0.0001 training_epochs=5 label=musiccaps_finetune
pause