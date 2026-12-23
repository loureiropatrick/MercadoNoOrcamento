"""Gera o painel HTML interativo e autossuficiente (não exige internet).

Depois de analisar.py: python analise/montar_painel.py
"""
from pathlib import Path
import json
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parents[1]


def main():
    dados = json.loads((ROOT / 'dados/tratados/painel_dados.json').read_text(encoding='utf-8'))
    assert len(dados['mensais']) >= 72 * 2, 'Séries incompletas'
    ids = {c['id'] for c in dados['categorias']}
    assert {7169, 7171, 7173, 7392, 7212, 12393, 7375, 7260} <= ids
    html = (ROOT / 'analise/modelo_painel.html').read_text(encoding='utf-8')
    html = html.replace('/*PLOTLY_EMBUTIDO*/', get_plotlyjs())
    html = html.replace('/*DADOS_EMBUTIDOS*/{}', json.dumps(dados, ensure_ascii=False, separators=(',', ':')))
    output = ROOT / 'materiais/Painel_Inflacao_dos_alimentos.html'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    main()
