"""Página inicial do painel (Streamlit multipage: as demais páginas ficam em pages/).

Código gerado/adaptado com IA: ver uso_de_ia.md.
"""
import streamlit as st

from utils import fmt_int, obter_dados  # [IA] registro 13

st.set_page_config(page_title="Vendedores parceiros", page_icon="🤝", layout="wide")  # [IA] registro 12

st.title("🤝 Gestão de vendedores parceiros")
st.write(
    "Painel para apoiar a conversa com os vendedores parceiros. "
    "Use o menu à esquerda para ver uma página por pergunta:"
)
st.markdown(
    """
1. **Quais vendedores mais atrasam o despacho dos pedidos?**
2. **Vendedores que atrasam recebem avaliações piores?**
3. **Que critérios objetivos a empresa poderia usar para acompanhar ou advertir vendedores?**
"""
)

df = obter_dados()  # [IA] registro 13
c1, c2, c3 = st.columns(3)
c1.metric("Vendedores na base", fmt_int(df["seller_id"].nunique()))
c2.metric("Pedidos na base", fmt_int(df["order_id"].nunique()))
c3.metric("Período", f"{df['order_purchase_timestamp'].min():%m/%Y} a {df['order_purchase_timestamp'].max():%m/%Y}")

with st.expander("Como ler os números deste painel"):
    st.markdown(
        """
- **Unidade:** cada contagem é de *pedidos de um vendedor* (um pedido com vários itens do mesmo
  vendedor conta uma vez).
- **Despacho atrasado:** o vendedor despachou depois do prazo combinado.
- **Taxa de atraso** = pedidos com despacho atrasado ÷ pedidos com despacho medido.
- **Volume mínimo:** vendedores com poucos pedidos têm taxas instáveis; por isso as páginas
  permitem definir um volume mínimo para entrar nos rankings.
- **Filtros** (barra lateral): período da compra, categoria do produto e porte do vendedor.
"""
    )