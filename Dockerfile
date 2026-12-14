# Образ «Бюро знахідок»: збирається з requirements.txt і src/, без .env.
FROM python:3.12-slim

WORKDIR /app

# Конфігурація йде зі змінних оточення, а не з файлу .env, запакованого в образ.
# APP_HOST=0.0.0.0, бо 127.0.0.1 усередині контейнера недосяжний ззовні.
# PYTHONPATH потрібен, бо пакет app лежить у src/ і в образ не встановлюється.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Спершу залежності окремим шаром: поки requirements.txt не змінився,
# Docker бере цей шар із кешу, і зміна коду не ставить залежності заново.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Код копіюється після залежностей. Ніякого COPY . ., щоб .env не потрапив в образ.
COPY src/ ./src/

# Процес усередині образу не повинен працювати від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Сервіс слухає 8000, запуск той самий, що й у make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
