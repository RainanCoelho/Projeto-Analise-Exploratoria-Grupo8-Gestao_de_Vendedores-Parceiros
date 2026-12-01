"""Pergunta 1: Quais vendedores mais atrasam o despacho dos pedidos?

Código gerado/adaptado com IA: ver uso_de_ia.md.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import conclusoes
from utils import (AZUL, VERMELHO, cartoes_cobertura, dados_filtrados, fmt_int, fmt_pct,
                   mostrar_conclusao, resumo_por_vendedor)  # [IA] registro 12

st.set_page_config(page_title="Quem mais atrasa", page_icon="⏱️", layout="wide")  # [IA] registro 12

pedidos, texto_periodo = dados_filtrados()  # [IA] registro 12

st.sidebar.divider()
st.sidebar.subheader("Ranking")
vol_min = st.sidebar.number_input("Volume mínimo de pedidos por vendedor", min_value=1, value=30, step=5,
                                  help="Vendedores com menos pedidos medidos ficam fora dos rankings.")
top_n = st.sidebar.slider("Vendedores nos gráficos", 5, 50, 15)

st.title("⏱️ Quais vendedores mais atrasam o despacho dos pedidos?")
st.caption(texto_periodo)

resumo = resumo_por_vendedor(pedidos)  # [IA] registro 12
validos = resumo[resumo["volume"] >= vol_min]
n_elig = int(pedidos["flag_despacho_atrasado"].notna().sum())
taxa_geral = pedidos["flag_despacho_atrasado"].mean()

st.subheader("Cobertura dos dados")
cartoes_cobertura(pedidos, resumo, vol_min)
taxa_geral_texto = fmt_pct(taxa_geral) if n_elig else "—"  # [IA]
st.caption(f"Taxa geral de despacho atrasado no filtro: **{taxa_geral_texto}** "
           f"({fmt_int(pedidos['flag_despacho_atrasado'].sum())} de {fmt_int(n_elig)} pedidos medidos).")

if validos.empty:
    st.warning(f"Nenhum vendedor com ao menos {vol_min} pedidos medidos. Reduza o volume mínimo.")
    st.stop()

st.divider()
col_a, col_b = st.columns(2)

with col_a:  # [IA] registro 12
    st.subheader("Maiores taxas de atraso")
    topo = validos.sort_values(["taxa", "volume"], ascending=False).head(top_n).sort_values("taxa")
    fig = px.bar(topo, x="taxa", y="id_curto", orientation="h",
                 custom_data=["seller_id", "volume", "atrasados"],
                 labels={"taxa": "Taxa de atraso", "id_curto": "Vendedor"})
    fig.update_traces(marker_color=AZUL,
                      hovertemplate="Vendedor %{customdata[0]}<br>Taxa: %{x:.1%}<br>"
                                    "%{customdata[2]} atrasos em %{customdata[1]} pedidos<extra></extra>")
    fig.add_vline(x=taxa_geral, line_dash="dash", line_color="#888",
                  annotation_text=f"geral {fmt_pct(taxa_geral)}", annotation_position="top")
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(type="category")
    fig.update_layout(height=max(350, 26 * len(topo) + 120), margin=dict(l=0, r=10, t=30, b=0))
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Vendedores com pelo menos {vol_min} pedidos medidos. A linha tracejada é a taxa geral.")

with col_b:  # [IA] registro 12
    st.subheader("Maior quantidade de pedidos atrasados")
    topo = validos.sort_values(["atrasados", "taxa"], ascending=False).head(top_n).sort_values("atrasados")
    fig2 = px.bar(topo, x="atrasados", y="id_curto", orientation="h",
                  custom_data=["seller_id", "volume", "taxa"],
                  labels={"atrasados": "Pedidos atrasados", "id_curto": "Vendedor"})
    fig2.update_traces(marker_color=VERMELHO,
                       hovertemplate="Vendedor %{customdata[0]}<br>Atrasados: %{x}<br>"
                                     "Pedidos medidos: %{customdata[1]}<br>Taxa: %{customdata[2]:.1%}<extra></extra>")
    fig2.update_yaxes(type="category")
    fig2.update_layout(height=max(350, 26 * len(topo) + 120), margin=dict(l=0, r=10, t=30, b=0))
    st.plotly_chart(fig2, width="stretch")
    st.caption("Ordenado pelo número absoluto de pedidos atrasados.")

st.divider()
st.subheader("Tabela por vendedor")  # [IA] registro 12
tabela = validos.rename(columns={
    "seller_id": "ID do vendedor", "volume": "Pedidos medidos", "atrasados": "Pedidos atrasados",
    "taxa": "Taxa de atraso", "mediana_atraso": "Mediana do atraso (dias)",
})[["ID do vendedor", "Pedidos medidos", "Pedidos atrasados", "Taxa de atraso", "Mediana do atraso (dias)"]]
tabela = tabela.sort_values(["Taxa de atraso", "Pedidos medidos"], ascending=False)
st.dataframe(
    tabela, hide_index=True, width="stretch",
    column_config={
        "Pedidos medidos": st.column_config.NumberColumn(format="%d"),
        "Pedidos atrasados": st.column_config.NumberColumn(format="%d"),
        "Taxa de atraso": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
        "Mediana do atraso (dias)": st.column_config.NumberColumn(format="%.2f"),
    },
)
st.caption("Mediana do atraso: valores negativos indicam despacho antes do prazo.")
st.download_button("Baixar tabela (CSV)", tabela.to_csv(index=False).encode("utf-8"),
                   "vendedores_despacho.csv", "text/csv")

mostrar_conclusao(conclusoes.CONCLUSAO_PERGUNTA_1)
