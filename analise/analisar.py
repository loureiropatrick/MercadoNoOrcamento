"""Reproduz a análise e os gráficos a partir dos arquivos brutos locais do IBGE.

Uso: python analise/analisar.py
As taxas têm unidade percentual (1,43 significa 1,43%, não 143%).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'dados' / 'brutos'
OUT = ROOT / 'dados' / 'tratados'
CHARTS = ROOT / 'graficos'
FONTE = 'https://sidra.ibge.gov.br/tabela/7060'
PERIODOS = [f'{ano}-{mes:02d}' for ano in range(2020, 2026) for mes in range(1, 13)]
GERAL, ALIMENTACAO = 7169, 7171
SELECIONADOS = [7392, 7375, 12393, 7173]


def records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.to_json(orient='records', force_ascii=False, double_precision=12))


def gravar_json(name: str, value: object) -> None:
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    meta = json.loads((RAW / 'metadados_7060.json').read_text(encoding='utf-8-sig'))
    bruto = json.loads((RAW / 'ipca_brasil_2020_2025.json').read_text(encoding='utf-8-sig'))[1:]
    origem = pd.DataFrame(bruto)
    if not origem['D1C'].eq('1').all() or not origem['MN'].eq('%').all():
        raise ValueError('Recorte ou unidade diferente de Brasil / %.')
    if origem.duplicated(['D2C', 'D3C', 'D4C']).any():
        raise ValueError('Observações duplicadas na origem.')
    origem['valor'] = pd.to_numeric(origem['V'], errors='raise')
    origem['categoria_id'] = origem['D4C'].astype(int)
    origem['mes'] = origem['D3C'].str[:4] + '-' + origem['D3C'].str[4:]
    cats = next(c for c in meta['classificacoes'] if c['id'] == 315)['categorias']
    cat_rows = []
    for c in cats:
        if c['id'] not in origem['categoria_id'].unique():
            continue
        code, name = ('', c['nome']) if c['id'] == GERAL else c['nome'].split('.', 1)
        kind = 'geral' if c['id'] == GERAL else 'alimentacao' if c['id'] == ALIMENTACAO else 'item' if c['nivel'] == 3 else 'subitem'
        cat_rows.append({'id': c['id'], 'nome': name, 'codigo': code, 'nivel': c['nivel'], 'tipo': kind})
    categorias = pd.DataFrame(cat_rows)
    mensais = origem.pivot(index=['categoria_id', 'mes'], columns='D2C', values='valor').reset_index().rename(columns={'63': 'variacao_mensal_pct', '69': 'acumulado_ano_oficial_pct'})
    mensais.columns.name = None
    mensais = mensais.sort_values(['categoria_id', 'mes']).reset_index(drop=True)
    if mensais.isna().any().any() or len(mensais) != len(categorias) * len(PERIODOS):
        raise ValueError('Dados incompletos; não é seguro compor a série.')
    if not mensais.groupby('categoria_id')['mes'].apply(lambda s: list(s) == PERIODOS).all():
        raise ValueError('Série sem 72 meses consecutivos.')
    mensais['indice_base_dez2019'] = (1 + mensais['variacao_mensal_pct'] / 100).groupby(mensais['categoria_id']).cumprod() * 100
    mensais['ano'] = mensais['mes'].str[:4].astype(int)

    anuais = mensais.groupby(['categoria_id', 'ano']).agg(
        variacao_calculada_pct=('variacao_mensal_pct', lambda s: (np.prod(1 + s / 100) - 1) * 100),
        variacao_oficial_pct=('acumulado_ano_oficial_pct', 'last'),
        meses=('mes', 'size'),
    ).reset_index()
    anuais['diferenca_arredondamento_pp'] = anuais['variacao_calculada_pct'] - anuais['variacao_oficial_pct']
    max_dif = float(anuais['diferenca_arredondamento_pp'].abs().max())
    # O SIDRA divulga mensais com duas casas. Composição desses números pode diferir
    # do acumulado oficial, que o IBGE calcula antes do arredondamento das divulgações.
    if max_dif > 0.15 or not anuais['meses'].eq(12).all():
        raise ValueError(f'Divergência inesperada na validação anual: {max_dif:.5f} p.p.')
    acumulados = mensais.groupby('categoria_id').tail(1)[['categoria_id', 'indice_base_dez2019']].copy()
    acumulados['variacao_pct'] = acumulados['indice_base_dez2019'] - 100
    acumulados = acumulados.rename(columns={'indice_base_dez2019': 'indice_final'}).merge(categorias.rename(columns={'id': 'categoria_id'}), on='categoria_id')
    ranking = anuais.loc[anuais['ano'].eq(2025)].merge(categorias.rename(columns={'id': 'categoria_id'}), on='categoria_id')
    ranking = ranking.loc[ranking['nivel'].eq(4)].sort_values('variacao_oficial_pct', ascending=False).reset_index(drop=True)
    destaques = ranking.set_index('categoria_id').loc[SELECIONADOS].reset_index()
    fonte = {'nome': 'IBGE/SIDRA', 'url': FONTE, 'tabela': 7060, 'periodo_inicio': '2020-01', 'periodo_fim': '2025-12', 'territorio': 'Brasil', 'base_indice': 'Dezembro de 2019 = 100', 'recorte': 'Série histórica fechada; não representa os dados mais recentes disponíveis.'}

    for filename, frame in [('categorias.csv', categorias), ('serie_mensal.csv', mensais), ('variacao_anual.csv', anuais), ('acumulado_2020_2025.csv', acumulados), ('subitens_2025.csv', ranking)]:
        data = frame.copy()
        data['fonte_url'] = FONTE
        data.to_csv(OUT / filename, sep=';', decimal=',', index=False, encoding='utf-8-sig', float_format='%.10f')
    dados_painel = {'fonte': fonte, 'categorias': records(categorias), 'mensais': records(mensais.drop(columns='ano')), 'anuais': records(anuais)}
    gravar_json('painel_dados.json', dados_painel)
    ac = acumulados.set_index('categoria_id')
    food_factor, general_factor = float(ac.loc[ALIMENTACAO, 'indice_final'] / 100), float(ac.loc[GERAL, 'indice_final'] / 100)
    cenario = {
        'natureza': 'Simulação histórica de correção de orçamento, não gasto observado nem previsão.',
        'inicio': '2019-12', 'fim': '2025-12', 'orcamento_alimentos_inicial_reais': 1000,
        'equivalente_alimentacao_final_reais': 1000 * food_factor,
        'acrescimo_alimentacao_reais': 1000 * (food_factor - 1),
        'equivalente_ipca_geral_final_reais': 1000 * general_factor,
        'diferenca_entre_indices_reais': 1000 * (food_factor - general_factor),
        'hipotese': 'O orçamento hipotético acompanha o índice nacional de alimentação no domicílio. A inflação de cada família depende da cesta e da região.',
        'participacao_inicial_alimentacao_pct': 30,
        'renda_fixa_hipotetica_reais': 1000 / .30,
        'participacao_final_com_renda_fixa_pct': 30 * food_factor,
    }
    validacao = {'observacoes_brutas': len(origem), 'categorias': len(categorias), 'subitens_alimentacao': int(categorias['nivel'].eq(4).sum()), 'meses_por_categoria': 72, 'observacoes_mensais': len(mensais), 'duplicadas': 0, 'ausentes': 0, 'max_diferenca_anual_composto_oficial_pp': max_dif, 'nota': 'Anuais e exemplos de 2025 usam a variável oficial 69. Acumulado 2020–2025 e trajetórias usam composição dos mensais 63, com arredondamento na apresentação.'}
    resultado = {'fonte': fonte, 'series': records(categorias), 'mensais': records(mensais), 'anuais': records(anuais), 'acumulados': records(acumulados), 'destaques_2025': records(destaques), 'ranking_2025': records(ranking), 'cenario': cenario, 'validacao': validacao}
    gravar_json('resultados.json', resultado)

    plt.rcParams.update({'font.family': 'Arial', 'font.size': 13, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False, 'axes.spines.bottom': False, 'axes.labelcolor': '#49635C', 'text.color': '#102B28', 'xtick.color': '#49635C', 'ytick.color': '#49635C', 'figure.facecolor': '#FFFFFF', 'axes.facecolor': '#FFFFFF'})
    food, general, muted = '#007758', '#91AAA0', '#49635C'
    def finish(fig, name, foot):
        fig.text(.07, .035, foot, fontsize=10, color=muted)
        fig.savefig(CHARTS / name, dpi=180, facecolor='white')
        plt.close(fig)
    # Gráfico1: taxas acumuladas compostas, base no mês anterior ao primeiro dado.
    fig, ax = plt.subplots(figsize=(12, 6.7))
    fig.subplots_adjust(left=.08, right=.88, bottom=.16, top=.82)
    fig.text(.07, .93, 'O preço dos alimentos subiu mais que a inflação geral', fontsize=21, weight='bold')
    fig.text(.07, .875, 'Brasil, janeiro de 2020 a dezembro de 2025 • variação acumulada', color=muted)
    for cid, label, color in [(ALIMENTACAO, 'Alimentação no domicílio', food), (GERAL, 'IPCA geral', general)]:
        rows = mensais.loc[mensais['categoria_id'].eq(cid)]
        dates = pd.to_datetime(['2019-12-01'] + (rows['mes'] + '-01').tolist())
        vals = [0] + (rows['indice_base_dez2019'] - 100).tolist()
        ax.plot(dates, vals, label=label, lw=3, color=color)
        ax.annotate(f'+{vals[-1]:.1f}%'.replace('.', ','), (dates[-1], vals[-1]), xytext=(10, 0), textcoords='offset points', va='center', weight='bold', color=color, fontsize=17)
    ax.set_ylim(0, 65)
    ax.set_yticks(range(0, 61, 20), [f'{v}%' for v in range(0, 61, 20)])
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.set_xlim(pd.Timestamp('2019-12-01'), pd.Timestamp('2025-12-01'))
    ax.grid(axis='y', alpha=.2)
    ax.legend(loc='upper left', frameon=False)
    finish(fig, '01_inflacao_acumulada.png', 'Fonte: IBGE/SIDRA, tabela 7060. Cálculo: composição das taxas mensais publicadas. Base: dez/2019.')
    # Gráfico2: comparação anual oficial, evitando diferenças de arredondamento.
    fig, ax = plt.subplots(figsize=(12, 6.7))
    fig.subplots_adjust(left=.08, right=.96, bottom=.15, top=.78)
    fig.text(.07, .93, 'A alta dos alimentos desacelerou em 2025', fontsize=22, weight='bold')
    fig.text(.07, .875, 'Variação anual oficial (%) • Brasil, 2020 a 2025', color=muted)
    years = list(range(2020, 2026))
    x = np.arange(6)
    for offset, cid, label, color in [(-.19, GERAL, 'IPCA geral', general), (.19, ALIMENTACAO, 'Alimentação no domicílio', food)]:
        vals = anuais.set_index(['categoria_id', 'ano']).loc[[(cid, y) for y in years], 'variacao_oficial_pct'].to_numpy()
        bars = ax.bar(x + offset, vals, width=.34, color=color, label=label)
        for bar, value in zip(bars, vals):
            ax.annotate(f'{value:.2f}'.replace('.', ','), (bar.get_x() + bar.get_width()/2, value), xytext=(0, 5 if value >= 0 else -5), textcoords='offset points', ha='center', va='bottom' if value >= 0 else 'top', fontsize=11)
    ax.set_xticks(x, years)
    ax.set_ylim(-3.5, 20)
    ax.set_yticks([-0., 5, 10, 15, 20], ['0%', '5%', '10%', '15%', '20%'])
    ax.axhline(0, color='#B8CBC2', lw=.8)
    ax.grid(axis='y', alpha=.15)
    ax.legend(loc='upper right', frameon=False)
    finish(fig, '02_inflacao_por_ano.png', 'Fonte: IBGE/SIDRA, tabela 7060, variável 69 em dezembro. Inflação menor ainda pode significar alta de preços.')
    # Gráfico3: exemplos explícitos, todos subitens, sem sugerir ranking exaustivo.
    fig, ax = plt.subplots(figsize=(12, 6.7))
    fig.subplots_adjust(left=.22, right=.9, bottom=.16, top=.8)
    fig.text(.07, .93, 'O resultado médio esconde movimentos diferentes', fontsize=21, weight='bold')
    fig.text(.07, .875, 'Exemplos selecionados de alimentos • variação oficial em 2025', color=muted)
    vals = destaques['variacao_oficial_pct'].tolist()
    ax.barh(destaques['nome'], vals, color=[food if v >= 0 else '#C57A42' for v in vals], height=.55)
    ax.invert_yaxis()
    for i, v in enumerate(vals):
        ax.text(v + (1 if v >= 0 else -1), i, f'{v:+.2f}%'.replace('.', ','), ha='left' if v >= 0 else 'right', va='center', weight='bold', fontsize=15)
    ax.set_xlim(-37, 46)
    ax.set_xticks([-30, -15, 0, 15, 30, 45], ['−30%', '−15%', '0%', '15%', '30%', '45%'])
    ax.axvline(0, color='#B8CBC2', lw=1)
    ax.grid(axis='x', alpha=.15)
    finish(fig, '03_alimentos_em_2025.png', 'Fonte: IBGE/SIDRA, tabela 7060. Exemplos selecionados, sem pesos de consumo ou sugestão de substituição.')
    print(json.dumps({'cenario': cenario, 'validacao': validacao}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
