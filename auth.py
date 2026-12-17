"""Повышенный 1: вход по паролю.

Эту функцию вызывает КАЖДАЯ страница. Иначе можно было бы открыть,
например, /Notes напрямую по ссылке и обойти главную страницу.
"""
import hmac

import streamlit as st


def check_password():
    # уже вошли в этой сессии — ничего не делаем
    if st.session_state.get("authenticated"):
        with st.sidebar:
            if st.button("Выйти"):
                st.session_state.authenticated = False
                st.rerun()
        return

    # пароль хранится в .streamlit/secrets.toml, а не в коде
    try:
        correct_password = st.secrets["password"]
    except Exception:
        st.error(
            "Пароль не настроен. Создайте файл .streamlit/secrets.toml "
            'со строкой: password = "ваш_пароль"'
        )
        st.stop()

    st.title("🔒 Вход")
    with st.form("login"):
        password = st.text_input("Пароль", type="password")
        submitted = st.form_submit_button("Войти")

    if submitted:
        # compare_digest сравнивает за одинаковое время,
        # поэтому пароль нельзя подобрать, замеряя время ответа
        if hmac.compare_digest(password.encode(), correct_password.encode()):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Неверный пароль")

    # пока не вошли — остальная страница не выполняется
    st.stop()
