# Practice Network

Original Minecraft 1.8 practice network • infrastructure alpha, **not production-ready**.

Цель: один игровой сервер с оригинальными тренировочными режимами и одна точка входа; не копировать карты, код, оформление или ресурсы других сетей.

## Фундамент

- PandaSpigot 1.8.8 build 228, Java 21 (локально проверен; CI также проверяет Java 17), контейнер 16 GiB (heap 4–14 GiB).
- Velocity 4.4.1 build 1, Java 25, контейнер 4 GiB (heap 1–3 GiB).
- Внешняя MySQL; без Redis и дополнительного игрового контейнера.
- Основная механика и клиент: 1.8.9; ViaVersion для подключения новых версий.
- Смешанный режим аккаунтов — только после успешного тестирования авторизации и forwarding.
- 10 собственных плагинов в едином Gradle 9.2.1 monorepo. Сейчас **только загрузочные каркасы**, игровые режимы ещё не разрабатывались.

## Быстрый старт разработки

Требования: JDK 25, Python 3.11+, интернет к официальным источникам.

```bash
python3 scripts/fetch_artifacts.py api
./gradlew --no-daemon clean build
python3 scripts/check_bundle.py
```

JAR-файлы находятся в `build/plugins/`. На Windows: `gradlew.bat clean build`.

Ни одно стороннее ядро/плагин не распространяется в этом репозитории. Скрипт загружает его в игнорируемую папку `.deps/` и проверяет SHA-256 по `infrastructure/artifacts.lock.json`. Изменившиеся байты (в том числе dev-build) не принимаются автоматически. Gradle wrapper использует SHA-256 официальной дистрибуции.

## CI

- **Build and verify**: сборка всех 10 JAR, проверки class-file и дескрипторов, тест бюджета памяти, отдельная проверка JDBC на временном MySQL, GitHub Artifacts (7 дней).
- **infrastructure compatibility**: ручной запуск матрицы чистого и расширенного стека. Backend запускается только при явном принятии Minecraft EULA в параметрах workflow.
- Результаты CI необходимо дождаться. Зелёная сборка не является доказательством безопасности или прохождения интеграции.

## Документация

- [Архитектура и модули](docs/architecture.md)
- [Отчёт о совместимости](docs/compatibility.md)
- [План безопасного запуска](docs/deployment.md)
- [Проверки перед дальнейшей разработкой](docs/gates.md)

Запрещено публиковать реальные пароли, секреты forwarding, IP-профили, runtime-конфиги, логи игроков, скачанные сторонние JAR и чужие карты. Пользуйтесь тестовыми экземплярами, связанными только с localhost.

## Проверка forwarding

```bash
python3 scripts/fetch_artifacts.py servers --platform backend
python3 scripts/fetch_artifacts.py security
python3 scripts/forwarding_smoke.py --java java --accept-eula
```

Последнюю команду запускайте только после отдельного принятия Minecraft EULA. Она создаёт временный сервер на 127.0.0.1, проверяет BungeeGuard через реальные Minecraft 1.8 login-пакеты, выполняет тесты фактического парсера и удаляет временные секреты и логи. Это не тест авторизации через Velocity, не доказательство безопасности production и не графический клиент.
