import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from auth import check_password

st.set_page_config(page_title="Модель", page_icon="🤖", layout="wide")
check_password()

st.title("🤖 Классификация ирисов")
st.write("Модель случайного леса из лабораторной работы № 5: "
         "по размерам цветка определяет его вид.")

# русские названия признаков
FEATURES = {
    "sepal length (cm)": "Длина чашелистика, см",
    "sepal width (cm)": "Ширина чашелистика, см",
    "petal length (cm)": "Длина лепестка, см",
    "petal width (cm)": "Ширина лепестка, см",
}


@st.cache_data
def load_data():
    ds = load_iris()
    X = pd.DataFrame(ds.data, columns=ds.feature_names)
    y = pd.Series(ds.target)
    return X, y, list(ds.target_names)


@st.cache_resource
def train(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, model.predict(X_test))
    return model, accuracy


X, y, class_names = load_data()
model, accuracy = train(X, y)

st.metric("Accuracy на тестовой выборке", f"{accuracy:.3f}")

left, right = st.columns(2)

with left:
    st.subheader("Введите размеры цветка")
    values = {}
    for feature, label in FEATURES.items():
        values[feature] = st.slider(
            label, float(X[feature].min()), float(X[feature].max()),
            float(X[feature].mean()),
        )

    proba = model.predict_proba(pd.DataFrame([values]))[0]
    st.success(f"Это, скорее всего, **{class_names[proba.argmax()]}** "
               f"(уверенность {proba.max():.0%})")

with right:
    st.subheader("Где ваш цветок среди остальных")
    plot_df = X.assign(вид=[class_names[i] for i in y])
    fig = px.scatter(
        plot_df, x="petal length (cm)", y="petal width (cm)", color="вид",
        labels=FEATURES, template="plotly_white",
    )
    # отмечаем введённый цветок звёздочкой
    fig.add_scatter(
        x=[values["petal length (cm)"]], y=[values["petal width (cm)"]],
        mode="markers", marker=dict(symbol="star", size=18, color="black"),
        name="Ваш цветок",
    )
    st.plotly_chart(fig)
