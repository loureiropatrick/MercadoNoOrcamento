"""Baixa as séries públicas oficiais do IBGE; nenhuma chave de acesso necessária."""
from __future__ import annotations
import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'dados' / 'brutos'
META_URL = 'https://servicodados.ibge.gov.br/api/v3/agregados/7060/metadados'
PERIODOS = ','.join(f'{ano}{mes:02d}' for ano in range(2020, 2026) for mes in range(1, 13))

def baixar(url: str, destino: Path) -> dict:
    req = Request(url, headers={'User-Agent': 'Projeto-academico-inflacao/1.0', 'Accept': 'application/json'})
    with urlopen(req, timeout=180) as resposta:
        data = resposta.read()
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    obj = json.loads(data.decode('utf-8-sig'))
    destino.write_bytes(data)
    return {'arquivo': destino.name, 'url': url, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'consulta_utc': datetime.now(timezone.utc).isoformat()}

def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    registros = [baixar(META_URL, RAW / 'metadados_7060.json')]
    meta = json.loads((RAW / 'metadados_7060.json').read_text(encoding='utf-8-sig'))
    cats = next(c for c in meta['classificacoes'] if c['id'] == 315)['categorias']
    selecionadas = [c for c in cats if c['id'] == 7169 or c['nome'].startswith('11.') or c['nome'].startswith('11') and '.' in c['nome']]
    ids = ','.join(str(c['id']) for c in selecionadas)
    url = f'https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63,69/p/{PERIODOS}/c315/{ids}?formato=json'
    registros.append(baixar(url, RAW / 'ipca_brasil_2020_2025.json'))
    manifest = {'fonte': 'IBGE/SIDRA', 'tabela': 7060, 'pagina': 'https://sidra.ibge.gov.br/tabela/7060', 'recorte': 'Brasil; janeiro de 2020 a dezembro de 2025; índice geral e alimentação no domicílio com itens/subitens.', 'classificacao': 315, 'variaveis': {'63': 'Variação mensal (%)', '69': 'Variação acumulada no ano (%)'}, 'quantidade_categorias': len(selecionadas), 'arquivos': registros}
    (RAW / 'fontes.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Dados oficiais baixados: {len(selecionadas)} categorias, 72 meses e 2 variáveis.')

if __name__ == '__main__':
    main()
