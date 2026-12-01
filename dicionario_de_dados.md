# Dicionário de Dados — Tabela Analítica (`tabela_analitica.csv`)

Gerada pela função `preprocessar(orders, items, products, reviews)` do notebook `Pipeline_preprocessamentofinal.ipynb`.

- **Granularidade:** uma linha por item de pedido (base: `olist_order_items_dataset`).
- **Tamanho na base completa:** 112.646 linhas × 28 colunas (~30 MB).
- **Período:** compras de 04/09/2016 a 03/09/2018.
- **Cobertura:** 98.663 pedidos, 3.095 vendedores, 74 categorias (73 originais + `sem_categoria`).
- **Formato do CSV:** números gravados com 4 casas decimais (`float_format="%.4f"`). Ao ler o CSV, `order_purchase_timestamp` volta como texto e precisa de `pd.to_datetime`.
- **Valores ausentes:** as colunas de flag ficam vazias (NaN), e não 0, quando falta a data ou a nota que as originam. Por isso aparecem como `float` (0.0 / 1.0).

| Coluna | Tipo | Origem | Descrição | Tratamento aplicado |
|---|---|---|---|---|
| order_id | texto | items / order_id | Identificador do pedido. Chave usada para unir items, orders e reviews. | Nenhum (chave). Repete quando o pedido tem mais de um item. |
| order_item_id | inteiro | items / order_item_id | Número sequencial do item dentro do pedido (1, 2, 3...). | Nenhum. |
| seller_id | texto | items / seller_id | Identificador do vendedor que despachou o item. | Nenhum (chave usada nas agregações por vendedor). |
| product_id | texto | items / product_id | Identificador do produto. Chave para unir com products. | Nenhum. |
| product_category_name | texto | products / product_category_name | Categoria do produto (em português). | `strip()` + `lower()`; os 610 produtos sem categoria receberam o valor `sem_categoria`. |
| order_status | texto | orders / order_status | Situação do pedido (delivered, shipped, canceled, invoiced, processing, unavailable, approved). | Nenhum; mantido como texto para filtros no painel. |
| order_purchase_timestamp | datetime | orders / order_purchase_timestamp | Data e hora em que o cliente fez a compra. | Convertida de texto para datetime (`errors="coerce"`). |
| price | float | items / price | Preço do item em R$. | Convertido para numérico (`errors="coerce"`); outliers mantidos. |
| atraso_despacho_dias | float | orders / order_delivered_carrier_date − items / shipping_limit_date | Dias entre o prazo-limite que o vendedor tinha para despachar e a entrega real à transportadora. Positivo = despachou atrasado; negativo = adiantado. | Datas de despacho anteriores à compra (166 pedidos) anuladas antes do cálculo. NaN em 1.380 itens sem data de despacho. |
| flag_despacho_atrasado | float (0/1) | atraso_despacho_dias | 1 se o vendedor despachou depois do prazo-limite, 0 caso contrário. | NaN quando `atraso_despacho_dias` é NaN (1.380 itens). |
| review_score | float (1 a 5) | reviews / review_score | Nota dada pelo cliente ao pedido. | Notas fora de 1–5 virariam NaN (nenhuma encontrada); em pedidos com mais de uma avaliação, ficou só a mais recente. NaN em 942 itens sem avaliação. |
| faixa_avaliacao | categoria | review_score | Faixa da nota: `negativa` (1–2), `neutra` (3), `positiva` (4–5). | Discretização com `pd.cut(bins=[0, 2, 3, 5])`. NaN quando não há nota. |
| flag_avaliacao_negativa | float (0/1) | review_score | 1 se a nota é 1 ou 2, 0 caso contrário. | NaN quando não há nota (942 itens). |
| atraso_entrega_dias | float | orders / order_delivered_customer_date − orders / order_estimated_delivery_date | Dias entre a data prevista de entrega e a entrega real ao cliente. Positivo = chegou atrasado. | NaN em 2.452 itens não entregues ou sem data de entrega. |
| flag_entregue_com_atraso | float (0/1) | atraso_entrega_dias | 1 se o pedido chegou ao cliente depois da data prevista, 0 caso contrário. | NaN quando `atraso_entrega_dias` é NaN. |
| tempo_transporte_dias | float | orders / order_delivered_customer_date − orders / order_delivered_carrier_date | Dias que a transportadora levou entre receber o pacote e entregá-lo ao cliente. | Valores negativos (50 itens, entrega antes do despacho) trocados por NaN. NaN total em 2.689 itens. |
| qtd_itens_vendedor | inteiro | items / seller_id, items / order_id | Quantidade de itens que o vendedor tem na tabela. | Agregação `groupby("seller_id").transform("count")`. Calculada sobre o recorte recebido pela função. |
| porte_vendedor | categoria | qtd_itens_vendedor | Porte do vendedor: `pequeno` (até 10 itens), `medio` (11 a 100), `grande` (mais de 100). | Discretização com `pd.cut(bins=[0, 10, 100, inf])`. |
| porte_pequeno | inteiro (0/1) | porte_vendedor | 1 se o vendedor é de porte pequeno. | One-hot encoding (`pd.get_dummies`). |
| porte_medio | inteiro (0/1) | porte_vendedor | 1 se o vendedor é de porte médio. | One-hot encoding (`pd.get_dummies`). |
| porte_grande | inteiro (0/1) | porte_vendedor | 1 se o vendedor é de porte grande. | One-hot encoding (`pd.get_dummies`). |
| flag_pedido_cancelado | inteiro (0/1) | orders / order_status | 1 se o status é `canceled` ou `unavailable`. | Flag binária a partir do texto do status. |
| atraso_despacho_dias_minmax | float (0 a 1) | atraso_despacho_dias | Atraso de despacho reescalado para o intervalo 0–1. | `MinMaxScaler`; NaN preservado. |
| atraso_despacho_dias_zscore | float | atraso_despacho_dias | Atraso de despacho padronizado (média 0, desvio 1). | `StandardScaler`; NaN preservado. |
| atraso_entrega_dias_minmax | float (0 a 1) | atraso_entrega_dias | Atraso de entrega reescalado para 0–1. | `MinMaxScaler`; NaN preservado. |
| atraso_entrega_dias_zscore | float | atraso_entrega_dias | Atraso de entrega padronizado (média 0, desvio 1). | `StandardScaler`; NaN preservado. |
| review_score_minmax | float (0 a 1) | review_score | Nota reescalada para 0–1 (1 → 0; 5 → 1). | `MinMaxScaler`; NaN preservado. |
| review_score_zscore | float | review_score | Nota padronizada (média 0, desvio 1). | `StandardScaler`; NaN preservado. |
