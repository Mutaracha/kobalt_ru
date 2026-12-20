# Beta10 — актуальная проверка устройства

Пакет: **[1da4445c / CI45491097786](https://github.com/Mutaracha/kobalt_ru/actions/runs/45491097786/artifacts/14965972454)**.
Все jobs серии/native selected regressions/Qt5/package/qemu PASS, не all-variant/device PASS.
Сохранить полный профиль при закрытом Kobalt; не очищать кэши/данные для обновления.

## FB2: целевой шаг выполнен

Пользователь прислал `test & diagnostic/1da4445c/diagnostics.zip` (74e25306).
[Результаты038](../archive/beta11/patch-series/038-1da4445c-layout-evidence.md): первые manual
A1/A2 reasons2 (style-hash), повтор A1 disk-hit reasons0 и paginate10ms; после нового
startup preload A1 снова reasons2. Это подтверждает работу новой диагностики и
возможность disk-layout reuse, но не закрывает причину межзапускного изменения hash.

Повторять A1→A2→A1, cold A/B или reboot-матрицу сейчас не нужно. Следующая работа
на host: hash constituents и separate-process reproduction. Новая runtime-правка
по этому upload ещё не сделана, ускорение не обещано. FB2 Home preload остаётся включён.

## Визуальная проверка при случае

«О приложении»: Kobalt — Instrument Serif regular, не Monotype Corsiva. RU-префикс
закрытия/заголовки остаются Monotype Corsiva. Исправление общее для About/opening/exit.
Полная новая Corsiva family и menu-status toggle ещё не включены.

## Уже принято

Exit-wordmark, cache-cleanup wording и persistence OFF после reboot подтверждены.
Сохранение/чтение кэша подтверждено, но повторная вёрстка — отдельная незакрытая проблема.
Не очищать данные и не ослаблять layout/source compatibility guards ради времени.

Источники: [4d9985e2](../archive/beta11/patch-series/036-4d9985e2-device-review.md),
[каталог](../../test%20%26%20diagnostic/README.md).

## Host продолжение, без нового device-update

037 добавил отдельные cold/warm процессы и сохранение hash evidence в CI.
[Host результаты039](../archive/beta11/patch-series/039-host-cross-process-cache-probe.md):
short/long warm reasons0, changed-width reasons16, source isolation PASS; device fault
не воспроизведён. f6c68d26 test-only, installing generated package не является новым
диагностическим шагом. На устройстве пока оставаться на1da4445c. Следующее действие
на host — реальные input/fonts/settings и startup/manual ordering.

## Текущий visual-only package

[2c1914e3/CI45596424824](https://github.com/Mutaracha/kobalt_ru/actions/runs/45596424824/artifacts/15012959489):
RU Noto Serif Display Condensed Regular+Italic вместо Corsiva; Kobalt Instrument Serif
не меняется. Проверить settings tabs на clipping, обычную italic подпись opening,
About и closing wordmark. Кэш не очищать; timing matrix сейчас не требуется.
Это font presentation update, не FB2 cache-speed fix. Новый полный Monotype task отозван.

## Актуальный FB2 diagnostic gate:833c8e28

[Пакет CI45599360375](https://github.com/Mutaracha/kobalt_ru/actions/runs/45599360375/artifacts/15014992792),
[новые поля/границы042](../archive/beta11/patch-series/042-layout-input-observation.md).

- Logs ON, Accurate, прежние файлы/fonts/layout/cache. Ничего не очищать.
- Вручную A1 → дождаться чтения → закрыть книгу в Home; затем так же A2.
- Дождаться завершения закрытия, закрыть Kobalt штатно, перезагрузить устройство.
- Вручную A1 и A2 тем же порядком с закрытием, затем export diagnostics.
- Stopwatch необязателен. Эти opens нужны для snapshot before/after process restart,
  не новой cold/reboot timing-матрицы. Листать страницы/менять layout не требуется.

Первые старые cache checks могут иметь saved_inputs_valid=false; после priming/save
нужен actual saved snapshot. Metadata не используется для принятия layout. Old compatible
cache может один раз дополнительно записаться при закрытии, без repagination. Все CI jobs
PASS, device acceptance pending. Noto Regular+Italic/Instrument brand unchanged от2c1914e3.

## Последний gate после upload214bf213: visual-only7566324a

[Пакет](https://github.com/Mutaracha/kobalt_ru/actions/runs/45607993683/artifacts/15018104913),
[043](../archive/beta11/patch-series/043-214bf213-font-inventory-and-optical-scale.md).
Проверить balance «Закрыть Kobalt»: RU Noto85%, Instrument wordmark unchanged.
Проверить другие Noto widgets/tabs и hint «Подготовка к чтению». Italic semantics
сохранены, classic Sans/book typography не менялись. Кэш не очищать; новый timing run
не нужен. Late disk hits из upload all inputs match; initial font_list mismatch не
объяснён конкретной face/path. Уточнить timing reboot устно, без требования повтора.

## Reboot clarification and transition to Hybrid correctness

User confirms the late fast A1/A2 pair followed reboot. Do not ask that chronology
question again or repeat the cache timing matrix. Save/read/disk-layout reuse after
reboot accepted as observed; earlier font_list difference is residual, not a fixed bug.
Hybrid044 tests pass (CI45613247416), host-only test additions; no device update needed.
Remaining targeted notes/images/resource-backed revoke/session-count gates in
[044](../archive/beta11/patch-series/044-hybrid-correctness-gates.md). Keep7566324a for visual gate.

## Current visual package3aeb9efb (supersedes7566324a)

[Qt5](https://github.com/Mutaracha/kobalt_ru/actions/runs/45629224994/artifacts/15029143933),
all selected CI gates PASS. RU Playful: Shantell Sans Italic instead of upright Caveat,
verify ordinary labels/settings/list clipping and real cursive appearance. Switch Classic/EN
for isolation. Noto85%/Instrument Kobalt visual balance still pending. No cache clearing or
timing matrix; font inventory change may legitimately invalidate an old layout once.
Bounded Hybrid automated gates complete: [046](../archive/beta11/patch-series/046-hybrid-session-gates.md).

## Current packagefd9a70ac: RU reading roles058

[Qt5](https://github.com/Mutaracha/kobalt_ru/actions/runs/45636420364/artifacts/15034715785),
CI all jobs PASS. [048](../archive/beta11/patch-series/048-ru-reading-font-roles.md).
Check RU default Literata, Bookish Lora, Noto Serif selection/Publisher generic text;
excluded/replaced names absent in RU pickers, English unaffected. Check sleep-letter
and HTML export typeface. Shantell/Noto decorative visual gates remain pending.
No timing matrix/cache clearing. Font/layout change may legitimately cause one reflow.
