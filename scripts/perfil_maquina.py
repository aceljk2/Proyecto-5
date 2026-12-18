"""Perfil de la máquina (Sección 1 del video): CPU, RAM y dispositivos que ve OpenVINO (CPU / GPU / NPU).
Uso:  python scripts/perfil_maquina.py      → también lo guarda en reporte/u5_perfil_maquina.json"""
import json, platform
from pathlib import Path
import psutil

perfil = {"sistema": f"{platform.system()} {platform.release()} ({platform.version()})",
          "cpu": platform.processor() or platform.machine(),
          "nucleos_fisicos": psutil.cpu_count(logical=False), "hilos": psutil.cpu_count(logical=True),
          "ram_total_gb": round(psutil.virtual_memory().total / 2**30, 1),
          "ram_libre_gb": round(psutil.virtual_memory().available / 2**30, 1), "openvino": {}}
try:
    import openvino as ov
    core = ov.Core()
    perfil["openvino_version"] = ov.get_version()
    for d in core.available_devices:
        info = {"nombre": core.get_property(d, "FULL_DEVICE_NAME")}
        if d.startswith("GPU"):
            try:
                info["memoria_gb"] = round(core.get_property(d, "GPU_DEVICE_TOTAL_MEM_SIZE") / 2**30, 1)
            except Exception:
                pass
        perfil["openvino"][d] = info
except Exception as e:
    perfil["openvino"] = {"error": f"{type(e).__name__}: instala openvino (pip install openvino) para listar GPU/NPU"}

print(json.dumps(perfil, indent=2, ensure_ascii=False))
salida = Path(__file__).resolve().parent.parent / "reporte" / "u5_perfil_maquina.json"
salida.parent.mkdir(exist_ok=True)
salida.write_text(json.dumps(perfil, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"\nGuardado en {salida}")
