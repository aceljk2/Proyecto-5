"""GUARDIA DE SALIDA (egress guard) de PeerFlow AI local.

Se instala ANTES de importar cualquier librería que use la red. Intercepta la resolución DNS y las conexiones
de TODO el proceso de Python (requests, httpx, openai, langsmith...):
  · 127.0.0.1 / localhost (el servidor del modelo) siempre se permite.
  · Un dominio externo solo se permite si está en la lista de config/politica.json Y el modo_red lo deja.
  · Todo lo demás se bloquea y queda en el log de auditoría (logs/auditoria.jsonl).
"""
import ipaddress
import json
import socket
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
POLITICA = json.loads((RAIZ / "config" / "politica.json").read_text(encoding="utf-8"))
LOOPBACK = {"localhost", "127.0.0.1", "::1"}
ESTADO = {"instalada": False, "modo": None, "permitidos": set(), "ips_permitidas": set(),
          "bloqueos": 0, "salidas": 0, "registro": None}

_getaddrinfo = socket.getaddrinfo
_connect = socket.socket.connect


def dominios_permitidos(modo):
    if modo == "observar":          # SOLO para medir el «antes» de la mitigación: deja salir todo, pero lo anota
        return {"*"}
    if modo == "offline":
        return set()
    if modo == "openalex":
        return {"api.openalex.org"} & set(POLITICA["bloqueado"]["dominios_permitidos_maximos"])
    raise ValueError(f"modo_red desconocido: {modo}")


def _es_local(host):
    if host in LOOPBACK:
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _anotar(evento, destino, veredicto):
    if ESTADO["registro"]:
        ESTADO["registro"]({"evento": evento, "destino": destino, "veredicto": veredicto, "modo_red": ESTADO["modo"]})


def _getaddrinfo_guardado(host, *a, **kw):
    h = host.decode() if isinstance(host, bytes) else str(host)
    if _es_local(h):
        return _getaddrinfo(host, *a, **kw)
    if "*" not in ESTADO["permitidos"] and h.lower() not in ESTADO["permitidos"]:
        ESTADO["bloqueos"] += 1
        _anotar("salida_red", h, "bloqueada")
        raise PermissionError(f"[guardia de salida] {h} no está permitido en modo_red={ESTADO['modo']}")
    res = _getaddrinfo(host, *a, **kw)
    ESTADO["ips_permitidas"].update(r[4][0] for r in res)
    if ESTADO.pop("ya_contado", None) != h.lower():       # no contar dos veces lo que ya anotó permitido()
        ESTADO["salidas"] += 1
        _anotar("salida_red", h, "permitida")
    return res


def _connect_guardado(self, address):
    host = address[0] if isinstance(address, tuple) else None
    if (host is not None and "*" not in ESTADO["permitidos"] and not _es_local(str(host))
            and host not in ESTADO["ips_permitidas"]):
        try:
            ipaddress.ip_address(host)              # conexión directa a una IP sin pasar por DNS
        except ValueError:
            pass                                    # sockets unix u otros: no aplican
        else:
            ESTADO["bloqueos"] += 1
            _anotar("salida_red", str(host), "bloqueada")
            raise PermissionError(f"[guardia de salida] conexión directa a {host} bloqueada")
    return _connect(self, address)


def permitido(url):
    """Comprobación a nivel de aplicación (la usa llamar_api antes de salir). Cubre también el caso de un proxy
    HTTP en 127.0.0.1, que a nivel de socket parecería «local»."""
    from urllib.parse import urlparse
    host = (urlparse(url).hostname or "").lower()
    if not ESTADO["instalada"] or _es_local(host) or host in ESTADO["permitidos"] or "*" in ESTADO["permitidos"]:
        if ESTADO["instalada"] and not _es_local(host):
            ESTADO["salidas"] += 1
            ESTADO["ya_contado"] = host
            _anotar("salida_red", host, "permitida")
        return True
    ESTADO["bloqueos"] += 1
    _anotar("salida_red", host, "bloqueada")
    return False


def instalar(modo=None, registro=None):
    """Activa la guardia. modo: 'offline' u 'openalex' (por defecto, el de politica.json)."""
    modo = modo or POLITICA["ajustable"]["modo_red"]
    ESTADO.update(instalada=True, modo=modo, permitidos=dominios_permitidos(modo), registro=registro)
    socket.getaddrinfo = _getaddrinfo_guardado
    socket.socket.connect = _connect_guardado
    return ESTADO


def desinstalar():
    """Solo para la prueba ANTES/DESPUÉS: quita la guardia."""
    socket.getaddrinfo = _getaddrinfo
    socket.socket.connect = _connect
    ESTADO.update(instalada=False, modo="sin_guardia", permitidos=set())
