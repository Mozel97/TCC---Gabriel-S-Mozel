import os
import re
from pathlib import Path
import pandas as pd

def processar_e_converter(pasta_origem, pasta_destino, deg_pct=92):
    """
    Parâmetros:
    - pasta_origem: Caminho onde estão os arquivos originais
    - pasta_destino: Caminho onde os arquivos convertidos serão salvos
    - deg_pct: Valor inteiro da degradação em porcentagem (ex: 92 para 92%)
    """
    origem = Path(pasta_origem)
    destino = Path(pasta_destino)
    destino.mkdir(parents=True, exist_ok=True)

    if not origem.exists():
        print(f"Erro: Pasta de origem '{pasta_origem}' não encontrada.")
        return

    # Formata a string para o cabeçalho e para o nome do arquivo (ex: 92 -> deg092)
    deg_str_header = str(deg_pct)
    deg_str_nome = f"{deg_pct:03d}"

    arquivos = list(origem.glob("*.csv"))
    print(f"Encontrados {len(arquivos)} arquivos .csv na origem.\n")
    print(f"Degradação configurada: Header={deg_str_header}%, Nome=deg{deg_str_nome}\n")

    for i, arq in enumerate(sorted(arquivos), start=1):
        # 1. Extrai parâmetros do nome do arquivo original
        pattern = r"(?P<prefix>[\w_]+)_road_(?P<pista>[A-Z])_speed_(?P<speed>[0-9\.\+eE]+)kmh\.csv"
        match = re.match(pattern, arq.name)
        
        if match:
            pista = match.group("pista")
            speed = round(float(match.group("speed")))
            novo_nome = f"sim_{i:03d}_pista{pista}_vel{speed:03d}_deg{deg_str_nome}.csv"
        else:
            pista = "A"
            speed = 20
            novo_nome = f"sim_{i:03d}_{arq.name}"

        # 2. Lê os dados originais
        try:
            df = pd.read_csv(arq)
            num_pontos = len(df)
            
            if num_pontos > 1:
                dt = df.iloc[1, 0] - df.iloc[0, 0]
                fs = round(1.0 / dt) if dt > 0 else 1000
            else:
                fs = 1000

            # 3. Monta o cabeçalho com o parâmetro de degradação informado
            header = (
                f"# formato=intercambio-1\n"
                f"# pista={pista},vel_kmh={speed},deg_pct={deg_str_header},fs={fs},n={num_pontos}\n"
                f"a1,a8\n"
            )

            caminho_destino = destino / novo_nome

            # 4. Grava o arquivo formatado
            with open(caminho_destino, "w", encoding="utf-8") as f_out:
                f_out.write(header)
                df.to_csv(f_out, index=False, header=False)

            print(f"[CONVERTIDO] {arq.name} ---> {novo_nome}")

        except Exception as e:
            print(f"[ERRO] Falha ao processar {arq.name}: {e}")

    print(f"\nConcluído! Todos os arquivos formatados foram salvos em: {pasta_destino}")

if __name__ == "__main__":
    PASTA_ENTRADA = "/home/gabriel-s-mozel/Downloads/dataset/damage_08pct_factor_0p92"
    PASTA_SAIDA = "/tmp/simulacao_herbert"
    
    # -------------------------------------------------------------
    # DIGITE AQUI A DEGRADAÇÃO DESEJADA (ex: 92 para 92%)
    # -------------------------------------------------------------
    DEGRADACAO_PCT = 90
    
    processar_e_converter(PASTA_ENTRADA, PASTA_SAIDA, deg_pct=DEGRADACAO_PCT)