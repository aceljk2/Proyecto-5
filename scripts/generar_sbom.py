"""SBOM (CycloneDX) del agente: todas las librerías de Python instaladas en el entorno + el modelo y el runtime.

  pip install cyclonedx-bom
  python scripts/generar_sbom.py            → sbom/sbom.cdx.json
Córrelo dentro del .venv del proyecto (recién instalado desde requirements.txt) para que el SBOM sea fiel.
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "sbom" / "sbom.cdx.json"
SALIDA.parent.mkdir(exist_ok=True)
subprocess.run([sys.executable, "-m", "cyclonedx_py", "environment", sys.executable, "--of", "JSON", "-o", str(SALIDA)], check=True)
sbom = json.loads(SALIDA.read_text(encoding="utf-8"))

modelo = {"type": "machine-learning-model", "bom-ref": "modelo-qwen3-4b-int4-ov", "name": "OpenVINO/Qwen3-4B-int4-ov",
          "supplier": {"name": "OpenVINO (Intel) · modelo base Qwen/Qwen3-4B (Alibaba Qwen)"},
          "licenses": [{"license": {"id": "Apache-2.0"}}],
          "externalReferences": [{"type": "website", "url": "https://huggingface.co/OpenVINO/Qwen3-4B-int4-ov"}],
          "description": "INT4_SYM, group_size 128, ratio 1.0, AWQ + scale estimation (NNCF). No se incluye en el repositorio."}
bin_modelo = Path(os.environ.get("MODELO_DIR", r"C:\models\OpenVINO\Qwen3-4B-int4-ov")) / "openvino_model.bin"
if bin_modelo.exists():
    h = hashlib.sha256()
    with open(bin_modelo, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    modelo["hashes"] = [{"alg": "SHA-256", "content": h.hexdigest()}]
runtime = {"type": "application", "bom-ref": "runtime-ovms", "name": "OpenVINO Model Server", "version": os.environ.get("OVMS_VERSION", "ver ovms.exe --version"),
           "licenses": [{"license": {"id": "Apache-2.0"}}],
           "externalReferences": [{"type": "website", "url": "https://github.com/openvinotoolkit/model_server"}]}
sbom.setdefault("components", []).extend([modelo, runtime])
SALIDA.write_text(json.dumps(sbom, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"SBOM con {len(sbom['components'])} componentes → {SALIDA}")
