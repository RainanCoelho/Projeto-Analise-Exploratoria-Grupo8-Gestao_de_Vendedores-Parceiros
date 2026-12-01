# Consultoria de Dados Olist — Grupo 08 (Briefing 5: Gestão de Vendedores Parceiros)

Trabalho final da disciplina de **Ciência de Dados** (Bacharelado em Engenharia de Software — UNIFSA).

## Integrantes e Frentes

| Integrante | Frente Principal | Responsabilidade |
| :--- | :--- | :--- |
| Rainan Araújo Coelho | Frente 1 | Limpeza e tratamento dos dados e diário de decisões |
| Arthur Andrade Lima | Frente 2 | Transformações (codificação, normalização, seleção de atributos) e feature engineering |
| Iago Frânquel Freitas Sousa | Frente 3 | Pipeline de pré-processamento e reprodutibilidade |
| Thiago Borges Menezes Silva | Frente 4 | Painel em Streamlit e comunicação dos resultados |

## Briefing Recebido

**Briefing 5: Gestão de Vendedores Parceiros**

 **"A marca é nossa, mas quem despacha é o vendedor. Desconfio que alguns poucos parceiros estão prejudicando a reputação da plataforma inteira. Preciso de critérios objetivos antes de conversar com eles."**

### Perguntas de Negócio

1. Quais vendedores mais atrasam o despacho dos pedidos?
2. Vendedores que atrasam recebem avaliações piores?
3. Que critérios objetivos a empresa poderia usar para acompanhar ou advertir vendedores?

## Links do Projeto

- **Base de dados (Kaggle):** [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Painel publicado (Streamlit):** [https://gestaovendedoresparceiros.streamlit.app](https://gestaovendedoresparceiros.streamlit.app)

## Datasets Utilizados

- **Obrigatórios:** olist_orders_dataset.csv, olist_order_items_dataset.csv e olist_products_dataset.csv
- **Complementar:** olist_order_reviews_dataset.csv
- **Tabela analítica final:** tabela_analitica.csv (112.646 linhas × 28 colunas, ~30 MB, cobrindo 98.663 pedidos e 3.095 vendedores entre 04/09/2016 e 03/09/2018)

## Processo de Tratamento dos Dados

1. **Limpeza e padronização (Frente 1):** exploração inicial das quatro tabelas, correção de tipos de datas e números, padronização de textos de categorias, tratamento de datas inconsistentes, valores impossíveis, cálculo iqr e verificação de outlier. Todas as decisões foram registradas em diario_de_decisoes.md.
2. **Transformações e criação de atributos (Frente 2):** criação de indicadores de tempo e atraso (separando despacho do vendedor de transporte), métricas de volume e perfil por vendedor, classificação por faixas de porte e avaliação, codificação de categorias preservando as chaves de cruzamento, normalização e padronização das métricas numéricas e remoção de colunas redundantes ou sem variação relevante.
3. **Pipeline e reprodutibilidade (Frente 3):** integração das etapas de limpeza, junção das tabelas e transformações em uma única função de pipeline (Pipeline_preprocessamentofinal.ipynb), testada também em amostra reduzida para garantir reprodutibilidade e gerar a tabela analítica final (tabela_analitica.csv) e o dicionario_de_dados.md.
4. **Painel interativo (Frente 4):** construção do painel multipage em Streamlit consumindo diretamente a tabela analítica final, com filtros interativos e simulador de critérios para apoiar a tomada de decisão do cliente.

## Principais Desafios Encontrados

- **Inconsistências temporais:** foram encontrados 166 pedidos com despacho anterior à data da compra, 4 itens com datas futuras pós-2018 e 50 itens com entrega anterior ao despacho, exigindo anulação pontual para não distorcer as médias sem perder o restante do pedido.
- **Controle da granularidade nos cruzamentos:** como um mesmo pedido pode conter múltiplos itens do mesmo vendedor (e mais de uma avaliação), foi necessário manter 1 linha por item na tabela analítica, selecionar apenas a avaliação mais recente no merge e deduplicar por pedido e vendedor no painel para evitar contagem duplicada.
- **Preservação de nulos legítimos e outliers reais:** valores extremos de preço, frete e peso representavam vendas reais e foram mantidos, enquanto registros sem data ou nota permaneceram ausentes nos indicadores para não mascarar taxas de atraso nem tratar cancelamentos como entregas no prazo.
- **Justiça nos rankings de vendedores:** lojas com pouquíssimas vendas geravam taxas extremas e instáveis, exigindo a adoção de um volume mínimo de pedidos medidos e a segmentação por porte do vendedor.

## Principais Conclusões

- **Concentração dos atrasos no despacho:** os atrasos não ocorrem de maneira uniforme na plataforma; uma parcela pequena de vendedores concentra grande parte dos envios fora do prazo, o que confirma a necessidade de acompanhamento direcionado em vez de ações genéricas.
- **Impacto negativo nas avaliações:** existe relação clara entre atraso no despacho e insatisfação do cliente — pedidos enviados fora do prazo recebem notas inferiores aos despachados dentro do combinado, afetando diretamente a reputação da plataforma.
- **Critérios objetivos de acompanhamento e advertência:** a gestão dos parceiros deve combinar volume mínimo de pedidos (para garantir justiça na avaliação), taxa de despacho atrasado e acompanhamento contínuo ao longo do tempo, aplicando alertas preventivos inicialmente e medidas corretivas ou penalidades em casos de reincidência.

## Estrutura do Repositório

- Datasets/ — arquivos brutos da Olist utilizados no projeto
- Notebooks/ — notebooks exploratórios e de tratamento individual por tabela
- Pipeline_preprocessamentofinal.ipynb — pipeline completo e validação em amostra
- tabela_analitica.csv — base final tratada utilizada pelo painel
- app.py, pages/, utils.py, conclusoes.py e requirements.txt — código do painel em Streamlit
- diario_de_decisoes.md — registro de todas as decisões de tratamento (Frentes 1 e 2)
- dicionario_de_dados.md — documentação das 28 colunas da tabela analítica final
- uso_de_ia.md — registro transparente de uso de ferramentas de IA

