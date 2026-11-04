import os
from safetensors.torch import load_file, save_file
from tqdm import tqdm

# Список ваших файлов в правильном порядке
files = [
    "model-00001-of-00004.safetensors",
    "model-00002-of-00004.safetensors",
    "model-00003-of-00004.safetensors",
    "model-00004-of-00004.safetensors"
]

merged_weights = {}

print("Загрузка и объединение частей...")
for file in tqdm(files):
    if os.path.exists(file):
        # Загружаем веса из отдельного файла
        weights = load_file(file)
        # Объединяем их в один общий словарь
        merged_weights.update(weights)
    else:
        print(f"Ошибка: Файл {file} не найден!")

print("Сохранение объединенного файла (это может занять время)...")
# Сохраняем итоговый файл
save_file(merged_weights, "model_full.safetensors")
print("Готово! Файл 'model_full.safetensors' успешно создан.")
