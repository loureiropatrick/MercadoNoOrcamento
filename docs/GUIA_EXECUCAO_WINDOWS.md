# Executar no Windows

Instale Python 3.11 ou superior e Git. Abra o PowerShell na pasta onde deseja baixar o projeto.

## Baixar e preparar

```powershell
git clone https://github.com/loureiropatrick/MercadoNoOrcamento.git
Set-Location MercadoNoOrcamento
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r analise/requirements.txt
```

## Reproduzir a análise

```powershell
.\.venv\Scripts\python.exe analise/analisar.py
.\.venv\Scripts\python.exe analise/montar_painel.py
Start-Process .\materiais\Painel_Inflacao_dos_alimentos.html
```

O primeiro comando lê a base original incluída e recria as tabelas e os gráficos. O segundo gera o HTML. No painel, altere o período ou informe outro orçamento para comparar os resultados.

Para consultar novamente a API pública do IBGE, execute ` .\.venv\Scripts\python.exe analise/baixar_dados.py` antes da análise. A consulta exige internet e atualiza os arquivos brutos do recorte de 2020 a 2025.

Se o comando `py` não estiver disponível, use `python -m venv .venv` e confira a instalação do Python no Windows. Os comandos usam diretamente o Python do ambiente virtual e dispensam a ativação pelo PowerShell.
