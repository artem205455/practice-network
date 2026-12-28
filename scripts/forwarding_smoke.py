#!/usr/bin/env python3
"""Actual localhost PandaSpigot login packet checks with BungeeGuard. Never contacts production."""
import argparse
import json
import pathlib
import secrets
import shutil
import socket
import struct
import subprocess
import tempfile
import time
import uuid
from smoke import ROOT, varint, read_varint, read_exact

def string(value):
    raw = value.encode()
    return varint(len(raw)) + raw

def frame(payload):
    return varint(len(payload)) + payload

def login(port, hostname):
    with socket.create_connection(("127.0.0.1", port), timeout=10) as sock:
        sock.settimeout(15)
        sock.sendall(frame(b"\x00" + varint(47) + string(hostname) +
                           struct.pack(">H", port) + b"\x02"))
        sock.sendall(frame(b"\x00" + string("PracticeProbe")))
        length = read_varint(sock)
        packet = read_exact(sock, length)
        return packet[0]  # 1.8 login disconnect=0, success=2; compression disabled.

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--java", required=True)
    p.add_argument("--accept-eula", action="store_true")
    p.add_argument("--cache", type=pathlib.Path, help="Optional existing local Panda cache")
    args = p.parse_args()
    if not args.accept_eula:
        p.error("Explicit EULA acceptance required")
    runtime = ROOT / ".runtime"
    runtime.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="forwarding-", dir=runtime) as temp:
        work = pathlib.Path(temp)
        plugins = work / "plugins"
        guard = plugins / "BungeeGuard"
        guard.mkdir(parents=True)
        shutil.copy(ROOT / ".deps/backend/BungeeGuard-1.4.0.jar", plugins)
        for jar in (ROOT / "build/plugins").glob("*.jar"):
            if not jar.name.startswith("PracticeProxy-"):
                shutil.copy(jar, plugins)
        if args.cache:
            shutil.copytree(args.cache, work / "cache")
        token = secrets.token_hex(32)
        (guard / "config.yml").write_text(
            "allowed-tokens:\n  - \"" + token + "\"\n"
            "no-data-kick-message: \"Proxy required\"\n"
            "invalid-token-kick-message: \"Proxy authentication failed\"\n")
        (work / "eula.txt").write_text("eula=true\n")
        (work / "spigot.yml").write_text("config-version: 8\nsettings:\n  bungeecord: true\n")
        # PandaSpigot getConfig() exposes bukkit.yml, which BungeeGuard checks.
        # The actual forwarding switch remains in spigot.yml above. Both must be true.
        (work / "bukkit.yml").write_text("settings:\n  connection-throttle: -1\n  bungeecord: true\n")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        (work / "server.properties").write_text(
            f"server-ip=127.0.0.1\nserver-port={port}\nonline-mode=false\n"
            "level-type=FLAT\ngenerate-structures=false\nview-distance=3\n"
            "network-compression-threshold=-1\nspawn-protection=0\n")
        log = work / "private.log"
        with log.open("wb") as out:
            proc = subprocess.Popen([args.java, "-Xms256M", "-Xmx1536M", "-jar",
                str(ROOT / ".deps/backend/panda.jar"), "nogui"], cwd=work,
                stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT)
            try:
                deadline = time.monotonic() + 180
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise RuntimeError("PandaSpigot exited during startup")
                    log_text = log.read_text(errors="replace")
                    if "Done (" in log_text:
                        break
                    time.sleep(1)
                else:
                    raise RuntimeError("PandaSpigot startup timeout")
                if "Using Paper's PlayerHandshakeEvent" not in log_text:
                    for line in log_text.splitlines():
                        if "BungeeGuard" in line or "Exception" in line:
                            print(line.replace(token, "[REDACTED]")[:400], flush=True)
                    raise RuntimeError("Guard native handshake listener not detected")
                print("PASS: PandaSpigot startup and BungeeGuard native listener", flush=True)
                expected = ("PracticeCore", "PracticeArena", "PracticeGames", "PracticeLobby", "PracticeUI", "PracticeSocial", "PracticeStaff", "PracticeProgression", "PracticeSecurity")
                for plugin in expected:
                    if f"{plugin} scaffold initialized" not in log_text:
                        raise RuntimeError(f"Missing startup marker: {plugin}")
                print("PASS: nine custom backend bootstrap plugins enabled", flush=True)
                prefix = "localhost\0" + "127.0.0.1\0" + str(uuid.uuid4()) + "\0"
                def prop(value): return {"name":"bungeeguard-token","value":value}
                cases = [
                    ("direct login", "localhost", 0),
                    ("missing token", prefix + "[]", 0),
                    ("wrong token", prefix + json.dumps([prop(secrets.token_hex(32))]), 0),
                    ("duplicate token", prefix + json.dumps([prop(token),prop(token)]), 0),
                    ("valid token", prefix + json.dumps([prop(token)]), 2),
                ]
                for name, hostname, expected in cases:
                    result = login(port, hostname)
                    if result != expected:
                        raise RuntimeError(f"{name}: expected login packet {expected}, got {result}")
                    print(f"PASS: {name} (packet {result})", flush=True)
                cache = work / "cache/patched_1.8.8.jar"
                if cache.is_file():
                    subprocess.run([args.java, "--class-path",
                        str(cache) + ":" + str(ROOT / ".deps/backend/BungeeGuard-1.4.0.jar"),
                        str(ROOT / "infrastructure/ForwardingProbe.java")], check=True)
            except Exception:
                # Never print the raw runtime log: upstream can include handshake values.
                sanitized = log.read_text(errors="replace")
                if "Using Paper's PlayerHandshakeEvent" not in sanitized:
                    for line in sanitized.splitlines():
                        if "BungeeGuard" in line or "Exception" in line or "config" in line.lower():
                            print(line.replace(token, "[REDACTED]")[:400], flush=True)
                print("Startup markers: version=", "Starting minecraft server version 1.8.8" in sanitized,
                      "guard=", "Using Paper's PlayerHandshakeEvent" in sanitized,
                      "done=", "Done (" in sanitized, flush=True)
                raise
            finally:
                if proc.poll() is None:
                    try:
                        proc.stdin.write(b"stop\n"); proc.stdin.flush()
                        proc.wait(timeout=20)
                    except (BrokenPipeError, subprocess.TimeoutExpired):
                        proc.kill(); proc.wait()
if __name__ == "__main__":
    main()
