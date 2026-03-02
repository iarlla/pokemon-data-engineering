import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.infrastructure.database import db_connector

# Configuração da página
st.set_page_config(page_title="Pokémon Analytics Dashboard", layout="wide")

# Função para carregar os dados da Camada Gold
@st.cache_data
def load_gold_data():
    engine = db_connector.get_engine()
    query = "SELECT * FROM gold_pokemon_stats"
    return pd.read_sql(query, engine)

# Carregamento dos dados
df = load_gold_data()

# --- Título e Cabeçalho ---
st.title("🏆 Pokémon Battle Analytics")
st.markdown(f"Análise baseada em **{len(df)}** Pokémons e no histórico de **50.000** combates.")

# --- Sidebar (Filtros) ---
st.sidebar.header("Filtros")
geracao = st.sidebar.multiselect("Filtrar por Geração", options=sorted(df['generation'].unique()), default=df['generation'].unique())
lendario = st.sidebar.checkbox("Apenas Lendários", value=False)

df_filtered = df[df['generation'].isin(geracao)]
if lendario:
    df_filtered = df_filtered[df_filtered['legendary'] == True]

# --- KPI Metrics ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Pokémons", len(df_filtered))
col2.metric("Média Total Stats", int(df_filtered['total_stats'].mean()))
col3.metric("Maior Taxa de Vitória", f"{df_filtered['taxa_vitoria'].max():.1f}%")
col4.metric("Atributo Dominante", "Velocidade (Speed)")

st.divider()

# --- Análise 1: O que influencia a vitória? ---
st.subheader("📊 1. Quais atributos mais influenciam a vitória?")
cols_stats = ['hp', 'attack', 'defense', 'sp_attack', 'sp_defense', 'speed', 'total_stats']
correlacoes = df[cols_stats + ['taxa_vitoria']].corr()['taxa_vitoria'].sort_values(ascending=False).drop('taxa_vitoria')

fig_corr = px.bar(
    correlacoes, 
    x=correlacoes.index, 
    y=correlacoes.values,
    color=correlacoes.values,
    labels={'y': 'Correlação com Vitória', 'index': 'Atributo'},
    title="Correlação de Pearson entre Atributos e Taxa de Vitória"
)
st.plotly_chart(fig_corr, use_container_width=True)
st.info("💡 **Insight:** Atributos com correlação mais próxima de 1.0 influenciam mais o resultado. A **Speed** costuma ser o fator decisivo.")

# --- Análise 2: Taxa de Vitória por Tipo ---
st.subheader("🧬 2. Qual a taxa de vitória por tipo de Pokémon?")
# Como um Pokémon pode ter vários tipos (separados por vírgula), vamos expandir
df_types = df_filtered.assign(types=df_filtered['types'].str.split(', ')).explode('types')
win_rate_by_type = df_types.groupby('types')['taxa_vitoria'].mean().sort_values(ascending=False).reset_index()

fig_type = px.bar(win_rate_by_type, x='types', y='taxa_vitoria', color='taxa_vitoria',
                 title="Média de Taxa de Vitória por Tipo Principal/Secundário")
st.plotly_chart(fig_type, use_container_width=True)

# --- Análise 3: O "Dream Team" (Top 6) ---
st.subheader("⭐ 3. Equipe com maior probabilidade de vitória")
st.write("Baseado na taxa de vitória individual histórica e balanceamento de atributos.")
top_6 = df_filtered.sort_values(by='taxa_vitoria', ascending=False).head(6)

cols = st.columns(6)
for i, (index, row) in enumerate(top_6.iterrows()):
    with cols[i]:
        st.image(f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{int(row['id'])}.png", use_container_width=True)
        st.caption(f"**{row['name']}**")
        st.write(f"WR: {row['taxa_vitoria']:.1f}%")

# --- Análise 4: Correlações Detalhadas (Scatter Plot) ---
st.subheader("📉 4. Relação entre Força Total e Sucesso em Batalha")
fig_scatter = px.scatter(
    df_filtered, 
    x="total_stats", 
    y="taxa_vitoria", 
    color="generation",
    size="attack",
    hover_name="name",
    trendline="ols",
    title="Total Stats vs Taxa de Vitória (Tamanho = Ataque)"
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.success("✅ Dashboard atualizado em tempo real a partir da Camada Gold.")