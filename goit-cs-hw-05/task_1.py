import argparse
import asyncio
import logging
from pathlib import Path
import aioshutil

# Налаштування логування
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def parse_arguments():
    """Обробка аргументів командного рядка."""
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширеннями.")
    parser.add_argument("--source", type=Path, required=True, help="Вихідна папка з файлами.")
    parser.add_argument("--output", type=Path, default=Path("dist"), help="Папка для відсортованих файлів.")
    return parser.parse_args()

async def read_folder(source: Path, output: Path):
    """
    Асинхронно читає всі файли у вихідній папці та її підпапках.
    
    Args:
        source (Path): Шлях до вихідної папки
        output (Path): Шлях до папки призначення
    """
    try:
        tasks = []
        for item in source.iterdir():
            if item.is_dir():
                # Рекурсивно обробляємо підпапки
                tasks.append(read_folder(item, output))
            elif item.is_file():
                # Асинхронно копіюємо файли
                tasks.append(copy_file(item, output))
        
        # Виконуємо всі завдання паралельно
        if tasks:
            await asyncio.gather(*tasks)
            
    except PermissionError as e:
        logging.error(f"Немає прав доступу до папки {source}: {e}")
    except Exception as e:
        logging.error(f"Помилка при читанні папки {source}: {e}")


async def copy_file(file: Path, output: Path):
    """
    Асинхронно копіює файл у відповідну підпапку на основі розширення.
    
    Args:
        file (Path): Шлях до файлу
        output (Path): Шлях до папки призначення
    """
    try:
        # Визначаємо розширення файлу
        extension = file.suffix[1:] if file.suffix else "no_extension"
        target_dir = output / extension
        
        # Створюємо папку для розширення асинхронно
        await asyncio.to_thread(target_dir.mkdir, exist_ok=True, parents=True)
        
        # Копіюємо файл асинхронно
        await aioshutil.copy(file, target_dir / file.name)
        logging.info(f"Скопійовано {file.name} до {target_dir}")
        
    except PermissionError as e:
        logging.error(f"Немає прав для копіювання файлу {file}: {e}")
    except FileNotFoundError as e:
        logging.error(f"Файл {file} не знайдено: {e}")
    except Exception as e:
        logging.error(f"Не вдалося скопіювати файл {file}: {e}")

async def main():
    """Головна функція програми."""
    args = parse_arguments()
    
    # Перевірка існування вихідної папки
    if not args.source.exists():
        logging.error(f"Вихідна папка {args.source} не існує.")
        return
    
    if not args.source.is_dir():
        logging.error(f"{args.source} не є папкою.")
        return
    
    logging.info(f"Початок сортування з {args.source} до {args.output}")
    await read_folder(args.source, args.output)
    logging.info("Сортування завершено.")


if __name__ == "__main__":
    asyncio.run(main())