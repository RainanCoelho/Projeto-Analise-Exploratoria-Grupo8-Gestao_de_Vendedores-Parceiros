"""Pergunta 3: Que critérios objetivos a empresa poderia usar para acompanhar ou advertir vendedores?

Esta página é uma ferramenta de simulação: a equipe ajusta os critérios e vê quantos
vendedores seriam atingidos. A escolha dos critérios e a conclusão são da equipe.

Código gerado/adaptado com IA: ver uso_de_ia.md.
"""
import plotly.express as px
import streamlit as st

import conclusoes
from utils import (AZUL, VERMELHO, dados_filtrados, fmt_int, fmt_pct, mostrar_conclusao,
                   resumo_por_vendedor)  # [IA] registro 1

st.set_page_config(page_title="Critérios de acompanhamento", page_icon="📋", layout="wide")  # [IA] registro 1

pedidos, texto_periodo = dados_filtrados()  # [IA] registro 1

# ---------- Simulador de critérios ----------
st.sidebar.divider()  # [IA] registro 1
st.sidebar.subheader("Simulador de critérios")
st.sidebar.caption("Valores iniciais apenas para exploração. A definição dos critérios é da equipe.")
vol_min = st.sidebar.number_input("Volume mínimo de pedidos medidos", min_value=1, value=30, step=5)

usar_taxa = st.sidebar.checkbox("Critério: taxa de despacho atrasado", value=True)
lim_taxa = st.sidebar.slider("Taxa de atraso a partir de", 0, 100, 20, 1, format="%d%%",
                             disabled=not usar_taxa) / 100

usar_nota = st.sidebar.checkbox("Critério: nota média baixa", value=False)
lim_nota = st.sidebar.slider("Nota média até", 1.0, 5.0, 3.5, 0.1, disabled=not usar_nota)

usar_mediana = st.sidebar.checkbox("Critério: mediana de atraso alta", value=False)
lim_mediana = st.sidebar.slider("Mediana do atraso (dias) a partir de", -10.0, 10.0, 0.0, 0.5,
                                disabled=not usar_mediana)

combinacao = st.sidebar.radio("Vendedor é sinalizado quando atende…", ["Todos os critérios", "Qualquer critério"])

st.title("📋 Que critérios objetivos podem acompanhar ou advertir vendedores?")
st.caption(texto_periodo)

resumo = resumo_por_vendedor(pedidos)
validos = resumo[resumo["volume"] >= vol_min].copy()
total_atrasos = resumo["atrasados"].sum()

# ---------- Aplicação dos critérios ----------
criterios = {}  # [IA] registro 1
if usar_taxa:
    criterios[f"Taxa de atraso ≥ {lim_taxa:.0%}"] = validos["taxa"] >= lim_taxa
if usar_nota:
    criterios[f"Nota média ≤ {lim_nota:.1f}"] = validos["nota_media"] <= lim_nota
if usar_mediana:
    criterios[f"Mediana do atraso ≥ {lim_mediana:g} dia(s)"] = validos["mediana_atraso"] >= lim_mediana

st.subheader("Cobertura dos dados")
c1, c2, c3 = st.columns(3)
c1.metric("Vendedores no filtro", fmt_int(len(resumo)))
c2.metric("Vendedores avaliados (≥ volume mínimo)", fmt_int(len(validos)))
c3.metric("Pedidos atrasados no filtro", fmt_int(total_atrasos))
st.caption("Só vendedores com o volume mínimo de pedidos medidos podem ser sinalizados, "
           "para evitar conclusões a partir de poucos pedidos.")

if validos.empty:
    st.warning(f"Nenhum vendedor com ao menos {vol_min} pedidos medidos. Reduza o volume mínimo.")
    st.stop()

# ---------- Resultado da simulação ----------
st.divider()
st.subheader("1. Quem seria sinalizado com esses critérios")  # [IA] registro 1
if not criterios:
    st.info("Marque ao menos um critério na barra lateral para simular.")
else:
    mascaras = list(criterios.values())
    sinal = mascaras[0]
    for m in mascaras[1:]:
        sinal = (sinal & m) if combinacao == "Todos os critérios" else (sinal | m)
    sinalizados = validos[sinal]
    atrasos_sinal = sinalizados["atrasados"].sum()

    m1, m2, m3 = st.columns(3)
    m1.metric("Vendedores sinalizados", fmt_int(len(sinalizados)),
              help=f"{fmt_pct(len(sinalizados) / len(validos))} dos vendedores avaliados")
    m2.metric("% dos vendedores avaliados", fmt_pct(len(sinalizados) / len(validos)))
    m3.metric("% dos pedidos atrasados do filtro", fmt_pct(atrasos_sinal / total_atrasos) if total_atrasos else "—",
              help="Parcela de todos os pedidos atrasados do filtro que veio dos vendedores sinalizados.")

    col_a, col_b = st.columns(2)
    with col_a:
        por_criterio = [{"Critério": nome, "Vendedores": int(m.sum())} for nome, m in criterios.items()]
        fig = px.bar(por_criterio, x="Vendedores", y="Critério", orientation="h")
        fig.update_traces(marker_color=AZUL)
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(title="Vendedores que atendem a cada critério", height=260,
                          margin=dict(l=0, r=10, t=40, b=0))
        st.plotly_chart(fig, width="stretch")
    with col_b:
        # Concentração: quanto dos atrasos vem dos vendedores com mais atrasos
        ordenado = resumo.sort_values("atrasados", ascending=False).reset_index(drop=True)
        ordenado["vendedores_acumulados"] = ordenado.index + 1
        ordenado["pct_atrasos"] = ordenado["atrasados"].cumsum() / total_atrasos if total_atrasos else 0
        fig2 = px.line(ordenado, x="vendedores_acumulados", y="pct_atrasos")
        fig2.update_traces(line_color=VERMELHO)
        fig2.update_yaxes(tickformat=".0%", range=[0, 1.02])
        fig2.update_layout(title="Concentração dos atrasos", height=260, margin=dict(l=0, r=10, t=40, b=0),
                           xaxis_title="Vendedores (do que mais atrasa ao que menos atrasa)",
                           yaxis_title="% acumulado dos atrasos")
        st.plotly_chart(fig2, width="stretch")

    st.subheader("2. Vendedores sinalizados")
    tabela = sinalizados.rename(columns={
        "seller_id": "ID do vendedor", "volume": "Pedidos medidos", "atrasados": "Pedidos atrasados",
        "taxa": "Taxa de atraso", "mediana_atraso": "Mediana do atraso (dias)",
        "nota_media": "Nota média", "n_avaliados": "Pedidos avaliados",
    })[["ID do vendedor", "Pedidos medidos", "Pedidos atrasados", "Taxa de atraso",
        "Mediana do atraso (dias)", "Nota média", "Pedidos avaliados"]]
    tabela = tabela.sort_values(["Taxa de atraso", "Pedidos medidos"], ascending=False)
    st.dataframe(
        tabela, hide_index=True, width="stretch",
        column_config={
            "Pedidos medidos": st.column_config.NumberColumn(format="%d"),
            "Pedidos atrasados": st.column_config.NumberColumn(format="%d"),
            "Taxa de atraso": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
            "Mediana do atraso (dias)": st.column_config.NumberColumn(format="%.2f"),
            "Nota média": st.column_config.NumberColumn(format="%.2f"),
            "Pedidos avaliados": st.column_config.NumberColumn(format="%d"),
        },
    )
    st.download_button("Baixar vendedores sinalizados (CSV)", tabela.to_csv(index=False).encode("utf-8"),
                       "vendedores_sinalizados.csv", "text/csv")

mostrar_conclusao(conclusoes.CONCLUSAO_PERGUNTA_3)
