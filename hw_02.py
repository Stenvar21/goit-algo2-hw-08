import random
import time
from collections import deque
from typing import Dict


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        self.user_history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """Очищає застарілі запити з вікна та видаляє користувача, якщо його історія порожня."""
        if user_id not in self.user_history:
            return

        # Визначаємо ліву межу активного 10-секундного вікна
        boundary_time = current_time - self.window_size

        # Видаляємо всі повідомлення, що вийшли за межі вікна (з лівого боку деки)
        while (
            self.user_history[user_id]
            and self.user_history[user_id][0] <= boundary_time
        ):
            self.user_history[user_id].popleft()

        # Якщо повідомлень не залишилось, видаляємо користувача взагалі
        if not self.user_history[user_id]:
            del self.user_history[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """Перевіряє можливість відправлення повідомлення в поточному часовому вікні."""
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        # При першому повідомленні (або після очищення) завжди True
        if user_id not in self.user_history:
            return True

        # Перевіряємо, чи кількість повідомлень у вікні менша за ліміт
        return len(self.user_history[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """Записує нове повідомлення й оновлює історію користувача, якщо це дозволено."""
        current_time = time.time()

        # Перевіряємо, чи проходить запит по лімітах
        if self.can_send_message(user_id):
            if user_id not in self.user_history:
                self.user_history[user_id] = deque()

            # Додаємо новий таймстемп у хвіст черги
            self.user_history[user_id].append(current_time)
            return True

        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        """Розраховує час очікування в секундах до наступного дозволеного повідомлення."""
        current_time = time.time()
        self._cleanup_window(user_id, current_time)

        # Якщо ліміт не перевищено, чекати не потрібно
        if (
            user_id not in self.user_history
            or len(self.user_history[user_id]) < self.max_requests
        ):
            return 0.0

        # Найстаріше активне повідомлення завжди лежить на початку деки [0]
        oldest_message_time = self.user_history[user_id][0]
        next_allowed_time = oldest_message_time + self.window_size

        # Рахуємо залишок часу, уникаючи мінусових значень
        return max(0.0, next_allowed_time - current_time)


def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )

        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(
            f"Повідомлення {message_id:2d} | Користувач {user_id} | "
            f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}"
        )
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
