# Прогон `6394cba2`: время открытия после поворота раскладки

Дамп `external/reports/archive/beta12/6394cba/diagnostics.zip` (журнал 2 396 строк, 152,9 с),
`source_commit 6394cba2`, Qt 5.2.1, прошивка 4.38.23852, большая FB2
(443 страницы в портрете, 561 в альбоме).

## Что было

| время | событие | числа |
|---|---|---|
| 14:43:06 | поворот в альбом | `fb2-startup-plan {slice:true, place_window:true, cache_hit:false, layout_fits:false}` |
| 14:43:07 | окно | `crengine-render-split pages 61, total_ms 1037`, кадр на 14:43:08 (`+1.9 с`), `hybrid-adoption page 5 → 5, place_kept` |
| 14:43:49 | целая книга в альбоме в фоне | `crengine-render-split pages 561, total_ms 15 957`, `full-document-ready 561` |
| 14:43:55 | подмена | `hybrid-adoption page 10 → 10, place_kept`, `header-state 12/561` |
| 14:44:07 | закрытие | `document-cache-save {saved:true}` — сохранена **альбомная** раскладка |
| 14:44:14 | открытие в портрете | `fb2-startup-plan {cache_hit:true, layout_fits:false, slice:false}` |
| 14:44:29 | перекладка | `crengine-render-split pages 443, total_ms 15 208`, `open-end 15 651 мс` |
| 14:44:31 | книга на экране | `reader-shown total_ms 20 306` |

Поворот и фоновая сборка отработали как задумано: окно за 1,9 с, место
удержано, целая книга альбома достроена в фоне и сохранена. Медленным оказалось
**следующее открытие**: `layout_fits:false` (раскладка альбомная, страница
портретная), но окно не взяли — `slice:false`.

## Почему окно не взяли

Условие стартового окна требовало пустой сохранённой позиции:

```cpp
const bool candidate = chapterMode() && (!openedFromCache_ || !cachedLayoutFits)
        && (placeWindow
            || (!saved.contains("koblaze_first_spine_item")
                && saved.value("position").toString().isEmpty()))
```

У обычного открытия из библиотеки позиция есть (`saved_position:true`), поэтому
окно отказывалось, и книга перекладывалась целиком: 15,2 с до кадра, 20,3 с до
показанной книги. Ошибка в моей же правке `6394cba2`: она учитывала только
случай без позиции.

## Что сделано

Патч 070 (сборка `892935dc`): окно берётся и при сохранённой позиции, и
**начинается с её символа** — `textBefore(position)` возвращает смещение в той
же системе координат, что `sliceFirst_`/`sliceEnd_` (её же использует переход по
проценту и `linkDestination`), поэтому первый кадр — страница читателя, без
прыжка после открытия.

Сборка целой книги не задета: в ней `saved.remove("position")` и явные
`koblaze_first_spine_item`/`last` (`explicit_window:true`), то есть ни одно из
условий окна не выполняется — что и видно в журнале: её план на 14:43:33 имел
`slice:false`.

В план добавлены `slice_first_char` (с какого символа начало окна) и
`slice_position_ms` (сколько стоил `textBefore`).

## Что смотреть в следующем журнале

- открытие в другом размере: `fb2-startup-plan {layout_fits:false, slice:true,
  slice_first_char:<не 0>}`, `open-end` 2–4 с вместо 15,7, кадр на странице
  читателя, затем `hybrid-adoption` с `place_kept:true`;
- открытие в том же размере: `layout_fits:true`, окно не нужно, около 3,4 с;
- `slice_position_ms` — если `textBefore` на кэше дорог (больше секунды),
  позицию надо запоминать в кэше, а не считать заново.
