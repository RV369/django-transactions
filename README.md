# Django Transactions Processor

Сервис для обработки транзакций пользователей с атомарным обновлением статусов и профиля.

## 📋 Описание

Проект демонстрирует работу с Django ORM в транзакциях:
- Атомарное обновление множества записей
- Использование `transaction.atomic()` для обеспечения целостности данных
- Обработка ошибок с автоматическим откатом изменений
- Тестирование с моками для проверки rollback-механизма

## 🗄️ Структура данных

### User
- `id` — bigint, первичный ключ
- `username` — varchar(150)
- `email` — varchar(254)

### Profile
- `id` — bigint, первичный ключ
- `user_id` — bigint, FK → User.id (UNIQUE)
- `has_processed_transactions` — boolean

### Transaction
- `id` — bigint, первичный ключ
- `user_id` — bigint, FK → User.id
- `status` — varchar(20)
- `amount` — decimal(12,2)
- `created_at` — timestamp
- `updated_at` — timestamp

## 🚀 Установка

### Клонируй репозиторий

```bash
git clone https://github.com/RV369/django-transactions.git
cd django-transactions
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
```

### Запуск сервера

```bash
python new_app/manage.py runserver
```

### Запуск тестов

```bash
python new_app/manage.py test
```
