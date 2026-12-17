import pandas as pd
import requests
import streamlit as st

from auth import check_password

st.set_page_config(page_title="Погода", page_icon="🌤️", layout="wide")
check_password()

st.title("🌤️ Прогноз погоды")

CITIES = {
    "Бишкек": (42.87, 74.59),
    "Ош": (40.53, 72.80),
    "Каракол": (42.49, 78.39),
    "Нарын": (41.43, 75.99),
    "Алматы": (43.24, 76.95),
}


# ttl=1800: результат хранится полчаса, чтобы не дёргать сервис каждый клик
@st.cache_data(ttl=1800, show_spinner="Запрашиваю прогноз...")
def get_forecast(lat, lon, days):
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation",
            "forecast_days": days,
            "timezone": "auto",
        },
        timeout=10,  # не ждём ответа дольше 10 секунд
    )
    response.raise_for_status()  # ошибка, если сервер ответил 4xx/5xx
    df = pd.DataFrame(response.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    return df


city = st.selectbox("Город", list(CITIES))
days = st.slider("Дней прогноза", 1, 7, 3)

try:
    df = get_forecast(*CITIES[city], days)
except requests.RequestException as exc:
    st.error(f"Не удалось получить данные от сервиса: {exc}")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Максимум, °C", f"{df['temperature_2m'].max():.1f}")
c2.metric("Минимум, °C", f"{df['temperature_2m'].min():.1f}")
c3.metric("Осадки, мм", f"{df['precipitation'].sum():.1f}")

st.subheader("Температура, °C")
st.line_chart(df, x="time", y="temperature_2m")

st.subheader("Осадки, мм")
st.bar_chart(df, x="time", y="precipitation")

st.caption("Данные: Open-Meteo (open-meteo.com), обновляются не чаще раза в 30 минут.")
