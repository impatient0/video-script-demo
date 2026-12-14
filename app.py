import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Загружаем переменные из локального .env (если файл существует)
load_dotenv()

PLACEHOLDER_VIDEO = Path(__file__).parent / "assets" / "placeholder.mp4"

SYSTEM_PROMPT = """You are an expert video scriptwriter and prompt engineer for AI video generators.
The user will give you a short video idea (often in Russian), a visual style, and a target duration.

Write a concise, vivid video script in English:
- **Title:** 1 short line
- **Style & Mood:** 1-2 sentences
- **Scenes:** numbered list matching the requested duration; for each scene include timecode (e.g., 0:00–0:03), concrete visual prompt (subject, action, camera movement, lighting), and a brief sound/voiceover cue.

Rules:
- Output plain Markdown in English only.
- Do NOT wrap the response in triple backticks or code blocks.
- Keep headings compact (use bold text, not H1/H2 headers)."""


def strip_code_fences(text: str) -> str:
    """Убирает обёртку ```markdown ... ``` (включая возможный вводный текст до неё)."""
    cleaned = text.strip()
    if "```" in cleaned:
        start = cleaned.find("```")
        end = cleaned.rfind("```")
        if end > start:
            inner = cleaned[start:end].splitlines()
            if inner and inner[0].startswith("```"):
                inner = inner[1:]
            return "\n".join(inner).strip()
    return cleaned


def get_config(name: str, default: str = "") -> str:
    """Читает настройку сначала из st.secrets (Streamlit Cloud), затем из env."""
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        # Локально файла .streamlit/secrets.toml может не быть — это нормально
        pass
    return os.getenv(name, default)


def generate_script(idea: str, style: str, duration: str) -> str:
    """Отправляет идею в LLM через OpenAI-совместимый API и возвращает сценарий на EN."""
    api_key = get_config("API_KEY")
    base_url = get_config("BASE_URL")
    model_name = get_config("MODEL_NAME")

    missing = [
        name
        for name, val in [
            ("API_KEY", api_key),
            ("BASE_URL", base_url),
            ("MODEL_NAME", model_name),
        ]
        if not val
    ]
    if missing:
        raise ValueError(
            f"Не заданы переменные окружения: {', '.join(missing)}. "
            "Проверьте файл .env (локально) или Secrets (в Streamlit Cloud)."
        )

    client = OpenAI(api_key=api_key, base_url=base_url)

    user_message = (
        f"Video idea: {idea}\n"
        f"Visual style: {style}\n"
        f"Target duration: {duration}"
    )

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )
    content = response.choices[0].message.content or ""
    return strip_code_fences(content)


# --- Интерфейс Streamlit ---

st.set_page_config(page_title="Генератор видео", page_icon="🎬", layout="wide")

st.header("🎬 Генератор видео")

left, right = st.columns([5, 6], gap="large")

with left:
    idea = st.text_area(
        "Идея ролика (на русском)",
        placeholder="Например: Кот-астронавт находит на Марсе старый кофемат и пытается сварить эспрессо",
        height=95,
    )
    c1, c2 = st.columns(2)
    with c1:
        style = st.selectbox(
            "Визуальный стиль",
            [
                "Кинематографичный (Cinematic)",
                "Аниме (Anime)",
                "3D-мультфильм (Pixar style)",
                "Ретро VHS / 80-е (Retro VHS)",
                "Документальный (Documentary)",
            ],
        )
    with c2:
        duration = st.selectbox(
            "Длительность",
            [
                "5 секунд (1 сцена)",
                "10 секунд (2–3 сцены)",
                "15 секунд (3–4 сцены)",
            ],
        )
    generate_clicked = st.button(
        "Сгенерировать",
        type="primary",
        use_container_width=True,
    )

if generate_clicked:
    if not idea.strip():
        with left:
            st.warning("Сначала введите идею ролика.")
    else:
        with right:
            with st.spinner("Генерируем сценарий..."):
                try:
                    script = generate_script(idea.strip(), style, duration)
                    st.session_state["script"] = script
                except Exception as exc:
                    st.error(f"Не удалось сгенерировать сценарий: {exc}")

if "script" in st.session_state:
    with left:
        st.markdown("**🎥 Видео** — *генерация пока не подключена, показываем заглушку*")

        if PLACEHOLDER_VIDEO.exists():
            video_bytes = PLACEHOLDER_VIDEO.read_bytes()
            st.video(video_bytes)
            st.download_button(
                label="Скачать MP4",
                data=video_bytes,
                file_name="placeholder_video.mp4",
                mime="video/mp4",
                use_container_width=True,
            )
        else:
            st.error(f"Файл заглушки не найден: {PLACEHOLDER_VIDEO}")

with right:
    if "script" not in st.session_state:
        st.info("Введите идею слева и нажмите «Сгенерировать».")
    else:
        st.markdown("**📝 Сценарий (EN)**")
        st.code(
            strip_code_fences(st.session_state["script"]),
            language="markdown",
            wrap_lines=True,
        )
