"""
=============================================================================
SENSIBILIDADE AO PASSO DE INTEGRACAO — fonte da Secao 3.3
=============================================================================
Efeito do passo de integracao sobre a SAUDE ESTIMADA pelo modelo final.
Mesma funcao de simulacao, mesma semente, mesmo caso; so muda o passo.
Semente 5001 (fora de treino, validacao e teste). Executado em 01/10/2026.
Saida: 03_RESULTADOS/metricas/sensibilidade_passo.csv
Uso:   python Sensibilidade_Passo.py      (cerca de 3 min)
=============================================================================
"""
import sys, time, numpy as np
from fractions import Fraction
from scipy.signal import resample_poly
R = '/home/gabriel-s-mozel/Documentos/vscode/TCC---Gabriel-S-Mozel'
sys.path.insert(0, R + '/TCC_Final/01_CODIGO/simulacao')
sys.path.insert(0, R + '/Python/herbert')
sys.path.insert(0, R + '/TCC_Final/codigo_final')
import pandas as pd
LINHAS = []
from experimento_controlado import simular
import mfcc
from modelo_final import ModeloFinal

mod = ModeloFinal()
def saude(a, dt):
    fs = 1.0 / dt
    if abs(fs - 1000) > 0.5:
        fr = Fraction(1000.0 / fs).limit_denominator(5000)
        a = resample_poly(a, fr.numerator, fr.denominator)
    return a

CASOS = [(3, 20), (3, 60), (3, 120), (2, 60), (4, 100)]
print('%-6s %-6s %-6s %10s %10s %10s %8s' % ('pista', 'vel', 'saude', 'est 1ms', 'est 0,1ms',
                                           'diferenca', 'tempo'))
dif = []
for pista, vel in CASOS:
    for s in (60.0, 90.0):
        t0 = time.time()
        r = {}
        for dt in (0.001, 0.0001):
            a = simular(pista, vel, s, dt, 30.0, True, 5001)
            a8 = np.asarray(a[7] if np.ndim(a) == 2 and a.shape[0] == 20 else a, float)
            a8 = saude(a8, dt)
            _, letra, conf, est = mod.prever(mfcc.atributos(a8, 1000.0), vel)
            r[dt] = (est, letra)
        d = abs(r[0.001][0] - r[0.0001][0]); dif.append(d)
        LINHAS.append(dict(pista='ABCD'[pista-1], vel_kmh=vel, saude_pct=s, est_dt_1ms=round(r[0.001][0], 4),
                           est_dt_0_1ms=round(r[0.0001][0], 4), diferenca_pp=round(d, 4),
                           via_1ms=r[0.001][1], via_0_1ms=r[0.0001][1]))
        print('%-6s %-6d %-6.0f %10.2f %10.2f %10.2f %7.1fs   via %s/%s' % (
            'ABCD'[pista-1], vel, s, r[0.001][0], r[0.0001][0], d, time.time()-t0,
            r[0.001][1], r[0.0001][1]))
print('\nmaior diferenca na saude estimada: %.2f p.p. | media: %.2f p.p.' % (max(dif), np.mean(dif)))
pd.DataFrame(LINHAS).to_csv(R + '/TCC_Final/03_RESULTADOS/metricas/sensibilidade_passo.csv', index=False)
