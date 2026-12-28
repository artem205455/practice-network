# Deployment — заблокирован до прохождения gates

## Целевые контейнеры

Backend: 16 GiB, Java 21 (локально проверен), аргументы -Xms4G -Xmx14G -jar pandaspigot.jar nogui.
Proxy: 4 GiB, Java 25, аргументы -Xms1G -Xmx3G -jar velocity.jar.
Это стартовые параметры; тест CI использует намного меньший heap. MySQL отдельная, предоставлена хостингом. Порты 80/8080 не требуются. Использовать выданные TCP-порты.

## Forwarding и авторизация

PandaSpigot 1.8.8 не следует считать совместимым с современным forwarding Paper. На shared hosting одного spigot.yml bungeecord=true недостаточно. Публичный запуск запрещён, пока не выполнено одно из условий: приватная сеть/ACL хоста плюс проверка токена; или проверенный совместимый BungeeGuard-совместимый backend-адаптер, с ограничением доступа к игровому порту на уровне хоста по возможности. PracticeSecurity пока пустой scaffold.

Velocity имеет встроенную отправку BungeeGuard-токена; backend должен проверять его до доверия UUID/IP/правам. Секреты генерируются отдельно при установке, запрещено публиковать или копировать их в CI. Проверить прямой вход, недействительный токен, неверный UUID, отсутствие токена; все должны отклоняться. Не подменять современный протокол legacy без защиты.

Смешанная авторизация: проверенные аккаунты проходят штатную проверку Mojang, остальные регистрируются/входят через Limbo, если эта связка пройдёт тесты. Нельзя разрешить занять ник подтверждённого пользователя. До успешной авторизации нет маршрутизации на игровой backend. Требуются проверка прав, устойчивый UUID, rate limit, тест переподключения и 2FA администрации. **Не включать offline-mode в production сейчас.**

## MySQL

Для каждого сервиса отдельный пользователь с минимальными правами; отдельные таблицы/схемы где доступны; внешние пароли только в переменных окружения хостинга. Использовать TLS с проверкой сертификата где поддерживается. Не использовать root. Ссылочные документы: https://docs.papermc.io/velocity/security/ и https://docs.papermc.io/velocity/player-information-forwarding/.

Сборка и тестирование: [README](../README.md). Публичная установка заблокирована.

## Verified native guard candidate (2026-12-28)

PandaSpigot build 228 on Java 21 passed actual local protocol-47 login tests with BungeeGuard v1.4.0. Use only the hash-locked artifact. In PandaSpigot, set `settings.bungeecord: true` in **both** spigot.yml (config-version 8) and bukkit.yml, because the upstream plugin reads the Bukkit config through Panda's legacy Spigot API. The actual forwarding switch is still the spigot.yml setting. Use a unique high-entropy secret; remove all default allowed tokens. Set Velocity's `player-info-forwarding-mode = "bungeeguard"`. Only deploy while the backend is isolated or stopped, then verify the guard is active before routing players. BungeeGuard is a bearer token, not encryption or a network ACL; request source-IP restrictions/private networking from the host and protect the token in transit and at rest. Never upload raw BungeeGuard logs (misformed handshakes may contain sensitive values).

LimboAuth 1.1.14 candidate: do not enable mixed login until real auth tests pass. Use strict premium mode, never classify Mojang/rate-limit API errors as cracked accounts, enable TOTP, require a strong minimum password of at least 12 characters, use stable UUIDs and enforce unique identity. The local generated config uses H2 and defaults to disabling SSL for network storage: change only after verifying the MySQL endpoint, TLS trust and connector semantics; do not copy the example password or expose credentials. Dedicated MySQL account, no root. Test both account types, nick collision, wrong password, cooldown, reconnect and backend isolation.

Official API: https://panel.plugged.host/api (OpenAPI: https://panel.plugged.host/openapi.json). Cloudflare error 1010 blocked authenticated server listing on 2026-12-28. No remote config was altered. An independent read-only preflight from an authorized network is available in `scripts/hosting_audit.py`; enter the key interactively, never in a command line or repository. It selects the two exact allocations and requests database counts without passwords.

GrimAC 2.3.74 explicitly flags ViaVersion 5.13.2 default `fix-1_21-placement-rotation: true` as incompatible. Set it to `false` in `plugins/ViaVersion/config.yml` before startup. Full backend candidate startup passed locally after this fix. Real anti-cheat exercises and mixed login remain gates.
