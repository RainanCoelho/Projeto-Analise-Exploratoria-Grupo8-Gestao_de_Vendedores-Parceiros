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
