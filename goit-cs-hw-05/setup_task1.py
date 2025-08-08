import os
from pathlib import Path

def create_test_structure():
    """Створює тестову структуру файлів для перевірки task_1.py"""
    
    source_folder = Path("source_folder")
    source_folder.mkdir(exist_ok=True)

    # Створюємо підпапки
    subfolders = ["images", "documents", "videos", "archives"]
    for subfolder in subfolders:
        (source_folder / subfolder).mkdir(exist_ok=True)

    # Типи файлів для створення
    file_types = {
        "images": ["jpg", "png", "svg"],
        "documents": ["doc", "docx", "txt", "pdf"],
        "videos": ["mp4", "mov", "avi"],
        "archives": ["zip", "gz", "tar"],
        "others": ["tmp", "dat", ""]
    }

    # Створюємо тестові файли
    for folder, extensions in file_types.items():
        for i, ext in enumerate(extensions):
            filename = f"file_{i}.{ext}" if ext else f"file_without_ext_{i}"
            target_folder = source_folder / folder if folder != "others" else source_folder
            
            try:
                with open(target_folder / filename, "w", encoding="utf-8") as f:
                    content = f"This is a test file for extension .{ext}" if ext else "This is a file without extension"
                    f.write(content)
                print(f"Створено файл: {target_folder / filename}")
            except Exception as e:
                print(f"Помилка при створенні файлу {filename}: {e}")

    print(f"\n✅ Тестову структуру файлів створено в папці '{source_folder}'")
    print(f"📁 Створено {len(subfolders)} підпапок")
    
    # Підрахунок кількості файлів
    total_files = sum(len(files) for files in file_types.values())
    print(f"📄 Створено {total_files} тестових файлів")


if __name__ == "__main__":
    create_test_structure()