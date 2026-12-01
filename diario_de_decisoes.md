# Diário de Decisões — Frente 1

## 1. olist_products_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Correção de tipos | As colunas "product_name_lenght", "product_description_lenght" e "product_photos_qty" estavam marcando como float. | Altera o tipo dos dados das colunas para inteiro (Int64). | Faz mais sentido elas serem lidas do tipo inteiro. | 3 colunas mudaram de tipo, nenhuma linha removida. |
| 2 | Padronização de nomes | Nomes da coluna "product_category_name" sem padrão. | Padronizar os nomes da coluna "product_category_name" (strip e lower). | Para que não haja erro na leitura dos nomes. | Nenhuma linha removida. |
| 3 | Valores impossíveis | 4 valores exatamente iguais a 0 na coluna "product_weight_g". | Os 4 valores foram substituidos como valores nulos, mas não excluídos. | A exclusão dos mesmos iria fazer uma intervenção mínima no sistema. | 4 valores anulados (Antes: 4, Depois: 0). |
| 4 | Outliers | Com base nos parâmetros IQR: 4.551 produtos acima de 4.300 g, 1.380 acima de 68 cm de comprimento, 1.892 acima de 40,5 cm de altura e 912 acima de 52,5 cm de largura. | Os outliers foram mantidos. | Eles podem ser facilmente aceitos levando em conta a diferença de produtos cadastrados, então uma exclusão de dados outliers não seria a melhor opção. | Nenhuma linha removida. |

## 2. olist_order_items_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Correção de tipos | O pandas reconhece a tabela "shipping_limit_date" como "Object". | Mudar o tipo dos valores de Object para Date. | O correto seria uma leitura da mesma como "Date". | 1 coluna mudou de tipo, nenhuma linha removida. |
| 2 | Tratamento de valores | Na tabela existe valores que estão datados após o valor máximo de 2018. | Esses determinados valores foram retirados do sistema. | No site da Kaggle, foi dito que os dados foram retirados entre os períodos de 2016 a 2018. | 4 linhas removidas. |
| 3 | Outliers | Valores acima dos limites superiores e inferiores das colunas "price" e "freight_value". | Foi decidido que os valores de outlier seriam mantidos no sistema. | A correlação dos valores está entre 0.4, ou seja, é moderada, e há uma relação entre valor alto no frete e valor alto no preço. Uma exclusão dos valores faria com que houvesse uma distorção na análise, já que em muitos casos um preço alto possui um frete alto. | Nenhuma linha removida. |
| 4 | Verificação de IDs | Os IDs se repetem: 13.984 em "order_id", 79.699 em "product_id" e 109.555 em "seller_id". | Todas as linhas foram mantidas. | Os IDs se repetem, mas isso é normal nessa tabela, já que cada linha é um item do pedido. Um pedido pode ter vários itens, o mesmo produto pode ser vendido várias vezes e um vendedor faz várias vendas. | Nenhuma linha removida. |

## 3. olist_orders_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Correção de tipos | As colunas que possuem dados de datas estão sendo lidas como "Object". | Alteração do tipo de cada uma para "date-time". | O correto seria uma leitura das mesmas para "date-time". | 5 colunas mudaram de tipo, nenhuma linha removida. |
| 2 | Tratamento de inconsistências | Foram encontrados 166 pedidos com a data de despacho anterior a data da compra. | A data de despacho acabou que foi anulada, mas os pedidos foram mantidos na tabela. | É algo impossível de acontecer, há uma distorção na análise, e faz com que o vendedor pareça adiantado. As demais informações são importantes para a tabela. | 166 datas de despacho anuladas (Antes: 166, Depois: 0). |

## 4. olist_order_reviews_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Correção de tipos | As colunas "review_creation_date" e "review_answer_timestamp" estavam como "Object". | Alteração do tipo para "date-time". | O correto seria uma leitura das mesmas como data. | 2 colunas mudaram de tipo, nenhuma linha removida. |
| 2 | Verificação de valores | Os valores registrados como nulo foram apenas nas colunas atreladas a comentários. | Os valores nulos foram mantidos. | Comentário é algo que normalmente não é considerado obrigatório, então os valores nulos na coluna não são tão perigosos e errados assim. | Nenhuma linha removida. |

---

# Diário de Decisões — Frente 2

## 1. olist_products_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Feature Engineering | As medidas estavam separadas e não havia marcador de cadastro completo nem de produto pesado. | Foram criadas as colunas volume_cm3, densidade_g_cm3, flag_cadastro_completo e flag_produto_pesado. | Volume, peso e checagem de cadastro ajudam a ver se produtos grandes, pesados ou mal cadastrados causam atrasos e notas ruins. | 4 colunas criadas, nenhuma linha removida. |
| 2 | Codificação de dados categóricos | A coluna product_category_name tinha mais de 70 categorias e 610 valores nulos. | As 5 maiores categorias foram mantidas, o restante foi agrupado em outras, os nulos em sem_categoria e tudo foi convertido em colunas de 0 e 1. | Transformar todas as categorias em colunas criaria dezenas de colunas quase zeradas. Agrupar em outras e sem_categoria resolve isso. | 8 colunas criadas, nenhuma linha removida. |
| 3 | Normalização e padronização | As colunas de peso, volume, densidade, fotos e tamanho da descrição estavam em escalas diferentes. | Foi aplicado MinMax e Z-score nas 5 colunas, mantendo as originais. | Escalas iguais permitem comparar peso, fotos e descrição. As originais ficam na tabela por serem mais fáceis de ler. | 10 colunas criadas, nulos preservados e nenhuma linha removida. |
| 4 | Seleção de atributos | A coluna cat_sem_categoria repetia ao contrário a flag_cadastro_completo (correlação -1,00). | A coluna cat_sem_categoria foi removida. | A coluna cat_sem_categoria mostrava o oposto de flag_cadastro_completo, repetindo a mesma informação na tabela. | 1 coluna removida (de 31 para 30), nenhuma linha removida. |

## 2. olist_order_items_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Feature Engineering | Preço e frete isolados não mostravam o peso do frete nem o volume e preço médio por vendedor. | Foram criadas as colunas valor_total_item, proporcao_frete_preco, qtd_itens_vendedor, ticket_medio_vendedor e flag_multiplos_itens. | Olhar preço e frete separados não mostra o peso do frete nem o porte do vendedor. Essas colunas tornam a comparação mais justa. | 5 colunas criadas, nenhuma linha removida. |
| 2 | Codificação de dados categóricos | A tabela não tinha coluna categórica para classificar o porte de cada vendedor. | Os vendedores foram divididos em pequeno, médio e grande porte em porte_vendedor e convertidos em colunas de 0 e 1, mantendo os IDs intactos. | Classificar por porte ajuda a ver se atrasos e notas baixas acontecem mais em lojas pequenas ou grandes, sem mexer nos IDs. | 4 colunas criadas, nenhuma linha removida. |
| 3 | Normalização e padronização | As colunas price, freight_value, valor_total_item, proporcao_frete_preco e qtd_itens_vendedor estavam em escalas diferentes. | Foi aplicado MinMax e Z-score nas 5 colunas, mantendo as originais. | Preço, proporção e quantidade têm escalas bem diferentes. Padronizar facilita comparações e destaca extremos, mantendo os valores originais. | 10 colunas criadas, nenhuma linha removida. |
| 4 | Seleção de atributos | A coluna valor_total_item apresentou correlação 1,00 com price. | Foram removidas as colunas valor_total_item, valor_total_item_minmax e valor_total_item_zscore. | Como valor_total_item tinha correlação 1,00 com price, remover ele e suas escalas evita redundância mantendo preço e frete separados. | 3 colunas removidas (de 26 para 23), nenhuma linha removida. |

## 3. olist_orders_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Feature Engineering | As datas isoladas não mostravam o tempo de cada etapa e havia datas invertidas gerando tempos negativos. | Foram criadas 4 colunas de tempo (aprovação, despacho, transporte e atraso) e 2 flags, trocando tempos negativos de despacho e transporte por NaN. | Separar as etapas evita culpar o vendedor por atraso do banco ou da transportadora, e anular tempos negativos evita distorcer a média. | 6 colunas criadas, nulos preservados e nenhuma linha removida. |
| 2 | Codificação de dados categóricos | A coluna order_status estava em texto (8 categorias). | Foram criadas flag_pedido_entregue, flag_pedido_cancelado e colunas de 0 e 1 para cada status, mantendo order_status e os IDs. | Valores de 0 e 1 facilitam contas e cruzamentos. Os IDs e o order_status original ficam para juntar tabelas e aplicar filtros. | 10 colunas criadas, nenhuma linha removida. |
| 3 | Normalização e padronização | As 4 colunas de tempo e atraso estavam em medidas diferentes (horas e dias). | Foi aplicado MinMax e Z-score nas 4 colunas, mantendo as originais. | Como há colunas em horas e em dias, padronizar permite comparar etapas e achar casos extremos, mantendo os originais para leitura. | 8 colunas criadas, valores válidos preservados e nenhuma linha removida. |
| 4 | Seleção de atributos | 6 colunas de status tinham variância baixa (<= 0,01) e status_delivered repetia flag_pedido_entregue. | Foram removidas as 6 colunas de status raros e status_delivered. | Os 6 status raros quase nunca aparecem e status_delivered repetia flag_pedido_entregue. Removê-los deixou a tabela mais enxuta. | 7 colunas removidas (de 32 para 25), nenhuma linha removida. |

## 4. olist_order_reviews_dataset

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
| 1 | Feature Engineering | As notas de 1 a 5 e os textos de comentário precisavam virar indicadores simples. | Foram criadas faixa_avaliacao (negativa, neutra e positiva), flag_avaliacao_negativa e flag_tem_comentario. | Agrupar notas em faixas e marcar notas baixas ou comentários ajuda a ver se atrasos geram mais reclamações. | 3 colunas criadas, nenhuma linha removida. |
| 2 | Codificação de dados categóricos | A coluna faixa_avaliacao estava em texto. | As 3 faixas foram convertidas em colunas de 0 e 1, mantendo faixa_avaliacao e os IDs. | Colunas de 0 e 1 facilitam contas e gráficos. A faixa original e os IDs continuam na tabela para filtros e cruzamentos. | 3 colunas criadas, nenhuma linha removida. |
| 3 | Normalização e padronização | A coluna review_score (1 a 5) estava em escala diferente das métricas das outras tabelas. | Foi aplicado MinMax e Z-score em review_score, mantendo a nota original. | Escalonar a nota deixa ela compatível com métricas de tempo e valor das outras tabelas, mantendo a nota de 1 a 5 para leitura. | 2 colunas criadas, nenhuma linha removida. |
| 4 | Seleção de atributos | A coluna avaliacao_negativa repetia flag_avaliacao_negativa (correlação 1,00) e havia duas colunas de texto longo. | Foram removidas avaliacao_negativa, review_comment_title e review_comment_message. | A coluna avaliacao_negativa repetia flag_avaliacao_negativa, e os textos longos só deixariam a tabela pesada após criar a flag de comentário. | 3 colunas removidas (de 15 para 12), nenhuma linha removida. |


---

# Diário de Decisões — Frente 3 (Pipeline de pré-processamento)

Decisões tomadas ao reunir o tratamento das Frentes 1 e 2 na função `preprocessar(orders, items, products, reviews)`. Os números de impacto são da execução sobre a base completa (112.650 itens brutos → 112.646 linhas finais).

| Nº | Etapa | Problema encontrado | Decisão tomada | Justificativa | Impacto nos dados |
|----|-------|---------------------|----------------|---------------|-------------------|
|  1 | Estrutura do pipeline | O tratamento estava espalhado em 4 notebooks separados (um por dataset), com células executadas manualmente. | O tratamento foi dividido em funções (`limpar_orders`, `limpar_items`, `limpar_products`, `limpar_reviews`, `unir_tabelas`, `criar_features`, `codificar_e_escalonar`) chamadas em sequência por `preprocessar(...)`. | _(escrever)_ | Uma única chamada gera a tabela final a partir dos 4 CSVs brutos.  |
|  2 | Carga dos dados | Na apresentação os CSVs da amostra serão enviados para outra pasta, e não lidos do GitHub. | A função `carregar_brutos(base)` recebe o caminho como parâmetro (URL do repositório ou `/content` no Colab). | _(escrever)_ | Nenhuma alteração nos dados.  |
|  3 | Duplicatas | Uma amostra recortada pode trazer linhas repetidas, mesmo sem duplicatas na base completa. | `drop_duplicates` em todas as tabelas (por `order_id` em orders e por `product_id` em products). | _(escrever)_ | Base completa: 0 linhas removidas.  |
|  4 | Conversão de tipos | Datas e valores numéricos chegam como texto e um valor malformado quebraria a execução ao vivo. | `pd.to_datetime` e `pd.to_numeric` com `errors="coerce"`, transformando valores inválidos em NaT/NaN. | _(escrever)_ | Base completa: nenhum valor novo virou NaT/NaN além dos nulos que já existiam.  |
|  5 | Inconsistências (reaplicada da Frente 1) | 166 pedidos com data de despacho anterior à data da compra. | A data de despacho é anulada dentro de `limpar_orders`, mantendo o pedido. | _(escrever)_ | 166 datas de despacho anuladas, nenhuma linha removida.  |
|  6 | Datas fora do período (reaplicada da Frente 1) | Itens com `shipping_limit_date` posterior a 2018. | Filtro `shipping_limit_date.dt.year <= 2018` em `limpar_items`. | _(escrever)_ | 4 linhas removidas (0,004% dos itens).  |
|  7 | Valores ausentes (categoria) | 610 produtos sem `product_category_name`. | Os nulos receberam o valor `sem_categoria`, depois do `strip()` e `lower()`. | _(escrever)_ | 610 produtos rotulados como `sem_categoria`; nenhuma linha removida.  |
|  8 | Avaliações duplicadas por pedido | 551 avaliações a mais para pedidos que já tinham avaliação (o mesmo `order_id` com mais de uma review). | Mantida apenas a avaliação mais recente de cada pedido (ordenação por `review_answer_timestamp`, `keep="last"`). | _(escrever)_ | 99.224 → 98.673 avaliações (551 descartadas).  |
|  9 | Valores inválidos (nota) | Uma amostra poderia trazer notas fora da escala de 1 a 5. | Notas fora de 1–5 viram NaN. | _(escrever)_ | Base completa: 0 notas anuladas.  |
|  10 | Merge das tabelas | Era preciso escolher a tabela base e o tipo de junção para unir os 4 datasets. | `order_items` como base (uma linha por item) e `left join` com orders, products e reviews. | _(escrever)_ | 112.646 linhas antes e depois do merge; 942 itens ficaram sem nota (NaN mantido).  |
|  11 | Seleção de colunas na limpeza | Products tinha 9 colunas, mas as perguntas do briefing não usam medidas nem fotos do produto. | `limpar_products` devolve apenas `product_id` e `product_category_name`; reviews devolve apenas `order_id` e `review_score`. | _(escrever)_ | Colunas de dimensões, fotos e comentários não entram na tabela final.  |
|  12 | Feature engineering (atraso de despacho) | Era preciso medir o atraso do vendedor sem misturar com o tempo da transportadora. | `atraso_despacho_dias` = data de entrega à transportadora − `shipping_limit_date` (prazo do item). | _(escrever)_ | 1 coluna criada; 1.380 itens com NaN (sem data de despacho).  |
|  13 | Tempos negativos | 50 itens com entrega ao cliente anterior à entrega à transportadora. | `tempo_transporte_dias` negativo trocado por NaN. | _(escrever)_ | 50 valores anulados; nenhuma linha removida.  |
|  14 | Flags com dados faltantes | Marcar como 0 um item sem data ou sem nota o contaria como "não atrasou" / "não foi negativo". | As flags de despacho, entrega e avaliação negativa ficam NaN quando o valor de origem é NaN. | _(escrever)_ | Flags gravadas como float (0.0/1.0/NaN).  |
|  15 | Porte do vendedor | A quantidade de itens por vendedor é calculada sobre os dados que entram na função. | `qtd_itens_vendedor` por `groupby().transform("count")` e porte com cortes fixos: até 10, 11–100, mais de 100. | _(escrever)_ | Base completa: 70.157 itens de vendedores grandes, 35.926 médios e 6.563 pequenos. Em amostras pequenas quase todos os vendedores caem em `pequeno`.  |
|  16 | Codificação estável em amostras | Com `get_dummies` comum, uma amostra sem vendedores de algum porte geraria menos colunas. | O one-hot é feito sobre a coluna categórica criada por `pd.cut`, que tem as 3 categorias fixas. | _(escrever)_ | Sempre 3 colunas (`porte_pequeno`, `porte_medio`, `porte_grande`), em qualquer recorte.  |
|  17 | Normalização | Escalonar todas as colunas numéricas das Frentes 1 e 2 deixaria a tabela pesada. | MinMax e Z-score apenas em `atraso_despacho_dias`, `atraso_entrega_dias` e `review_score`, mantendo as originais; tratamento especial para tabela vazia. | _(escrever)_ | 6 colunas criadas; NaN preservado. Os valores escalonados dependem do recorte recebido.  |
|  18 | Seleção de atributos final | As Frentes 1 e 2 produziram dezenas de colunas, muitas sem uso nas três perguntas. | Lista fixa `COLUNAS_FINAIS` com as colunas de cada pergunta do briefing. | _(escrever)_ | Tabela final com 28 colunas e ordem fixa em qualquer execução.  |
|  19 | Exportação | O CSV final precisa ter menos de 100 MB para ficar no repositório. | Exportação com `float_format="%.4f"` e sem índice. | _(escrever)_ | `tabela_analitica.csv` com ~30 MB.  |
|  20 | Teste de reprodutibilidade | Era preciso garantir que a função roda em qualquer recorte, como na apresentação. | Teste com 200 pedidos sorteados (`random_state=42`) e os itens e reviews correspondentes. | _(escrever)_ | Amostra gerou 228 linhas × 28 colunas, sem erro e com as mesmas colunas da base completa.  |
| 21 | Preparação dos dados / métricas | Pedidos com vários produtos aparecem em várias linhas, e contar linhas inflaria o volume de cada vendedor. | Contar por pedido e por vendedor (pedidos únicos), e não por linha de item. | Evita contabilizar repetidamente pedidos com vários produtos, deixando o volume de cada vendedor fiel à realidade. | (preencher: nº de linhas antes e depois da deduplicação, e quantos vendedores mudaram de posição) |
| 22 | Cálculo da taxa de atraso | Alguns pedidos não têm data de despacho, e tratá-los como "dentro do prazo" mascararia atrasos reais. | Calcular a taxa de atraso sem considerar como no prazo os pedidos sem informação de despacho. | Evita considerar pedidos sem informação de despacho como pedidos no prazo, o que subestimaria a taxa de atraso. | (preencher: nº de pedidos sem data de despacho e quanto a taxa de atraso muda com essa regra) |
| 23 | Seleção de vendedores para análise | Vendedores com poucos pedidos geram taxas instáveis (um único atraso muda muito o percentual). | Adotar volume mínimo de 30 pedidos para entrar na análise e nos rankings. | Reduz o risco de conclusões baseadas em poucos pedidos. | (preencher: nº de vendedores antes e depois do corte e % do volume total mantido) |
| 24 | Critérios de acompanhamento | Os resultados da análise sozinhos não dizem à empresa quais vendedores acompanhar. | Definir critérios de acompanhamento (por exemplo, limites de taxa de atraso) aplicados aos vendedores elegíveis. | Demonstra como transformar os resultados da análise em decisões empresariais. | (preencher: nº de vendedores sinalizados em cada critério) |
| 25 | Painel (Streamlit) | O painel funcionava só com o dataset original, sem como testar outras amostras. | Incluir upload de CSV externo na barra lateral, com validação das colunas. | Demonstra a capacidade de utilizar o painel com diferentes amostras de dados. | Nenhum no dataset original; o upload só altera os dados exibidos quando um arquivo é enviado. |

