#!/usr/bin/env python3
"""Isolated localhost-only startup/ping test. Does not prove authentication or gameplay."""
import argparse, json, os, pathlib, re, shutil, socket, struct, subprocess, tempfile, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
def varint(number):
    data=bytearray()
    while number >= 128:
        data.append((number & 127)|128); number >>= 7
    data.append(number); return bytes(data)
def read_varint(sock):
    n=0
    for i in range(5):
        b=sock.recv(1)
        if not b: raise EOFError("unexpected disconnect")
        n |= (b[0]&127) << (7*i)
        if b[0]&128 == 0: return n
    raise ValueError("invalid varint")
def read_exact(sock,n):
    if not 0<=n<=1048576: raise ValueError("invalid packet length")
    data=bytearray()
    while len(data)<n:
        b=sock.recv(n-len(data))
        if not b: raise EOFError()
        data.extend(b)
    return bytes(data)
def ping(port, protocol):
    host=b"localhost"
    handshake=b"\x00"+varint(protocol)+varint(len(host))+host+struct.pack(">H",port)+b"\x01"
    with socket.create_connection(("127.0.0.1",port),timeout=4) as s:
        s.sendall(varint(len(handshake))+handshake+b"\x01\x00")
        size=read_varint(s)
        if size>1048576 or read_varint(s)!=0: raise ValueError("not a status packet")
        return json.loads(read_exact(s,read_varint(s)))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("component",choices=["backend","proxy"])
    parser.add_argument("--candidates",action="store_true")
    parser.add_argument("--java",required=True)
    parser.add_argument("--accept-eula",action="store_true")
    parser.add_argument("--cache",type=pathlib.Path,help="Optional local PandaSpigot patch cache")
    args=parser.parse_args()
    if args.component=="backend" and not args.accept_eula:
        parser.error("Backend startup needs explicit Minecraft EULA acceptance")
    lock=json.loads((ROOT/"infrastructure/artifacts.lock.json").read_text())["artifacts"]
    selected=[e for e in lock if e["platform"]==args.component and e["kind"] in ("candidate", "diagnostic", "builder")] if args.candidates else []
    root=ROOT/".runtime"; root.mkdir(exist_ok=True)
    work=pathlib.Path(tempfile.mkdtemp(prefix=f"smoke-{args.component}-",dir=root))
    plugins=work/"plugins"; plugins.mkdir()
    if args.cache:
        if args.component != "backend": parser.error("--cache is backend-only")
        shutil.copytree(args.cache, work/"cache")
    for jar in (ROOT/"build/plugins").glob("*.jar"):
        if (jar.name.startswith("PracticeProxy-")) == (args.component=="proxy"):
            shutil.copy(jar,plugins)
    for e in selected: shutil.copy(ROOT/".deps"/args.component/e["filename"],plugins)
    if args.component=="backend" and args.candidates:
        # GrimAC declares this ViaVersion default incompatible (false positives/bypasses).
        via=plugins/"ViaVersion"; via.mkdir(exist_ok=True)
        (via/"config.yml").write_text("fix-1_21-placement-rotation: false\n")
    port=25575 if args.component=="proxy" else 25576
    if args.component=="proxy":
        (work/"velocity.toml").write_text(f'config-version = "2.9"\nbind = "127.0.0.1:{port}"\nonline-mode = true\nplayer-info-forwarding-mode = "none"\nforwarding-secret-file = "forwarding.secret"\n[servers]\npractice = "127.0.0.1:25576"\ntry = ["practice"]\n[forced-hosts]\n')
        server=ROOT/".deps/proxy/velocity.jar"
    else:
        (work/"eula.txt").write_text("eula=true\n")
        (work/"server.properties").write_text(f"server-ip=127.0.0.1\nserver-port={port}\nonline-mode=true\nlevel-type=FLAT\ngenerate-structures=false\nspawn-protection=0\nview-distance=3\n")
        server=ROOT/".deps/backend/panda.jar"
    log=work/"startup.log"
    print("Startup log:",log.relative_to(ROOT),flush=True)
    cmd=[args.java,"-Xms256M","-Xmx1536M","-jar",str(server)]
    if args.component=="backend": cmd.append("nogui")
    with log.open("wb") as out:
        process=subprocess.Popen(cmd,cwd=work,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+180
            while time.monotonic()<deadline:
                if process.poll() is not None: raise RuntimeError(f"server exited {process.returncode}")
                text=log.read_text(errors="replace")
                if "Done (" in text:
                    time.sleep(3)
                    break
                time.sleep(1)
            else: raise TimeoutError("startup did not finish")
            text=log.read_text(errors="replace")
            if re.search(r"Couldn't pass ProxyInitializeEvent|Error occurred while enabling|Could not load .+\.jar|Unable to load dependency|UnsupportedClassVersionError|NoSuchMethodError|\bERROR\]",text):
                raise RuntimeError("initialization error detected; inspect startup.log")
            expected=["PracticeProxy"] if args.component=="proxy" else ["PracticeCore","PracticeArena","PracticeGames","PracticeLobby","PracticeUI","PracticeSocial","PracticeStaff","PracticeProgression","PracticeSecurity"]
            for name in expected:
                if f"{name} scaffold initialized" not in text: raise RuntimeError(f"Missing startup marker for {name}")
            for protocol in (47, 777):
                result=ping(port, protocol)
                if "version" not in result: raise RuntimeError("Missing version response")
                print(f"Status ping protocol {protocol}: {result['version']}")
            print(f"{args.component} startup smoke passed; login/game mechanics NOT tested.")
        finally:
            if process.poll() is None:
                try:
                    process.stdin.write(b"shutdown\n" if args.component=="proxy" else b"stop\n")
                    process.stdin.flush()
                    process.wait(timeout=15)
                except (BrokenPipeError, subprocess.TimeoutExpired):
                    process.terminate()
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired: process.kill(); process.wait()
if __name__=="__main__": main()
