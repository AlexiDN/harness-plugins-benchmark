#!/usr/bin/env python3
"""Allowlist HTTPS proxy: CONNECT to ALLOWED_HOSTS:443 only, everything else 403.

Runs inside the `benchmark-proxy` container (see run.py:ensure_proxy), the only
thing on the internal docker network that can reach the internet. Agent
containers have no route out except through it. Denied hosts are logged, so a
CLI that starts calling a new domain shows up in `docker logs benchmark-proxy`.
"""
import asyncio
import os
import sys

ALLOWED = {h.strip() for h in os.environ.get("ALLOWED_HOSTS", "api.anthropic.com").split(",") if h.strip()}


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        writer.close()


async def handle(client_r, client_w):
    try:
        request = (await client_r.readuntil(b"\r\n\r\n")).decode("latin-1")
        method, target, *_ = request.split("\r\n", 1)[0].split()
        host, _, port = target.rpartition(":")
        if method != "CONNECT" or host not in ALLOWED or port != "443":
            print(f"DENY {method} {target}", file=sys.stderr, flush=True)
            client_w.write(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        up_r, up_w = await asyncio.open_connection(host, 443)
        client_w.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        await asyncio.gather(pipe(client_r, up_w), pipe(up_r, client_w))
    except (ConnectionError, asyncio.IncompleteReadError, OSError, ValueError):
        pass
    finally:
        client_w.close()


async def main():
    server = await asyncio.start_server(handle, os.environ.get("BIND", "0.0.0.0"), 3128)
    print(f"allowing: {sorted(ALLOWED)}", file=sys.stderr, flush=True)
    async with server:
        await server.serve_forever()


asyncio.run(main())
