# Горизонтальное отражение батареи

По просьбе пользователя общий ui::paintBattery отражает весь значок по горизонтали:
контакт теперь слева, заполнение и молния также отражены. Число процентов и текст
не отражаются. Геометрия занятой области не меняется: ось учитывает выступ контакта
(part(5)), а не только центр прямоугольного корпуса. Painter save/restore ограничивает
transform только значком и сохраняет внешние transforms вызывающего кода.

Все вызовы используют общий renderer: верхний/нижний колонтитул reading_page,
BatteryIndicator в меню, options, preview header_footer_panel, sleep_screen и
sleep_designs. Штатный интерфейс Nickel за пределами Kobalt не изменяется.
Данные батареи, charging state, размеры текста, раскладка меню не меняются.

Изменение включено в основной 050-presentation, file-map и reference amendment
обновлены. Локально 15 series/package tests PASS, 1552 runtime files identical.
CI и визуальная приёмка нового значка на устройстве pending.
