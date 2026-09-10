"""
=============================================================================
O PASSO DE TEMPO DO PROFESSOR RESOLVE O MODELO?
=============================================================================
`simulateVehicle20DOF.m` fixa dt = 1/(10*v*nmax), isto e, dez pontos por
periodo da MAIOR FREQUENCIA DA EXCITACAO DA VIA. Esse criterio dimensiona o
sinal de entrada, nao os modos do sistema.

O modelo biodinamico tem modos bem acima dessa faixa. O grau de liberdade 19
(m = 3,5 kg, k = 1 800 000 N/m) responde perto de 114 Hz. A 20 km/h o passo
resultante e de 6,6 ms, ou seja, menos de dois pontos por periodo desse modo.
Newmark com alfa=0,25 e beta=0,5 e incondicionalmente estavel, entao nada
diverge: o modo simplesmente e amortecido e distorcido numericamente, e a
distorcao contamina o assento pelo acoplamento k9/c9.

Este teste refaz a MESMA simulacao reduzindo dt e mede quando a aceleracao do
assento para de mudar. Tudo e comparado contra dt = 0,05 ms como referencia.
=============================================================================
"""
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
import DoE_Simulacoes as doe
import gerar_dataset_mfcc as gm
from experimento_controlado import simular, mfcc20

FREQ_MODOS = [(19, doe.m19, doe.k19), (20, doe.m20, doe.k20)]


def para_1000(x, fs):
    fr = Fraction(1000.0 / fs).limit_denominator(5000)
    return resample_poly(x, fr.numerator, fr.denominator)


def main():
    print("frequencias isoladas dos modos mais rapidos do modelo biodinamico:")
    for gl, m, k in FREQ_MODOS:
        print(f"   GL {gl}: sqrt(k/m)/2pi = {np.sqrt(k/m)/(2*np.pi):7.1f} Hz  "
              f"-> exige dt << {1000/(np.sqrt(k/m)/(2*np.pi)):.2f} ms")

    T = 20.0
    for vel in (21.79, 60.0, 96.95):
        dt_prof = 1.0 / (10 * (vel / 3.6) * doe.nmax)
        print(f"\n{'='*70}\n  pista C, {vel:.2f} km/h, saude 65,78 %")
        print(f"  passo do professor: {dt_prof*1000:.3f} ms "
              f"({1/dt_prof:.0f} Hz) — {1000/(114*dt_prof*1000):.2f} pontos por periodo de 114 Hz")
        print(f"{'='*70}")
        print(f"  {'dt [ms]':>9} {'fs [Hz]':>9} {'RMS':>9} {'dist. MFCC p/ ref':>19}")

        ref = None
        passos = [dt_prof, dt_prof/2, dt_prof/4, 0.001, 0.0005, 0.0002, 0.00005]
        saida = []
        for dt in sorted(set(passos), reverse=True):
            a = simular(3, vel, 65.7803, dt, T, corrigir_kv=True, road_seed=0)
            a1k = para_1000(a, 1/dt) if abs(1/dt - 1000) > 1 else a
            m = mfcc20(a1k, 1000.0)
            saida.append((dt, a.std(), m))
        ref = saida[-1][2]
        for dt, rms, m in saida:
            marca = "  <- professor" if abs(dt-dt_prof) < 1e-12 else (
                    "  <- treino do TCC" if abs(dt-0.001) < 1e-12 else "")
            print(f"  {dt*1000:9.3f} {1/dt:9.0f} {rms:9.4f} {np.linalg.norm(m-ref):19.3f}{marca}")


if __name__ == "__main__":
    main()
