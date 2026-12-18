"""Exposición de red (Sección 4): ¿quién escucha y en qué dirección? 127.0.0.1 = solo esta máquina; 0.0.0.0 = toda la red.
Complementa (no reemplaza) a:  netstat -ano | findstr LISTENING   (Windows)"""
import psutil

print(f"{'proceso':22s} {'PID':>7s}  {'escucha en':22s} exposición")
for c in psutil.net_connections(kind="inet"):
    if c.status != psutil.CONN_LISTEN:
        continue
    try:
        nombre = psutil.Process(c.pid).name() if c.pid else "?"
    except psutil.Error:
        nombre = "?"
    if not any(k in nombre.lower() for k in ("ovms", "python")):
        continue
    ip, puerto = c.laddr.ip, c.laddr.port
    expo = "solo local ✔" if ip in ("127.0.0.1", "::1") else "EXPUESTO a la red ✘"
    print(f"{nombre:22s} {c.pid or 0:>7d}  {ip + ':' + str(puerto):22s} {expo}")
