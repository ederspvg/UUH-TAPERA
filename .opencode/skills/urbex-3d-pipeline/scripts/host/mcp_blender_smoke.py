"""Smoke test for the MCP for Blender server over stdio (no GUI needed).

Spawns: uvx mcp-for-blender  (Blender addon need not be running for the
handshake + tools/list; tool *calls* need the addon server in Blender GUI).

Usage: python mcp_blender_smoke.py [--uvx C:\\Users\\...\\uvx.exe]
"""
import argparse
import json
import os
import queue
import subprocess
import sys
import threading


def reader(proc, q):
    for line in proc.stdout:
        q.put(line.strip())


def send(proc, obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def wait_for(q, want_id, timeout=60):
    while True:
        line = q.get(timeout=timeout)
        if not line:
            continue
        msg = json.loads(line)
        if msg.get("id") == want_id:
            return msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uvx", default=r"C:\Users\eders\.local\bin\uvx.exe")
    args = ap.parse_args()
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               BLENDERMCP_NO_UPDATE_CHECK="1", DISABLE_TELEMETRY="true")
    proc = subprocess.Popen([args.uvx, "mcp-for-blender"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, env=env,
                            bufsize=1)
    q = queue.Queue()
    threading.Thread(target=reader, args=(proc, q), daemon=True).start()
    try:
        send(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "urbex-smoke", "version": "1.0"}}})
        init = wait_for(q, 1)
        assert "result" in init, init
        print("[mcp] initialize OK server=", init["result"].get("serverInfo"))
        send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools = wait_for(q, 2)
        names = [t["name"] for t in tools["result"]["tools"]]
        print(f"[mcp] tools/list OK ({len(names)} tools): {names[:20]}")
        assert names, "no tools returned"
        print("MCP_BLENDER_SMOKE_PASS")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
