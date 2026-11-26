import ipaddress
import socket
from urllib.parse import urlparse

async def validate_public_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http and https URLs are allowed.")
    if not parsed.hostname:
        raise ValueError("A valid hostname is required.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing embedded credentials are not allowed.")
    host = parsed.hostname.lower()
    if host in ("localhost",) or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Local and internal hostnames are not allowed.")

    try:
        records = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
    except socket.gaierror:
        raise ValueError("The website hostname could not be resolved.")

    for record in records:
        ip = ipaddress.ip_address(record[4][0])
        if not ip.is_global:
            raise ValueError("Private, loopback, and non-public IP addresses are not allowed.")

    # Remove fragments; preserve query string.
    return url.split("#", 1)[0]
