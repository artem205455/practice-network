# Readiness gates

Все gate должны иметь evidence: версия, SHA-256, дата, тестовый сценарий, фактический результат. Отдельно проверять Java/API и клиентское подключение. Не называть статусный ping проверкой входа.

- [x] Скачаны и закреплены два ядра, API и 11 сторонних плагинов.
- [x] Реально собраны 10 кастомных bootstrap JAR и проверен bytecode/descriptors.
- [x] Чистый Velocity 4.4.1 на Java 25: startup и status ping 47/777.
- [x] PandaSpigot Java 17: патчер, запуск до проверки EULA и версия 1.8.8.
- [ ] PandaSpigot 1.8.8 на Java 17: полный старт и загрузка 9 модулей (EULA).
- [x] Полный прокси-стек: локальный startup без исключений после настройки доверенного сетевого окружения. Не проверены вход/авторизация или внешний MySQL.
- [ ] Полный backend-стек запускается без исключений.
- [ ] JDBC CI: соединение, транзакции; production MySQL не использовать в публичном CI.
- [ ] Проверка реальных клиентов 1.8.9, 1.12.2, 1.16.5, 1.20.x, 1.21.x, 26.3: login, chat, инвентарь, блокирование мечом, отключение; проверить безопасные ограничения протоколов.
- [ ] Лицензионный аккаунт и offline-аккаунт: регистрация, login, reconnect, конфликт никнейма, UUID, скины.
- [ ] Backend защищён токеном и сетевой изоляцией; вход напрямую отклонён.
- [ ] GrimAC: проверка легитимных GodBridge/Telly/Reduce, отсутствие ложных банов; новая версия клиента не отключается.
- [ ] Локальная воспроизводимость по хешам; GitHub Actions green.
- [ ] Только затем начинать игровое ядро и нагрузочные тесты.

## Follow-up gates — 2026-12-28

- [x] PandaSpigot full local startup on Java 21 with nine custom bootstrap plugins and BungeeGuard v1.4.0 (owner accepted EULA).
- [x] Local TCP login packets protocol 47: accepted valid disposable forwarding token and rejected four unauthorized handshakes.
- [x] Actual upstream parser checks (8); documented PandaSpigot Bukkit/Spigot config mismatch.
- [ ] Production proxy/backend end-to-end, external MySQL, authentication, all third-party backend stack and external direct-login rejection. Official API denied access; no production changes.
- [x] Full backend candidate startup on Java 21 (separate from guard-specific run), including ViaVersion, PacketEvents, LuckPerms, WorldEdit, GrimAC and spark; fixed ViaVersion placement rotation setting.
- [x] GitHub Actions build + temporary MySQL probe passed (run 52301743996).
