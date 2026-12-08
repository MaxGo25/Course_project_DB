# Веб-інтерфейс системи управління транспортною компанією (Курсовий проєкт)

## Запуск на macOS (VS Code / Термінал)
1. Переконайтеся, що сервер MySQL запущений і база `transport_company_db` створена.
2. За потреби впишіть свій пароль від MySQL у файлі `app.py` (рядок `password`).
3. У терміналі в папці проєкту виконайте:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
4. Відкрийте у браузері: `http://127.0.0.1:5050`
