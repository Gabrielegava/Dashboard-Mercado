import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Produtos mais vendidos por dia", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("mercado.csv", sep=";", encoding="latin1")

    # Ajuste numéricos
    df["QUANTIDADE"] = (
        df["QUANTIDADE"].astype(str)
        .str.replace(",", ".", regex=False)
        .str.extract(r'([0-9.]+)', expand=False)
        .astype(float)
    )

    df["VENDA_TOTAL"] = (
        df["VENDA_TOTAL"].astype(str)
        .str.replace(",", ".", regex=False)
        .str.extract(r'([0-9.]+)', expand=False)
        .astype(float)
    )

    df["DATA"] = pd.to_datetime(df["DATA"], errors="coerce", dayfirst=True)

    return df

df = load_data()

st.title("🏆 Produtos Mais Vendidos por Dia")

dia_produto = df.groupby(["DATA", "NOME_PRODUTO"])["QUANTIDADE"].sum().reset_index()

mais_vendidos = dia_produto.loc[
    dia_produto.groupby("DATA")["QUANTIDADE"].idxmax()
].sort_values("DATA")

mais_vendidos["LABEL"] = (
    mais_vendidos["DATA"].dt.strftime("%d/%m/%Y") +
    " – " +
    mais_vendidos["NOME_PRODUTO"]
)

st.sidebar.header("📅 Filtro por Data")

data_min = mais_vendidos["DATA"].min().date()
data_max = mais_vendidos["DATA"].max().date()

intervalo = st.sidebar.date_input(
    "Selecione o intervalo:",
    [data_min, data_max]
)

if len(intervalo) == 2:
    dt_ini, dt_fim = intervalo
    df_filtrado = mais_vendidos[
        (mais_vendidos["DATA"].dt.date >= dt_ini) &
        (mais_vendidos["DATA"].dt.date <= dt_fim)
    ]
else:
    df_filtrado = mais_vendidos.copy()

st.subheader("📋 Produtos mais vendidos nos dias selecionados")
st.dataframe(df_filtrado[["DATA", "NOME_PRODUTO", "QUANTIDADE"]])

st.subheader("📊 Produto mais vendido por dia (com nome no eixo)")

if len(df_filtrado) > 0:
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(df_filtrado["LABEL"], df_filtrado["QUANTIDADE"])
    ax.set_title("Produto mais vendido por dia")
    ax.set_ylabel("Quantidade")
    ax.set_xticklabels(df_filtrado["LABEL"], rotation=45, ha="right")

    st.pyplot(fig)
else:
    st.warning("Nenhum dia dentro do intervalo selecionado.")
