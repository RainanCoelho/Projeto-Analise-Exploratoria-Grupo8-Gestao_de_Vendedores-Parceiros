"""Pergunta 3: Que critérios objetivos a empresa poderia usar para acompanhar ou advertir vendedores?

Esta página permite aplicar os critérios mensais da equipe e simular outros limites.
A escolha dos critérios e a conclusão são da equipe.

Código gerado/adaptado com IA: ver uso_de_ia.md.
"""
import pandas as pd  # [IA] registro 15
import plotly.express as px
import streamlit as st

import conclusoes
from utils import (
    SITUACOES_ACOMPANHAMENTO,
    VERMELHO,
    dados_filtrados,
    fmt_int,
    mostrar_conclusao,
    resumo_mensal_por_vendedor,
)  # [IA] registro 15

st.set_page_config(page_title="Critérios de acompanhamento", page_icon="📋", layout="wide")  # [IA] registro 12

pedidos, texto_periodo = dados_filtrados()  

# [IA] registro 15. Limites mensais configuráveis.
st.sidebar.divider()
st.sidebar.subheader("Critérios mensais")
vol_min = st.sidebar.number_input("Volume mínimo de pedidos medidos", min_value=1, value=30, step=1)
lim_taxa = st.sidebar.slider("Taxa de atraso a partir de", 0, 100, 20, 1, format="%d%%") / 100

st.title("📋 Que critérios objetivos podem acompanhar ou advertir vendedores?")
st.caption(texto_periodo)

# [IA] registro 15. Cada vendedor aparece uma vez nos indicadores, pela maior situação no recorte.
mensal = resumo_mensal_por_vendedor(pedidos, vol_min, lim_taxa)  
mensal["situacao_periodo"] = mensal.groupby("seller_id")["situacao"].transform("max")
vendedores = mensal.drop_duplicates("seller_id")
contagens = vendedores["situacao_periodo"].value_counts()

st.subheader("Vendedores por situação")
regulares, alertas, reincidentes = st.columns(3)
regulares.metric("Regulares", fmt_int(contagens["Regular"]))
alertas.metric("Em alerta", fmt_int(contagens["Alerta"]))
reincidentes.metric("Reincidentes", fmt_int(contagens["Reincidente"]))
st.caption(
    "Cada vendedor conta uma vez, pela situação mais grave que atingiu no período. "
    "Regular indica ausência de alerta e inclui vendedores com volume abaixo do mínimo. "
    "A reincidência começa no segundo mês consecutivo em alerta."
)

if mensal.empty:
    st.warning("Nenhum pedido com identificadores de pedido e vendedor válidos no recorte.")
elif not mensal["volume_minimo_atingido"].any():
    st.info(f"Nenhum vendedor atingiu {vol_min} pedidos com despacho medido em um mês do recorte.")

# [IA] registro 15. A taxa geral usa a soma dos volumes e dos atrasos de cada mês.
st.subheader("Evolução mensal dos atrasos")
if mensal["volume"].sum() == 0:
    st.info("Não há pedidos com despacho medido para calcular a evolução da taxa.")
else:
    evolucao = mensal.groupby("mes")[["volume", "atrasados"]].sum()
    meses = pd.period_range(evolucao.index.min(), evolucao.index.max(), freq="M", name="mes")
    evolucao = evolucao.reindex(meses, fill_value=0)
    evolucao["taxa"] = evolucao["atrasados"] / evolucao["volume"].where(evolucao["volume"].gt(0))
    evolucao = evolucao.reset_index()
    evolucao["mes"] = evolucao["mes"].dt.to_timestamp()

    fig = px.line(
        evolucao, x="mes", y="taxa", markers=True, custom_data=["atrasados", "volume"],
        labels={"mes": "Mês da compra", "taxa": "Taxa de atraso"},
    )
    fig.update_traces(
        line_color=VERMELHO,
        connectgaps=False,
        hovertemplate="%{x|%m/%Y}<br>Taxa de atraso: %{y:.1%}<br>"
                      "%{customdata[0]} atrasos em %{customdata[1]} pedidos medidos<extra></extra>",
    )
    fig.update_xaxes(tickformat="%m/%Y", hoverformat="%m/%Y")
    fig.update_yaxes(tickformat=".0%", rangemode="tozero")
    fig.update_layout(margin=dict(l=0, r=10, t=15, b=0))
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "Taxa calculada sobre todos os pedidos medidos no recorte, inclusive de vendedores "
        "abaixo do volume mínimo. Meses sem medição aparecem como lacunas."
    )

# [IA] registro 15. A tabela mostra os meses sinalizados e o CSV inclui todas as situações.
st.subheader("Vendedores sinalizados")
mensal = mensal.sort_values(
    ["mes", "situacao", "taxa", "volume", "seller_id"], ascending=[False, False, False, False, True]
)
tabela = mensal.assign(
    mes=mensal["mes"].astype(str),
    volume_minimo_atingido=mensal["volume_minimo_atingido"].map({True: "Sim", False: "Não"}),
).rename(columns={
    "mes": "Mês da compra",
    "seller_id": "ID do vendedor",
    "volume": "Pedidos medidos",
    "atrasados": "Pedidos atrasados",
    "taxa": "Taxa de atraso",
    "volume_minimo_atingido": "Volume mínimo atingido",
    "situacao": "Situação no mês",
    "situacao_periodo": "Situação no período",
})
colunas = [
    "Mês da compra", "ID do vendedor", "Situação no mês", "Situação no período",
    "Pedidos medidos", "Pedidos atrasados", "Taxa de atraso",
]
sinalizados = tabela[tabela["Situação no mês"].isin(["Alerta", "Reincidente"])]
if sinalizados.empty:
    st.info("Nenhum vendedor foi sinalizado com os filtros e limites selecionados.")
else:
    st.dataframe(
        sinalizados[colunas], hide_index=True, width="stretch",
        column_config={
            "Pedidos medidos": st.column_config.NumberColumn(format="%d"),
            "Pedidos atrasados": st.column_config.NumberColumn(format="%d"),
            "Taxa de atraso": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
        },
    )

st.download_button(
    "Baixar resultados mensais (CSV)",
    tabela[colunas + ["Volume mínimo atingido"]].to_csv(index=False).encode("utf-8-sig"),
    "acompanhamento_mensal_vendedores.csv",
    "text/csv",
    disabled=tabela.empty,
)

mostrar_conclusao(conclusoes.CONCLUSAO_PERGUNTA_3)
