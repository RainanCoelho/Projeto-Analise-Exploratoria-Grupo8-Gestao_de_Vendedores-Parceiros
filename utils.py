"""Funções compartilhadas pelas páginas do painel.

Todo o código deste arquivo foi gerado/adaptado com IA: ver uso_de_ia.md.
"""
import io
from pathlib import Path

import pandas as pd
import streamlit as st

# [IA] registro 12
CSV_PADRAO = Path(__file__).parent / "tabela_analitica.csv"

COLUNAS = [
    "order_id", "seller_id", "product_category_name", "order_purchase_timestamp",
    "atraso_despacho_dias", "flag_despacho_atrasado", "review_score", "porte_vendedor",
]

AZUL = "#3b6ea5"
VERMELHO = "#c0504d"


# ---------- Formatação ----------
def fmt_int(n) -> str:  # [IA] registro 12
    return f"{int(n):,}".replace(",", ".")


def fmt_pct(x, casas: int = 1) -> str:  # [IA] registro 12
    return f"{x * 100:.{casas}f}%".replace(".", ",")


def fmt_num(x, casas: int = 2) -> str:  # [IA] registro 12
    return f"{x:.{casas}f}".replace(".", ",")


# ---------- Dados ----------
@st.cache_data(show_spinner="Carregando dados…")
def carregar_dados(fonte) -> pd.DataFrame:  # [IA] registro 13
    """Lê uma tabela analítica. `fonte` é o caminho do CSV do repositório ou os bytes de um upload.
    Cada linha = item de pedido. Levanta ValueError se faltarem colunas ou datas válidas."""
    abrir = (lambda: io.BytesIO(fonte)) if isinstance(fonte, bytes) else (lambda: fonte)

    cabecalho = pd.read_csv(abrir(), nrows=0).columns
    faltando = [c for c in COLUNAS if c not in cabecalho]
    if faltando:
        raise ValueError("Colunas ausentes no CSV: " + ", ".join(faltando))

    df = pd.read_csv(abrir(), usecols=COLUNAS, dtype={"order_id": str, "seller_id": str})  # [IA] registro 15
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df = df.dropna(subset=["order_purchase_timestamp"])  # sem data de compra não entra em nenhum filtro
    if df.empty:
        raise ValueError("Nenhuma linha com data de compra válida em `order_purchase_timestamp`.")
    for col in ["atraso_despacho_dias", "flag_despacho_atrasado", "review_score"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def obter_dados() -> pd.DataFrame:  # [IA] registro 13
    """Escolhe a base: CSV enviado pelo usuário (guardado na sessão, vale para todas as páginas)
    ou, se não houver upload, o CSV do repositório."""
    st.sidebar.subheader("Dados")
    versao_envio = st.session_state.get("csv_widget_versao", 0)  # [IA] registro 15
    envio = st.sidebar.file_uploader(
        "Testar com outro CSV", type="csv", key=f"csv_envio_{versao_envio}",  # [IA] registro 15
        help="Precisa ter a mesma estrutura da tabela analítica final (saída do pipeline), "
             f"com as colunas: {', '.join(COLUNAS)}.")

    # [IA] registro 15. Um arquivo reenviado com o mesmo nome pode ter conteúdo diferente.
    if envio is not None:
        conteudo = envio.getvalue()
        atual = (st.session_state.get("csv_nome"), st.session_state.get("csv_bytes"))
        if (envio.name, conteudo) != atual:
            try:
                carregar_dados(conteudo)  # valida antes de adotar
                st.session_state["csv_bytes"] = conteudo
                st.session_state["csv_nome"] = envio.name
            except ValueError as erro:
                st.sidebar.error(f"CSV não aceito. {erro}")

    if "csv_bytes" in st.session_state:
        st.sidebar.success(f"Usando: {st.session_state['csv_nome']}")
        if st.sidebar.button("Voltar ao CSV padrão"):
            del st.session_state["csv_bytes"], st.session_state["csv_nome"]
            st.session_state["csv_widget_versao"] = versao_envio + 1  # [IA] registro 15. Limpa o upload ao recriar o campo.
            st.rerun()
        return carregar_dados(st.session_state["csv_bytes"])

    if not CSV_PADRAO.exists():
        st.error("Arquivo `tabela_analitica.csv` não encontrado. Envie um CSV na barra lateral.")
        st.stop()
    st.sidebar.caption("Usando: tabela_analitica.csv (repositório)")
    return carregar_dados(CSV_PADRAO)


def consolidar_pedidos(itens: pd.DataFrame) -> pd.DataFrame: 
    """Consolida os itens filtrados em uma linha por par pedido-vendedor.

    Um item atrasado basta para marcar o pedido como atrasado. Sem flags 0 ou 1,
    a flag e os dias de atraso ficam nulos. O desvio em dias é o maior entre os
    itens medidos. A nota do pedido é a primeira avaliação válida de 1 a 5.
    """
    chaves = ["order_id", "seller_id"]
    validos = itens.dropna(subset=[*chaves, "order_purchase_timestamp"])
    flags = validos["flag_despacho_atrasado"]
    flags = flags.where(flags.isin([0, 1]))
    notas = validos["review_score"]

    return (
        validos.assign(
            flag_despacho_atrasado=flags,
            atraso_despacho_dias=validos["atraso_despacho_dias"].where(flags.notna()),
            review_score=notas.where(notas.between(1, 5)),
        )
        .groupby(chaves, as_index=False, sort=False)
        .agg(
            order_purchase_timestamp=("order_purchase_timestamp", "min"),
            flag_despacho_atrasado=("flag_despacho_atrasado", "max"),
            atraso_despacho_dias=("atraso_despacho_dias", "max"),
            review_score=("review_score", "first"),
        )
    )


def dados_filtrados() -> tuple[pd.DataFrame, str]: 
    """Aplica os filtros aos itens e devolve os pedidos consolidados e o período."""
    df = obter_dados()  # [IA] registro 13
    st.sidebar.divider()
    st.sidebar.title("Filtros")  # [IA] registro 12

    # Filtro 1: período da compra
    dmin = df["order_purchase_timestamp"].min().date()
    dmax = df["order_purchase_timestamp"].max().date()
    periodo = st.sidebar.date_input("Período da compra", value=(dmin, dmax),
                                    min_value=dmin, max_value=dmax)
    ini, fim = periodo if isinstance(periodo, tuple) and len(periodo) == 2 else (dmin, dmax)

    # Filtro 2: categoria do produto (vazio = todas)
    categorias = sorted(df["product_category_name"].dropna().unique())
    sel_cat = st.sidebar.multiselect("Categoria do produto", categorias,
                                     placeholder="Todas as categorias")

    # Filtro 3: porte do vendedor
    portes = [p for p in ["pequeno", "medio", "grande"] if p in df["porte_vendedor"].unique()]
    sel_porte = st.sidebar.multiselect("Porte do vendedor", portes, default=portes)

    mask = df["order_purchase_timestamp"].dt.date.between(ini, fim)
    if sel_cat:
        mask &= df["product_category_name"].isin(sel_cat)
    mask &= df["porte_vendedor"].isin(sel_porte)  # lista vazia => nenhum item
    pedidos = consolidar_pedidos(df.loc[mask]) 

    texto_periodo = f"compras de {ini.strftime('%d/%m/%Y')} a {fim.strftime('%d/%m/%Y')}"
    if pedidos.empty:
        st.warning("Nenhum pedido com os filtros selecionados.")
        st.stop()
    return pedidos, texto_periodo


def resumo_por_vendedor(pedidos: pd.DataFrame) -> pd.DataFrame:  # [IA] registro 12
    """Uma linha por vendedor, só com pedidos ELEGÍVEIS (despacho com informação).

    volume          = pedidos elegíveis (denominador da taxa)
    atrasados       = pedidos com despacho atrasado (numerador)
    taxa            = atrasados / volume
    mediana_atraso  = mediana de atraso_despacho_dias (negativo = despachou antes do prazo)
    nota_media      = média de review_score dos pedidos avaliados
    n_avaliados     = pedidos elegíveis que têm nota
    """
    elegiveis = pedidos[pedidos["flag_despacho_atrasado"].notna()]
    r = elegiveis.groupby("seller_id").agg(
        volume=("flag_despacho_atrasado", "size"),
        atrasados=("flag_despacho_atrasado", "sum"),
        mediana_atraso=("atraso_despacho_dias", "median"),
        nota_media=("review_score", "mean"),
        n_avaliados=("review_score", "count"),
    ).reset_index()
    r["taxa"] = r["atrasados"] / r["volume"]
    r["id_curto"] = r["seller_id"].str[:8]
    return r


# [IA] registro 15. A ordem define a situação mais grave atingida por um vendedor no período.
SITUACOES_ACOMPANHAMENTO = ("Regular", "Alerta", "Reincidente")


def resumo_mensal_por_vendedor(
    pedidos: pd.DataFrame, vol_min: int, lim_taxa: float
) -> pd.DataFrame:  # [IA] registro 15
    """Calcula os indicadores por vendedor e mês a partir dos pedidos consolidados."""
    mensal = ( 
        pedidos.assign(mes=pedidos["order_purchase_timestamp"].dt.to_period("M"))
        .groupby(["seller_id", "mes"], as_index=False, sort=True)
        .agg(
            volume=("flag_despacho_atrasado", "count"),
            atrasados=("flag_despacho_atrasado", "sum"),
        )
    )
    mensal["atrasados"] = mensal["atrasados"].astype(int)
    mensal["taxa"] = mensal["atrasados"] / mensal["volume"].where(mensal["volume"].gt(0))
    mensal["volume_minimo_atingido"] = mensal["volume"].ge(vol_min)
    em_alerta = mensal["volume_minimo_atingido"] & mensal["taxa"].ge(lim_taxa)

    mes_anterior = mensal.groupby("seller_id")["mes"].shift()
    alerta_anterior = em_alerta.groupby(mensal["seller_id"]).shift(fill_value=False)
    reincidente = em_alerta & alerta_anterior & mensal["mes"].eq(mes_anterior + 1)

    mensal["situacao"] = "Regular"
    mensal.loc[em_alerta, "situacao"] = "Alerta"
    mensal.loc[reincidente, "situacao"] = "Reincidente"
    mensal["situacao"] = pd.Categorical(
        mensal["situacao"], categories=SITUACOES_ACOMPANHAMENTO, ordered=True
    )
    return mensal


def cartoes_cobertura(pedidos: pd.DataFrame, resumo: pd.DataFrame, vol_min: int) -> None:  # [IA] registro 12
    """Cartões com cobertura dos dados e denominadores da análise de despacho."""
    n_total = len(pedidos)
    n_elig = int(pedidos["flag_despacho_atrasado"].notna().sum())
    n_vend = pedidos["seller_id"].nunique()
    validos = resumo[resumo["volume"] >= vol_min]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Pedidos de vendedores no filtro", fmt_int(n_total))
    c2.metric("Pedidos com despacho medido", fmt_int(n_elig),
              help="Denominador das taxas. Pedidos sem data de despacho (ex.: cancelados ou "
                   "ainda não despachados) ficam de fora.")
    c3.metric("Cobertura do despacho", fmt_pct(n_elig / n_total))
    c4.metric("Vendedores ≥ volume mínimo", f"{fmt_int(len(validos))} de {fmt_int(n_vend)}")
    c5.metric("Pedidos medidos nesses vendedores",
              fmt_pct(validos["volume"].sum() / n_elig) if n_elig else "—")


def mostrar_conclusao(texto: str) -> None:  # [IA] registro 12
    """Mostra a conclusão escrita pela EQUIPE (conclusoes.py). A IA não escreve conclusões."""
    st.divider()
    st.subheader("Conclusão")
    if texto and texto.strip():
        st.success(texto)
    else:
        st.info("Conclusão ainda não escrita pela equipe (arquivo `conclusoes.py`).")
