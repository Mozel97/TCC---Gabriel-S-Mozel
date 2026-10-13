"""Gera o audiolivro de estudo do TCC a partir do roteiro em texto.

Lê o roteiro (``2026-10-12_audiolivro_TCC.txt``), dividido em faixas por linhas
``[FAIXA NN | Título]``, sintetiza cada faixa com a voz neural Piper (offline, o
texto não sai da máquina) e grava em ``audiolivro/``:

- ``faixas/NN_Titulo.mp3``: uma faixa por capítulo, com etiquetas ID3;
- ``TCC_Gabriel_Mozel_audiolivro.mp3``: o livro inteiro, com marcadores de capítulo;
- ``audiolivro.m3u``: lista de reprodução das faixas.

Dependências (fora do ``requirements.txt`` do projeto): ``piper-tts`` e
``imageio-ffmpeg``. Voz: ``pt_BR-faber-medium``. Ver ``LEIA-ME.md`` desta pasta.

Uso:
    python gerar_audiolivro.py --voz /caminho/pt_BR-faber-medium.onnx
"""

import argparse
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import numpy as np
from piper import PiperVoice, SynthesisConfig

PASTA = Path(__file__).resolve().parent
MARCADOR = re.compile(r"^\[FAIXA (\d+) \| (.+)\]\s*$")
AUTOR = "Gabriel Silva Mozel"
ALBUM = "Audiolivro de estudo do TCC"


def ler_faixas(caminho):
    """Devolve [(numero, titulo, [paragrafos])] a partir dos marcadores de faixa."""
    faixas = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        m = MARCADOR.match(linha)
        if m:
            faixas.append((int(m.group(1)), m.group(2).strip(), [""]))
        elif faixas:
            pars = faixas[-1][2]
            if linha.strip():
                pars[-1] = (pars[-1] + " " + linha.strip()).strip()
            elif pars[-1]:
                pars.append("")
    return [(n, t, [p for p in ps if p]) for n, t, ps in faixas]


def silencio(segundos, taxa):
    return np.zeros(int(segundos * taxa), dtype=np.int16)


def sintetizar(voz, paragrafos, cfg, pausa_frase, pausa_paragrafo):
    """Sintetiza os parágrafos com pausas entre frases e entre parágrafos."""
    taxa = voz.config.sample_rate
    partes = []
    for i, par in enumerate(paragrafos):
        for trecho in voz.synthesize(par, syn_config=cfg):
            partes.append(np.frombuffer(trecho.audio_int16_bytes, dtype=np.int16))
            partes.append(silencio(pausa_frase, taxa))
        # O primeiro parágrafo é o título do capítulo: pausa maior depois dele
        extra = 1.2 if i == 0 else 0.0
        partes.append(silencio(pausa_paragrafo - pausa_frase + extra, taxa))
    return np.concatenate(partes)


def nome_arquivo(numero, titulo):
    base = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9]+", "_", base).strip("_")
    return f"{numero:02d}_{base}.mp3"


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        exe = shutil.which("ffmpeg")
        if not exe:
            raise SystemExit("ffmpeg não encontrado: instale imageio-ffmpeg ou ffmpeg")
        return exe


def gravar_mp3(ffmpeg, bruto, taxa, destino, metadados, bitrate, capitulos=None):
    """Converte áudio PCM 16 bits mono (arquivo bruto) em MP3 com etiquetas ID3."""
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(taxa), "-ac", "1", "-i", str(bruto)]
    if capitulos:
        cmd += ["-i", str(capitulos), "-map", "0:a", "-map_chapters", "1"]
    for chave, valor in metadados.items():
        cmd += ["-metadata", f"{chave}={valor}"]
    cmd += ["-c:a", "libmp3lame", "-b:a", bitrate, "-id3v2_version", "3", str(destino)]
    subprocess.run(cmd, check=True)


def escapar_meta(texto):
    return re.sub(r"([=;#\\\n])", r"\\\1", texto)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--texto", type=Path, default=PASTA / "2026-10-12_audiolivro_TCC.txt")
    ap.add_argument("--voz", type=Path, required=True, help="modelo .onnx da voz Piper (pt_BR-faber-medium)")
    ap.add_argument("--saida", type=Path, default=PASTA / "audiolivro")
    ap.add_argument("--ritmo", type=float, default=1.05, help="length_scale da Piper; maior = mais devagar")
    ap.add_argument("--bitrate", default="48k")
    ap.add_argument("--faixas", type=int, nargs="*", help="gera só estas faixas (para testes)")
    args = ap.parse_args()

    faixas = ler_faixas(args.texto)
    if args.faixas:
        faixas = [f for f in faixas if f[0] in args.faixas]
    voz = PiperVoice.load(str(args.voz))
    taxa = voz.config.sample_rate
    cfg = SynthesisConfig(length_scale=args.ritmo)
    ffmpeg = ffmpeg_exe()
    total_faixas = len(ler_faixas(args.texto))

    (args.saida / "faixas").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        livro = tmp / "livro.raw"
        capitulos = [";FFMETADATA1"]
        inicio = 0
        nomes = []
        with livro.open("wb") as f_livro:
            for numero, titulo, paragrafos in faixas:
                audio = sintetizar(voz, paragrafos, cfg, pausa_frase=0.35, pausa_paragrafo=0.9)
                # Silêncio inicial: sem ele, alguns tocadores cortam a primeira sílaba
                audio = np.concatenate([silencio(0.5, taxa), audio, silencio(1.5, taxa)])
                bruto = tmp / f"{numero:02d}.raw"
                audio.tofile(bruto)
                audio.tofile(f_livro)
                nome = nome_arquivo(numero, titulo)
                nomes.append(nome)
                gravar_mp3(ffmpeg, bruto, taxa, args.saida / "faixas" / nome, {
                    "title": f"{numero:02d}. {titulo}", "artist": AUTOR, "album": ALBUM,
                    "track": f"{numero + 1}/{total_faixas}", "genre": "Audiobook", "date": "2026",
                    "language": "por",
                }, args.bitrate)
                fim = inicio + len(audio) * 1000 // taxa
                capitulos += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={inicio}", f"END={fim}",
                              f"title={escapar_meta(f'{numero:02d}. {titulo}')}"]
                print(f"faixa {numero:02d}  {(fim - inicio) / 60000:5.1f} min  {titulo}", flush=True)
                inicio = fim

        if not args.faixas:
            meta = tmp / "capitulos.txt"
            meta.write_text("\n".join(capitulos) + "\n", encoding="utf-8")
            gravar_mp3(ffmpeg, livro, taxa, args.saida / "TCC_Gabriel_Mozel_audiolivro.mp3", {
                "title": "Análise de vibrações utilizando machine learning para detecção de degradação de suspensão veicular",
                "artist": AUTOR, "album": ALBUM, "genre": "Audiobook", "date": "2026", "language": "por",
            }, args.bitrate, capitulos=meta)
            (args.saida / "audiolivro.m3u").write_text(
                "#EXTM3U\n" + "\n".join(f"faixas/{n}" for n in nomes) + "\n", encoding="utf-8")
    print(f"total  {inicio / 60000:.1f} min  ->  {args.saida}")


if __name__ == "__main__":
    main()
