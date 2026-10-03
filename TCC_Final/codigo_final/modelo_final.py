"""
=============================================================================
MODELO FINAL — cascata de dois estagios
=============================================================================
Estagio 1  regressao logistica multinomial  ->  classe de rugosidade da via
Estagio 2  regressao de Ridge               ->  saude da suspensao, em %,
                                                condicionada a classe predita

Entrada do Estagio 1 (22 atributos): os 20 coeficientes do MFCC, mais a
velocidade e o seu quadrado.
Entrada do Estagio 2 (26 atributos): os 22 acima, mais a codificacao um-de-
quatro da classe de via PREDITA pelo Estagio 1.

A classe da via e a saude sao sempre preditas. Nada no arquivo de entrada
alem da aceleracao do assento e da velocidade entra no modelo: as colunas
`pista` e `deg_pct`, quando existem, servem apenas para calcular o erro.

Os pesos vem de `modelo/parametros.json`, exportados do treinamento. A
predicao esta escrita em numpy puro, sem scikit-learn, para que o pacote rode
em qualquer ambiente sem depender da versao que gravou os pickles. Os pickles
originais ficam em `modelo/pickles_originais/` apenas como procedencia, e
`verificar.py` confirma que os dois caminhos dao o mesmo resultado.
=============================================================================
"""

import json
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
PARAMETROS = AQUI / "modelo" / "parametros.json"

# faixa de velocidade coberta pelo treinamento; fora dela o modelo extrapola
VEL_MIN, VEL_MAX = 20.5, 119.5
# faixa de saude coberta pelo treinamento
SAUDE_MIN, SAUDE_MAX = 50.0, 100.0

LETRA_DA_CLASSE = {1: "A", 2: "B", 3: "C", 4: "D"}


class ModeloFinal:
    def __init__(self, caminho=PARAMETROS):
        caminho = Path(caminho)
        if not caminho.exists():
            raise FileNotFoundError(f"parametros do modelo ausentes em {caminho}")
        p = json.loads(caminho.read_text(encoding="utf-8"))
        self.origem = p["origem"]

        e1 = p["estagio1"]
        self.classes = np.array(e1["classes"], dtype=int)
        self.w1 = np.array(e1["coef"], dtype=float)            # (4, 22)
        self.b1 = np.array(e1["intercept"], dtype=float)       # (4,)
        self.mu1 = np.array(e1["scaler_mean"], dtype=float)
        self.sd1 = np.array(e1["scaler_scale"], dtype=float)

        e2 = p["estagio2"]
        self.alpha = e2["alpha"]
        self.w2 = np.array(e2["coef"], dtype=float)            # (26,)
        self.b2 = float(e2["intercept"])
        self.mu2 = np.array(e2["scaler_mean"], dtype=float)
        self.sd2 = np.array(e2["scaler_scale"], dtype=float)

        self.categorias = np.array(p["onehot_categorias"], dtype=int)

    def prever(self, atributos20, vel_kmh):
        """
        Devolve (classe_de_via, letra, confianca, saude_pct).
        `atributos20` sai de mfcc.atributos(); `vel_kmh` e a velocidade media.
        """
        x1 = np.concatenate([np.asarray(atributos20, float),
                             [vel_kmh, vel_kmh ** 2]])
        if x1.size != self.w1.shape[1]:
            raise ValueError(f"esperados {self.w1.shape[1]} atributos, vieram {x1.size}")

        # Estagio 1 — padroniza, aplica a logistica, toma a classe mais provavel
        z1 = (x1 - self.mu1) / self.sd1
        logits = self.w1 @ z1 + self.b1
        expo = np.exp(logits - logits.max())
        proba = expo / expo.sum()
        i = int(proba.argmax())
        classe = int(self.classes[i])

        # Estagio 2 — acrescenta a classe predita em codificacao um-de-quatro
        um_de_quatro = (self.categorias == classe).astype(float)
        x2 = np.concatenate([x1, um_de_quatro])
        z2 = (x2 - self.mu2) / self.sd2
        saude = float(self.w2 @ z2 + self.b2)

        return classe, LETRA_DA_CLASSE[classe], float(proba[i]), saude

    def avisos(self, vel_kmh, confianca, saude):
        """Ressalvas de leitura, nas mesmas condicoes discutidas no relatorio."""
        fora = []
        if not VEL_MIN <= vel_kmh <= VEL_MAX:
            fora.append(f"velocidade de {vel_kmh:g} km/h fora da faixa de treino "
                        f"({VEL_MIN:g} a {VEL_MAX:g} km/h): o modelo extrapola")
        if confianca < 0.90:
            fora.append("classe de via incerta; cada 1 % de erro na classe custa "
                        "cerca de 1 p.p. na saude")
        if not (SAUDE_MIN - 5) <= saude <= (SAUDE_MAX + 5):
            fora.append(f"saude fora do intervalo de treino ({SAUDE_MIN:g} a "
                        f"{SAUDE_MAX:g} %): leia como indicativo")
        return fora
