import random
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1

        # Переміщуємо елемент в кінець, позначаючи його як "найновіший"
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value

        # Якщо перевищили ліміт, видаляємо найстаріший елемент (з самого початку)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


# Створюємо глобальний об'єкт кешу ємністю 1000
cache_instance = LRUCache(capacity=1000)


def range_sum_no_cache(array, left, right):
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right):
    key = (left, right)
    cached_result = cache_instance.get(key)

    if cached_result != -1:
        return cached_result

    result = sum(array[left : right + 1])
    cache_instance.put(key, result)
    return result


def update_with_cache(array, index, value):
    array[index] = value

    keys_to_remove = []
    for left, right in cache_instance.cache.keys():
        if left <= index <= right:
            keys_to_remove.append((left, right))

    for key in keys_to_remove:
        del cache_instance.cache[key]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:  # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


if __name__ == "__main__":
    N = 100_000
    Q = 50_000

    # Створюємо два ідентичні масиви для тесту
    array_no_cache = [random.randint(1, 100) for _ in range(N)]
    array_with_cache = array_no_cache.copy()

    # Генеруємо 50 000 запитів
    queries = make_queries(N, Q)

    print("Запуск тесту БЕЗ кешування...")
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(array_no_cache, query[1], query[2])
        elif query[0] == "Update":
            update_no_cache(array_no_cache, query[1], query[2])
    time_no_cache = time.time() - start_time

    print("Запуск тесту З LRU-кешем...")
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(array_with_cache, query[1], query[2])
        elif query[0] == "Update":
            update_with_cache(array_with_cache, query[1], query[2])
    time_with_cache = time.time() - start_time

    print("\nРезультати виконання програми:")
    print(f"Без кешу : {time_no_cache:.2f} c")
    print(
        f"LRU-кеш  : {time_with_cache:.2f} c  (прискорення ×{time_no_cache / time_with_cache:.1f})"
    )
