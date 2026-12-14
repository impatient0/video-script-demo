# Генератор видео (Streamlit Demo)

Учебное демо-приложение на Streamlit: принимает идею ролика на русском языке, генерирует сценарий и промпты на английском через OpenAI-совместимый API, а вместо рендера видео пока отдаёт MP4-заглушку (`assets/placeholder.mp4`).

## Локальный запуск (AI Tunnel)

1. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Создайте файл `.env` на основе `.env.example` и укажите свой ключ:
   ```bash
   cp .env.example .env
   ```

3. Запустите приложение:
   ```bash
   streamlit run app.py
   ```

## Деплой в Streamlit Community Cloud (OpenRouter)

1. Выберите этот репозиторий и файл `app.py` в [share.streamlit.io](https://share.streamlit.io).
2. В **Advanced settings → Secrets** укажите:
   ```toml
   API_KEY = "sk-or-v1-..."
   BASE_URL = "https://openrouter.ai/api/v1"
   MODEL_NAME = "anthropic/claude-haiku-5.5"
   ```
