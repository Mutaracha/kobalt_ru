# Kobalt RU

**Kobalt RU** — форк [Kobalt](https://github.com/nicoverbruggen/kobalt) (читалки
электронных книг для Kobo на базе CREngine и Qt), добавляющий поддержку формата
**FB2** и **полную русскую локализацию** интерфейса.

> **Форк.** Имя «Kobalt» принадлежит исходному проекту от Nico Verbruggen.
> Это неофициальный форк; он распространяется отдельно от оригинала.
> Оригинальный проект: **https://github.com/nicoverbruggen/kobalt**

Этот репозиторий содержит **только патчи** против upstream Kobalt
`v1.0-beta.11` (commit `9f74370fb41571bc3a338cf979699077067d9c0d`). Исходный код
Kobalt в репозиторий не входит — патчи применяются к чистому экспорту upstream
при сборке.

---

## Состав серии

Серия — `010`…`070` (7 слоёв), применяются строго по порядку:

| # | Патч | Назначение |
|---|------|-----------|
| 010 | ru-localization | Русские строки, роли/ассеты/лицензии шрифтов, UI шрифтов; тесты локали. |
| 020 | fb2-engine-core | Инспекция FB2 и raw-ресурсов, интеграция движка FB2/comics, reference-based notes и numeric labels, lifecycle сессии/кэша, Hybrid-движок. |
| 030 | reader-ui | Окно ридера, swipe/toolbar/settings/menu-status, общая UI/brand/sleep/annotation-презентация, standby-gate. |
| 040 | fb2-binary-access | Streaming binary access к FB2, generation guards, bounded decoded cache, runtime `#id` resolver, persistent disk cache, Kobo preflight, authorized generation. |
| 050 | fb2-gate-telemetry | Identity-gated fingerprint reuse (пропуск полного хэша при подтверждённой записи), per-book slots, drift healing через head/tail samples, opening-phase telemetry. |
| 060 | build-integration | Финальная интеграция CMake/packaging/CI + fork updater guard (`KOBALT_FORK_DISABLE_UPSTREAM_UPDATES`). |
| 070 | fb2-optimizations | Pre-full Hybrid search, cold hash progress bar, дефект-фиксы (B2/B3/B4/B5), hash skip. Холодное открытие −9.1 с (38.6 с вместо 47.7 с). |

---

## Установка (сборка из патчей)

> Требуются: Git, Python 3.9+ и среда сборки Kobalt (CMake, Qt5/Qt6 SDK,
> docker для SDK-образа Kobo). См. [документацию upstream](https://github.com/nicoverbruggen/kobalt).

### 1. Получить исходники upstream

```sh
git clone https://github.com/nicoverbruggen/kobalt.git
cd kobalt
git checkout 9f74370fb41571bc3a338cf979699077067d9c0d
```

### 2. Применить серию патчей по порядку

```sh
PATCHES=/path/to/kobalt-ru/patches   # этот репозиторий
for p in 010-ru-localization 020-fb2-engine-core 030-reader-ui \
         040-fb2-binary-access 050-fb2-gate-telemetry \
         060-build-integration 070-fb2-optimizations; do
  git apply --whitespace=nowarn "$PATCHES/${p}.patch" || { echo "FAIL: $p"; exit 1; }
done
```

> Патчи применяются строго в указанном порядке — каждый следующий опирается на
> предыдущий.

### 3. Собрать

Следуйте инструкциям upstream внутри полученного дерева:
- **Desktop (Linux):** `cd platforms/desktop && cmake --preset linux …`
- **Kobo Qt5/Qt6:** `cd platforms/kobo && cmake --preset qt5 …` (сборка в
  SDK-контейнере, как в upstream CI).

---

## Контрольные суммы

SHA-256 каждого патча приведён в [`patches/series.json`](patches/series.json).
Проверка целостности:

```sh
cd /path/to/kobalt-ru
python3 - <<'PY'
import json, hashlib, pathlib
s = json.load(open('patches/series.json'))
for p in s['patches']:
    f = pathlib.Path('patches') / pathlib.Path(p['path']).name
    actual = hashlib.sha256(f.read_bytes()).hexdigest()
    print(('OK ' if actual == p['sha256'] else 'BAD') + ' ' + p['id'])
PY
```

---

## Что добавляет форк

- **FB2** — бинарный streaming-доступ, raw-ресурсы, persistent disk cache с
  верификацией, identity-gated fingerprint reuse, drift healing, Hybrid-движок.
- **Русская локализация** — строки, шрифты (Noto Serif Display, Shantell Sans,
  Sable), UI шрифтов, locale-тесты.
- **Оптимизации** — холодное открытие FB2 −9.1 с, pre-full Hybrid search.
- **Форк-updater guard** — пакеты форка не обнаруживают и не устанавливают
  поток релизов upstream (входит в патч 060).

## Лицензия

Kobalt распространяется по лицензии upstream (см.
[LICENSE](https://github.com/nicoverbruggen/kobalt) оригинального проекта).
Имя «Kobalt» зарезервировано за исходным проектом; данный форк распространяется
под теми же условиями с указанием авторства Nico Verbruggen.
