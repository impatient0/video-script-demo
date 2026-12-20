import os


import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


PLACEHOLDER_VIDEO = "assets/placeholder.mp4"


SYSTEM_PROMPT = """You are an expert video scriptwriter and prompt engineer for AI video generators.
The user will give you a short video idea (often in Russian), a visual style, and a target duration.


Write a concise, vivid video script in English:
- Title: 1 short line
- Style & Mood: 1-2 sentences
- Scenes: numbered list matching the requested duration; for each scene include timecode (e.g., 0:00–0:03), concrete visual prompt (subject, action, camera movement, lighting), and a brief sound/voiceover cue.


Rules:
- Output plain Markdown in English only.
- Do NOT wrap the response in triple backticks or code blocks.
- Keep headings compact (use bold text, not H1/H2 headers)."""


def generate_script(pormpt, stlye, duration):
    client = OpenAI(
        api_key=os.getenv("API_KEY"),
        base_url=os.getenv("BASE_URL")
    )
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f"Video idea: {prompt}\nVisual style: {style}\nTarget duration: {duration}"
            }
        ]
    )
    return response.choices[0].message.content or ""


st.set_page_config(page_title="Video generator", page_icon="🎬", layout="wide")
st.header("Video generator")


left, right = st.columns([5, 6], gap="large")


with left:
    prompt = st.text_area(
        "Ввод идеи ролика",
        placeholder="Опишите идею своими словами...",
        height=95
    )
    c1, c2 = st.columns(2)
    with c1:
        duration = st.selectbox(
            "Длительность",
            [
                "5 секунд (1 сцена)",
                "10 секунд (2-3 сцены)",
                "15 секунд (3-4 сцены)"
            ]
        )
    with c2:
        style = st.selectbox(
            "Стили",
            [
                "Аниме",
                "Реалиализм",
                "Дисней",
                "Ретро-стиль"
            ]
        )
    generate_clicked = st.button("Сгенерировать", type="primary", use_container_width=True)


if generate_clicked:
    if not prompt.strip():
        with left:
            st.warning("Сначала введите идею ролика!")
    else:
        with right:
            with st.spinner("Генерируем сценарий..."):
                st.session_state["script"] = generate_script(prompt,style,duration)


if "script" in st.session_state:
    with left:
        st.markdown("Видео — *генерация пока не реализована, показываем заглушку*")
        with open(PLACEHOLDER_VIDEO, "rb") as f:
            video_bytes = f.read()
        st.video(video_bytes)
        st.download_button(
            label="Скачать видео",
            data=video_bytes,
            file_name="placeholder_video.mp4",
            mime="video/mp4",
            use_container_width=True
        )
        
with right:
    if "script" not in st.session_state:
        st.info("Введите свою идею слева и запустите генерацию")
    else:
        st.markdown("Сценарий (EN)")
        st.code(st.session_state["script"], language="markdown", wrap_lines=True)