import requests

# Адреса сайту
BASE_URL = "http://127.0.0.1:5000/api/tasks"


def test_api():
    print("🚀 Початок тестування API\n")

    # 1. ТЕСТ GET (Отримати всі)
    print("1. Отримуємо список завдань")
    response = requests.get(BASE_URL)
    print(f"Статус: {response.status_code}")
    print(f"Дані: {response.json()}\n")

    # 2. ТЕСТ POST (Створити нове)
    print("2. Створення нового завдання 'Тест API'")
    new_task = {"title": "Тест API Python"}
    response = requests.post(BASE_URL, json=new_task)
    print(f"Статус: {response.status_code}")
    data = response.json()
    print(f"Відповідь: {data}")
    task_id = data.get('id')
    print(f"Створено ID: {task_id}\n")

    if task_id:
        # 3. ТЕСТ PUT (Оновити)
        print(f"3. Оновлення завдання ID {task_id}")
        update_data = {"title": "Оновлено через API"}
        response = requests.put(f"{BASE_URL}/{task_id}", json=update_data)
        print(f"Статус: {response.status_code}")
        print(f"Відповідь: {response.json()}\n")

        # 4. ТЕСТ DELETE (Видалити)
        print(f"4. Видаляємо завдання ID {task_id}...")
        response = requests.delete(f"{BASE_URL}/{task_id}")
        print(f"Статус: {response.status_code}")
        print(f"Відповідь: {response.json()}\n")

    print("✅ Тестування завершено!")


if __name__ == "__main__":
    # pip install requests
    try:
        test_api()
    except Exception as e:
        print(f"Помилка: {e}")
        print("Переконайтеся, що файл app.py ЗАПУЩЕНО!")


    # pip install requests