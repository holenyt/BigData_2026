import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px


@st.cache_data
def load_data():
    return pd.read_csv("imdb_movies.csv")

df = load_data()


df["date_x"] = pd.to_datetime(df["date_x"], errors="coerce", format="mixed")
df = df.dropna(subset=["date_x"])
df["year"] = df["date_x"].dt.year.astype(int)
df = df.dropna(subset=["score", "budget_x", "revenue", "year", "status"])
df["profit"] = df["revenue"] - df["budget_x"]
df["names"] = df["names"].astype(str).str.strip().str.lower()


st.set_page_config(page_title="Dashboard", layout="wide")
st.title("Dashboard")


st.sidebar.header("Фильтры")

year_range = st.sidebar.slider(
    "Год",
    int(df["year"].min()),
    int(df["year"].max()),
    (int(df["year"].min()), int(df["year"].max()))
)

score_range = st.sidebar.slider(
    "Рейтинг",
    float(df["score"].min()),
    float(df["score"].max()),
    (float(df["score"].min()), float(df["score"].max()))
)

status_filter = st.sidebar.multiselect(
    "Статус",
    df["status"].unique(),
    df["status"].unique()
)

filtered_df = df[
    (df["year"].between(*year_range)) &
    (df["score"].between(*score_range)) &
    (df["status"].isin(status_filter))
]

if filtered_df.empty:
    st.warning("Нет данных")
    st.stop()


st.subheader("Основная статистика")
col1, col2, col3 = st.columns(3)
col1.metric("Средний рейтинг", filtered_df["score"].mean())
col2.metric("Средний бюджет", filtered_df["budget_x"].mean())
col3.metric("Средняя выручка", filtered_df["revenue"].mean())

st.subheader("Детальная статистика")
st.dataframe(filtered_df.drop(columns=["date_x"]).describe())

st.subheader("Зависимость между бюджетом фильма и его выручкой")
st.plotly_chart(
    px.scatter(
        filtered_df,
        x="budget_x",
        y="revenue",
        color="status",
        hover_data=["names"]
    )
)

st.subheader("Распределение рейтингов")
fig, ax = plt.subplots()
sns.histplot(filtered_df["score"], bins=20, kde=True, ax=ax)
st.pyplot(fig)

st.subheader("Топ прибыльных фильмов")
top_profit = (
    filtered_df
    .groupby("names", as_index=False)
    .agg({"profit": "max"})
    .nlargest(10, "profit")
)
st.plotly_chart(
    px.bar(
        top_profit,
        x="names",
        y="profit"
    )
)

st.subheader("Аномалии")
anomalies = filtered_df[
    (filtered_df["profit"] < 0) &
    (filtered_df["score"] > 80)
]
st.write("Фильмы с высоким рейтингом, но убытком:")
st.dataframe(
    anomalies[["names", "year", "score", "budget_x", "revenue", "profit"]].head(10)
)