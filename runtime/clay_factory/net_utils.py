"""Resilient Cross-Platform HTTPS / TLS & Proxy Failover Helper (macOS + Linux + Colab).

Features:
  - Combines verified root CA bundles (certifi + macOS /etc/ssl/cert.pem + Linux ca-certificates)
    with any custom proxy CA in SSL_CERT_FILE while keeping full TLS certificate verification ON.
  - Dynamically discovers active macOS System HTTP Proxy (`scutil --proxy`) and automatically
    fails over between System Proxy, Environment Proxy (HTTPS_PROXY), and Direct connection on
    timeout / connection error / HTTP 502-504 so VPN port changes NEVER break production jobs!
"""
import os
import platform
import re
import ssl
import subprocess
import time
import urllib.error
import urllib.request
from typing import List, Optional, Tuple

_CACHED_CTX: Optional[ssl.SSLContext] = None
_SYS_PROXY_CACHE: Tuple[float, Optional[str]] = (0.0, None)


def get_ssl_context() -> ssl.SSLContext:
    global _CACHED_CTX
    if _CACHED_CTX is not None:
        return _CACHED_CTX

    ctx = ssl.create_default_context()
    ca_candidates = []
    try:
        import certifi
        ca_candidates.append(certifi.where())
    except Exception:
        pass
    ca_candidates.extend([
        "/etc/ssl/cert.pem",
        "/private/etc/ssl/cert.pem",
        "/etc/ssl/certs/ca-certificates.crt",
        "/etc/pki/tls/certs/ca-bundle.crt",
    ])
    env_ca = os.environ.get("SSL_CERT_FILE", "").strip()
    if env_ca:
        ca_candidates.append(env_ca)

    loaded = set()
    for path in ca_candidates:
        if path and path not in loaded and os.path.isfile(path):
            try:
                ctx.load_verify_locations(cafile=path)
                loaded.add(path)
            except Exception:
                pass

    _CACHED_CTX = ctx
    return ctx


def detect_macos_system_proxy() -> Optional[str]:
    """Read live macOS HTTP proxy from `scutil --proxy` (cached 20s)."""
    global _SYS_PROXY_CACHE
    if platform.system() != "Darwin":
        return None
    now = time.time()
    if now - _SYS_PROXY_CACHE[0] < 20.0:
        return _SYS_PROXY_CACHE[1]
    proxy_url = None
    try:
        out = subprocess.check_output(["scutil", "--proxy"], text=True, timeout=2, stderr=subprocess.DEVNULL)
        en = re.search(r"HTTPEnable\s*:\s*1", out)
        host_m = re.search(r"HTTPProxy\s*:\s*(\S+)", out)
        port_m = re.search(r"HTTPPort\s*:\s*(\d+)", out)
        if en and host_m and port_m:
            proxy_url = f"http://{host_m.group(1)}:{port_m.group(1)}"
    except Exception:
        pass
    _SYS_PROXY_CACHE = (now, proxy_url)
    return proxy_url


def _proxy_candidates(url: str) -> List[Optional[str]]:
    """Return ordered list of proxy URLs (None = direct) for resilient failover."""
    low = url.lower()
    if "127.0.0.1" in low or "localhost" in low:
        return [None]
    cands: List[Optional[str]] = []
    sys_p = detect_macos_system_proxy()
    env_p = (os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY") or "").strip() or None
    # On macOS, live system proxy (`scutil --proxy`) is prioritized because shell env proxies often go stale
    for p in (sys_p, env_p, None):
        if p not in cands:
            cands.append(p)
    return cands


def open_url(req: urllib.request.Request, timeout: float = 30.0):
    """Open URL with full TLS verification and automatic macOS System Proxy / Env Proxy / Direct failover."""
    ctx = get_ssl_context()
    last_err: Optional[Exception] = None
    cands = _proxy_candidates(req.full_url)
    for idx, proxy_url in enumerate(cands):
        proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else {}
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler(proxies),
            urllib.request.HTTPSHandler(context=ctx),
        )
        try:
            return opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            # Fail over to next proxy candidate only on proxy/gateway errors (502/503/504)
            if e.code in (502, 503, 504) and idx + 1 < len(cands):
                last_err = e
                continue
            raise
        except Exception as e:
            last_err = e
            if idx + 1 < len(cands):
                continue
            raise
    if last_err:
        raise last_err
    raise RuntimeError(f"Failed to open URL: {req.full_url}")
