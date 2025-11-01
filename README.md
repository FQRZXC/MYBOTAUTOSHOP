# 🤖 Telegram Bot - Автопродажа

Telegram бот для автоматической продажи цифровых товаров с интеграцией CryptoBot и Send для приема платежей.

## 🚀 Возможности

- ✅ Автоматическая продажа цифровых товаров
- 💳 Прием платежей через CryptoBot и Send
- 👨‍💼 Админ-панель для управления товарами
- 📊 Dashboard со статистикой
- 📁 Система категорий и товаров
- 🔐 Система прав доступа для администраторов
- 📦 Автоматическая выдача товаров после оплаты

## 📋 Требования

- Python 3.9 или выше
- pip (менеджер пакетов Python)

## 🛠 Установка

### 1. Клонируйте репозиторий или скачайте файлы

\`\`\`bash
git clone <your-repo-url>
cd telegram-bot
\`\`\`

### 2. Создайте виртуальное окружение

\`\`\`bash
python -m venv venv

# Активация на Linux/Mac:
source venv/bin/activate

# Активация на Windows:
venv\Scripts\activate
\`\`\`

### 3. Установите зависимости

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 4. Настройте переменные окружения

Скопируйте `.env.example` в `.env` и заполните своими данными:

\`\`\`bash
cp .env.example .env
\`\`\`

Отредактируйте `.env`:

\`\`\`env
BOT_TOKEN=8418990412:AAGvj8iOjTcF9cpMy3jAo6nLG9j36TOIuo0
CRYPTOBOT_TOKEN=your_cryptobot_token_here
SEND_TOKEN=your_send_token_here
\`\`\`

### 5. Запустите бота

\`\`\`bash
python bot.py
\`\`\`

## 🔑 Получение токенов

### Токен бота
1. Напишите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям
4. Скопируйте полученный токен

### CryptoBot токен
1. Напишите [@CryptoBot](https://t.me/CryptoBot) в Telegram
2. Перейдите в раздел "Crypto Pay"
3. Создайте приложение
4. Скопируйте API токен

### Send токен
1. Напишите [@send](https://t.me/send) в Telegram
2. Получите API токен согласно документации

## 👨‍💼 Администраторы

По умолчанию администраторами являются пользователи с ID:
- 5553991472
- 8427432736

Для добавления других администраторов измените список `ADMIN_IDS` в файле `config.py`.

## 📖 Использование

### Для пользователей:
1. Запустите бота командой `/start`
2. Выберите "🛍 Каталог" для просмотра товаров
3. Выберите категорию и товар
4. Нажмите "💳 Купить" и выберите способ оплаты
5. После оплаты товар будет доставлен автоматически

### Для администраторов:
1. Нажмите "👨‍💼 Админ-панель"
2. Доступные разделы:
   - **📊 Dashboard** - статистика продаж
   - **📁 Категории** - управление категориями
   - **📦 Товары** - управление товарами
   - **👥 Пользователи** - просмотр пользователей

### Добавление товаров:
1. Перейдите в "📦 Товары"
2. Нажмите "➕ Добавить товар"
3. Выберите категорию
4. Введите название, описание и цену
5. Добавьте товарные позиции (ключи, аккаунты и т.д.)

## 🖥 Развертывание на хостинге

### На VPS (Ubuntu/Debian):

\`\`\`bash
# Обновите систему
sudo apt update && sudo apt upgrade -y

# Установите Python и pip
sudo apt install python3 python3-pip python3-venv -y

# Клонируйте проект
git clone <your-repo-url>
cd telegram-bot

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Настройте .env файл
nano .env

# Запустите бота в фоне с помощью screen
screen -S telegram-bot
python bot.py

# Отключитесь от screen: Ctrl+A, затем D
\`\`\`

### Автозапуск с systemd:

Создайте файл `/etc/systemd/system/telegram-bot.service`:

\`\`\`ini
[Unit]
Description=Telegram Shop Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/telegram-bot
Environment="PATH=/path/to/telegram-bot/venv/bin"
ExecStart=/path/to/telegram-bot/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
\`\`\`

Запустите сервис:

\`\`\`bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
\`\`\`

### На Heroku:

1. Создайте `Procfile`:
\`\`\`
worker: python bot.py
\`\`\`

2. Деплой:
\`\`\`bash
heroku create your-bot-name
heroku config:set BOT_TOKEN=your_token
heroku config:set CRYPTOBOT_TOKEN=your_cryptobot_token
git push heroku main
heroku ps:scale worker=1
\`\`\`

## 📁 Структура проекта

\`\`\`
telegram-bot/
├── bot.py                 # Главный файл запуска
├── config.py             # Конфигурация
├── database.py           # Работа с базой данных
├── keyboards.py          # Клавиатуры бота
├── handlers/             # Обработчики команд
│   ├── __init__.py
│   ├── user_handlers.py      # Пользовательские команды
│   ├── admin_handlers.py     # Админ команды
│   └── payment_handlers.py   # Обработка платежей
├── requirements.txt      # Зависимости
├── .env                  # Переменные окружения (не в git)
├── .env.example         # Пример .env
└── README.md            # Документация
\`\`\`

## 🔧 Настройка webhook для платежей

Для автоматической обработки платежей от CryptoBot настройте webhook:

1. В CryptoBot API установите webhook URL на ваш сервер
2. Создайте endpoint для приема webhook
3. Обрабатывайте входящие платежи

## 📝 Лицензия

MIT License

## 💬 Поддержка

Если у вас возникли вопросы, создайте issue в репозитории.
