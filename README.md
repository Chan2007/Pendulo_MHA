# Pêndulo com movimento harmônico amortecido

Este repositório reúne dados, scripts de análise e gráficos de um experimento de
movimento harmônico amortecido (MHA).

## Estrutura

- `src/`: scripts Python para análise dos dados.
- `data/raw/`: dados originais e arquivo do Tracker.
- `data/processed/`: dados selecionados já processados.
- `assets/figures/`: gráficos existentes do experimento.
- `outputs/`: gráficos e planilhas gerados pelos scripts (não versionados).

## Executar as análises

Requisitos: Python 3 e as bibliotecas `matplotlib`, `numpy`, `pandas` e `scipy`.
Instale as dependências na raiz do repositório com:

```bash
python -m pip install -r requirements.txt
```

Na raiz do repositório, execute a análise completa:

```bash
python src/analise_mha_modulada.py
```

Para executar somente o ajuste da tabela:

```bash
python src/analise_mha.py
```

Os scripts usam `data/raw/dados_mha.csv` por padrão. Os resultados são gravados
em `outputs/data/` e `outputs/figures/`.

## Materiais do experimento

Os gráficos incluem energia cinética em função do tempo, posições X e Y,
comparação entre os eixos e tendência no eixo X. O arquivo
`data/raw/video_mha.trk` deve ser aberto no software Tracker.
