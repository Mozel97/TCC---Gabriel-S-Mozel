# Auto-gerado por DoE_Simulacoes.m
import pandas as pd, os, sys

out = r"resultados"

# --- Features janeladas ---
df = pd.read_csv(os.path.join(out, "_tmp_features.csv"))
df.to_parquet(os.path.join(out, "dataset_ML.parquet"),
              engine="pyarrow", index=False,
              compression="snappy")
print(f"dataset_ML.parquet  ->  {len(df)} linhas  {df.shape[1]} colunas")

# --- Séries temporais completas ---
df2 = pd.read_csv(os.path.join(out, "_tmp_timeseries.csv"))
df2.to_parquet(os.path.join(out, "doe_timeseries.parquet"),
               engine="pyarrow", index=False,
               compression="snappy")
print(f"doe_timeseries.parquet  ->  {len(df2)} linhas  {df2.shape[1]} colunas")

# --- Limpar temporários ---
os.remove(os.path.join(out, "_tmp_features.csv"))
os.remove(os.path.join(out, "_tmp_timeseries.csv"))
print("Parquet exportado com sucesso.")
