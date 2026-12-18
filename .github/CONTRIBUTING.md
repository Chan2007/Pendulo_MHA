# Como contribuir

Abra uma issue antes de iniciar uma alteração maior, para discutir o problema ou
a proposta. Para mudanças pequenas, envie um pull request com um resumo claro e
os passos usados para validar a alteração.

## Desenvolvimento

1. Instale as dependências com `python -m pip install -r requirements.txt`.
2. Mantenha os scripts e identificadores em `snake_case`.
3. Execute `python -m py_compile src/analise_mha.py src/analise_mha_modulada.py`.
4. Se mudar os cálculos ou o processamento, valide os resultados com dados
   apropriados e descreva o que verificou no pull request.

Não sobrescreva os arquivos originais em `data/raw/` e não inclua resultados
gerados ou arquivos temporários de `outputs/`.
