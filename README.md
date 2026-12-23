# Mercado no Orçamento

Análise da inflação dos alimentos e de seu efeito sobre um orçamento mensal hipotético. Projeto de portfólio de Patrick Rodrigues Loureiro, da Pós-graduação em Análise de Dados.

## O que o painel mostra

O estudo compara o IPCA geral e a alimentação no domicílio no Brasil de janeiro de 2020 a dezembro de 2025. Ao compor as taxas mensais publicadas, a alta acumulada foi de 39,2% no índice geral e 58,1% na alimentação em casa. A diferença foi de aproximadamente 18,9 pontos percentuais.

Uma referência mensal de R$ 1.000 em dezembro de 2019 equivale a cerca de R$ 1.581 em dezembro de 2025 pelo índice alimentar. A simulação mantém o padrão de referência e não representa o gasto observado de uma família. Em 2025, o café moído subiu 35,65% e o arroz caiu 26,56%, mostrando como os produtos podem seguir caminhos diferentes.

## Abrir o painel

Abra [o painel interativo](materiais/Painel_Inflacao_dos_alimentos.html) no navegador. Ele funciona sem internet e permite escolher o período e o orçamento de referência. A pasta [gráficos](graficos/) contém as imagens para consulta rápida.

## Executar no Windows

Siga o [guia de execução](docs/GUIA_EXECUCAO_WINDOWS.md). É necessário Python 3.11 ou superior para reproduzir a análise. O painel HTML pronto pode ser aberto diretamente.

## Estrutura

```text
MercadoNoOrcamento/
├── analise/       # Scripts Python e modelo do painel
├── dados/
│   ├── brutos/    # Respostas originais do IBGE e fontes
│   └── tratados/  # Tabelas e resultados da análise
├── docs/          # Guia de execução
├── graficos/      # Gráficos em PNG
├── imagens/       # Fotografias e créditos
└── materiais/     # Painel, apresentação e roteiro do pitch
```

## Método e ferramentas

Python, pandas e NumPy organizam os dados e calculam os indicadores. Matplotlib gera os gráficos e Plotly cria o painel interativo. O índice acumulado é calculado por 100 vezes o produto dos fatores mensais (1 + taxa/100). As taxas anuais dos gráficos de produtos vêm do acumulado oficial em dezembro. O arredondamento dos valores mensais pode gerar pequenas diferenças em relação ao acumulado anual oficial.

Fonte [IBGE/SIDRA, tabela 7060](https://sidra.ibge.gov.br/tabela/7060). O recorte é histórico e nacional. A composição da cesta de cada família e os preços locais podem variar. Consulte o [dicionário](dados/DICIONARIO.md) e os [créditos das imagens](imagens/CREDITOS_IMAGENS.md).

## Autor

[Patrick Rodrigues Loureiro](https://github.com/loureiropatrick)
