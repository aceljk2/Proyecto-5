"""Empaquetado y verificación (Sección 5).

  python scripts/empaquetar.py            → dist/peerflow-ai-local-u5.zip + dist/SHA256SUMS.txt
  python scripts/empaquetar.py --verificar dist/peerflow-ai-local-u5.zip
Excluye lo que NUNCA debe viajar: .env, logs/, models/, *.db, .venv/, __pycache__/.
"""
import hashlib, sys, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EXCLUIR_DIRS = {".git", ".venv", "venv", "logs", "models", "dist", "__pycache__", ".ipynb_checkpoints"}
EXCLUIR_ARCH = {".env"}


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def empaquetar():
    dist = RAIZ / "dist"; dist.mkdir(exist_ok=True)
    salida = dist / "peerflow-ai-local-u5.zip"
    archivos = sorted(p for p in RAIZ.rglob("*") if p.is_file()
                      and not (set(p.relative_to(RAIZ).parts) & EXCLUIR_DIRS)
                      and p.name not in EXCLUIR_ARCH and p.suffix != ".db")
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for p in archivos:
            z.write(p, Path("peerflow-ai-local") / p.relative_to(RAIZ))
    (dist / "SHA256SUMS.txt").write_text(f"{sha256(salida)}  {salida.name}\n", encoding="utf-8")
    print(f"{len(archivos)} archivos → {salida}\nSHA-256: {sha256(salida)}")


def verificar(zip_path):
    zip_path = Path(zip_path)
    esperado = (zip_path.parent / "SHA256SUMS.txt").read_text(encoding="utf-8").split()[0]
    real = sha256(zip_path)
    with zipfile.ZipFile(zip_path) as z:
        nombres = z.namelist()
    prohibidos = [n for n in nombres if n.endswith("/.env") or "/logs/" in n or "/models/" in n or n.endswith(".db")]
    print(f"Hash esperado: {esperado}\nHash real:     {real}\n→ {'✔ coincide' if esperado == real else '✘ NO coincide'}")
    print(f"Archivos prohibidos dentro del paquete: {prohibidos or 'ninguno ✔'}")
    sys.exit(0 if esperado == real and not prohibidos else 1)


if __name__ == "__main__":
    verificar(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--verificar" else empaquetar()
