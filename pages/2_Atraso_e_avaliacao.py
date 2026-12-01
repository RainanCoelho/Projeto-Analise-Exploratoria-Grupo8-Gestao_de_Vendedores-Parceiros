"""Pergunta 2: Vendedores que atrasam recebem avaliações piores?

Código gerado/adaptado com IA: ver uso_de_ia.md.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import conclusoes
from utils import (AZUL, VERMELHO, dados_filtrados, fmt_int, fmt_num, fmt_pct,
                   mostrar_conclusao, resumo_por_vendedor)  # [IA] registro 12

st.set_page_config(page_title="Atraso e avaliação", page_icon="⭐", layout="wide")  # [IA] registro 12

pedidos, texto_periodo = dados_filtrados()  # [IA] registro 12

st.sidebar.divider()
st.sidebar.subheader("Comparação entre vendedores")
vol_min = st.sidebar.number_input("Volume mínimo de pedidos por vendedor", min_value=1, value=30, step=5,
                                  help="Vendedores com menos pedidos medidos ficam fora dos gráficos por vendedor.")

st.title("⭐ Vendedores que atrasam recebem avaliações piores?")
st.caption(texto_periodo)

# Base: pedidos com despacho medido E com nota
medidos = pedidos[pedidos["flag_despacho_atrasado"].notna()]
avaliados = medidos[medidos["review_score"].notna()].copy()
avaliados["situacao"] = avaliados["flag_despacho_atrasado"].map({0.0: "Despacho no prazo", 1.0: "Despacho atrasado"})

# ---------- Cobertura ----------
st.subheader("Cobertura dos dados")  # [IA] registro 12
c1, c2, c3 = st.columns(3)
c1.metric("Pedidos com despacho medido", fmt_int(len(medidos)))
c2.metric("Desses, com nota de avaliação", fmt_int(len(avaliados)))
c3.metric("Cobertura das notas", fmt_pct(len(avaliados) / len(medidos)) if len(medidos) else "—")

if avaliados.empty or avaliados["situacao"].nunique() < 2:
    st.warning("Poucos dados com os filtros atuais para comparar pedidos no prazo e atrasados.")
    st.stop()

# ---------- Visão 1: pedidos no prazo x atrasados ----------
st.divider()
st.subheader("1. Nota dos pedidos: despacho no prazo × atrasado")  # [IA] registro 12
resumo_grupo = avaliados.groupby("situacao")["review_score"].agg(media="mean", mediana="median", pedidos="size")
cols = st.columns(2)
for col, sit in zip(cols, ["Despacho no prazo", "Despacho atrasado"]):
    r = resumo_grupo.loc[sit]
    col.metric(f"{sit}: nota média", fmt_num(r["media"]),
               help=f"Mediana {fmt_num(r['mediana'], 1)} · {fmt_int(r['pedidos'])} pedidos avaliados")
    col.caption(f"{fmt_int(r['pedidos'])} pedidos avaliados")

dist = (avaliados.groupby("situacao")["review_score"].value_counts(normalize=True)
        .rename("participacao").reset_index())
dist["review_score"] = dist["review_score"].astype(int).astype(str)
fig = px.bar(dist, x="review_score", y="participacao", color="situacao", barmode="group",
             color_discrete_map={"Despacho no prazo": AZUL, "Despacho atrasado": VERMELHO},
             category_orders={"review_score": ["1", "2", "3", "4", "5"]},
             labels={"review_score": "Nota da avaliação", "participacao": "% dos pedidos do grupo",
                     "situacao": ""})
fig.update_yaxes(tickformat=".0%")
fig.update_layout(margin=dict(l=0, r=10, t=30, b=0), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig, width="stretch")
st.caption("Cada grupo soma 100%: mostra como as notas se distribuem entre pedidos despachados no prazo e atrasados.")

# ---------- Visão 2: vendedor a vendedor ----------
st.divider()
st.subheader("2. Vendedor a vendedor: taxa de atraso × nota média")  # [IA] registro 12
resumo = resumo_por_vendedor(pedidos)
validos = resumo[(resumo["volume"] >= vol_min) & resumo["nota_media"].notna()].copy()

if len(validos) < 3:
    st.warning(f"Poucos vendedores com ao menos {vol_min} pedidos medidos e avaliados. Reduza o volume mínimo.")
else:
    st.caption(f"{fmt_int(len(validos))} vendedores com pelo menos {vol_min} pedidos medidos.")
    fig2 = px.scatter(validos, x="taxa", y="nota_media", size="volume", opacity=0.6,
                      custom_data=["seller_id", "volume", "n_avaliados"],
                      labels={"taxa": "Taxa de despacho atrasado", "nota_media": "Nota média"})
    fig2.update_traces(marker_color=AZUL,
                       hovertemplate="Vendedor %{customdata[0]}<br>Taxa de atraso: %{x:.1%}<br>"
                                     "Nota média: %{y:.2f}<br>Pedidos medidos: %{customdata[1]}<br>"
                                     "Pedidos avaliados: %{customdata[2]}<extra></extra>")
    fig2.update_xaxes(tickformat=".0%")
    fig2.update_layout(margin=dict(l=0, r=10, t=30, b=0))
    st.plotly_chart(fig2, width="stretch")

    # Spearman é a correlação de Pearson dos postos médios em caso de empate.
    postos = validos[["taxa", "nota_media"]].dropna().rank(method="average")
    corr = "—"
    if (postos.nunique() > 1).all():
        corr = fmt_num(postos["taxa"].corr(postos["nota_media"], method="pearson"))
    st.metric("Correlação de Spearman (taxa de atraso × nota média)", corr,
              help="Vai de -1 a 1. Negativa: quanto maior a taxa de atraso, menor a nota média. "
                   "Perto de 0: sem relação clara. Correlação não prova causa.")

    # ---------- Visão 3: nota média por faixa de atraso do vendedor ----------
    st.markdown("**Nota média por faixa de taxa de atraso do vendedor**")
    faixas = ["Sem atrasos", "Até 10%", "De 10% a 25%", "Acima de 25%"]
    validos["faixa"] = pd.cut(validos["taxa"], bins=[-1, 0, 0.10, 0.25, 1.0], labels=faixas)
    validos["soma_notas"] = validos["nota_media"] * validos["n_avaliados"]
    por_faixa = validos.groupby("faixa", observed=True).agg(
        vendedores=("seller_id", "size"), soma=("soma_notas", "sum"), n=("n_avaliados", "sum")).reset_index()
    por_faixa["nota_media"] = por_faixa["soma"] / por_faixa["n"]
    fig3 = px.bar(por_faixa, x="faixa", y="nota_media", text=por_faixa["nota_media"].round(2),
                  custom_data=["vendedores", "n"],
                  category_orders={"faixa": faixas},
                  labels={"faixa": "Taxa de atraso do vendedor", "nota_media": "Nota média"})
    fig3.update_traces(marker_color=AZUL, textposition="outside",
                       hovertemplate="%{x}<br>Nota média: %{y:.2f}<br>%{customdata[0]} vendedores · "
                                     "%{customdata[1]} pedidos avaliados<extra></extra>")
    fig3.update_yaxes(range=[1, 5])
    fig3.update_layout(margin=dict(l=0, r=10, t=30, b=0))
    st.plotly_chart(fig3, width="stretch")
    st.caption("A nota média da faixa é ponderada pelo número de pedidos avaliados de cada vendedor. "
               "O eixo começa em 1, a menor nota possível.")

mostrar_conclusao(conclusoes.CONCLUSAO_PERGUNTA_2)
