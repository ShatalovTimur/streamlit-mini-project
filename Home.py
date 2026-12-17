import streamlit as st

from auth import check_password

st.set_page_config(page_title="Мини-проект", page_icon="🏠", layout="wide")
check_password()

st.title("🏠 Мой мини-проект на Streamlit")
st.write("Персональный дашборд, собранный из материалов практикума. "
         "Выберите страницу в боковом меню слева.")

st.markdown(
    """
- **Weather** — прогноз погоды из открытого API Open-Meteo
- **Notes** — заметки, сохранённые в базе данных SQLite
- **Model** — классификация ирисов моделью машинного обучения (по мотивам лабы № 5)
"""
)

with st.expander("Как устроен проект"):
    st.code(
        """lab6/
├── Home.py              # главная страница (точка входа)
├── auth.py              # проверка пароля, вызывается на каждой странице
├── requirements.txt
├── .gitignore
├── .streamlit/
│   ├── config.toml      # тема оформления
│   └── secrets.toml     # пароль (НЕ добавляется в Git!)
├── data/                # база notes.db создаётся автоматически
└── pages/
    ├── 1_Weather.py
    ├── 2_Notes.py
    └── 3_Model.py""",
        language="text",
    )
