import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Frota de Veículos — BH, Betim e Contagem",
    layout="wide",
)

FONTE_DADOS = "https://basedosdados.org/"
CIDADES_ALVO = ["Belo Horizonte", "Betim", "Contagem"]


@st.cache_data
def carregar_e_tratar_dados(caminho_csv: str = "numero_veiculos.csv") -> pd.DataFrame:
    if caminho_csv.lower().endswith(".xlsx"):
        df = pd.read_excel(caminho_csv, engine="openpyxl")
    else:
        df = pd.read_csv(caminho_csv)

    # Normaliza nomes de colunas caso haja espaços extras
    df.columns = [col.strip() for col in df.columns]

    # Filtra apenas as três cidades e dezembro de 2025 (ano = 2025, mes = 12)
    df_filtrado = df[
        df["id_municipio_nome"].isin(CIDADES_ALVO)
        & (df["ano"] == 2025)
        & (df["mes"] == 12)
    ][["id_municipio_nome", "tipo_veiculo", "quantidade"]].copy()

    # Garante uma linha por cidade e tipo de veículo
    df_tratado = (
        df_filtrado.groupby(["id_municipio_nome", "tipo_veiculo"], as_index=False)[
            "quantidade"
        ].sum()
    )

    # Remove quantidades iguais a zero para melhorar a legibilidade dos gráficos de pizza
    df_tratado = df_tratado[df_tratado["quantidade"] > 0].sort_values(
        by=["id_municipio_nome", "quantidade"], ascending=[True, False]
    ).reset_index(drop=True)

    return df_tratado


df_dados = carregar_e_tratar_dados("numero_veiculos.csv")

# Título principal do painel
st.title("Painel da Frota de Veículos — Dezembro de 2025")
st.caption(f"Fonte dos dados: {FONTE_DADOS}")

# Barra lateral para alternar entre Tabela e Gráficos
opcao_visualizacao = st.sidebar.radio(
    "Selecione a visualização:",
    options=["Tabela", "Gráficos"],
)

if opcao_visualizacao == "Tabela":
    st.header("Tabela de Dados Tratados (Belo Horizonte, Betim e Contagem)")
    st.dataframe(df_dados, use_container_width=True, hide_index=True)

elif opcao_visualizacao == "Gráficos":
    st.header("Distribuição por Tipo de Veículo (Gráficos de Pizza)")

    colunas = st.columns(3)
    for idx, cidade in enumerate(CIDADES_ALVO):
        df_cidade = df_dados[df_dados["id_municipio_nome"] == cidade]
        fig = px.pie(
            df_cidade,
            names="tipo_veiculo",
            values="quantidade",
            title=f"{cidade} (Dez/2025)",
        )
        with colunas[idx]:
            st.plotly_chart(fig, use_container_width=True)
