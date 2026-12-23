# Dados e método

Fonte: [IBGE, IPCA, tabela SIDRA 7060](https://sidra.ibge.gov.br/tabela/7060). País: Brasil. Recorte histórico: janeiro de 2020 a dezembro de 2025, seis anos completos. Os dados são públicos e agregados. Este projeto não apresenta os meses mais recentes de 2026.

## Origem preservada

- `brutos/metadados_7060.json`: dicionário oficial da tabela, variáveis e classificação.
- `brutos/ipca_brasil_2020_2025.json`: resposta original da API SIDRA, sem alterações de conteúdo. A primeira linha descreve as colunas.
- `brutos/fontes.json`: endereços exatos das consultas, horário UTC, tamanho e SHA256 dos arquivos. O SHA256 permite conferir se o arquivo foi modificado.

Seleção: classificação 315; índice geral 7169 e alimentação no domicílio 7171 com seus itens e subitens (códigos iniciados em 11). A variável 63 é a variação mensal em percentual; a variável 69 é o acumulado no ano em percentual. O total de 177 categorias inclui níveis hierárquicos diferentes: não devem ser somados nem tratados como 177 produtos independentes.

## Arquivos tratados

Os CSV usam ponto e vírgula como separador, vírgula decimal e UTF-8 com BOM, para facilitar a abertura no Excel em português. JSON usa números com ponto decimal conforme o padrão. Em ambos os formatos, taxa 1,43 significa 1,43%.

| Arquivo | Unidade de cada linha | Colunas principais |
|---|---|---|
| categorias.csv | categoria oficial | id, nome, codigo, nivel, tipo |
| serie_mensal.csv | categoria e mês | categoria_id, mes, variacao_mensal_pct, acumulado_ano_oficial_pct, indice_base_dez2019, ano |
| variacao_anual.csv | categoria e ano | categoria_id, ano, variacao_oficial_pct, variacao_calculada_pct, meses, diferenca_arredondamento_pp |
| acumulado_2020_2025.csv | categoria | indice_final, variacao_pct, nome, nivel |
| subitens_2025.csv | subitem de alimentação | nome, variacao_oficial_pct e variacao_calculada_pct; ordem decrescente pela taxa oficial |
| painel_dados.json | pacote para o painel | fonte, categorias, mensais, anuais |
| resultados.json | pacote completo de resultados | séries, mensais, anuais, acumulados, destaques_2025, ranking_2025, cenario, validacao |

`nivel`: 0=índice geral; 2=subgrupo alimentação no domicílio; 3=item; 4=subitem. `codigo` é o código de produto do IBGE, diferente de `id`, que é o identificador da categoria na API. Os CSV incluem `fonte_url`. Os nomes das categorias podem ser unidos às outras tabelas por `id=categoria_id`.

## Cálculos

Variação acumulada calculada (%) = 100×[produto(1+taxa mensal/100)−1]. Não somamos taxas mensais. Índice base dezembro de 2019=100: 100×produto dos fatores mensais desde janeiro de 2020.

Os acumulados anuais oficiais vêm diretamente da variável 69 em dezembro. A composição dos mensais publicados pode diferir alguns centésimos de ponto percentual porque cada taxa mensal foi arredondada para duas casas pelo IBGE. A tabela anual guarda os dois valores e a diferença. Os gráficos anuais, ranking e exemplos de 2025 usam os acumulados oficiais. A trajetória 2020–2025 e a simulação usam o produto dos mensais publicados, arredondado somente ao exibir.

Simulação: orçamento inicial hipotético de R$ 1.000 em dezembro de 2019 × fator acumulado de alimentação no domicílio. O resultado indica um equivalente histórico de orçamento, não gasto real observado de uma família, preço de uma cesta específica nem previsão. A composição nacional do IPCA não reproduz exatamente os hábitos, a cidade e os preços de cada família. A comparação com o IPCA geral aplica o outro índice ao mesmo valor inicial.

O cenário adicional de participação de 30% na renda é apenas uma hipótese didática. Mantém renda nominal constante durante todo o período; não representa a renda brasileira nem constitui recomendação financeira. A narrativa principal não depende dessa hipótese.

## Interpretação

- Inflação desacelerando significa aumento mais lento. Uma taxa anual positiva de 1,43% ainda indica alta média de preços, mesmo após meses com queda.
- Taxas distintas de café e arroz são exemplos de heterogeneidade. Não significam que um alimento deva substituir o outro.
- Ranking usa apenas subitens do mesmo nível 4. Percentual de variação não equivale a contribuição para o IPCA, que depende também dos pesos.
- O projeto descreve padrões. Não testa causalidade, não prevê preços e não mede economias obtidas por usuários do painel.

## Reprodução

Instale as dependências de `analise/requirements.txt`. Execute `python analise/baixar_dados.py` para consultar a fonte novamente, ou mantenha os dados brutos fornecidos para reproduzir exatamente esta edição. Depois execute `python analise/analisar.py` para refazer os CSV, JSON e três gráficos PNG. O script interrompe a análise se houver lacunas, duplicidade ou divergência anual inesperada.
