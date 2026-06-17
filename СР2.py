import logging
import threading
from functools import wraps


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s: %(message)s')
class LoggingMeta(type):
    def __call__(cls, *args, **kwargs):
        logging.info(f"Ініціалізація класу: {cls.__name__}")
        return super().__call__(*args, **kwargs)
def validate_input(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        for arg in args[1:]:
            if not isinstance(arg, str) or not arg.strip():
                raise ValueError(f"Валідація не пройдена: аргумент '{arg}' некоректний.")
        return func(*args, **kwargs)
    return wrapper
class Book(metaclass=LoggingMeta):
    @validate_input
    def __init__(self, title, author):
        self.title = title
        self.author = author
class Reader(metaclass=LoggingMeta):
    @validate_input
    def __init__(self, name):
        self.name = name
class LibraryDatabase(metaclass=LoggingMeta):
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.books = []
        return cls._instance

    def add_book(self, book):
        with self._lock:
            self.books.append(book)
            logging.info(f"Книга '{book.title}' успішно додана в базу.")
def worker(db, title, author):
    try:
        book = Book(title, author)
        db.add_book(book)
    except ValueError as e:
        logging.error(f"Помилка при обробці запиту: {e}")
if __name__ == "__main__":
    db = LibraryDatabase()
    requests = [
        ("Кобзар", "Шевченко"),
        ("", "Невідомий"),
        ("1984", "Орвелл"),
        ("    ", "Пустий автор")
    ]
    threads = []
    for title, author in requests:
        t = threading.Thread(target=worker, args=(db, title, author))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    logging.info(f"Фінальна кількість книг у базі: {len(db.books)}")