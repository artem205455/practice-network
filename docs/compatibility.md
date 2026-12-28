# Compatibility audit — 2026-12-26

Checksums below are hashes of downloaded byte sequences; no duplicate copies of third-party JARs are published. Candidate does not mean compatible.

| Artifact | Exact version / build | SHA-256 | Status |
|---|---|---|---|
| panda | 1.8.8-build-228 | `8cd89465614fa69cb6ce267a85a8f870af2b14224c51732b884f901dd1922794` | Downloaded + ZIP/checksum verified |
| velocity | 4.4.1-build-1 | `b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78` | Downloaded + ZIP/checksum verified |
| panda-api | 1.8.8-R0.1-20251003.170525-12 | `37d032ad2a1492cdc2801d71924b43353627839f72e9eb8953f8640beb634b6e` | Downloaded + ZIP/checksum verified |
| velocity-api | 4.4.1 | `2ee1cd2e2d91939d23cb77ad3ded826aad107fb1c4ca837e76d180a3e3f3cb6b` | Downloaded + ZIP/checksum verified |
| viaversion | 5.13.2 | `76868b1f77c0dfafe844120ff8048e26f899b21e3e8e1653111e4ffdff7cf67e` | Downloaded + ZIP/checksum verified |
| packetevents | 2.15.0+spigot | `dbb8c7220f8ba5ef693e1d3c2296d42845d6a6d707a39ad5ab8599cceee92295` | Downloaded + ZIP/checksum verified |
| luckperms-bukkit | v5.5.71-bukkit | `49cecb66fa1fd22a133039a490e9c1e5095a238e7cd66eb9d2a16fe6c897550d` | Downloaded + ZIP/checksum verified |
| luckperms-velocity | v5.5.71-velocity | `a3ac92ef4e29fd87a4d706dc92445fd946f1caf1d33526ca18422a62554fa18a` | Downloaded + ZIP/checksum verified |
| skinsrestorer | 15.12.7 | `d0e39d8bb2032e53a23ef9c9fc19bc2b8d0c08a130e28a77a9754089b4a1ccc3` | Downloaded + ZIP/checksum verified |
| worldedit | 6.1.9 | `5a7b88f6f75b4a0b6efd47ae03e9c26a2036ecd122b03a45ca635dde386d6186` | Downloaded + ZIP/checksum verified |
| grim | 2.3.74 | `3ac71c0b6ef8ab586c1dd3ab4c0b3254394ef39d048e4985efb2898b9fef628c` | Downloaded + ZIP/checksum verified |
| limboapi | Dev-build 168688d | `92c5da4415a2f4ad9431fb60a071cda23a5c9665533ad4fe7706064b24cb3955` | Downloaded + ZIP/checksum verified |
| limboauth | Release 1.1.14 | `2502680c0c4cdfc51881e12c19cab2d2b666ab554f6056fa35458bb0f273480e` | Downloaded + ZIP/checksum verified |
| limbofilter | Dev-build 486fd84 | `4df74cecde3a20c3ddd9238c4ca7e8a116d09e51d618ef29f5877cd5564011eb` | Downloaded + ZIP/checksum verified |
| spark | spark-1.10.203-bukkit.jar | `f4948df44d89d238ec9b3d862ef88441efa7662ba3d7099b4f85b23bc5f1e4b7` | Downloaded + ZIP/checksum verified |
| mysql-driver | 9.5.0 | `f2ca3dfaf00d4aa311470db7ea3051962944ba0cb60005a2f75467549c39f425` | Downloaded + ZIP/checksum verified |

## Runtime evidence (local)

- **PASS:** Gradle 9.2.1 (official distro SHA-256 checked), JDK 25 compilation; all ten JAR descriptors and class majors verified (61 Java 17, 69 Java 25). Container-budget self-test passed.
- **PASS:** bare Velocity 4.4.1 / Java 25: PracticeProxy loaded, listening on localhost, status requests for protocols 47 and 777 returned a response. Not client login.
- **PASS (startup only):** candidate Velocity + LimboAPI 1.2.0 dev 168688d, LimboAuth 1.1.14, LimboFilter dev 486fd84 1.1.19, LuckPerms Velocity, SkinsRestorer, PracticeProxy. Initial attempts failed with DNS/PKIX dependency-fetch errors. With the executor’s configured proxy and both certificates from its existing trust bundle, all six plugin descriptors loaded; LuckPerms successfully enabled (H2), LimboAPI reported Loaded, LimboFilter generated captcha, SkinsRestorer identified version 15.12.7 and proxy reached Done (24.91 s) listening locally without initialization ERROR. No client login, MySQL auth or status ping with candidates demonstrated. No changed TLS validation or production configuration.
- **PASS (pre-EULA bootstrap only):** PandaSpigot build 228 on JDK 17 downloaded vanilla, patched and reported Starting minecraft server version 1.8.8. Stopped at the EULA notice with eula=false. Backend plugin enablement NOT tested.
- **NOT RUN:** real client login, MySQL service (no local Docker), backend forwarding validation, Grim functional tests, load/anti-bot tests. EULA confirmation is required for backend smoke; integration workflow is manual.
- **Known risks:** Grim issue https://github.com/GrimAnticheat/Grim/issues/2904 (26.3 client on 1.8.8); BungeeGuard issue https://github.com/lucko/BungeeGuard/issues/124. LimboAPI/Filter dev-build links can change: hashes are verified and mismatch stops downloads, never silently updates.
- **Status:** production deployment is blocked. CI does not contain real secrets; it uses temporary local MySQL credentials. GitHub CI not executed yet until repository is created.

## Sources

- Exact artifact URLs, version and SHA-256: [lockfile](../infrastructure/artifacts.lock.json).
- https://docs.papermc.io/velocity/server-compatibility/
- https://github.com/hpfxd/PandaSpigot
- https://github.com/ViaVersion/ViaVersion/wiki/Installation

## Follow-up — 2026-12-28

- **PASS:** BungeeGuard release v1.4.0 (embedded descriptor says 1.4-SNAPSHOT), official release SHA-256 matched `f2f3a3df266b0d3cc241f67bf87d6cdb6f12ecd0d556bd8e07a5e58dcf7e1d47`.
- **PASS:** Java 21 / PandaSpigot build 228, temporary localhost backend, Minecraft EULA explicitly accepted by the owner. Nine custom bootstrap plugins enabled; BungeeGuard selected the native PlayerHandshakeEvent. Actual 1.8 protocol TCP tests: direct login, missing token, wrong token, duplicate token returned login-disconnect packet 0; valid disposable token returned login-success packet 2. No real Velocity/authentication/Minecraft graphical client was involved.
- **PASS:** Eight Java checks using real BungeeGuard parser and Panda runtime classes, including token stripping, rotation, default config rejection, native listener linkage.
- **FIX REQUIRED:** Panda's `Server.Spigot.getConfig()` returns Bukkit config, not Spigot config. BungeeGuard reads that method; with only spigot.yml set it shuts down. Setting `settings.bungeecord: true` in both files (Spigot config-version 8) passed the actual local protocol checks. Do not remove the real Spigot setting.
- **BLOCKED:** official plugged.host OpenAPI schema was available; authenticated GET /api/client/servers returned Cloudflare HTTP 403 / 1010. No server changes, credentials or API response bodies published and no bypass attempted. The current hosted Velocity 4.4.2-SNAPSHOT, auth, external MySQL and real proxy-to-backend connection remain unverified.
- **PASS (full backend candidate startup):** PandaSpigot 228 on Java 21, nine custom backend modules plus ViaVersion 5.13.2, PacketEvents 2.15.0, LuckPerms 5.5.71, WorldEdit 6.1.9, spark 1.10.203 and GrimAC 2.3.74. First attempt failed because Java did not use the executor's configured network proxy; after using the existing proxy and CA bundle, GrimAC flagged the default ViaVersion placement rotation option. After setting `fix-1_21-placement-rotation: false`, startup finished without initialization errors (8.653s), and actual localhost status pings for protocols 47/777 returned responses. This does not establish client login compatibility, anti-cheat accuracy, or combined operation with BungeeGuard.
- **PASS (GitHub CI):** https://github.com/artem205455/practice-network/actions/runs/52301743996 — build + mysql completed successfully, including actual disposable MySQL JDBC probe, 10 JARs, bare Velocity startup and artifact upload.
