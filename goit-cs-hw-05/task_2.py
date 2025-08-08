import requests
import matplotlib.pyplot as plt
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
import string
import re


def get_text(url):
    """
    Завантажує текст з URL-адреси.
    
    Args:
        url (str): URL-адреса для завантаження тексту
        
    Returns:
        str: Текст з URL або пустий рядок у разі помилки
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Викидає виняток для HTTP помилок
        return response.text
    except requests.RequestException as e:
        print(f"Помилка при завантаженні тексту: {e}")
        return ""


def remove_punctuation(text):
    """
    Видаляє пунктуацію з тексту.
    
    Args:
        text (str): Вхідний текст
        
    Returns:
        str: Текст без пунктуації
    """
    return re.sub(r'[^\w\s]', '', text)


def map_function(word):
    """
    Функція map для MapReduce - перетворює слово на пару (слово, 1).
    
    Args:
        word (str): Слово для обробки
        
    Returns:
        tuple: Пара (слово, 1)
    """
    return word.lower(), 1


def shuffle_function(mapped_values):
    """
    Функція shuffle для MapReduce - групує значення за ключами.
    
    Args:
        mapped_values (list): Список пар (ключ, значення)
        
    Returns:
        dict: Словник з групованими значеннями
    """
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()


def reduce_function(key_values):
    """
    Функція reduce для MapReduce - підсумовує значення для кожного ключа.
    
    Args:
        key_values (tuple): Пара (ключ, список значень)
        
    Returns:
        tuple: Пара (ключ, сума значень)
    """
    key, values = key_values
    return key, sum(values)


def map_reduce(text, search_words=None):
    """
    Виконує MapReduce для підрахунку частоти слів.
    
    Args:
        text (str): Текст для аналізу
        search_words (list, optional): Список слів для пошуку. Якщо None, аналізуються всі слова.
        
    Returns:
        dict: Словник з частотою слів
    """
    # Видаляємо пунктуацію та розбиваємо на слова
    text = remove_punctuation(text)
    words = text.split()
    
    # Фільтруємо слова, якщо задано список для пошуку
    if search_words:
        words = [word for word in words if word.lower() in search_words]
    
    # Map phase з використанням багатопотоковості
    with ThreadPoolExecutor() as executor:
        mapped_values = list(executor.map(map_function, words))
    
    # Shuffle phase
    shuffled_values = shuffle_function(mapped_values)
    
    # Reduce phase з використанням багатопотоковості
    with ThreadPoolExecutor() as executor:
        reduced_values = list(executor.map(reduce_function, shuffled_values))
    
    return dict(reduced_values)


def visualize_top_words(word_freq, top_n=10):
    """
    Візуалізує топ-слова з найвищою частотою використання.
    
    Args:
        word_freq (dict): Словник з частотою слів
        top_n (int): Кількість топ-слів для відображення
    """
    # Отримуємо топ-слова
    top_words = Counter(word_freq).most_common(top_n)
    
    if not top_words:
        print("Немає слів для візуалізації")
        return
    
    # Розділяємо на слова та частоти
    words, frequencies = zip(*top_words)
    
    # Створюємо графік
    plt.figure(figsize=(12, 8))
    bars = plt.bar(words, frequencies, color='skyblue', alpha=0.7)
    
    # Налаштовуємо графік
    plt.title(f'Топ-{top_n} найчастіше вживаних слів', fontsize=16, fontweight='bold')
    plt.xlabel('Слова', fontsize=12)
    plt.ylabel('Частота використання', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    
    # Додаємо значення на стовпчики
    for bar, freq in zip(bars, frequencies):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                str(freq), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.grid(axis='y', alpha=0.3)
    plt.show()


def main():
    """Головна функція програми."""
    # URL для завантаження тексту (Romeo and Juliet from Project Gutenberg)
    url = "https://www.gutenberg.org/files/1513/1513-0.txt"
    
    print("🔄 Завантаження тексту...")
    text = get_text(url)
    
    if not text:
        print("❌ Не вдалося завантажити текст. Програма завершується.")
        return
    
    print(f"✅ Текст завантажено. Розмір: {len(text):,} символів")
    
    # Виконуємо MapReduce аналіз
    print("🔄 Виконання MapReduce аналізу...")
    word_frequencies = map_reduce(text)
    
    print(f"📊 Знайдено унікальних слів: {len(word_frequencies):,}")
    
    # Візуалізуємо результати
    print("📈 Створення візуалізації...")
    visualize_top_words(word_frequencies, top_n=10)
    
    # Виводимо статистику топ-10 слів
    top_words = Counter(word_frequencies).most_common(10)
    print("\n🏆 Топ-10 найчастіше вживаних слів:")
    print("-" * 40)
    for i, (word, freq) in enumerate(top_words, 1):
        print(f"{i:2d}. {word:15s} - {freq:4d} разів")
    print("-" * 40)


if __name__ == "__main__":
    main()
