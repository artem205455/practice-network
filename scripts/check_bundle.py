#!/usr/bin/env python3
"""Check all ten JAR descriptors and class target versions."""
import json, pathlib, re, struct, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
EXPECTED = {"PracticeCore","PracticeArena","PracticeGames","PracticeLobby","PracticeUI","PracticeSocial","PracticeStaff","PracticeProgression","PracticeSecurity","PracticeProxy"}
seen = set()
for p in sorted((ROOT/"build/plugins").glob("*.jar")):
    with zipfile.ZipFile(p) as jar:
        proxy = "velocity-plugin.json" in jar.namelist()
        if proxy:
            doc=json.loads(jar.read("velocity-plugin.json"))
            name,main=doc["name"],doc["main"]
        else:
            doc=dict(re.findall(r"^([a-z]+): (.+)$", jar.read("plugin.yml").decode(), re.M))
            name,main=doc["name"],doc["main"]
        assert name in EXPECTED and name not in seen, name
        assert "${" not in doc["version"]
        major=struct.unpack(">H",jar.read(main.replace(".","/")+".class")[6:8])[0]
        assert major == (69 if proxy else 61), (name,major)
        seen.add(name)
        print(f"{p.name}: valid descriptor, Java class major {major}")
assert seen==EXPECTED, EXPECTED-seen
print("All ten plugin JARs verified.")
