# Versões antigas do código

Guardadas como registro; nenhuma é usada pelos scripts atuais.

| Arquivo | O que é |
|---|---|
| `DoE_Simulacoes_antes_da_correcao_2026-09-10.py` | Simulador com as duas divergências corrigidas em 10/09/2026 (`Kv` com `c3*w`/`c4*w` e `m13` = 62,697 kg). Reproduz os dados e modelos anteriores a essa data (por exemplo, NARX e LSTM de abril). |
| `databricks/` | Primeira versão do DoE, do NARX, do LSTM e da inferência, escrita para o Databricks (abril de 2026). O caminho do workspace pessoal foi trocado por `<usuario>`. |
| `leitura_npz.ipynb` | Caderno de leitura e visualização dos `.npz`. |
| `csv_para_parquet.py` | Conversão dos CSVs de resultados para parquet, de agosto de 2026. |
