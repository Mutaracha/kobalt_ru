# Beta11 — 27 конфликтных файлов: решения и границы проверки

Исторический разбор первого кандидата. Пользователь позже подтвердил работу
страниц в меню и выбрал NV Sable вместо KF Sable. Актуальный FB2/comics срез:
[beta11-fb2-epub-audit.md](beta11-fb2-epub-audit.md). Diff ниже относится к первому кандидату.

Это **27 файлов с текстовым конфликтом**, а не 27 согласованных продуктовых решений. Таблица описывает итог экспортированной серии, не утверждает исчерпывающую аппаратную проверку. Исходный audit остаётся неизменным.

| № | Файл | Итог объединения / замечание |
|---|---|---|
| 1 | `assets/fonts/ebook-supplemental.json` | Сохранены supplemental fonts beta11 и добавлены supplied KF Sable. Совместное присутствие NV/KF Sable требует исправления списка после согласования. |
| 2 | `assets/manifest.json` | Объединены assets beta11 и RU/UI/font assets форка. |
| 3 | `platforms/desktop/CMakeLists.txt` | Перенесены fork build/tests в desktop CMake beta11. |
| 4 | `platforms/kobo/CMakeLists.txt` | Сохранены bootstrap/payload targets beta11 и fork provenance/assets/tests. |
| 5 | `platforms/kobo/package.cmake` | Принята новая упаковка bootstrap в KoboRoot.tgz, reader+assets в releases/current/package; добавлена provenance. |
| 6 | `platforms/source-info.cmake` | Адаптирована экспортируемая версия и build number к beta11. |
| 7 | `src/app/about/about_page.cpp` | Перенесена RU презентация страницы About на структуру beta11; OTA блокируется отдельно updater guard-ом. |
| 8 | `src/app/reader/panels/choice_screen.cpp` | Объединены новый font preview API и fork локализация/оформление. |
| 9 | `src/app/reader/settings/appearance_panel.cpp` | Перенесены fork controls внешнего вида на новые beta11 widgets/API. |
| 10 | `src/app/reader/settings/interface_style.h` | Новая схема icon style + color beta11 объединена с RU font/theme choices и миграцией старых preferences. |
| 11 | `src/app/reader/settings/settings_panel.cpp` | Объединены fork settings/скрытые функции, dark/comics и новые настройки beta11, включая MenuBookProgress. Нужна пользовательская проверка доступности и размещения. |
| 12 | `src/app/reader/views/navigation.cpp` | Сохранена новая progress strip/Minimal/Standard навигация beta11 и fork toolbar/status integration. |
| 13 | `src/app/reader/window/reader_annotations.cpp` | Адаптированы fork annotation callbacks/object names к beta11. |
| 14 | `src/app/reader/window/reader_build.cpp` | Перенесены fork menu-status toggle, dark/comics toolbar, settings bindings; beta11 names/API использованы для upstream controls. |
| 15 | `src/app/reader/window/reader_refresh.cpp` | Перенесены fork refresh/sleep/menu status; обновлён refresh API. Наличие логики не доказывает доступность на устройстве. |
| 16 | `src/app/reader/window/reader_text_presets.cpp` | Перенесены fork text preset/locale font roles и beta11 layout handling. |
| 17 | `src/engine/blaze/adapter/engine_document.cpp` | Объединены engine beta11 и FB2/comics/font/cache guards; PageDrawBuffer используется вынесенным общим типом. |
| 18 | `src/engine/blaze/adapter/engine_document.h` | Согласованы engine declarations с объединённой реализацией и вынесенным PageDrawBuffer. |
| 19 | `src/engine/blaze/adapter/reader_alignment.cpp` | Обновления numeric element IDs beta11 объединены с FB2 semantic exclusions. |
| 20 | `src/engine/blaze/adapter/reader_beautifier.cpp` | Обновления numeric element IDs beta11 объединены с FB2 semantic exclusions. |
| 21 | `src/engine/blaze/adapter/reader_source.cpp` | Объединён source parsing beta11 с fork publication/FB2 semantics. |
| 22 | `src/engine/blaze/crengine/src/lvfntman.cpp` | Сохранены font engine beta11 и fork font integration. |
| 23 | `src/reading/appearance_settings.cpp` | Объединены новые preferences/defaults/cleanup beta11 и fork typography/comics/locale settings. |
| 24 | `src/reading/appearance_settings.h` | Сохранены новые appearance keys beta11 и fork comics key; итог 41. Regression completeness обновлён до41. |
| 25 | `src/reading/features.h` | Сохранён новый MenuBookProgress и добавлены fork DarkMode/Comics; итог11 flags. |
| 26 | `src/reading/reader_session.cpp` | Объединены beta11 session/render lifecycle и fork Hybrid/comics/save-position policies. |
| 27 | `tests/model/font_sources.cpp` | Сохранены beta11 content-addressed fonts tests и fork firmware-byte identity regression. |

## Неподтверждённые расхождения

- Пользователь сообщил дубль Sable. В manifest реально есть NV_Sable и KF_Sable с разными SHA256. RU alias NV Sable → KF Sable есть, но это не гарантирует уникальность строк каталога. Нужна проверка фактических family names; удалять пользовательские файлы нельзя.
- Пользователь не нашёл настройку страниц в меню. В исходниках есть и новый upstream MenuBookProgress, и старый fork reading_menu_status / rrMenuStatusToggle. Нельзя объявлять вопрос закрытым по наличию кода: необходимо уточнить, какой элемент отсутствует, и проверить его UI wiring.
- Default нового меню — Minimal, Standard содержит progress strip. Это изменение видимого поведения нужно было явно представить пользователю.
- Переводы104 новых ключей внесены без отдельного согласования. Список вынесен в beta11-translation-review.md;33 старых RU строки требуют сверки с изменившимся English.

## Точный diff итогового кандидата относительно pristine beta11 по этим файлам

Это не журнал ручных действий: это воспроизводимая разница upstream → экспорт семи слоёв. Изменения objectName могут занимать значительную часть diff.

### assets/fonts/ebook-supplemental.json

```diff
--- upstream/assets/fonts/ebook-supplemental.json
+++ fork/assets/fonts/ebook-supplemental.json
@@ -441,6 +441,26 @@
       "file": "NV_Zilla_Slab-BoldItalic.ttf",
       "collection": "extra",
       "sha256": "917e26cd646fdcdfd39854432e4e895d94212652b2e3f07a98651eade281c1d7"
+    },
+    {
+      "file": "KF_Sable-Bold.ttf",
+      "sha256": "9e60de78be46979863819944836e0678ce87752904231eb2db68d552af851c1e",
+      "collection": "user-supplied-ebook-fonts"
+    },
+    {
+      "file": "KF_Sable-Italic.ttf",
+      "sha256": "b3a1519fdf77a708606bf42e6f20bcd6819ed6db4f25176a499be88f75ace45e",
+      "collection": "user-supplied-ebook-fonts"
+    },
+    {
+      "file": "KF_Sable-BoldItalic.ttf",
+      "sha256": "c2623b0d0c7394edfe2a21a3f176ae6ac30eabcf5c9224a156477623687e13d9",
+      "collection": "user-supplied-ebook-fonts"
+    },
+    {
+      "file": "KF_Sable-Regular.ttf",
+      "sha256": "417e589beacfbc270493a58ac9af8689272bd9cac314eecaf0ebec7be21e09e5",
+      "collection": "user-supplied-ebook-fonts"
     }
   ]
 }
```

### assets/manifest.json

```diff
--- upstream/assets/manifest.json
+++ fork/assets/manifest.json
@@ -116,6 +116,16 @@
       "size": 280180
     },
     {
+      "path": "fonts/NotoSerifDisplay_Condensed-Italic.ttf",
+      "sha256": "6ba708fbcf00c8f4cca6be85662b0258df05596a58e684f59d3497f26e945cef",
+      "size": 447160
+    },
+    {
+      "path": "fonts/NotoSerifDisplay_Condensed-Regular.ttf",
+      "sha256": "f72663e6fc3ee44b7dc1503e49fcec79200a6d9b4277ced3acf12518da67b490",
+      "size": 430852
+    },
+    {
       "path": "fonts/NotoSerifGeorgian-Bold.ttf",
       "sha256": "6d30bd1fd83882002cab9da8e3fadb6bbe86fc710913a07305b3aea861de007a",
       "size": 64396
@@ -171,6 +181,16 @@
       "size": 1567080
     },
     {
+      "path": "fonts/ShantellSans-BoldItalic.ttf",
+      "sha256": "c2edbd7060f88a5daee67d0143507a6d54c3748805882b72bac61ef64050712d",
+      "size": 408200
+    },
+    {
+      "path": "fonts/ShantellSans-Italic.ttf",
+      "sha256": "ae42adb94b1f8eb0385fd1bacbfe8c2c9d686aaa4495388537e7863fc76f537a",
+      "size": 408028
+    },
+    {
       "path": "fonts/ebook-core.json",
       "sha256": "893dcd514c3e2bff17bb4e317cf8dbc8edc43ad07e2eefbbc61f71ff47b44419",
       "size": 5845
@@ -377,8 +397,8 @@
     },
     {
       "path": "fonts/ebook-supplemental.json",
-      "sha256": "1b5474596b4b7bd18008aeda4ed54ea30264592c83de26ba1069a2c6c5ab7228",
-      "size": 14577
+      "sha256": "d1a718694b1d52947839d9fb174679f8b8d59e87bdf938ef66599e66096a4792",
+      "size": 15308
     },
     {
       "path": "fonts/ebook-supplemental/Cartisse-Bold.ttf",
@@ -399,6 +419,26 @@
       "path": "fonts/ebook-supplemental/Cartisse-Regular.ttf",
       "sha256": "8eac77e6acca81acea6d7d40ca09994984ac69ee0a06141917a9fd3ed9b99282",
       "size": 199520
+    },
+    {
+      "path": "fonts/ebook-supplemental/KF_Sable-Bold.ttf",
+      "sha256": "9e60de78be46979863819944836e0678ce87752904231eb2db68d552af851c1e",
+      "size": 270880
+    },
+    {
+      "path": "fonts/ebook-supplemental/KF_Sable-BoldItalic.ttf",
+      "sha256": "c2623b0d0c7394edfe2a21a3f176ae6ac30eabcf5c9224a156477623687e13d9",
+      "size": 287200
+    },
+    {
+      "path": "fonts/ebook-supplemental/KF_Sable-Italic.ttf",
+      "sha256": "b3a1519fdf77a708606bf42e6f20bcd6819ed6db4f25176a499be88f75ace45e",
+      "size": 286044
+    },
+    {
+      "path": "fonts/ebook-supplemental/KF_Sable-Regular.ttf",
+      "sha256": "417e589beacfbc270493a58ac9af8689272bd9cac314eecaf0ebec7be21e09e5",
+      "size": 270068
     },
     {
       "path": "fonts/ebook-supplemental/NV_Adelph-Bold.ttf",
```

### platforms/desktop/CMakeLists.txt

```diff
--- upstream/platforms/desktop/CMakeLists.txt
+++ fork/platforms/desktop/CMakeLists.txt
@@ -108,7 +108,10 @@
     "${source}/assets/assets.cpp" "${source}/assets/bundled_fonts.cpp" "${source}/assets/font_catalog.cpp"
     "${source}/assets/system_fonts.cpp"
     "${source}/support/diagnostics.cpp" "${source}/support/main_thread.cpp"
+    "${source}/support/locale.cpp" "${source}/support/debug_language.cpp"
     "${source}/publication/publication.cpp" "${source}/publication/zip_resource.cpp"
+    "${source}/publication/publication_fb2.cpp"
+    "${source}/publication/fb2_resources.cpp"
     "${source}/publication/zip_resource_file.cpp"
     "${source}/publication/resource_cache.cpp" "${source}/publication/local_resources.cpp"
     "${source}/publication/image_policy.cpp"
@@ -493,7 +496,7 @@
             endif()
         endforeach()
     endfunction()
-    foreach(check teardownRemovesApplicationFilter settingsTeardownReleasesConfirmation settingsChoiceSheetReusesRows settingsFontSheetReusesRows interfaceFontSections settingsChoiceFitsAfterResize appearancePreviewInterruptsEstimate appearanceTeardownStopsPanelCallbacks shutdownFinalSaveTimesOut
+    foreach(check teardownRemovesApplicationFilter settingsTeardownReleasesConfirmation settingsChoiceSheetReusesRows settingsFontSheetReusesRows interfaceFontSections settingsChoiceFitsAfterResize appearancePreviewInterruptsEstimate appearanceTeardownStopsPanelCallbacks fb2ComicsPreviewRoundTrip shutdownFinalSaveTimesOut
             backgroundWriteFailureRetriesWithoutCountingPause backgroundCheckpointStopsBeforeOtherCallbacks standaloneReadingHistory navigationDismissalWaitsForPanel uneditedPanelTransitions lightReplacesDefaultMenu appearanceApplyOnNavigation appearanceRelayoutPreservesPassage
             overflowClosesCurrentPanel appearanceSettingsRetainsDraft appearanceWriteFailureRetainsDraft
             appearanceSleepRetainsDraft appearanceFailedPreviewDismisses appearanceApplyFailureCanExit
@@ -504,13 +507,13 @@
             searchHighlightClearsOnReflow
             settingsOrientationHandoff exactRotationLock rotationRoundTripKeepsReadingResponsive sleepRequestFreezesOrientationBeforeHandoff closePublishesHeldOrientationBeforeBackgroundPaint
             closeRestoresOrientationBeforeBackgroundPaint rotationOwnership readerUsesSelectedSleepScreen
-            closedReaderDoesNotSaveSleepScreen usbDoesNotSaveSleepScreen sleepScreenFollowsDecimalPercentages usbSavesBeforeReleaseWithinDeadline persistedSleepScreenRejectsStaleAndDamagedFrames
+            closedReaderSavesOnlyCoverBackdrop usbDoesNotSaveSleepScreen sleepScreenFollowsDecimalPercentages usbSavesBeforeReleaseWithinDeadline persistedSleepScreenRejectsStaleAndDamagedFrames
             homeSleepScreenRequiresUnambiguousLastBook homeSleepScreenSkipsUnreadBook homeSleepScreenSkipsFinishedBook nativeOpeningStatus
             sleepScreenUpdatesWhilePluggedIn sleepWidgetsKeepTimeAcrossSessionTimeout sleepWidgetsUseLocalDay sleepWidgetsUseSavedDay sleepPowerOffWithoutCoverKeepsDesign sleepRandomStatusUntilWake sleepCustomPowerOffUsesItsOwnLook sleepCustomPowerOffRedrawsItsWallpaper sleepCustomEditorShowsTheCover activityCoverReplacement sleepKobaltFolderStaysOutOfNickelLibrary sleepPrivateBookOverridesEveryDesign sleepPrivateBookRetainsNeutralFrameWhenHandoffFails sleepPrivatePreviewsHideBookPixels sleepPrivateBookCloseSavesAnonymousDesign sleepScreenDimsOnlyItsOwnedPage sleepTilesRepaintOnlyTheirArea sleepDesignsRepaintOnlyTheirStatus sleepPillOmitsUnknownProgress sleepMetadataStaysInsideItsLayout sleepLetterPreservesLiteralPlaceholders sleepBackdropsUsePortrait sleepHandoffKeepsPortraitDirection sleepRefreshUsesDisplayedContent sleepClassifiesReaderOverlay
             sleepSnapshotMatchesTheDisplayedPage
             sleepSnapshotReplacesEachClockWithoutChangingTheReadingPage sleepTimeLeftUsesHoursAboveTwoHours sleepTimeLeftApproximate timeRemainingFormatShared
             sleepScreenDefaultsMigrateOnce sleepPngOverlaysUseEitherFolder sleepNativePreviewFollowsSettings sleepSettingsShowWhereToAddPngs sleepGalleryCancelsInterruptedPresses sleepGreetingEditor sleepOverlayUsesTheDimmedPage sleepCoverFitsWithoutCroppingOrDimming
-            sleepCoverDecodingIsBoundedAndHonorsSourceCancellation wifiStatus readingTimeStatsVisibility readingTimeStatus remoteKeyActivityRequiresActiveReading
+            sleepCoverDecodingIsBoundedAndHonorsSourceCancellation wifiStatus readingMenuStatusToggle readingTimeStatsVisibility readingTimeStatus remoteKeyActivityRequiresActiveReading
             textPresetsWithoutOpeningWait panelsAfterBackgroundWork closeWithoutWaitingForHost finishChoiceSurvivesSleepAndRequiresActiveReader finishPromptPersistence progressPercentagesAgree kosyncAccountGating kosyncSignInValidation kosyncOpening kosyncAutoApplyForward kosyncNetwork kosyncBackgroundWifi kosyncWifiRelease kosyncMoments minuteClock clockRestsWithoutConsumers clockAsksPaceForTimeLeft liveBatteryIndicators headerFooterSlotOptions turnSkipsHiddenControls idleTimers readerStandbySetting wifiPowerSaver wifiPowerSaverAtSleep kosyncManualToolbar kosyncManualConnection kosyncDialogResume kosyncInvalidPosition kosyncFailure kosyncMissingProgress kosyncMetadata kosyncPasswordSleep kosyncSleepSavesSyncTime kosyncPause kosyncFinal nativeProgressWaitsForSleep appearanceRetryCooldown closeWithUnusableSettings automaticUpdateOnOpen recoveryNoticeAfterFirstPage benchmarkNoticeAfterRun activityBatchesAndLowBattery shutdownFinalSave developmentOptions developmentStateReports annotationExportHandoff annotationExportOwnerDestruction
             progressChoiceKeepAndGo progressChoiceWaitsForSettings progressChoiceWaitsForBookmarks
             finishedSyncWithoutPositionKeepsLocalReading
@@ -764,7 +767,7 @@
             target_compile_definitions(kobalt-${name}-tests PRIVATE
                 KOBALT_TEST_ASSET_ROOT="${KOBALT_ASSETS}" KOBALT_FONT_DIRECTORY="${KOBALT_ASSETS}/fonts"
                 KOBALT_INSTALLED_FONTS)
-            if(check MATCHES "^(vertical_spacing|large_toc|links|search|chapter_parity|page_estimate|bookmark_session|document_cache)$")
+            if(check MATCHES "^(comics|comics_layout|fb2_engine|vertical_spacing|large_toc|links|search|chapter_parity|page_estimate|bookmark_session|document_cache)$")
                 target_compile_definitions(kobalt-${name}-tests PRIVATE KOBALT_TEST_ZIP="${KOBALT_TEST_ZIP}")
             endif()
             if(check MATCHES "^(search|reading_book|legacy_profiles)$")
@@ -824,15 +827,17 @@
     endfunction()
     kobalt_regressions(model storage_assets android_assets android_light profile_storage legacy_profiles record_writer main_thread reading_history bookmark_store custom_pins highlight_store annotation_database appearance_settings text_presets header_footer
         resource_cache reading_pace reading_speed engine_activity
-        local_resources zip_resource diagnostics crash_reports dictionary_store image_damage page_pixels
+        local_resources fb2_cache_session zip_resource diagnostics crash_reports dictionary_store image_damage page_pixels
         logical_word_counter brightness_gesture qt_compat page_refresh_regions screen_refresh plain_archive reading_progress
         library kosync sync_coordinator annotation_draft chapter_progress style_sample_cache preview_store save_wait saved_words reading_activity)
-    kobalt_regressions(model font_axes touch_rotation)
+    kobalt_regressions(model font_axes touch_rotation strings_locale)
     kobalt_regressions(platform reader_orientation font_sources system_fonts nickel_dictionary_selection
         nickel_reading_pace_cache nickel_save_trace nickel_account nickel_session_calls nickel_session_volume nickel_book_menu nickel_font_scale native_progress native_sync_network native_dialog_overlay native_lifecycle standby_input standby_diagnostics usb_removal page_transition_native page_animation)
+    kobalt_regressions(engine fb2_engine comics_layout comics)
     kobalt_regressions(engine epub_compatibility large_toc vertical_spacing source_index location_round_trip engine_contract text_sample page_estimate layout_interrupt spine_window chapter_slices chapter_parity fast_surfaces fast_shaping columns advanced_text paragraph_spacing beautifier alignment indentation page_layout vertical_writing mathml line_breaking
         css_class_index compiled_hyphenation fallback_styles svg_limits image_proportions figure_layout whitespace links search word_selection reader publisher_markup local_reader document_word_count document_cache alternate_layout)
-    kobalt_regressions(component ui acknowledgments kosync_ui)
+    kobalt_regressions(component ui acknowledgments kosync_ui comics_ui reader_controls)
+    kobalt_regressions(component ru_control_ui debug_language_ui fork_presentation)
     target_sources(kobalt-page-animation-tests PRIVATE "${KOBALT_ROOT}/platforms/kobo/display/page_animation.cpp")
     target_include_directories(kobalt-page-animation-tests PRIVATE "${KOBALT_ROOT}" "${source}")
     target_link_libraries(kobalt-ui-tests PRIVATE Qt6::GuiPrivate)
@@ -858,6 +863,10 @@
     # `light`, `fast` and `integration` must not appear in one because the lane
     # presets filter on them.
     set(kobalt_test_areas
+        "reading:^model[.]fb2-cache-session$"
+        "reading:^engine[.](fb2-engine|comics-layout|comics)$"
+        "settings:^component[.](ru-control-ui|comics-ui|reader-controls|debug-language-ui|fork-presentation)$"
+        "settings:^model[.]strings-locale$"
         "gallery:^(build\\.screenshotBooks|desktop\\.(gallery.*|phoneFrame|primaryViews))$"
         "evaluation:^(build\\.(loadLock|eval-device-outcomes)|desktop\\.(scenarioCacheRemoval|scenarioResultFile|timingEvents|fastLocateText|deviceChecks)|platform\\.scenario-sleep|lifecycle\\.benchmarkNoticeAfterRun)$"
         "kosync:^(lifecycle\\.(kosync.*|wifi.*)|desktop\\.(fastKosyncChoice|kosyncChoice|syncChoiceView)|model\\.(kosync|sync-coordinator)|component\\.kosync-ui|platform\\.native-sync-network)$"
@@ -867,7 +876,7 @@
         "images:^(desktop\\.imageViewer|engine\\.(image-proportions|svg-limits)|resource\\.image-policy)$"
         "viewport:^(platform\\.reader-orientation|desktop\\.(viewport.*|bookmarkRibbonSafeArea|fullWidthPanels)|engine\\.alternate-layout|lifecycle\\.(rotationOwnership|settingsOrientationHandoff|exactRotationLock|rotationRoundTripKeepsReadingResponsive|sleepRequestFreezesOrientationBeforeHandoff|close.*Orientation.*)|ui\\.libraryCanvasFollowsViewport|model\\.touch-rotation)$"
         "display:^(platform\\.page-(animation|transition-native)|desktop\\.(pageAnimationCompatibility|pageAnimationDarkMode|softwarePageAnimations|refreshPreview|boox.*)|ui\\.(pageTurnFrames|boox.*|libraryThemeSurface|.*Paints.*|openingFirstPaintCallback|openingLogoSplash|openingCoverDamage|openingCoverDisabled|openingMessages|openingHandoffLayout|continuationHintClears|hidingSelectionMenuKeepsDamageCompact|keyboardDamageStaysApartFromEditor|navigationPressKeepsDamageInItsTab|navigationRefreshKeepsOverlayAndPanelPolicies)|model\\.(screen-refresh|page-refresh-regions|image-damage|page-pixels)|lifecycle\\.(appearanceOpeningDoesNotRepaintToolbar|navigationDismissalWaitsForPanel))$"
-        "chrome:^(lifecycle\\.(readingTimeStatsVisibility|layoutTimeEndsWhenWholeBookIsReady|readingTimeStatus|liveBatteryIndicators|headerFooterSlotOptions|clock.*|minuteClock|idleTimers|timeRemainingFormatShared|exit.*|closeGuard.*)|model\\.header-footer|desktop\\.(headerFooter.*|menuBookProgress|menuCountsPagesWithoutTurn|percentageFormat|batteryPercentageOnly|largeInterfaceScale.*|desktopControls|deviceZoom|openingFollowsPreviewScale|liveTextSize)|ui\\.(chapterPageSurvivesLongTitles|batteryTextAlignment|readingStripChangesLeaveBodyUnpainted))$"
+        "chrome:^(lifecycle\\.(readingMenuStatusToggle|readingTimeStatsVisibility|layoutTimeEndsWhenWholeBookIsReady|readingTimeStatus|liveBatteryIndicators|headerFooterSlotOptions|clock.*|minuteClock|idleTimers|timeRemainingFormatShared|exit.*|closeGuard.*)|model\\.header-footer|desktop\\.(headerFooter.*|menuBookProgress|menuCountsPagesWithoutTurn|percentageFormat|batteryPercentageOnly|largeInterfaceScale.*|desktopControls|deviceZoom|openingFollowsPreviewScale|liveTextSize)|ui\\.(chapterPageSurvivesLongTitles|batteryTextAlignment|readingStripChangesLeaveBodyUnpainted))$"
         "library:^(desktop\\.(library.*|resourceFolders|restartFinishedBooks)|ui\\.library.*|model\\.library)$"
         "input:^(ui\\.(paged.*|pageTurnTapFilter|pageTurnFilterSeparatesInputClocks|hold.*|fontHoldCancellation|canvas.*|cancelledCanvasTouchRestoresSlider|listPressFeedback|optionAndSwatchPressFeedback)|desktop\\.(navigation|swipeChoices|pageSwipes|buttonMapping|buttonMappingActions|buttonMappingFollowsRotation|buttonMappingUnavailable|largeToc|chapterGroups|contentsReturn|mainTextBoundaries|mainTextChapterAnchors|mainTextSplitChapterEnd|illustratedNavigation|printedPageNavigation|hardwarePageButtons\\..*|wordSelection\\..*|touchCursor.*|annotationTwoFingerTapConsumesWholeSequence|annotationRightClickRejectsChords)|lifecycle\\.(pageTurnTimingIgnoresNoopNavigation|pageButtonsAfterTouchUseDeliveryTime|pageFrameDuringHold|pageImageDuringHold|pageGestureBurstIgnoresRapidTurns|remoteKeyActivityRequiresActiveReading))$"
         "links:^(desktop\\.(links|inpageFootnotes|footnote.*|revealedLinkPress|linkDiscoveryStrip|tappableLinks|bookmarkCornerLinks)|engine\\.(links|search|word-selection)|lifecycle\\.(staleSearchReplyIgnored|searchScopesAndPagination|searchSurvivesReflow|searchHighlightClearsOnReflow))$"
@@ -875,10 +884,10 @@
         "fonts:^(desktop\\.(publisherFontDefault|fontPagingClearsCaptions|interfaceFontSizeLimit|kfFontVariants|opticalSize)|ui\\.fontSelectionDoesNotToggle|model\\.font-axes|platform\\.(font-sources|system-fonts)|resource\\.resource-provider)$"
         "progress:^(desktop\\.(graphMode|activity.*|mainTextHybridRanges|fastBookEnd|fastFirstNavigateJump|fastProgressSurfaces|hybridCountsPages|hybridColumnPairs|hybridNavigateHandoff|hybridReopensCounted|hybridFooterAfterMarginReflow)|lifecycle\\.(activityCoverReplacement|progress.*|hybridTurnPreparationDuringExit|finish.*|developmentOptions|nativeProgressWaitsForSleep)|model\\.(reading-activity|reading-pace|reading-speed|reading-progress|chapter-progress|logical-word-counter)|engine\\.(document-word-count|large-toc)|platform\\.(native-progress|nickel-reading-pace-cache))$"
         "storage:^(model\\.(storage-assets|android-assets|profile-storage|legacy-profiles|record-writer|main-thread|save-wait|reading-history)|session\\.reading-book|lifecycle\\.(closeWaitsFor.*|closeWritesPositionBeforeNativeTime|closeWithoutWaitingForHost|slowCloseSave|sleepCancelsPendingExit|preSleepCloseAcknowledgedAfterWake|retryFailedSaveAfterWake|closeRetriesRequiredNativeSaves|closeWithUnusableSettings|sleepWritesPositionBeforeNativeTime|background.*|standaloneReadingHistory|revokedNativeDrainRetainsLocalSave|quitAfterFailedLocalSaveRetry|appearanceRetryCooldown|automaticUpdateOnOpen|recoveryNoticeAfterFirstPage|activityBatchesAndLowBattery)|desktop\\.(sameProcessReadersDoNotRecoverEachOther|standaloneHistorySourceKeys|desktopProfileReset)|platform\\.nickel-(event|reading)-save)$"
-        "sleep:^(lifecycle\\.(sleep.*|readerStandbySetting|readerUsesSelectedSleepScreen|closedReaderDoesNotSaveSleepScreen|usb.*|persistedSleepScreen.*|homeSleepScreen.*|pageTurnsResumeWhenReaderIsShownAfterSleep|shutdownFinalSave.*|teardownRemovesApplicationFilter)|platform\\.(shutdown|sleep-persistence|kobo-power-screen|usb-removal|native-lifecycle)|desktop\\.(deviceEmulation|sleepRandomStatusSelection)|model\\.engine-activity)$"
+        "sleep:^(lifecycle\\.(sleep.*|readerStandbySetting|readerUsesSelectedSleepScreen|closedReaderSavesOnlyCoverBackdrop|usb.*|persistedSleepScreen.*|homeSleepScreen.*|pageTurnsResumeWhenReaderIsShownAfterSleep|shutdownFinalSave.*|teardownRemovesApplicationFilter)|platform\\.(shutdown|sleep-persistence|kobo-power-screen|usb-removal|native-lifecycle)|desktop\\.(deviceEmulation|sleepRandomStatusSelection)|model\\.engine-activity)$"
         "diagnostics:^(model\\.(diagnostics|crash-reports)|desktop\\.(engineMonitor|engineMonitorSlowdown|engineMonitorReading|fastConsecutiveChapterJumps|diagnostics|storageDiagnostics|settingChangesLogged)|lifecycle\\.developmentStateReports|platform\\.standby-(input|diagnostics))$"
         "kobo:^(platform\\.(startup-recovery|native-startup-wait|screensaver-loader|native-dialog-overlay|nickel-.*)|lifecycle\\.nativeOpeningStatus|model\\.qt-compat)$"
-        "settings:^(desktop\\.(settings.*|backgroundStyleSamplesYieldToReader|lightDarkModeShortcut|themeChanges|themeApplyProgress|defaultIconTheme|zenToolbarIconStyle|prototypeThemeKeys)|lifecycle\\.(settingsTeardownReleasesConfirmation|settingsChoiceSheetReusesRows|settingsFontSheetReusesRows|interfaceFontSections|settingsChoiceFitsAfterResize|appearance.*|textPresetsWithoutOpeningWait|panelsAfterBackgroundWork|uneditedPanelTransitions|overflowClosesCurrentPanel|turnSkipsHiddenControls)|model\\.(appearance-settings|text-presets|style-sample-cache|preview-store)|component\\.(ui|acknowledgments)|ui\\.(openingCoverDisabled|regularIconWeight|connectedModalFooter|modalFitsCompletedContentsOnShow|modalListDividers|modalClosesOnBackdropOnly|choiceSheetListFillsCard|paletteSwitchKeepsSheetColors))$"
+        "settings:^(desktop\\.(settings.*|backgroundStyleSamplesYieldToReader|lightDarkModeShortcut|themeChanges|themeApplyProgress|defaultIconTheme|zenToolbarIconStyle|prototypeThemeKeys)|lifecycle\\.(settingsTeardownReleasesConfirmation|settingsChoiceSheetReusesRows|settingsFontSheetReusesRows|interfaceFontSections|settingsChoiceFitsAfterResize|fb2ComicsPreviewRoundTrip|appearance.*|textPresetsWithoutOpeningWait|panelsAfterBackgroundWork|uneditedPanelTransitions|overflowClosesCurrentPanel|turnSkipsHiddenControls)|model\\.(appearance-settings|text-presets|style-sample-cache|preview-store)|component\\.(ui|acknowledgments)|ui\\.(openingCoverDisabled|regularIconWeight|connectedModalFooter|modalFitsCompletedContentsOnShow|modalListDividers|modalClosesOnBackdropOnly|choiceSheetListFillsCard|paletteSwitchKeepsSheetColors))$"
         "layout:^(engine\\..*|corpus\\..*|desktop\\.(columns|globalLayout|advancedText|verticalJustification|stylesheet)|model\\.layout-(cache|compatibility))$"
         "reading:^(desktop\\.(startup|reading|openingProgressStages|standaloneOpeningPassageFollowsRequest|errors|formattingWarning|features)|lifecycle\\.preloadedBookOpensWithFreshHost|ui\\.openingCover(Layout|Upgrade|Disabled)|session\\.reader-session|model\\.(local-resources|zip-resource|resource-cache|plain-archive))$"
         "build:^build\\..*$")
```

### platforms/kobo/CMakeLists.txt

```diff
--- upstream/platforms/kobo/CMakeLists.txt
+++ fork/platforms/kobo/CMakeLists.txt
@@ -55,6 +55,8 @@
 include("${KOBALT_ROOT}/platforms/shared-inputs.cmake")
 set(KOBALT_COMMIT "" CACHE STRING "Source commit, passed by the container launcher")
 option(KOBALT_COMMIT_MODIFIED "Source has uncommitted changes" OFF)
+set(KOBALT_FORK_NAME "" CACHE STRING "Fork identifier; empty hides About fork row")
+string(TIMESTAMP KOBALT_BUILD_TIME "%Y-%m-%d %H:%M UTC" UTC)
 configure_file("${source}/support/build_info.h.in" build_info.h @ONLY)
 
 # The source lists, compile options and definitions, which the syntax check
@@ -186,13 +188,17 @@
     qt6_add_resources(compiled_resources "${CMAKE_CURRENT_BINARY_DIR}/notices.qrc")
 endif()
 target_sources(kobalt PRIVATE ${compiled_resources})
+set(kobalt_series_provenance)
+if(EXISTS "${KOBALT_ROOT}/series-provenance.json")
+    set(kobalt_series_provenance "${KOBALT_ROOT}/series-provenance.json")
+endif()
 set(package_file "${CMAKE_CURRENT_BINARY_DIR}/Kobalt-qt${KOBALT_QT_MAJOR}${package_suffix}.zip")
 add_custom_command(OUTPUT "${package_file}"
     COMMAND "${CMAKE_COMMAND}" "-DLIBRARY=$<TARGET_FILE:kobalt-bootstrap>" "-DSTRIP=${CMAKE_STRIP}" "-DPAYLOAD=$<TARGET_FILE:kobalt>"
         "-DBUILD_NUMBER=${KOBALT_BUILD_NUMBER}" "-DASSETS=${KOBALT_ASSETS}" "-DQT_MAJOR=${KOBALT_QT_MAJOR}" "-DOUTPUT=${package_file}"
         "-DEVAL=${KOBALT_EVAL_PACKAGE}" "-DROOT=${KOBALT_ROOT}"
         -P "${CMAKE_CURRENT_SOURCE_DIR}/package.cmake"
-    DEPENDS kobalt-bootstrap ${kobo_targets} ${asset_inputs} "${CMAKE_CURRENT_SOURCE_DIR}/package.cmake"
+    DEPENDS kobalt-bootstrap ${kobo_targets} ${asset_inputs} ${kobalt_series_provenance} "${CMAKE_CURRENT_SOURCE_DIR}/package.cmake"
         "${KOBALT_ROOT}/platforms/eval/scenarios.json" VERBATIM)
 add_custom_target(package DEPENDS "${package_file}")
```

### platforms/kobo/package.cmake

```diff
--- upstream/platforms/kobo/package.cmake
+++ fork/platforms/kobo/package.cmake
@@ -40,6 +40,9 @@
         set(separator ",")
     endforeach()
     file(WRITE "${current}/manifest.json" "${manifest}}}")
+    if(EXISTS "${ROOT}/series-provenance.json")
+        file(COPY "${ROOT}/series-provenance.json" DESTINATION "${stage}/zip/.adds/kobalt")
+    endif()
     # Books marked for the package go to a library folder. The scenario file
     # and the diagnostics switch go to Kobalt's profile, where the player and
     # the diagnostics log look for them.
```

### platforms/source-info.cmake

```diff
--- upstream/platforms/source-info.cmake
+++ fork/platforms/source-info.cmake
@@ -47,16 +47,19 @@
 
 function(kobalt_build_info_header root header)
     kobalt_source_info("${root}")
+    set(KOBALT_FORK_NAME "" CACHE STRING "Fork identifier; empty hides About fork row")
+    string(TIMESTAMP KOBALT_BUILD_TIME "%Y-%m-%d %H:%M UTC" UTC)
     kobalt_build_number("${root}" KOBALT_BUILD_NUMBER)
     configure_file("${root}/src/support/build_info.h.in" "${header}" @ONLY)
 endfunction()
 
 function(kobalt_desktop_build_info root)
+    set(KOBALT_FORK_NAME "" CACHE STRING "Fork identifier; empty hides About fork row")
     set(header "${CMAKE_CURRENT_BINARY_DIR}/build_info.h")
     # The Kobo syntax check can use the header immediately after configuration.
     kobalt_build_info_header("${root}" "${header}")
     add_custom_target(kobalt-build-info
-        COMMAND "${CMAKE_COMMAND}" "-DKOBALT_BUILD_INFO_HEADER=${header}"
+        COMMAND "${CMAKE_COMMAND}" "-DKOBALT_BUILD_INFO_HEADER=${header}" "-DKOBALT_FORK_NAME=${KOBALT_FORK_NAME}"
             -P "${root}/platforms/source-info.cmake"
         BYPRODUCTS "${header}"
         VERBATIM)
```

### src/app/about/about_page.cpp

```diff
--- upstream/src/app/about/about_page.cpp
+++ fork/src/app/about/about_page.cpp
@@ -1,4 +1,5 @@
 #include "about_page.h"
+#include "fork_about.h"
 #include <QJsonObject>
 #include "app/reader/settings/settings_panel.h"
 #include "ui/controls/icons.h"
@@ -126,7 +127,7 @@
     auto *wordmark = new ui::InterfaceLabel(strings::get("app.wordmark"), this);
     wordmark->setObjectName("aboutWordmark");
     wordmark->setAlignment(Qt::AlignCenter);
-    readerStyle(wordmark, styles::brand(metrics::about::wordmarkText));
+    readerStyle(wordmark, styles::wordmark(metrics::about::wordmarkText));
     aboutRows->addWidget(wordmark);
     // A short rule above and below sets the build apart from the name and the actions.
     const auto buildRule = [&](const char *name) {
@@ -161,6 +162,7 @@
     commit->setAlignment(Qt::AlignCenter);
     build->addWidget(commit);
     commit->setVisible(kobaltCommit[0] != '\0');
+    reader::appendForkBuildRow(this, build, window());
     if (kobaltBuildNumber[0]) {
         auto *number = new ui::InterfaceLabel(
                 strings::get("about.build_number").arg(QString::fromLatin1(kobaltBuildNumber)),
```

### src/app/reader/panels/choice_screen.cpp

```diff
--- upstream/src/app/reader/panels/choice_screen.cpp
+++ fork/src/app/reader/panels/choice_screen.cpp
@@ -1,3 +1,4 @@
+#include "reading/locale_font_roles.h"
 #include "ui/controls/buttons.h"
 #include "ui/controls/icons.h"
 #include "ui/controls/text.h"
@@ -647,7 +648,7 @@
                     .arg(selectedItem ? "palette(window-text)" : "palette(window)")
                     .arg(int(metrics::control::border)));
     const QFont labelFont = ui::chromeFont(metrics::text::body);
-    const auto family = item.value.isEmpty() ? QStringLiteral("Libron") : item.value;
+    const auto family = item.value.isEmpty() ? QString::fromLatin1(kobalt::localeDefaultFontFace()) : item.value;
     label->setFont(labelFont);
     // The default slot draws its Aa with the private renderer.
     fontCell->helpFont = QFont(family);
```

### src/app/reader/settings/appearance_panel.cpp

```diff
--- upstream/src/app/reader/settings/appearance_panel.cpp
+++ fork/src/app/reader/settings/appearance_panel.cpp
@@ -382,6 +382,11 @@
                                   "appearanceLooser", 100, maximumLineSpacing, 1, {}, {}, "%");
     spacingSlider->setMarkers({ 100, 110, 120, 130, 140, 150, 175, 200, 250, 300 },
                               ui::SettingSlider::MarkerMode::Stops);
+    comicsOption = new ui::DescribedOption(strings::get("reader.comics_reading_mode"),
+            strings::get("reader.comics_reading_mode_description"), pageLayout);
+    comicsOption->setObjectName("rrComicsReadingMode");
+    ui::stylePanelCheckbox(comicsOption);
+    pageRows->addWidget(comicsOption);
     marginSlider = kobalt::ui::sliderRow(pageLayout, pageRows, "appearanceMargins", "marginsValue",
                                          strings::get("reader.margins"), "appearanceNarrower",
                                          "appearanceWider", 0, 120, 3, {});
```

### src/app/reader/settings/interface_style.h

```diff
--- upstream/src/app/reader/settings/interface_style.h
+++ fork/src/app/reader/settings/interface_style.h
@@ -1,5 +1,6 @@
 #pragma once
 #include <QJsonObject>
+#include "support/strings.h"
 #include "platform/api/reader_brand.h"
 #include "ui/controls/icons.h"
 
@@ -29,7 +30,8 @@
 {
     InterfaceStyle style;
     if (id == "playful") {
-        style.mainFace = QStringLiteral("Kalam");
+        style.mainFace = strings::locale() == strings::Locale::Russian ? QStringLiteral("Shantell Sans")
+                                                                       : QStringLiteral("Kalam");
         style.icons = ui::IconStyle::Tiles;
         style.iconColor = ui::IconColor::Variety;
         style.palette = QStringLiteral("blue");
@@ -59,6 +61,9 @@
 {
     InterfaceStyle style;
     style.mainFace = preferences.value("ui_font_face").toString();
+    // Preserve an explicitly saved old RU handwriting choice after replacement.
+    if (strings::locale() == strings::Locale::Russian && style.mainFace == "Caveat")
+        style.mainFace = QStringLiteral("Shantell Sans");
     const auto savedStyle =
             preferences.value("ui_icon_style")
                     .toString(preferences.value("ui_colorful_icons").toBool() ? "pastel"
```

### src/app/reader/settings/settings_panel.cpp

```diff
--- upstream/src/app/reader/settings/settings_panel.cpp
+++ fork/src/app/reader/settings/settings_panel.cpp
@@ -10,6 +10,8 @@
 #include "ui/style/theme.h"
 #include "ui/panel_timing.h"
 #include "settings_panel.h"
+#include "debug_language_dialog.h"
+#include "support/debug_language.h"
 #include "ui/dialogs/choice_sheet.h"
 #include "support/qt_compat.h"
 #include "reading/text_presets.h"
@@ -85,6 +87,8 @@
     { features::Bookmarks, "features.bookmarks", ui::ControlIcon::Bookmark },
     { features::HighlightLinks, "features.highlight_links", ui::ControlIcon::Link },
     { features::Words, "features.words", ui::ControlIcon::Note },
+    { features::DarkMode, "features.dark_mode", ui::ControlIcon::DarkTheme },
+    { features::Comics, "features.comics", ui::ControlIcon::Comics },
 };
 static_assert(sizeof(featureOptions) / sizeof(*featureOptions)
                       == sizeof(features::keys) / sizeof(*features::keys),
@@ -613,7 +617,7 @@
     settingsTitle = new SettingsTitle(strings::get("settings.title"), heading);
     settingsTitle->setObjectName("settingsTitle");
     settingsTitle->setContentsMargins(chrome::inset, 0, chrome::inset, 0);
-    readerStyle(settingsTitle, styles::brand(chrome::titleText) + "background:transparent;");
+    readerStyle(settingsTitle, styles::heading(chrome::titleText) + "background:transparent;");
     headingRows->addWidget(settingsTitle, 1);
     // The close cell sits on the right, as in Text Presets. An open section
     // replaces it with the back cell on the left.
@@ -1352,6 +1356,10 @@
     auto *debugRows = new QVBoxLayout(debugPage);
     debugRows->setContentsMargins(0, 0, 0, 0);
     debugRows->setSpacing(0);
+    auto *languageButton = listAction(debugPage, debugRows, "rrDebugLanguageButton",
+                                      strings::get("debug.language_title"), [] { });
+    installDebugLanguageChooser(languageButton, window(),
+                                QString::fromLatin1(debugLanguageDirectory));
     section(debugPage, debugRows, "settingsDebugCacheHeading",
             strings::get("debug.section_caches"));
     evictBookCacheButton = listAction(
@@ -1708,10 +1716,10 @@
         ui::readerStyle(
                 button,
                 QString("QPushButton{font-size:%1px;min-height:%2px;max-height:%2px;border:0;border-bottom:%5px solid %3;%6border-radius:0;text-align:left;padding:0 %4px;background:palette(window);color:palette(window-text);} %7")
-                        .arg(list ? int(chrome::labelText) : int(chrome::tabText))
+                        .arg(list ? int(chrome::labelText) : qMax(1, qRound(int(chrome::tabText) * .94)))
                         .arg(height)
                         .arg("palette(light)")
-                        .arg(list ? int(chrome::inset) : int(chrome::railInset))
+                        .arg(list ? int(chrome::inset) : qRound(int(chrome::railInset) * .5))
                         .arg(int(metrics::control::border))
                         .arg(list ? QString()
                                   : QString("border-right:%1px solid palette(window-text);")
@@ -3486,14 +3494,15 @@
                         chrome::tabIcon,
                         qMax(1,
                              qMin<int>(chrome::tabIcon,
-                                       rowHeight - chrome::tabText - chrome::tabGap - ui::px(8)))));
+                                       rowHeight - qMax(1, qRound(int(chrome::tabText) * .94))
+                                               - chrome::tabGap - ui::px(8)))));
             }
             button->ensurePolished();
             widest = qMax(widest,
                           ui::interfaceTextWidth(button->text(), button->font())
                                   + (shortRail ? int(chrome::tabIcon) + int(chrome::inset) : 0));
         }
-    tabRail->setFixedWidth(widest + 2 * chrome::railInset);
+    tabRail->setFixedWidth(widest + 2 * qRound(int(chrome::railInset) * .5));
 }
 
 } // namespace kobalt::reader
```

### src/app/reader/views/navigation.cpp

```diff
--- upstream/src/app/reader/views/navigation.cpp
+++ fork/src/app/reader/views/navigation.cpp
@@ -1,3 +1,5 @@
+#include "fork_navigation.h"
+#include "ui/style/locale_text.h"
 #include "support/percentage_text.h"
 #include "ui/controls/buttons.h"
 #include "ui/controls/icons.h"
@@ -493,10 +495,12 @@
             return;
         painter.setPen(color);
         painter.setFont(label);
-        ui::drawOpticalText(painter,
-                            QRect(ui::px(2), icon.bottom() + 1 + chrome::bottomTabGap,
-                                  width() - ui::px(4), capital),
-                            text(), true);
+        ui::drawOpticalText(
+                painter,
+                ui::localeLabelInkRect(
+                        QRect(ui::px(2), icon.bottom() + 1 + chrome::bottomTabGap,
+                              width() - ui::px(4), capital), text(), label),
+                text(), true);
     }
 
 private:
@@ -920,12 +924,13 @@
       annotate(controls.annotate),
       clock(controls.clock),
       session(controls.session),
+      statusToggle(controls.statusToggle),
       battery(controls.battery),
       bluetooth(controls.bluetooth),
       wifi(controls.wifi),
       formattingWarning(controls.formattingWarning),
       search(controls.search),
-      sync(controls.sync)
+      sync(controls.sync), darkTheme(controls.darkTheme), comics(controls.comics)
 {
     zenViewBase = new ZenViewBase(parent);
     zenViewBase->setObjectName("zenViewBase");
@@ -949,48 +954,13 @@
     zenStatsPanel = new ZenStatsPanel(toolbar);
     zenStatsPanel->hide();
     sessionStyle = session->styleSheet();
-    settingsStyle = settings->styleSheet();
-    bookmarksStyle = bookmarks->styleSheet();
     ui::readerStyle(session, ui::styles::font(chrome::countText) + "font-style:italic;");
-    ui::readerStyle(settings, "QPushButton{border:none;padding:0;}");
-    settings->setFixedSize(chrome::cellWidth, chrome::actionHeight);
-    if (auto *button = dynamic_cast<ui::Button *>(settings)) {
-        settingsPaint = button->paintMode();
-        button->setPaintMode(ui::ButtonPaintMode::ToolbarCell);
-    }
-    ui::readerStyle(bookmarks, "QPushButton{border:none;padding:0;}");
-    bookmarks->setFixedSize(chrome::cellWidth, chrome::actionHeight);
-    if (auto *button = dynamic_cast<ui::Button *>(bookmarks)) {
-        bookmarksPaint = button->paintMode();
-        button->setPaintMode(ui::ButtonPaintMode::ToolbarCell);
-    }
-    if (search) {
-        searchStyle = search->styleSheet();
-        ui::readerStyle(search, "QPushButton{border:none;padding:0;}");
-        search->setFixedSize(chrome::cellWidth, chrome::actionHeight);
-        if (auto *button = dynamic_cast<ui::Button *>(search)) {
-            searchPaint = button->paintMode();
-            button->setPaintMode(ui::ButtonPaintMode::ToolbarCell);
-        }
-    }
-    if (sync) {
-        syncStyle = sync->styleSheet();
-        ui::readerStyle(sync, "QPushButton{border:none;padding:0;}");
-        sync->setFixedSize(chrome::cellWidth, chrome::actionHeight);
-        if (auto *button = dynamic_cast<ui::Button *>(sync)) {
-            syncPaint = button->paintMode();
-            button->setPaintMode(ui::ButtonPaintMode::ToolbarCell);
-        }
-    }
-    if (annotate) {
-        annotateStyle = annotate->styleSheet();
-        ui::readerStyle(annotate, "QPushButton{border:none;padding:0;}");
-        annotate->setFixedSize(chrome::cellWidth, chrome::actionHeight);
-        if (auto *button = dynamic_cast<ui::Button *>(annotate)) {
-            annotatePaint = button->paintMode();
-            button->setPaintMode(ui::ButtonPaintMode::ToolbarCell);
-        }
-    }
+    forkui::styleToolbarAction(settings, settingsStyle, settingsPaint);
+    forkui::styleToolbarAction(bookmarks, bookmarksStyle, bookmarksPaint);
+    forkui::styleToolbarAction(search, searchStyle, searchPaint);
+    styleForkToolbarActions();
+    forkui::styleToolbarAction(sync, syncStyle, syncPaint);
+    forkui::styleToolbarAction(annotate, annotateStyle, annotatePaint);
     if (formattingWarning) {
         formattingWarningStyle = formattingWarning->styleSheet();
         formattingWarning->setFixedSize(chrome::cellWidth, chrome::actionHeight);
@@ -1037,30 +1007,11 @@
         formattingWarning->setFixedSize(ui::metrics::control::toolbarButtonSize,
                                         ui::metrics::control::toolbarButtonSize);
     }
-    if (annotate) {
-        annotate->setStyleSheet(annotateStyle);
-        annotate->setFixedSize(ui::metrics::control::toolbarButtonSize,
-                               ui::metrics::control::toolbarButtonSize);
-        if (auto *button = dynamic_cast<ui::Button *>(annotate)) {
-            button->setPaintMode(annotatePaint);
-        }
-    }
-    if (search) {
-        search->setStyleSheet(searchStyle);
-        search->setFixedSize(ui::metrics::control::toolbarButtonSize,
-                             ui::metrics::control::toolbarButtonSize);
-        if (auto *button = dynamic_cast<ui::Button *>(search)) {
-            button->setPaintMode(searchPaint);
-        }
-    }
+    forkui::restoreToolbarAction(annotate, annotateStyle, annotatePaint);
+    forkui::restoreToolbarAction(search, searchStyle, searchPaint);
+    restoreForkToolbarActions();
     session->setStyleSheet(sessionStyle);
-    if (sync) {
-        sync->setStyleSheet(syncStyle);
-        sync->setFixedSize(ui::metrics::control::toolbarButtonSize,
-                           ui::metrics::control::toolbarButtonSize);
-        if (auto *button = dynamic_cast<ui::Button *>(sync))
-            button->setPaintMode(syncPaint);
-    }
+    forkui::restoreToolbarAction(sync, syncStyle, syncPaint);
     settings->setStyleSheet(settingsStyle);
     bookmarks->setStyleSheet(bookmarksStyle);
     settings->setFixedSize(ui::metrics::control::toolbarButtonSize,
@@ -1092,6 +1043,8 @@
 void Navigation::placeZenToolbar(QSize size, const QVector<QWidget *> &actions,
                                  const NavigationState &state)
 {
+    if (statusToggle)
+        statusToggle->hide();
     // The back arrow, reading stats and Settings in a centered group, below a
     // status line with the Zen mark, the clock and a low battery. The other
     // actions are tabs in the bottom group, or hidden. Like the bottom group,
@@ -1213,6 +1166,7 @@
     }
     clock->setVisible(statusVisible);
     updateBatteryVisibility();
+    // Page count belongs to the separate reading-menu strip, not the status line.
     settings->setFixedWidth(chrome::cellWidth);
     int rightActions = 0;
     for (auto *action : actions)
@@ -1298,7 +1252,7 @@
     rules->show();
     rules->raise();
     const QVector<QWidget *> actions{
-        settings, bookmarks, annotate, search, sync, formattingWarning
+        settings, bookmarks, annotate, darkTheme, comics, search, sync, formattingWarning
     };
     if (zenTop)
         placeZenToolbar(size, actions, state);
@@ -1458,10 +1412,19 @@
     if (wifi && wifi->active())
         right = qMin(right, wifi->x());
     right = qMax(0, right - int(chrome::inset));
-    const int left = qMin(right, clock->geometry().right() + 1 + int(chrome::inset));
-    // Center the session in the gap after the time text, without reserving
-    // the clock's unused width or moving the status icons.
-    session->setGeometry(left, clock->y(), right - left, ui::metrics::panel::statusHeight);
+    const int inset = qMax(clock->geometry().right() + 1 + int(chrome::inset),
+                           toolbar->width() - right);
+    // Symmetric bounds keep the session caption centered on the screen,
+    // independently of battery/connectivity widths.
+    session->setGeometry(inset, clock->y(), qMax(0, toolbar->width() - 2 * inset),
+                         ui::metrics::panel::statusHeight);
+    if (statusToggle) {
+        statusToggle->setGeometry(clock->x(), clock->y(),
+                                  qMax(0, battery->geometry().right() + 1 - clock->x()),
+                                  ui::metrics::panel::statusHeight);
+        statusToggle->setVisible(statusVisible && !zenTop);
+        statusToggle->raise();
+    }
 }
 
 bool Navigation::contains(QPoint global) const
```

### src/app/reader/window/reader_annotations.cpp

```diff
--- upstream/src/app/reader/window/reader_annotations.cpp
+++ fork/src/app/reader/window/reader_annotations.cpp
@@ -35,7 +35,8 @@
 QByteArray exportFont(const EngineFontInputs &fonts)
 {
     for (const auto &path : fonts.sources.bundled) {
-        if (!path.endsWith("/Libron-Regular.ttf"))
+        if (!path.endsWith(strings::locale() == strings::Locale::Russian
+                                   ? "/NV_Literata-Regular.ttf" : "/Libron-Regular.ttf"))
             continue;
         QFile font(path);
         if (!font.open(QIODevice::ReadOnly))
@@ -360,6 +361,19 @@
         rows->addWidget(noteRow);
         desiredWidth = qMax(desiredWidth, ui::px(700));
     }
+    const auto section = [card, rows](const char *name, const char *key, bool divider = false) {
+        auto *header = new ui::Panel(card);
+        header->setDividers(ui::Edges(Qt::BottomEdge)
+                            | (divider ? ui::Edges(Qt::TopEdge) : ui::Edges{}));
+        header->setObjectName(name);
+        header->setFixedHeight(ui::px(40));
+        auto *layout = new QHBoxLayout(header);
+        layout->setContentsMargins(metrics::chrome::inset, 0, metrics::chrome::inset, 0);
+        auto *label = new ui::InterfaceLabel(strings::get(key), header);
+        ui::captionLabel(label);
+        layout->addWidget(label);
+        rows->addWidget(header);
+    };
     if (hasColorDisplay() && colorChanged) {
         auto *palette = new ui::HighlightPalette(paletteColor, colorChanged, card);
         rows->addWidget(palette);
@@ -367,6 +381,7 @@
         desiredWidth = qMax(desiredWidth, ui::px(700));
     }
     if (styleChanged) {
+        section("annotationStyleSection", "annotations.style_section");
         rows->addWidget(new ui::HighlightStylePicker(selectedStyle, styleChanged, card));
         desiredWidth = qMax(desiredWidth, ui::px(700));
     }
@@ -378,7 +393,7 @@
         menuActions.append(
                 { "annotationCancel",
                   adjusting ? ui::ControlIcon::Undo : ui::ControlIcon::ClearSelection,
-                  strings::get(adjusting ? "annotations.discard" : "annotations.cancel_selection"),
+                  strings::get(adjusting ? "common.cancel" : "annotations.cancel_selection"),
                   [this] { clearAnnotationDraft(); } });
     }
     if (compactActions && annotationMode && minimalAnnotationMode() && !quickAnnotations()) {
@@ -394,6 +409,8 @@
                    int(metrics::links::actionHeight));
     // Load failures can open this menu with no actions: then there is no strip.
     const bool compact = compactActions && !menuActions.isEmpty() && menuActions.size() <= 6;
+    if (styleChanged)
+        section("annotationActionsSection", "annotations.actions_section", true);
     QGridLayout *buttons = nullptr;
     int columns = menuActions.size();
     if (compact) {
@@ -929,7 +946,7 @@
         bounds = topControls->geometry();
     if (!annotationMode) {
         QVector<AnnotationAction> actions{ { "selectionLookup", ui::ControlIcon::Dictionary,
-                                             strings::get("annotations.look_up"), [this] {
+                                             strings::get("reader.link_dictionary"), [this] {
                                                  annotationPopover->hide();
                                                  lookupSelection();
                                              } } };
@@ -990,7 +1007,7 @@
         // selection. Both leave annotation mode first, as the hold had not
         // entered it in toggleable mode.
         actions.append({ "selectionLookup", ui::ControlIcon::Dictionary,
-                         strings::get("annotations.look_up"), [this] {
+                         strings::get("reader.link_dictionary"), [this] {
                              annotationPopover->hide();
                              annotationMode = false;
                              annotationColor = annotationSelectedColor;
@@ -1587,7 +1604,7 @@
     if (colorStep) {
         // Discard leaves the choices unsaved and returns to the note.
         actions.append(
-                { "annotationDiscard", ui::ControlIcon::Undo, strings::get("annotations.discard"),
+                { "annotationDiscard", ui::ControlIcon::Undo, strings::get("common.cancel"),
                   [this, id, anchor, navigate] { showSavedAnnotationAt(id, anchor, navigate); } });
     } else {
         actions.append({ "annotationAddNote", ui::ControlIcon::Note,
```

### src/app/reader/window/reader_build.cpp

```diff
--- upstream/src/app/reader/window/reader_build.cpp
+++ fork/src/app/reader/window/reader_build.cpp
@@ -1,3 +1,4 @@
+#include <QScopedValueRollback>
 #include <algorithm>
 #include "render/page_content.h"
 #include "ui/controls/text.h"
@@ -23,6 +24,7 @@
 #include "support/diagnostics.h"
 #include "ui/style/metrics.h"
 #include "ui/panel_timing.h"
+#include "ui/controls/return_title_text.h"
 #include "storage/reader_storage.h"
 #include "app/reader/settings/settings_panel.h"
 #include "render/page_refresh_regions.h"
@@ -102,6 +104,8 @@
 {
 public:
     using ui::InterfaceLabel::InterfaceLabel;
+    QSize sizeHint() const override { return ui::returnTitleSizeHint(*this); }
+    QSize minimumSizeHint() const override { return sizeHint(); }
 
 protected:
     void paintEvent(QPaintEvent *) override
@@ -119,8 +123,7 @@
                                                       : QPalette::WindowText));
         const auto bounds = contentsRect().adjusted(margin(), margin(), -margin(), -margin());
         // Font line boxes include padding above and below the visible letters.
-        ui::drawOpticalText(painter, bounds.translated(0, metrics::chrome::returnTitleOffset),
-                            text(), true);
+        ui::paintReturnTitle(painter, bounds, *this);
     }
 };
 
@@ -845,6 +848,18 @@
     auto *top = new QHBoxLayout;
     toolbar->addLayout(top);
     top->setSpacing(metrics::panel::toolbarGap);
+    menuStatusButton = new MenuStatusButton(topControls);
+    menuStatusButton->setObjectName("rrMenuStatusToggle");
+    menuStatusButton->setFocusPolicy(Qt::StrongFocus);
+    menuStatusButton->setCheckable(true);
+    toolbarComposition.statusToggle = menuStatusButton;
+    connect(menuStatusButton, &QAbstractButton::clicked, this, [this] {
+        savePreferences(menustatus::toggledPreferences(preferences), [this](bool saved) {
+            updateMenuStatus();
+            if (saved)
+                navigation->updateSessionGeometry();
+        });
+    });
     updateMenuStatus();
     const auto returnLabel = services.backButtonLabel.isEmpty() ? strings::get("reader.exit")
                                                                 : services.backButtonLabel;
@@ -859,10 +874,11 @@
 
     auto *returnTitle = new ReturnTitle(returnLabel, back);
     returnTitle->setObjectName("readingMenuReturnTitle");
+    returnTitle->setProperty("wordmark_pixels", int(metrics::chrome::titleText));
     returnTitle->setAttribute(Qt::WA_TransparentForMouseEvents);
     returnTitle->setAlignment(Qt::AlignCenter);
     returnTitle->setContentsMargins(0, 0, metrics::chrome::inset, 0);
-    readerStyle(returnTitle, styles::brand(metrics::chrome::titleText) + "background:transparent;");
+    readerStyle(returnTitle, styles::heading(metrics::chrome::titleText) + "background:transparent;");
     returnTitle->ensurePolished();
     returnRow->addSpacing(back->labelStart(returnTitle->font()));
     returnRow->addWidget(returnTitle, 1);
@@ -915,6 +931,15 @@
             iconButton(topControls, top, "readingMenuGraph", strings::get("reader.chapter_lengths"),
                        ControlIcon::Graph, [this] { toggleGraph(); });
     toolbarButtons.graph->setCheckable(true);
+    toolbarComposition.darkTheme = iconButton(topControls, top, "rrDarkTheme",
+            strings::get("settings.dark_mode"), ControlIcon::DarkTheme, [this] {
+                applyDarkMode(!preferences.value("dark_mode").toBool(false));
+            });
+    toolbarComposition.comics = iconButton(topControls, top, "rrComicsToggle",
+            strings::get("reader.comics_reading_mode"), ControlIcon::Comics, [this] {
+                toggleComicsMode();
+            });
+    styleForkToolbarActions();
     toolbarComposition.search =
             iconButton(topControls, top, "readingMenuSearchOpen",
                        strings::get("reader.search_book"), ControlIcon::Search,
@@ -973,7 +998,8 @@
             && button->objectName() != "readingMenuAnnotate"
             && button->objectName() != "formattingWarning"
             && button->objectName() != "readingMenuSearchOpen"
-            && button->objectName() != "readingMenuKosyncManual")
+            && button->objectName() != "readingMenuKosyncManual"
+            && button->objectName() != "rrDarkTheme" && button->objectName() != "rrComicsToggle")
             topActions.append(button);
         if (auto *action = dynamic_cast<kobalt::ui::Button *>(button))
             action->setPaintMode(kobalt::ui::ButtonPaintMode::ToolbarSquare);
@@ -1267,6 +1293,19 @@
         weightControls += slider->stepButtons();
     }
     spacingSlider = appearance.spacingSlider;
+    auto *comicsOption = appearance.comicsOption;
+    connect(comicsOption, &QCheckBox::clicked, this, [this](bool enabled) {
+        QSize viewport;
+        {
+            QScopedValueRollback<bool> mode(page->comicsMode);
+            page->comicsMode = enabled;
+            viewport = bodySize();
+        }
+        mutateAppearance([enabled, viewport](ReaderSession &preview) {
+            preview.editAppearance(kobalt::appearance::Patch(
+                    kobalt::qt::object({ { kobalt::appearance::comicsModeKey, enabled } })), viewport);
+        });
+    });
     marginSlider = appearance.marginSlider;
     verticalMarginSlider = appearance.verticalMarginSlider;
     buildTextPresets();
@@ -2529,11 +2568,11 @@
                              strings::get("reader.recommended_fonts") } };
     pickerNativeFamilies = services.fontFamilies();
     const auto state = settings->state();
-    auto defaultFace = preferences.value("default_font_face").toString(kobalt::defaultFontFace);
+    auto defaultFace = kobalt::localeReadingFamily(preferences.value("default_font_face").toString(kobalt::localeDefaultFontFace()));
     auto fonts = settings->fontCatalog();
     // The publisher row's sample uses Libron.
     for (const auto &font : fonts)
-        if (font.family == QLatin1String("Libron"))
+        if (font.family == QLatin1String(localeDefaultFontFace()))
             items[0].fontFiles = font.files;
     for (int row = fonts.size() - 1; row >= 0; --row) {
         const auto &font = fonts[row];
@@ -2563,13 +2602,13 @@
         if (items[i].value == defaultFace)
             defaultIndex = i;
     if (defaultIndex < 0 && !settings->fontFaces().contains(defaultFace)) {
-        defaultFace = kobalt::defaultFontFace;
+        defaultFace = kobalt::localeDefaultFontFace();
         defaultIndex = personalCount + 1;
     }
     const int embedded = state.value("embedded_font_count").toInt();
     auto serifFallback = state.value("serif_font_face").toString();
     if (serifFallback.isEmpty())
-        serifFallback = kobalt::defaultFontFace;
+        serifFallback = kobalt::localeDefaultFontFace();
     items[personalCount].detail = embedded > 0
             ? (embedded == 1 ? strings::get("reader.one_embedded_font")
                              : strings::get("reader.embedded_fonts").arg(embedded))
@@ -2587,7 +2626,7 @@
     slot.placeholder = true;
     // The Publisher fonts row samples Libron to fit its two-line caption.
     // Without this registration the sample can measure a fallback face.
-    registerPickerFonts(QString::fromLatin1(kobalt::defaultFontFace));
+    registerPickerFonts(QString::fromLatin1(kobalt::localeDefaultFontFace()));
     if (!services.phoneLayout) {
         // Registration reads only metadata. The slot's Aa loads its face when drawn.
         registerPickerFonts(defaultFace);
```

### src/app/reader/window/reader_refresh.cpp

```diff
--- upstream/src/app/reader/window/reader_refresh.cpp
+++ fork/src/app/reader/window/reader_refresh.cpp
@@ -1,5 +1,6 @@
 #include "reading/header_footer.h"
 #include "render/page_content.h"
+#include <QScopedValueRollback>
 #include "platform/api/reader_refresh.h"
 #include "ui/controls/rows.h"
 #include "ui/controls/text.h"
@@ -333,6 +334,13 @@
 // footer's place until it clears.
 void Reader::showChapterText()
 {
+    const bool comics =
+            session->requestedAppearance().fields().value(appearance::comicsModeKey).toBool(false);
+    if (page->comicsMode != comics) {
+        page->comicsMode = comics;
+        header->setVisible(page->showHeader());
+        resizeText();
+    }
     platform::requestRefresh(page, platform::RefreshIntent::ReadingPage);
     page->notice = !session->error().isEmpty() ? session->error() : session->imageWarning();
     page->stripPageMargin = session->margin();
@@ -400,8 +408,13 @@
     if (previewPageKind != kind) {
         previewPageKind = kind;
         previewPageKey = previewPageRequested = 0;
-        previewPage = {};
-    }
+        previewPage = { };
+    }
+    // Compose draft chrome using draft geometry, not the applied book mode.
+    const bool comics =
+            settings->requestedAppearance().fields().value(appearance::comicsModeKey).toBool(false);
+    QScopedValueRollback<bool> mode(page->comicsMode);
+    page->comicsMode = comics;
     const int side = kobalt::readingPixels(marginSlider->value());
     const int vertical = kobalt::readingPixels(verticalMarginSlider->value());
     kobalt::reader::AppearancePreview::Content content;
@@ -409,13 +422,11 @@
     content.bodyTop = page->topHeight();
     content.bodyHeight = bodySize().height();
     if (!textOpen) {
-        content.header =
-                page->showHeader() || page->progressAtTop() ? page->headerImage() : QImage();
-        content.footer =
-                page->showFooter() || page->progressAtBottom() ? page->footerImage() : QImage();
-    }
-    content.horizontalMargin = side;
-    content.verticalMargin = vertical;
+        content.header = page->headerImage();
+        content.footer = page->footerImage();
+    }
+    content.horizontalMargin = comics ? 0 : side;
+    content.verticalMargin = comics ? 0 : vertical;
     content.axis = appearancePreviewAxis;
     content.text = textOpen;
     content.sample = sample;
@@ -596,6 +607,12 @@
         syncTextPresets();
         return;
     }
+    if (auto *option = findChild<QCheckBox *>("rrComicsReadingMode")) {
+        option->setChecked(settings->requestedAppearance()
+                                   .fields()
+                                   .value(appearance::comicsModeKey)
+                                   .toBool(false));
+    }
     if (!sizeSlider->interacting()) {
         const int halfPoints = kobalt::pixelHalfPoints(settings->fontSize());
         sizeSlider->setValue(halfPoints);
@@ -784,6 +801,7 @@
         if (action)
             action->setVisible(!settingsOpen);
     toolbarComposition.search->setVisible(!settingsOpen && !zen);
+    refreshForkToolbarActions(settingsOpen, zen);
     const bool bookmarksShown = features::enabled(preferences, features::Bookmarks);
     const bool annotationsShown = features::enabled(preferences, features::Annotations);
     const bool wordsShown = savedWords && features::enabled(preferences, features::Words);
@@ -995,13 +1013,22 @@
 {
     const auto reading = book->sessionReadingMilliseconds();
     QString label;
-    const bool counting = menuShowsPagination();
+    const bool pageMode = menustatus::showsPage(preferences);
+    const bool counting = !pageMode && menuShowsPagination();
     menuSession->setCountingPages(counting, publisherPagesEnabled());
-    if (!counting && features::enabled(preferences, features::Stats) && reading > 300000)
+    if (pageMode)
+        label = menustatus::text(preferences, chromeValues(ChromeFields::Reading));
+    else if (!counting && features::enabled(preferences, features::Stats) && reading > 300000)
         label = strings::get("reader.session_minutes").arg(reading / 60000);
     if (menuSession->text() != label)
         menuSession->setText(label);
     menuSession->setVisible(!hideNativeStatus() && !zenMode() && (counting || !label.isEmpty()));
+    if (menuStatusButton) {
+        menuStatusButton->setAccessibleName(strings::get("zen.this_session") + " / "
+                + headerfooter::fieldLabel(headerfooter::Field::BookPage));
+        menuStatusButton->setAccessibleDescription(label);
+        menuStatusButton->setChecked(pageMode);
+    }
 }
 
 // Stats and the reading strips use the same platform or session estimates.
```

### src/app/reader/window/reader_text_presets.cpp

```diff
--- upstream/src/app/reader/window/reader_text_presets.cpp
+++ fork/src/app/reader/window/reader_text_presets.cpp
@@ -1,4 +1,5 @@
 #include "reader_p.h"
+#include "reading/fork_text_preset_names.h"
 #include "platform/api/display_refresh.h"
 #include "app/reader/settings/settings_panel.h"
 #include "app/reader/settings/text_presets_panel.h"
@@ -167,10 +168,10 @@
 {
     TextPresetView view;
     view.id = preset.id;
-    view.name = preset.name;
+    view.name = textpresets::displayName(preset);
     view.detail = presetDetail(preset);
     const auto face =
-            preset.fontFace.isEmpty() ? QString::fromLatin1(defaultFontFace) : preset.fontFace;
+            preset.fontFace.isEmpty() ? QString::fromLatin1(localeDefaultFontFace()) : preset.fontFace;
     for (const auto &font : textPresetSettings()->fontCatalog())
         if (font.family.compare(face, Qt::CaseInsensitive) == 0) {
             view.font = ui::fontPreviewSource(font.family, font.files);
@@ -263,7 +264,8 @@
     if (selectedIndex >= TextPresetSection::cardCount && !cards.isEmpty())
         cards.last() = textPresetView(presets[selectedIndex]);
     const auto *chosen = textpresets::find(presets, selected);
-    textPresetSection->setState(cards, selected, chosen ? chosen->name : QString(), modified,
+    textPresetSection->setState(cards, selected,
+                                chosen ? textpresets::displayName(*chosen) : QString(), modified,
                                 preferences.value(textpresets::rowKey).toBool(false));
     if (!textPresetChoosingNewBook)
         textPresetGalleryEntries = presets;
@@ -387,7 +389,8 @@
     editor->setObjectName("textPresetNameInput");
     dialog->setFocusProxy(editor);
     editor->setMaxLength(textpresets::maximumName);
-    editor->setText(existing ? preset.name : textpresets::suggestedName(presets, preset));
+    editor->setText(existing ? textpresets::displayName(preset)
+                             : textpresets::suggestedName(presets, preset));
     editor->selectAll();
     editor->setAccessibleName(strings::get("text_presets.name"));
     editor->setInputMethodHints(Qt::ImhNoPredictiveText);
@@ -508,7 +511,7 @@
     // tile is drawn once and kept.
     TextSampleRequest request;
     request.face =
-            preset.fontFace.isEmpty() ? QString::fromLatin1(defaultFontFace) : preset.fontFace;
+            preset.fontFace.isEmpty() ? QString::fromLatin1(localeDefaultFontFace()) : preset.fontFace;
     request.ppi = sampleCanvasPpi;
     request.pixels = qRound(preset.halfPoints * sampleCanvasPpi / 144.0);
     request.lineSpacing = preset.lineSpacing;
@@ -542,7 +545,7 @@
                        ui::ControlIcon::Trash, [this, id] { confirmDeleteTextPreset(id); }),
     };
     ui::ActionMenuHeader header;
-    header.title = preset->name;
+    header.title = textpresets::displayName(*preset);
     header.caption = presetSummary(*preset);
     if (textpresets::newBookChoice(preferences) == id)
         header.detail = strings::get("text_presets.used_for_new_books");
@@ -578,7 +581,7 @@
     auto *dialog =
             new ui::ChoiceModal(this,
                                 { strings::get("text_presets.delete_detail"),
-                                  strings::get("text_presets.delete_prompt").arg(preset->name),
+                                  strings::get("text_presets.delete_prompt").arg(textpresets::displayName(*preset)),
                                   {} },
                                 { strings::get("common.cancel"), "textPresetDeleteCancel" },
                                 { strings::get("text_presets.delete"), "textPresetDeleteConfirm" });
@@ -814,7 +817,7 @@
     const auto choice = textpresets::newBookChoice(preferences);
     const auto *chosen = textpresets::find(presets, choice);
     panel->textForNewBooksButton->setCaption(
-            chosen ? chosen->name
+            chosen ? textpresets::displayName(*chosen)
                    : strings::get(choice == "book" ? "settings.new_book_book_default"
                                                    : "settings.new_book_last_used"));
 }
```

### src/engine/blaze/adapter/engine_document.cpp

```diff
--- upstream/src/engine/blaze/adapter/engine_document.cpp
+++ fork/src/engine/blaze/adapter/engine_document.cpp
@@ -1,3 +1,7 @@
+#include "page_draw_buffer.h"
+#include "reader_comics.h"
+#include "reader_fb2.h"
+#include "reader_fork_styles.h"
 #include "column_view.h"
 #include "assets/bundled_fonts.h"
 #include <cmath>
@@ -67,261 +71,6 @@
     return Utf8ToUnicode(s.toUtf8().constData());
 }
 
-bool equationImage(const LVImageSourceRef &image)
-{
-    for (auto *node = image->GetSourceNode(); node; node = node->getParentNode()) {
-        if (!node->isElement())
-            continue;
-        if (!node->getAttributeValue("data-tex").empty()
-            || node->getAttributeValue("role") == U"math")
-            return true;
-    }
-    return false;
-}
-
-// Transform neutral ink before alpha compositing, so transparent pixels keep
-// the actual page background. Delegate vector sizing to avoid an extra raster scale.
-class EquationImage : public LVImageSource, private LVImageDecoderCallback
-{
-public:
-    explicit EquationImage(LVImageSourceRef source) : source(source) { }
-
-    ldomDocument *GetSourceDocument() override { return source->GetSourceDocument(); }
-
-    ldomNode *GetSourceNode() override { return source->GetSourceNode(); }
-
-    LVStream *GetSourceStream() override { return source->GetSourceStream(); }
-
-    void Compact() override { source->Compact(); }
-
-    int GetWidth() const override { return source->GetWidth(); }
-
-    int GetHeight() const override { return source->GetHeight(); }
-
-    bool IsScalable() const override { return source->IsScalable(); }
-
-    bool Decode(LVImageDecoderCallback *target) override
-    {
-        if (!target)
-            return source->Decode(nullptr);
-        callback = target;
-        int width = GetWidth(), height = GetHeight();
-        if (IsScalable())
-            target->GetTargetSize(width, height);
-        row.resize(width);
-        return source->Decode(this);
-    }
-
-private:
-    bool GetTargetSize(int &width, int &height) const override
-    {
-        return callback->GetTargetSize(width, height);
-    }
-
-    void OnStartDecode(LVImageSource *) override { callback->OnStartDecode(this); }
-
-    bool OnLineDecoded(LVImageSource *, int y, lUInt32 *pixels) override
-    {
-        for (size_t x = 0; x < row.size(); ++x) {
-            const auto pixel = pixels[x];
-            const bool neutral = qRed(pixel) == qGreen(pixel) && qRed(pixel) == qBlue(pixel);
-            row[x] = neutral ? pixel ^ 0x00ffffffU : pixel;
-        }
-        return callback->OnLineDecoded(this, y, row.data());
-    }
-
-    void OnEndDecode(LVImageSource *, bool errors) override { callback->OnEndDecode(this, errors); }
-
-    LVImageSourceRef source;
-    LVImageDecoderCallback *callback = nullptr;
-    std::vector<lUInt32> row;
-};
-
-// A white border and mostly white paper distinguish illustrations from dark artwork.
-// Even a single visible colour accent prevents inversion.
-class IllustrationProbe : public LVImageDecoderCallback
-{
-public:
-    IllustrationProbe(int width, int height) : width(width), height(height) { }
-
-    bool eligible(LVImageSourceRef source)
-    {
-        return source->Decode(this) && !failed && lines == height && neutral && total
-                && white * 2 >= total && border && whiteBorder * 10 >= border * 8;
-    }
-
-private:
-    bool GetTargetSize(int &w, int &h) const override
-    {
-        w = width;
-        h = height;
-        return true;
-    }
-
-    void OnStartDecode(LVImageSource *) override { }
-
-    bool OnLineDecoded(LVImageSource *, int y, lUInt32 *pixels) override
-    {
-        ++lines;
-        if (!neutral)
-            return true;
-        for (int x = 0; x < width; ++x) {
-            const auto pixel = pixels[x];
-            // CREngine uses an inverted alpha channel. Invisible RGB is irrelevant.
-            const int transparency = pixel >> 24;
-            if (transparency != 255
-                && (qRed(pixel) != qGreen(pixel) || qRed(pixel) != qBlue(pixel))) {
-                neutral = false;
-                return true;
-            }
-            const bool paper = transparency == 255
-                    || (qRed(pixel) >= 245 && qGreen(pixel) >= 245 && qBlue(pixel) >= 245);
-            ++total;
-            white += paper;
-            if (x == 0 || y == 0 || x == width - 1 || y == height - 1) {
-                ++border;
-                whiteBorder += paper;
-            }
-        }
-        return true;
-    }
-
-    void OnEndDecode(LVImageSource *, bool errors) override { failed = errors; }
-
-    int width, height, lines = 0;
-    quint64 total = 0, white = 0, border = 0, whiteBorder = 0;
-    bool neutral = true, failed = false;
-};
-
-class PageDrawBuffer : public LVColorDrawBuf
-{
-public:
-    PageDrawBuffer(QImage &image, bool dark, bool smooth, bool normalizeTextColors,
-                   QMap<std::tuple<quintptr, int, int>, bool> *inversion = nullptr, int x = 0,
-                   int width = -1)
-        : LVColorDrawBuf(width < 0 ? image.width() : width, image.height(), image.bits() + 4 * x,
-                         32),
-          pageSize(GetWidth(), image.height()),
-          dark(dark),
-          normalizeTextColors(normalizeTextColors),
-          inversion(inversion)
-    {
-        // A column starts partway into each scanline of the full page.
-        _rowsize = image.bytesPerLine();
-        setInvertColors(dark);
-        setSmoothScalingImages(smooth);
-    }
-
-    void SetTextColor(lUInt32 color) override
-    {
-        LVColorDrawBuf::SetTextColor(normalizeTextColors ? 0 : color);
-    }
-
-    void SetUnsupportedFormatting(bool unsupported) override { unsupportedSource = unsupported; }
-
-    void OnImageDrawn(bool visiblePixels) override { imageHasVisiblePixels = visiblePixels; }
-
-    void OnTableDrawn() override { hasTable = true; }
-
-    bool hasTable = false;
-    int visibleImages = 0;
-    bool hasImages = false, hasText = false, hasUnsupportedFormatting = false;
-    QVector<QRect> imageRegions;
-    using LVColorDrawBuf::Draw;
-
-    void Draw(int x, int y, const lUInt8 *bitmap, int width, int height,
-              const lUInt32 *palette) override
-    {
-        lvRect clip;
-        GetClipRect(&clip);
-        if (width > 0 && height > 0 && qint64(x) + width > clip.left && x < clip.right
-            && qint64(y) + height > clip.top && y < clip.bottom) {
-            hasText = true;
-            hasUnsupportedFormatting |= unsupportedSource;
-        }
-        const auto color = palette ? palette[0] : GetTextColor();
-        const auto background = GetBackgroundColor();
-        const bool neutral = qRed(color) == qGreen(color) && qRed(color) == qBlue(color);
-        const bool coloredPaper =
-                qRed(background) != qGreen(background) || qRed(background) != qBlue(background);
-        const bool preserveContrast = coloredPaper && (background >> 24) != 255;
-        // CREngine pre-inverts every non-gray text color. Undo that for faint
-        // tints on neutral paper so near-black text becomes light in dark mode.
-        // On preserved colored paper, keep the publisher's original contrast.
-        const bool invertInk =
-                dark && (preserveContrast ? neutral : !neutral && !hasVisibleColor(color));
-        const lUInt32 ink = normalizeTextColors ? 0 : invertInk ? color ^ 0x00ffffffU : color;
-        LVColorDrawBuf::Draw(x, y, bitmap, width, height, &ink);
-    }
-
-    void Draw(LVImageSourceRef image, int x, int y, int width, int height, bool dither) override
-    {
-        hasImages = true;
-        lvRect clip;
-        GetClipRect(&clip);
-        const qint64 left = qMax<qint64>(0, qMax<qint64>(x, clip.left));
-        const qint64 top = qMax<qint64>(0, qMax<qint64>(y, clip.top));
-        const qint64 right =
-                qMin<qint64>(pageSize.width(), qMin<qint64>(qint64(x) + width, clip.right));
-        const qint64 bottom =
-                qMin<qint64>(pageSize.height(), qMin<qint64>(qint64(y) + height, clip.bottom));
-        auto *node = image->GetSourceNode();
-        const auto style = node ? node->getStyle() : css_style_ref_t();
-        const bool unsupportedImage =
-                !style.isNull() && style->writing_mode_warning == css_wmw_unsupported;
-        if (right > left && bottom > top)
-            ++visibleImages;
-        if (!imageRegionsFull && right > left && bottom > top) {
-            if (imageRegions.size() < 128)
-                imageRegions.append(
-                        QRect(int(left), int(top), int(right - left), int(bottom - top)));
-            else {
-                imageRegions.clear();
-                imageRegions.append(QRect(QPoint(0, 0), pageSize));
-                imageRegionsFull = true;
-            }
-        }
-        bool invertIllustration = false;
-        if (dark && inversion && !equationImage(image)) {
-            const auto node = reinterpret_cast<quintptr>(image->GetSourceNode());
-            // Vector details can appear at a larger size. Do not reuse a smaller raster verdict.
-            const auto key = std::make_tuple(node, image->IsScalable() ? width : 0,
-                                             image->IsScalable() ? height : 0);
-            auto found = inversion->constFind(key);
-            if (node && found != inversion->constEnd()) {
-                invertIllustration = found.value();
-            } else {
-                IllustrationProbe probe(image->IsScalable() ? width : image->GetWidth(),
-                                        image->IsScalable() ? height : image->GetHeight());
-                invertIllustration = probe.eligible(image);
-                if (inversion->size() >= 1024)
-                    inversion->clear();
-                if (node)
-                    inversion->insert(key, invertIllustration);
-            }
-        }
-        if (dark && (equationImage(image) || invertIllustration))
-            image = LVImageSourceRef(new EquationImage(image));
-        // Composite images in the final page colors. CREngine's invert-images
-        // option instead blends transparency against a white background.
-        if (dark)
-            InvertRect(x, y, x + width, y + height);
-        LVColorDrawBuf::Draw(image, x, y, width, height, dither);
-        hasUnsupportedFormatting |= unsupportedImage && imageHasVisiblePixels;
-        if (dark)
-            InvertRect(x, y, x + width, y + height);
-    }
-
-private:
-    QSize pageSize;
-    bool imageRegionsFull = false;
-    bool unsupportedSource = false;
-    bool imageHasVisiblePixels = false;
-    bool dark;
-    bool normalizeTextColors;
-    QMap<std::tuple<quintptr, int, int>, bool> *inversion;
-};
-
 QVector<QRect> colorTileRegions(const QVector<uchar> &tiles, int columns, int rows,
                                 const QSize &size)
 {
@@ -412,6 +161,7 @@
 {
     searchText_.reset();
     sourceIndex_.reset();
+    comicImageRequests_.clear();
     engine_.reset();
     source_.reset();
     // Document work and destruction run on the engine worker. A preview may
@@ -468,6 +218,26 @@
                 ShutdownFontManager();
                 return false;
             }
+        }
+    }
+    // Firmware copies live under a new private directory on every launch.
+    // Hash their actual decoded bytes, never the random pathname or a basename.
+    // Restrict this to registered systemFiles: other font sources retain their
+    // existing cache identity and document-font scoping.
+    for (const auto &font : readingFonts) {
+        for (const auto &path : font.files) {
+            if (!fonts_.sources.systemFiles.contains(path))
+                continue;
+            QFile file(path);
+            QCryptographicHash hash(QCryptographicHash::Sha256);
+            if (!file.open(QIODevice::ReadOnly) || !hash.addData(&file)) {
+                readingFonts.clear();
+                ShutdownFontManager();
+                return false;
+            }
+            const auto identity = QByteArray("kobalt-system-sha256:") + hash.result().toHex();
+            fontMan->SetFontFileIdentity(lString8(path.toUtf8().constData()),
+                                        lString8(identity.constData()));
         }
     }
     // The generic monospace family for code, also under a chosen reading font,
@@ -609,28 +379,31 @@
 
 QByteArray EngineDocument::documentCachePolicy() const
 {
+    const auto modePolicy = cachePolicy_ + (comicsMode_ ? ":comics-v5:on" : "");
     // Detect CSS edits for cache reuse only. User CSS is never an installation asset.
     if (userStyleSheet_.isEmpty()) {
-        return cachePolicy_;
+        return modePolicy;
     }
     if (!policy_.isEmpty() && policySheet_.isSharedWith(userStyleSheet_)
-        && policyBase_ == cachePolicy_)
+        && policyBase_ == modePolicy)
         return policy_;
     policySheet_ = userStyleSheet_;
-    policyBase_ = cachePolicy_;
-    policy_ = cachePolicy_ + ":user-css-v1:"
+    policyBase_ = modePolicy;
+    policy_ = modePolicy + ":user-css-v1:"
             + QCryptographicHash::hash(userStyleSheet_, QCryptographicHash::Sha256).toHex();
     return policy_;
 }
 
 bool EngineDocument::saveDocumentCache()
 {
+    if (fb2StartupSlice_) return fullDocumentReady() && full_->saveDocumentCache();
     if (!engine_ || cacheDirectory_.isEmpty() || cacheFingerprint_.isEmpty()
         || !resourceError().isEmpty() || !pages())
         return false;
     // Only a document opened under this book's key may write that key's file.
     const auto name = engine_->getDocProps()->getStringDef(DOC_PROP_FILE_NAME, "");
-    if (QString::fromUtf8(UnicodeToUtf8(name).c_str()) != documentCacheName(cacheFingerprint_))
+    if (QString::fromUtf8(UnicodeToUtf8(name).c_str())
+            != documentCacheName(cacheFingerprint_) + (fb2Document_ ? QStringLiteral(".fb2") : QString()))
         return false;
     auto *document = engine_->getDocument();
     DocumentCacheScope cache(cacheDirectory_);
@@ -651,13 +424,15 @@
 
 bool EngineDocument::saveDocumentCacheStep(int milliseconds)
 {
+    if (fb2StartupSlice_) return !fullDocumentReady() || full_->saveDocumentCacheStep(milliseconds);
     // The same book and key as saveDocumentCache(); a step that cannot write
     // leaves the rest to it.
     if (!engine_ || cacheDirectory_.isEmpty() || cacheFingerprint_.isEmpty()
         || !resourceError().isEmpty() || !pages())
         return true;
     const auto name = engine_->getDocProps()->getStringDef(DOC_PROP_FILE_NAME, "");
-    if (QString::fromUtf8(UnicodeToUtf8(name).c_str()) != documentCacheName(cacheFingerprint_))
+    if (QString::fromUtf8(UnicodeToUtf8(name).c_str())
+            != documentCacheName(cacheFingerprint_) + (fb2Document_ ? QStringLiteral(".fb2") : QString()))
         return true;
     auto *document = engine_->getDocument();
     if (document->koblazeCacheMapped() && !document->isCacheFileStale())
@@ -691,7 +466,8 @@
 bool EngineDocument::removeDocumentCache(bool allBooks)
 {
     const auto directory = cacheDirectory_;
-    const auto name = documentCacheName(cacheFingerprint_);
+    const auto name = documentCacheName(cacheFingerprint_)
+            + (fb2Document_ ? QStringLiteral(".fb2") : QString());
     if (directory.isEmpty() || (!allBooks && name.isEmpty()))
         return false;
     // A mapped document keeps its cache file open and writes to it. Every
@@ -759,6 +535,8 @@
 void EngineDocument::configure(QSize size, const QJsonObject &settings)
 {
     auto saved = settings;
+    appearance::migrateLegacyNotes(saved);
+    comicsMode_ = saved.value(appearance::comicsModeKey).toBool(false);
     appearance::migrateLineSpacing(saved);
     // Outline thickness must not affect layout-time italic overhang measurements.
     setExtraFontWeight(0);
@@ -833,9 +611,9 @@
         bionic_ = "bold";
     if (bionic_ != "bold")
         bionic_ = "off";
-    face_ = saved.value("font_face").toString(defaultFontFace);
+    face_ = localeReadingFamily(saved.value("font_face").toString(localeDefaultFontFace()));
     if (face_ == "KF Libron")
-        face_ = defaultFontFace;
+        face_ = localeDefaultFontFace();
     alignment_ = saved.value("text_alignment").toString("left");
     if (!validAlignment(alignment_))
         alignment_ = "publisher";
@@ -844,9 +622,9 @@
         const auto family = saved.value(appearance::fallbackFontKeys[index]).toString();
         fallbackFaces_[index] = faces.contains(family) ? family : QString();
     }
-    defaultFace_ = saved.value("default_font_face").toString(defaultFontFace);
+    defaultFace_ = localeReadingFamily(saved.value("default_font_face").toString(localeDefaultFontFace()));
     if (!faces.contains(defaultFace_))
-        defaultFace_ = defaultFontFace;
+        defaultFace_ = localeDefaultFontFace();
     if (!face_.isEmpty() && !faces.contains(face_))
         face_ = defaultFace_;
     const auto axis = weightAxis();
@@ -862,6 +640,10 @@
     twoColumnsLandscape_ = saved.value("two_columns_landscape").toBool(false);
     columns_ = twoColumnsLandscape_ ? (size.width() > size.height() ? 2 : 1)
                                     : qBound(1, saved.value("columns").toInt(1), 2);
+    baseColumns_ = columns_;
+    const auto effectiveLayout = comicPageLayout(
+            comicsMode_, baseColumns_, lvRect(margin_, topMargin_, margin_, bottomMargin_));
+    columns_ = effectiveLayout.columns;
     columnSpacing_ = qBound(0, saved.value("column_spacing").toInt(readingPixels(60)),
                             maximumMarginPixels());
     columnSpacingPercent_ = saved.value("column_spacing_percent").toInt(0);
@@ -878,6 +660,7 @@
     landmarks_.clear();
     engine_ = std::make_unique<ColumnView>();
     engine_->setHangingPunctuation(hangingPunctuation_);
+    engine_->setComicSpreads(comicsMode_);
     engine_->setColumns(columns_);
     engine_->setColumnSpacing(columnSpacing_);
     // CREngine defaults to a 72-pixel cap. Use the same physical limits as the controls.
@@ -941,11 +724,11 @@
                                                                        : 0,
                                 verticalSpacingScope_ == "protection");
     engine_->setDefaultFontFace(
-            lString8((face_.isEmpty() ? QString(defaultFontFace) : face_).toUtf8().constData()));
+            lString8((face_.isEmpty() ? QString(localeDefaultFontFace()) : face_).toUtf8().constData()));
     engine_->setFontSize(pixels_);
     // CSS sets the line height; the engine must not multiply it again.
     engine_->setDefaultInterlineSpace(100);
-    engine_->setPageMargins(lvRect(margin_, topMargin_, margin_, bottomMargin_));
+    engine_->setPageMargins(effectiveLayout.margins);
     engine_->setPageHeaderInfo(0);
     engine_->setShowCover(false);
     engine_->setBackgroundColor(0xffffff);
@@ -1150,7 +933,11 @@
             return false;
     }
 #endif
-    if (!showSliceOf(position) || pointer.toPoint().y < 0)
+    if (!showSliceOf(position))
+        return false;
+    // A cold-FB2 prefix can promote to a full native document here.
+    pointer = ldomXPointerEx(engine_->getDocument()->createXPointer(cre(position)));
+    if (pointer.isNull() || pointer.toPoint().y < 0)
         return false;
     engine_->goToBookmark(pointer);
     anchor_ = position;
@@ -1210,6 +997,9 @@
             settings.value("beautifier_initials").toBool(beautifierInitials_);
     const bool beautifierSpacing = settings.value("beautifier_spacing").toBool(beautifierSpacing_);
     const bool beautifierIndent = settings.value("beautifier_indent").toBool(beautifierIndent_);
+    const bool comics = settings.contains(appearance::comicsModeKey)
+            ? settings.value(appearance::comicsModeKey).toBool(false) : comicsMode_;
+    const bool comicsChanged = comics != comicsMode_;
     const int margin = settings.value("margin_pixels").toInt(margin_);
     const int topMargin = settings.value("top_margin_pixels").toInt(topMargin_);
     const int bottomMargin = settings.value("bottom_margin_pixels").toInt(bottomMargin_);
@@ -1265,9 +1055,12 @@
         size = size_;
     const bool landscapeColumns =
             settings.value("two_columns_landscape").toBool(twoColumnsLandscape_);
-    const int columns = landscapeColumns
+    const int baseColumns = landscapeColumns
             ? (size.width() > size.height() ? 2 : 1)
-            : settings.value("columns").toInt(twoColumnsLandscape_ ? 1 : columns_);
+            : settings.value("columns").toInt(twoColumnsLandscape_ ? 1 : baseColumns_);
+    const auto effectiveLayout = comicPageLayout(
+            comics, baseColumns, lvRect(margin, topMargin, margin, bottomMargin));
+    const int columns = effectiveLayout.columns;
     const int gapPercent = settings.value("column_spacing_percent").toInt(columnSpacingPercent_);
     const int columnSpacing = gapPercent ? qRound(pixels * gapPercent / 100.0)
                                          : settings.value("column_spacing").toInt(columnSpacing_);
@@ -1316,7 +1109,7 @@
     const bool bionicChanged = bionic != bionic_;
     // Outline thickness changes pixels only. Keep the formatted page and its anchors.
     const bool thicknessChanged = weight != weight_;
-    const bool styled = normalizeTextColors != normalizeTextColors_
+    const bool styled = comicsChanged || normalizeTextColors != comicsChanged || normalizeTextColors_
             || normalizeLightWeights != normalizeLightWeights_
             || inpageFootnotes != inpageFootnotes_ || beautifierInitials != beautifierInitials_
             || beautifierSpacing != beautifierSpacing_ || beautifierIndent != beautifierIndent_
@@ -1335,6 +1128,10 @@
                 || chapterStartsSpread != chapterStartsSpread_);
     chapterStartsSpread_ = chapterStartsSpread;
     const bool resized = size != size_ || columns != columns_ || columnSpacing != columnSpacing_;
+    baseColumns_ = baseColumns;
+    comicsMode_ = comics;
+    engine_->setComicSpreads(comicsMode_);
+    if (comicsChanged && comicsMode_) markComicImages(engine_.get());
     twoColumnsLandscape_ = landscapeColumns;
     columnSpacingPercent_ = gapPercent;
     if (!verticalChanged && !styled && !resized && weight == weight_ && dark == darkMode_
@@ -1412,7 +1209,7 @@
         setExtraFontWeight(0);
         auto properties = LVCreatePropsContainer();
         properties->setInt(PROP_FONT_BASE_WEIGHT, LVRendGetBaseFontWeight());
-        properties->setInt(PROP_FORMAT_SPACE_WIDTH_SCALE_PERCENT, wordSpacing_);
+            properties->setInt(PROP_FORMAT_SPACE_WIDTH_SCALE_PERCENT, wordSpacing_);
         properties->setInt(PROP_FORMAT_MAX_ADDED_LETTER_SPACING_PERCENT, justificationTracking_);
         properties->setInt(PROP_FLOATING_PUNCTUATION, hangingPunctuation_);
         properties->setInt(PROP_RENDER_BLOCK_RENDERING_FLAGS,
@@ -1422,17 +1219,18 @@
         engine_->propsApply(properties);
         engine_->requestRender();
         applyPublisherFontFallbacks();
-        engine_->setPageMargins(lvRect(margin, topMargin, margin, bottomMargin));
+        engine_->setPageMargins(effectiveLayout.margins);
         engine_->setFontSize(pixels);
         engine_->setDefaultInterlineSpace(100);
         applyStyleSheet();
     }
-    if (bionicChanged) {
+    if (bionicChanged || comicsChanged) {
         if (!cacheFingerprint_.isEmpty())
             engine_->getDocProps()->setHex(
-                    DOC_PROP_FILE_CRC32,
-                    documentCacheChecksum(documentCachePolicy() + ":bionic-v3:" + bionic_.toUtf8(),
-                                          domVersion_));
+                DOC_PROP_FILE_CRC32,
+                documentCacheChecksum(documentCachePolicy() + fb2::cachePolicy(fb2Document_) +
+                                          ":bionic-v3:" + bionic_.toUtf8(),
+                                      domVersion_));
         engine_->getDocument()->getProps()->setInt("kobalt.bionic.mode", bionic_ == "bold" ? 1 : 0);
         engine_->requestRender();
     }
@@ -1445,6 +1243,7 @@
         engine_->Resize(size.width(), size.height());
     }
     cache_.clear();
+    comicImageRequests_.clear();
     spareImage_ = {};
     damage_.clear();
     if (thicknessChanged) {
@@ -1474,6 +1273,7 @@
             alternateViewport_ = {};
         }
     }
+    if (comicsMode_ && resized) applyStyleSheet();
     if (slices()) {
         // Slice starts belong to the old pagination. Rebuild them from the
         // chapter start before locating the reading position in the new layout.
@@ -1511,6 +1311,7 @@
     engine_->Render();
 #endif
     engine_->groupColumns(hideNonlinearFragments_, chapterStartsSpread_);
+    engine_->rebuildComicSpreads();
     cutSlice();
     return true;
 }
@@ -1568,11 +1369,11 @@
     const bool publisher = face_.isEmpty();
     const bool useDefaults = publisher && embeddedFontCount() == 0;
     const auto defaultSans =
-            fontFaces().contains(publisherSansFontFace) ? publisherSansFontFace : "IBM Plex Sans";
+            fontFaces().contains(localePublisherSansFontFace()) ? localePublisherSansFontFace() : "IBM Plex Sans";
     // The first field is empty so named publisher and embedded fonts keep precedence.
     // Explicit family choices also resolve generic CSS in books with embedded fonts.
     const auto serif = publisher
-            ? (fallbackFaces_[0].isEmpty() ? (useDefaults ? QString(defaultFontFace) : QString())
+            ? (fallbackFaces_[0].isEmpty() ? (useDefaults ? QString(localeDefaultFontFace()) : QString())
                                            : fallbackFaces_[0])
             : QString();
     const auto sans = publisher
@@ -1588,7 +1389,7 @@
                                                             : FONT_LIGHT_WEIGHTS_REGULAR);
     engine_->propsApply(properties);
     const auto fallback =
-            fallbackFaces_[0].isEmpty() ? QString(defaultFontFace) : fallbackFaces_[0];
+            fallbackFaces_[0].isEmpty() ? QString(localeDefaultFontFace()) : fallbackFaces_[0];
     engine_->setDefaultFontFace(lString8((publisher ? fallback : face_).toUtf8().constData()));
 }
 
@@ -1639,8 +1440,8 @@
     // font size of the element that sets it, and children inherit the result, so
     // each block that holds text, table cells and captions included, sets its own.
     overrides +=
-            QString("body,p,div,section,article,blockquote,li,dt,dd,h1,h2,h3,h4,h5,h6,td,th,caption,figcaption { line-height:%1% !important; }")
-                    .arg(spacing_);
+            QString("body,p,div,section,article,blockquote,li,dt,dd,h1,h2,h3,h4,h5,h6,td,th,caption,figcaption%1 { line-height:%2% !important; }")
+                    .arg(QString::fromLatin1(forkstyles::fb2LineHeightSelectors())).arg(spacing_);
     {
         const QString prose =
                 "p[data-kobalt-beautify=\"body\"], p[data-kobalt-beautify=\"opening\"], p[data-kobalt-beautify=\"first-letter\"]";
@@ -1674,12 +1475,16 @@
 *[type~="endnote"]:not(a), *[type~="rearnote"]:not(a),
 *[role~="doc-note"]:not(a), *[role~="doc-footnote"]:not(a),
 *[role~="doc-endnote"]:not(a), *[role~="doc-rearnote"]:not(a),
-._idFootnotes > ._idFootnote:not(a), [data-kobalt-page-note="start"] {
+._idFootnotes > ._idFootnote:not(a), [data-kobalt-page-note="start"])css";
+        overrides += forkstyles::fb2NoteSelectors();
+        overrides += R"css( {
     -cr-hint: footnote-inpage;
     font-size: 0.8rem;
 }
 [data-kobalt-page-note="extend"] { -cr-hint: extend-footnote-inpage; }
-/* Dedicated note groups must not paint their original box around moved notes. */
+)css";
+        overrides += forkstyles::noteLabelsCss();
+        overrides += R"css(/* Dedicated note groups must not paint their original box around moved notes. */
 [data-kobalt-page-note="box"], ._idFootnotes {
     -cr-hint: late;
     margin: 0 !important;
@@ -1718,9 +1523,13 @@
 }
 )css";
     }
-    engine_->setStyleSheet(lString8(readerHtmlCss) + lString8(readerOverridesCss)
-                           + lString8(overrides.toUtf8().constData()) + lString8("\n")
-                           + lString8(userStyleSheet_.constData()));
+    const auto base = fb2Document_ ? lString8(readerFb2Css)
+                                   : lString8(readerHtmlCss) + lString8(readerOverridesCss);
+    const auto comicsCss = comicsMode_ ? lString8(comicPageCss()) : lString8();
+    const auto spreadCss = comicsMode_ && size_.width() > size_.height()
+            ? lString8(comicSpreadCss()) : lString8();
+    engine_->setStyleSheet(base + lString8(overrides.toUtf8().constData()) + lString8("\n")
+                           + lString8(userStyleSheet_.constData()) + comicsCss + spreadCss);
 }
 
 void EngineDocument::resize(QSize size)
@@ -1818,7 +1627,8 @@
 {
     if (!source_ || !source_->resources)
         return false;
-    source_->resources->loadNextImage();
+    auto &resources = *source_->resources;
+    if (!loadVisibleComicImages()) resources.loadNextImage();
     return refreshImages();
 }
 
@@ -1832,6 +1642,7 @@
     if (engine_)
         engine_->getDocument()->clearAlternateLayout();
     alternateViewport_ = {};
+    comicImageRequests_.clear();
     cache_.clear();
     spareImage_ = {};
     damage_.clear();
@@ -1868,7 +1679,9 @@
     auto *document = engine_->getDocument();
     auto *list = engine_->getPageList();
     const auto anchor = document->createXPointer(cre(anchor_));
-    if (columns_ != 1 || anchor.isNull() || engine_->isVerticalText())
+    // Graphic screens are indivisible; anchored text slicing would crop art and
+    // confuse displayed-screen indices with internal source-page indices.
+    if (comicsMode_ || columns_ != 1 || anchor.isNull() || engine_->isVerticalText())
         return image(current);
     const int pageIndex = engine_->getBookmarkPage(anchor);
     if (pageIndex < 0 || pageIndex >= list->length()
@@ -1903,6 +1716,11 @@
     }
     // Stop after the last whole line, the same way that a page break does.
     int height = qMin(screen, chapterLimits.second - start);
+    // A chapter boundary can precede the restored text anchor after a reflow.
+    // Do not lend a non-positive page to the renderer; the ordinary current
+    // frame uses the same new settings and already contains the anchor.
+    if (height <= 0)
+        return image(current);
     const auto last = document->createXPointer(lvPoint(0, start + height - 1),
                                                PT_DIR_SCAN_BACKWARD_LOGICAL_FIRST);
     lvRect box;
@@ -1927,6 +1745,17 @@
     if (!kept.isNull())
         cache_.insert(pageIndex, kept);
     damage_ = keptDamage;
+    // Reflowing an FB2 draft out of comics can leave the anchored crop empty
+    // even though its ordinary page contains text. Never replace that valid
+    // current frame with an empty crop. This is a fresh frame of this draft,
+    // not a saved picture from the previous mode/viewport. Image-only pages
+    // and genuinely empty reading pages retain their existing behavior.
+    if (result.isNull() || (pageNeedsTextSample(result)
+                           && pageContent(result).images.rectangles.isEmpty())) {
+        const auto frame = image(current);
+        if (!frame.isNull() && !pageNeedsTextSample(frame))
+            return frame;
+    }
     return result;
 }
 
@@ -1948,6 +1777,13 @@
     if (result.isNull())
         return {};
     PageDrawBuffer buffer(result, darkMode_, true, normalizeTextColors_, &imageInversion_);
+    const bool trackSpread = beginComicImageRequests(pageNumber);
+    const auto comics = paintComicPage(pageNumber, result, buffer);
+    if (comics == ComicPaint::Failed) {
+        if (trackSpread) source_->resources->endImageRequests();
+        return {};
+    }
+    if (comics == ComicPaint::NotHandled) {
     if (columns_ == 1) {
         engine_->drawColumn(buffer, pageNumber, 0);
     } else {
@@ -1978,6 +1814,8 @@
                 buffer.imageRegions.append(region.translated(x, 0));
         }
     }
+    }
+    if (trackSpread) finishComicImageRequests(pageNumber);
     // CREngine composites into 0x00RRGGBB. Qt's opaque RGB32 contract requires
     // 0xffRRGGBB, including when a painter uses this image as a source.
     bool hasColor = false;
@@ -2167,6 +2005,10 @@
     mix(quint64(quintptr(engine_->getDocument())));
     mix(engine_->getDocumentRenderingHash(true));
     mix(columns_);
+    mix(comicsMode_);
+    mix(size_.width());
+    mix(size_.height());
+    mix(engine_->getPageCount());
     mix(columns_ > 1 && hideNonlinearFragments_);
     mix(columns_ > 1 && chapterStartsSpread_);
     mix(verticalSpacing_ == "center" ? 2 : verticalSpacing_ == "expand" ? 1 : 0);
@@ -2528,7 +2370,7 @@
     if (!engine_ || total <= 0)
         return info;
     const LayoutGeneration generation{ 0, layoutSignature() };
-    if (windowFirst_ >= 0) {
+    if (fb2StartupSlice_ || windowFirst_ >= 0) {
         // The window can start or end inside a contents entry. Its page
         // indexes describe neither the entire chapter nor the entire book.
         info.bookPage = info.bookPages = Query<int>::pending(generation);
@@ -2640,6 +2482,8 @@
 
 int EngineDocument::embeddedFontCount() const
 {
+    if (fb2Document_)
+        return 0;
     if (source_ && source_->embeddedFonts >= 0) {
         return source_->embeddedFonts;
     }
@@ -2705,7 +2549,8 @@
               { "reduce_chapter_spacing", reduceChapterSpacing_ },
               { "vertical_justification", verticalSpacing_ },
               { "vertical_spacing_scope", verticalSpacingScope_ },
-              { "columns", columns_ },
+              { appearance::comicsModeKey, comicsMode_ },
+              { "columns", baseColumns_ },
               { "two_columns_landscape", twoColumnsLandscape_ },
               { "chapter_starts_spread", chapterStartsSpread_ },
               { "column_spacing_percent", columnSpacingPercent_ },
```

### src/engine/blaze/adapter/engine_document.h

```diff
--- upstream/src/engine/blaze/adapter/engine_document.h
+++ fork/src/engine/blaze/adapter/engine_document.h
@@ -32,6 +32,7 @@
 
 namespace kobalt {
 class ColumnView;
+class PageDrawBuffer;
 
 namespace nickel {
 class NickelPositionCodec;
@@ -225,7 +226,7 @@
 
     double bookFraction() const override;
 
-    bool partOfBook() const override { return windowFirst_ >= 0 && spineItemCount_ > 0; }
+    bool partOfBook() const override { return fb2StartupSlice_ || (windowFirst_ >= 0 && spineItemCount_ > 0); }
 
     RoughPages roughPages() const override;
     QVector<int> wholeBookPages(const QStringList &positions,
@@ -259,7 +260,7 @@
 
     bool continuesAfter() const override
     {
-        return windowFirst_ >= 0
+        return fb2StartupSlice_ ? sliceEnd_ < spineItemText() : windowFirst_ >= 0
                 && ((slices() && sliceEnd_ < spineItemText()) || adjacentSpineItem(1) >= 0);
     }
 
@@ -305,6 +306,7 @@
                             const std::function<bool()> &current = {},
                             const QStringList &bookmarkPositions = {},
                             bool adoptingFullDocument = false) override;
+    QImage frameImage() override;
     // One screen that starts at the reading position instead of a page break. With
     // stayInChapter, it starts earlier near a chapter's end, so that a full screen stays in
     // the chapter. Without it, the text continues past the chapter to fill the screen.
@@ -389,6 +391,13 @@
     enum class AppearanceAction { Validate, Apply };
     bool updateAppearance(const appearance::Patch &patch, QSize size, OpeningProgress progress,
                           AppearanceAction action);
+    enum class ComicPaint { NotHandled, Painted, Failed };
+    ComicPaint paintComicPage(int pageNumber, QImage &result, PageDrawBuffer &buffer);
+    bool beginComicImageRequests(int pageNumber);
+    void finishComicImageRequests(int pageNumber);
+    bool loadVisibleComicImages();
+    bool loadComicImages(int pageNumber);
+    QImage comicFrameImage(int pageNumber);
     // Sets the current and next entries of `links` around `position`.
     ChapterSelection chapterAround(const QVector<ChapterLink> &links,
                                    const QString &position) const;
@@ -462,6 +471,8 @@
     QPair<int, qint64> sourceIndexUsage() const;
     int columns_ = 1, columnSpacing_ = readingPixels(60), columnSpacingPercent_ = 0;
     bool twoColumnsLandscape_ = false, chapterStartsSpread_ = false;
+    bool comicsMode_ = false;
+    int baseColumns_ = 1;
     QSize size_;
     QString anchor_;
     std::function<bool()> interrupt_;
@@ -527,7 +538,8 @@
     // True when the one spine item of the window is laid out in slices.
     bool slices() const
     {
-        return slicePages_ > 0 && windowFirst_ >= 0 && windowFirst_ == windowLast_;
+        return slicePages_ > 0 && (fb2StartupSlice_
+                || (windowFirst_ >= 0 && windowFirst_ == windowLast_));
     }
 
     // The characters of text in one slice, for the current font and page.
@@ -749,6 +761,11 @@
     qint64 cacheBytes_ = 0;
     bool openedFromCache_ = false;
     bool bypassDocumentCache_ = false;
+    bool fb2Document_ = false;
+    // Device experiment: only a cold, new FB2 opens with a prefix layout.
+    // This is NOT an EPUB spine window; native DOM positions never change.
+    bool fb2StartupSlice_ = false;
+    ldomNode *fb2MainBody() const;
     QVector<ChapterLink> contents_, graph_;
     // Native chapter metadata is separate from a graph derived from the DOM.
     bool externalChapters_ = false;
@@ -786,8 +803,8 @@
     quint64 layoutSignature() const;
     const ChapterIndex &chapterIndex(ChapterIndex &index, const QVector<ChapterLink> &source,
                                      bool toc) const;
-    QString face_ = defaultFontFace;
-    QString defaultFace_ = defaultFontFace;
+    QString face_ = localeDefaultFontFace();
+    QString defaultFace_ = localeDefaultFontFace();
     std::array<QString, 3> fallbackFaces_;
     QString alignment_ = "left";
     int pixels_ = defaultFontPixels(), spacing_ = defaultLineSpacing, paragraphSpacing_ = -1,
@@ -825,6 +842,7 @@
     int alternateColumns_ = 1, alternateColumnSpacing_ = 0, layoutPpi_ = 0;
     QByteArray layoutCss_;
     QMap<int, QImage> cache_;
+    QMap<int, QStringList> comicImageRequests_;
     // One retired page, owned only by this document. Never retain client images.
     QImage spareImage_;
     quint64 imageRevision_ = 0;
@@ -852,6 +870,7 @@
                     QString *error, OpeningProgress progress = {}, OpeningResult *result = nullptr,
                     std::function<void()> coverReady = {}, QSet<QString> skippedFonts = {},
                     std::function<void()> cacheReady = {}, int widened = 0);
+    bool openFb2Preview(EngineDocument &source, QSize size, QString *error);
     void trim();
     void applyPublisherFontFallbacks();
     void applyStyleSheet();
```

### src/engine/blaze/adapter/reader_alignment.cpp

```diff
--- upstream/src/engine/blaze/adapter/reader_alignment.cpp
+++ fork/src/engine/blaze/adapter/reader_alignment.cpp
@@ -1,3 +1,4 @@
+#include "reader_fb2.h"
 #include "support/qt_compat.h"
 #include "reader_alignment.h"
 #include "stop_point.h"
@@ -33,6 +34,8 @@
 
 bool preserve(ldomNode *node, lUInt16 tag, const lString32 &type)
 {
+    if (fb2::preserveAlignment(node))
+        return true;
     static const QSet<lUInt16> elements{
         el_h1,      el_h2,         el_h3,      el_h4,    el_h5,     el_h6,     el_header,
         el_figure,  el_figcaption, el_caption, el_table, el_img,    el_image,  el_svg,
```

### src/engine/blaze/adapter/reader_beautifier.cpp

```diff
--- upstream/src/engine/blaze/adapter/reader_beautifier.cpp
+++ fork/src/engine/blaze/adapter/reader_beautifier.cpp
@@ -1,3 +1,4 @@
+#include "reader_fb2.h"
 #include "reader_beautifier.h"
 #include "stop_point.h"
 #include <fb2def.h>
@@ -22,7 +23,7 @@
                                      el_code,       el_math,  el_ruby,    el_nav,    el_header,
                                      el_footer,     el_h1,    el_h2,      el_h3,     el_h4,
                                      el_h5,         el_h6 };
-    if (tags.contains(tag))
+    if (fb2::preserveBeautifier(node) || tags.contains(tag))
         return true;
     static const QRegularExpression names(
             "(?:^|[\\s_-])(?:quote|quotation|blockquote|letter|signature|verse|poem|poetry|stanza|caption|epigraph|dedication|footnote|endnote|noteref|title|subtitle|heading|scene|break|separator|copyright|toc)(?:$|[\\s_-])",
@@ -159,7 +160,7 @@
             // reflow updates their rendering when the source float is disabled.
             const bool leadingBox = !precedingText
                     && (childTag == el_floatBox || (firstLetter && childTag == el_pseudoElem));
-            if ((!inlineTags.contains(childTag) && !leadingBox) || special(child, childTag)) {
+            if ((!(inlineTags.contains(childTag) || fb2::inlineElement(text(child->getNodeName()))) && !leadingBox) || special(child, childTag)) {
                 safe = false;
                 break;
             }
```

### src/engine/blaze/adapter/reader_source.cpp

```diff
--- upstream/src/engine/blaze/adapter/reader_source.cpp
+++ fork/src/engine/blaze/adapter/reader_source.cpp
@@ -1,3 +1,4 @@
+#include "reader_comics.h"
 #include "support/main_thread.h"
 #include "engine/engine_worker.h"
 #include "stop_point.h"
@@ -6,6 +7,8 @@
 #include "support/diagnostics.h"
 #include "engine_document.h"
 #include "reader_source.h"
+#include "reader_fb2.h"
+#include "publication/fb2.h"
 #include "kobo_styles.h"
 #include "reader_render_callback.h"
 #include "reader_alignment.h"
@@ -291,7 +294,7 @@
 {
 public:
     explicit ContentContainer(LVContainerRef source, QSet<QString> skippedFonts = {})
-        : source(source), skippedFonts_(std::move(skippedFonts))
+        : source(source), skippedFonts_(std::move(skippedFonts)), singleComicPages_(singleComicPages(source))
     {
     }
 
@@ -346,6 +349,18 @@
             return stream;
         }
         auto cleaned = withoutKoboStyleHacks(bytes);
+        if (singleComicPages_.contains(QDir::cleanPath(path))) {
+            // Byte offsets from Latin-1 are identical to the source, including UTF-8.
+            // Keep the source file unchanged; only the engine input gets the marker.
+            const QRegularExpression body(QStringLiteral("<body(?=[\\s>])"), QRegularExpression::CaseInsensitiveOption);
+            const auto match = body.match(QString::fromLatin1(cleaned));
+            if (match.hasMatch()) {
+                const int end = cleaned.indexOf('>', match.capturedEnd());
+                const auto bodyTag = cleaned.mid(match.capturedStart(), end - match.capturedStart());
+                if (!bodyTag.contains("data-kobalt-comic-single="))
+                    cleaned.insert(match.capturedEnd(), " data-kobalt-comic-single=\"1\"");
+            }
+        }
         if (cleaned == bytes) {
             stream->SetPos(0);
             return stream;
@@ -358,6 +373,7 @@
 
 private:
     QSet<QString> skippedFonts_;
+    QSet<QString> singleComicPages_;
 };
 
 class SectionContainer : public ContentContainer
@@ -491,6 +507,9 @@
     // Inspect the central directory before giving the archive to the engine.
     if (!publication.inspect(bytes, error))
         return false;
+    // This helper is exclusively for ZIP/EPUB callers. Raw FB2 has its own path.
+    if (publication.format() == Publication::PublicationFormat::Fb2)
+        return fail(strings::get("error.unsupported_epub_archive"));
     qint64 expanded = 0;
     for (const auto size : publication.sizes())
         expanded += size;
@@ -518,11 +537,16 @@
                           OpeningProgress progress)
 {
     Publication publication;
-    if (!inspectMemoryArchive(bytes, publication, error))
+    const bool rawFb2 = fb2::matchesHead(bytes.left(65536));
+    if (rawFb2 ? !publication.inspect(bytes, error)
+               : !inspectMemoryArchive(bytes, publication, error))
         return false;
     auto source = std::make_shared<ReaderSource>();
     source->sizes = publication.sizes();
-    if (publication.zip64()) {
+    source->isFb2 = publication.format() == Publication::PublicationFormat::Fb2;
+    if (source->isFb2) {
+        source->bytes = std::move(bytes);
+    } else if (publication.zip64()) {
         // Blaze's memory ZIP reader uses 32-bit offsets. Use the same bounded
         // member reader as file-backed books for ZIP64 input.
         struct MemoryArchive
@@ -574,6 +598,8 @@
     auto source = std::make_shared<ReaderSource>();
     source->resources = std::move(resources);
     source->sizes = sizes;
+    source->isFb2 = sizes.size() == 1
+            && sizes.contains(QString::fromLatin1(Publication::singleFb2ResourceName));
     source->container = LVContainerRef(new ResourceContainer(source->resources, sizes));
     return openSource(std::move(source), size, saved, error, std::move(progress), result,
                       std::move(coverReady), {}, std::move(cacheReady));
@@ -642,18 +668,21 @@
     phase.start();
     // Supplying a container skips format detection in the engine. Keep the
     // EPUB media-type check at this boundary for every resource provider.
-    const QByteArray expectedType("application/epub+zip");
-    auto mime = source->container->OpenStream(U"mimetype", LVOM_READ);
-    QByteArray mediaType(expectedType.size(), '\0');
-    lvsize_t read = 0;
-    if (mime.isNull() || mime->GetSize() != lvsize_t(mediaType.size())
-        || mime->Read(mediaType.data(), mediaType.size(), &read) != LVERR_OK
-        || read != lvsize_t(mediaType.size()) || mediaType != expectedType) {
-        if (source->resources && !source->resources->error().isEmpty())
-            return fail(OpeningFailureKind::Io, "opening.resource-read",
-                        source->resources->error());
-        return fail(OpeningFailureKind::Unsupported,
-                    strings::key("error.the_publication_is_not_an_epub"));
+    const bool loadingFb2 = source->isFb2;
+    if (!loadingFb2) {
+        const QByteArray expectedType("application/epub+zip");
+        auto mime = source->container->OpenStream(U"mimetype", LVOM_READ);
+        QByteArray mediaType(expectedType.size(), '\0');
+        lvsize_t read = 0;
+        if (mime.isNull() || mime->GetSize() != lvsize_t(mediaType.size())
+            || mime->Read(mediaType.data(), mediaType.size(), &read) != LVERR_OK
+            || read != lvsize_t(mediaType.size()) || mediaType != expectedType) {
+            if (source->resources && !source->resources->error().isEmpty())
+                return fail(OpeningFailureKind::Io, "opening.resource-read",
+                            source->resources->error());
+            return fail(OpeningFailureKind::Unsupported,
+                        strings::key("error.the_publication_is_not_an_epub"));
+        }
     }
     if (!initializeFonts())
         return fail(OpeningFailureKind::HostUnavailable,
@@ -663,6 +692,8 @@
         fullFailed_.clear();
         fullUncached_.clear();
     }
+    fb2Document_ = loadingFb2;
+    fb2StartupSlice_ = false;
     configure(size, saved);
     layoutInterrupted_ = false;
     openedFromCache_ = false;
@@ -687,6 +718,11 @@
 #else
     firstSpineItem = lastSpineItem = -1;
 #endif
+    // FB2 has no EPUB spine, including when reusing runtime keys from an EPUB.
+    if (loadingFb2) {
+        firstSpineItem = lastSpineItem = -1;
+        slicePages_ = 0;
+    }
     EngineSlowdownScope slowdown(firstSpineItem >= 0,
                                  [this] { return openInterrupt_ && openInterrupt_(); });
     QElapsedTimer windowTimer;
@@ -700,19 +736,20 @@
     if (keyed) {
         properties->setString(
                 DOC_PROP_FILE_NAME,
-                Utf8ToUnicode(lString8(documentCacheName(cacheFingerprint_).toUtf8().constData())));
+                Utf8ToUnicode(lString8((documentCacheName(cacheFingerprint_)
+                        + (loadingFb2 ? QStringLiteral(".fb2") : QString())).toUtf8().constData())));
         properties->setHex(
                 DOC_PROP_FILE_CRC32,
-                documentCacheChecksum(documentCachePolicy() + ":bionic-v3:" + bionic_.toUtf8(),
+                documentCacheChecksum(documentCachePolicy() + fb2::cachePolicy(fb2Document_) + ":bionic-v3:" + bionic_.toUtf8(),
                                       domVersion_));
         properties->setString(DOC_PROP_FILE_SIZE,
                               lString32::itoa(int(cacheBytes_ < 0                 ? 0
                                                           : cacheBytes_ > INT_MAX ? INT_MAX
                                                                                   : cacheBytes_)));
     } else
-        properties->setString(DOC_PROP_FILE_NAME, lString32(U"publication.epub"));
+        properties->setString(DOC_PROP_FILE_NAME, lString32(loadingFb2 ? U"publication.fb2" : U"publication.epub"));
     // Once for a source: showSpineItems() opens the same source again.
-    if (!source->parent && !source->contentContainer) {
+    if (!loadingFb2 && !source->parent && !source->contentContainer) {
         source->container =
                 LVContainerRef(new ContentContainer(source->container, std::move(skippedFonts)));
         source->contentContainer = true;
@@ -747,7 +784,29 @@
         // window of spine items. The others stay empty.
         koblazeSetSpineWindow(firstSpineItem, lastSpineItem);
 #endif
-        loaded = engine_->LoadDocument(LVCreateMemoryStream(), false, source_->container);
+        if (loadingFb2) {
+            // The virtual resource name covers both the ResourceCache path
+            // and the in-memory buffer used by desktop tests and previews.
+            LVStreamRef documentStream;
+            if (!source_->container.isNull()) {
+                documentStream = source_->container->OpenStream(
+                    cre(QString::fromLatin1(Publication::singleFb2ResourceName)).c_str(), LVOM_READ);
+            } else if (!source_->bytes.isEmpty()) {
+                documentStream =
+                    LVCreateMemoryStream(source_->bytes.data(), source_->bytes.size(), false, LVOM_READ);
+            }
+            if (documentStream.isNull())
+                return fail(OpeningFailureKind::InvalidContent,
+                            strings::key("error.the_reading_engine_could_not_open_this_epub"));
+            loaded = engine_->LoadDocument(documentStream, false);
+            if (loaded && engine_->getDocFormat() != doc_format_fb2) {
+                engine_.reset();
+                return fail(OpeningFailureKind::Unsupported,
+                            strings::key("error.the_publication_is_not_an_epub"));
+            }
+        } else {
+            loaded = engine_->LoadDocument(LVCreateMemoryStream(), false, source_->container);
+        }
 #if __has_include(<koblaze.h>)
         koblazeSetSpineWindow(-1, -1);
 #endif
@@ -794,7 +853,8 @@
     }
     if (coverReady)
         coverReady();
-    source_->embeddedFonts = source_->parent ? source_->parent->embeddedFonts : embeddedFontCount();
+    source_->embeddedFonts = fb2Document_ ? 0
+            : source_->parent ? source_->parent->embeddedFonts : embeddedFontCount();
     applyPublisherFontFallbacks();
     auto *document = engine_->getDocument();
     const auto renderingPolicy = Utf8ToUnicode(lString8(KOBALT_RENDERING_POLICY));
@@ -822,6 +882,12 @@
 #endif
     // These optional markers can be added to older parsed caches without
     // changing source text, IDs or saved positions.
+    if (fb2Document_ && !openedFromCache_) {
+        const auto language = engine_->getLanguage().trim();
+        fb2::bindLanguage(document->getRootNode(), qstring(language.empty()
+                ? lString32(TEXTLANG_DEFAULT_MAIN_LANG) : language));
+        fb2::markNumericNoteTitles(document->getRootNode());
+    }
     markPageNotes();
     // A cached book was saved with these markers and its styles. Marking it
     // again would discard the cached pages.
@@ -845,10 +911,12 @@
         if (!beautifierSkipped_)
             markBeautifierContent(document);
         markChapterLeadingImages(engine_.get());
-        markKoboLinkDecorations();
+        if (!fb2Document_)
+            markKoboLinkDecorations();
         // Loading computed styles before the body markers existed, including in previews.
         engine_->getDocument()->forceReinitStyles();
     }
+    if (comicsMode_) markComicImages(engine_.get());
 #ifdef KOBLAZE_CANCEL_CHECK
     koblazeCheckCancel();
 #endif
@@ -873,15 +941,76 @@
         }
     }
     activateFastShaping();
+#if __has_include(<koblaze.h>)
+    // Conservative first experiment: preserve warm cache and all saved-position
+    // openings. Explicit runtime window keys also mean a full/background load.
+    if (loadingFb2) {
+        const bool candidate = chapterMode() && !openedFromCache_
+                && !saved.contains("koblaze_first_spine_item")
+                && saved.value("position").toString().isEmpty()
+                && qgetenv("KOBALT_FB2_HYBRID") != "0";
+        auto *body = candidate ? fb2MainBody() : nullptr;
+        const int characters = body ? document->koblazeTextLength(body) : 0;
+        slicePages_ = candidate ? qMax(1, chapterSlicePages()) : 0;
+        fb2StartupSlice_ = candidate && body && characters > sliceSize() * 2;
+        if (!fb2StartupSlice_) slicePages_ = 0;
+        if (fb2StartupSlice_) {
+            // Never serialize a prefix under the full-book fingerprint.
+            engine_->getDocProps()->setString(DOC_PROP_FILE_NAME, lString32(U"fb2-startup-preview.fb2"));
+        }
+        openingTimes_["fb2_startup_slice"] = fb2StartupSlice_;
+        diagnostic("fb2-startup-plan", {
+            { "experiment", true }, { "slice", fb2StartupSlice_ },
+            { "chapter_mode", chapterMode() }, { "cache_hit", openedFromCache_ },
+            { "saved_position", !saved.value("position").toString().isEmpty() },
+            { "explicit_window", saved.contains("koblaze_first_spine_item") },
+            { "characters", characters }, { "slice_budget", sliceSize() } }, false);
+    }
+#endif
     applySlice();
+    document->koblazeResetRenderCheck();
     engine_->Render();
+    const auto &renderCheck = document->koblazeRenderCheck();
+    QJsonObject currentInputs, savedInputs;
+    for (int i = 0; i < KoblazeStyleInputs::count; ++i) {
+        const auto key = QString::fromLatin1(KoblazeStyleInputs::name(i));
+        currentInputs[key] = double(renderCheck.inputs.values[i]);
+        if (renderCheck.savedInputsValid)
+            savedInputs[key] = double(renderCheck.savedInputs.values[i]);
+    }
+    const auto layoutCheck = qt::object({
+        { "checks", renderCheck.checks }, { "rejected", renderCheck.rejected },
+        { "inputs", currentInputs }, { "saved_inputs", savedInputs },
+        { "saved_inputs_valid", renderCheck.savedInputsValid },
+        { "reasons", renderCheck.reasons }, { "policy_match", sameRenderingPolicy },
+        { "style", double(renderCheck.style) }, { "saved_style", double(renderCheck.savedStyle) },
+        { "stylesheet", double(renderCheck.sheet) }, { "saved_stylesheet", double(renderCheck.savedSheet) },
+        { "flags", double(renderCheck.flags) }, { "saved_flags", double(renderCheck.savedFlags) },
+        { "width", renderCheck.width }, { "saved_width", renderCheck.savedWidth },
+        { "height", renderCheck.height }, { "saved_height", renderCheck.savedHeight }
+    });
+    openingTimes_["model_layout_check"] = layoutCheck;
+    if (loadingFb2)
+        diagnostic("fb2-cache-layout-check", {
+            { "cache_hit", openedFromCache_ }, { "layout", layoutCheck }
+        }, false);
     engine_->groupColumns(hideNonlinearFragments_, chapterStartsSpread_);
+    engine_->rebuildComicSpreads();
     openingTimes_["model_paginate_ms"] = double(phase.restart());
     cutSlice();
 #if __has_include(<koblaze.h>)
     // The first slice also ends at a page that starts a block.
     if (!extendSlice())
         throw KoblazeRenderCancelled();
+    if (fb2StartupSlice_) {
+        diagnostic("fb2-startup-layout", {
+            { "pages", pages() }, { "visible_pages", visiblePages_ },
+            { "slice_end", sliceEnd_ }, { "characters", spineItemText() },
+            { "extra", sliceExtra_ }, { "layout_ms", double(phase.elapsed()) } }, false);
+        // Include safe-cut extension in the reported foreground pagination time.
+        openingTimes_["model_paginate_ms"] = openingTimes_.value("model_paginate_ms").toDouble()
+                + double(phase.elapsed());
+    }
 #endif
     spineItemCount_ = spineItems().size();
     windowFirst_ = firstSpineItem < 0 ? -1 : firstSpineItem;
@@ -1092,6 +1221,9 @@
 #if __has_include(<koblaze.h>)
     if (!source_ || !engine_ || (current && !current()))
         return false;
+    // An FB2 is always reopened as a full document, never an EPUB spine window.
+    if (fb2Document_)
+        fast = false;
     // Hybrid rendering prepared the whole book for this appearance: show
     // that document. Nothing is loaded and nothing moves on the page. The
     // appearance compares without the page estimate, which costs more to
@@ -1190,6 +1322,8 @@
 
 bool EngineDocument::showSpineItems(int first, int last, QString *error)
 {
+    if (fb2Document_)
+        first = last = -1;
     DiagnosticOperation turning("chapter-turn", engineCancellationRequested);
     EngineSlowdownScope slowdown;
     if (!source_ || !engine_)
@@ -1833,7 +1967,7 @@
                                                          bool cachedOnly)
 {
 #if __has_include(<koblaze.h>) && defined(KOBLAZE_CANCEL_CHECK)
-    if (slicePages_ <= 0 || windowFirst_ < 0 || !source_ || source_->parent || !engine_)
+    if (slicePages_ <= 0 || (!fb2StartupSlice_ && windowFirst_ < 0) || !source_ || source_->parent || !engine_)
         return FullDocument::None;
     const auto key = fullDocumentKey(settingsState());
     if (full_ && (key != fullKey_ || size_ != fullSize_))
@@ -1844,12 +1978,14 @@
         return FullDocument::None;
     if (current && !current())
         return FullDocument::Stopped;
+    if (cachedOnly && fb2StartupSlice_)
+        return FullDocument::None;
     if (cachedOnly) {
         // A parsed cache for another policy cannot supply this layout.
         const QString name = documentCacheName(cacheFingerprint_);
         const auto stem = name.size() > 25 ? name.left(12) + '-' + name.right(12) : name;
         const auto checksum = documentCacheChecksum(
-                documentCachePolicy() + ":bionic-v3:" + bionic_.toUtf8(), domVersion_);
+                documentCachePolicy() + fb2::cachePolicy(fb2Document_) + ":bionic-v3:" + bionic_.toUtf8(), domVersion_);
         const QString pattern = stem + '.' + QStringLiteral("%1").arg(checksum, 8, 16, QChar('0'))
                 + QStringLiteral(".*.cr3");
         const auto files = cacheDirectory_.isEmpty() || cacheFingerprint_.isEmpty()
@@ -2003,7 +2139,7 @@
     // The whole book has the real pages of every spine item. Chapter mode
     // counts with them now, so the page fields show the exact count before
     // the next turn shows the whole book.
-    {
+    if (!fb2StartupSlice_) {
         const auto settings = settingsState();
         PageEstimateRecord whole;
         if (PageEstimateRecord::fromJson(full_->wholeBookEstimateRecord(settings), &whole)
@@ -2193,6 +2329,16 @@
 {
     if (!engine_ || !delta)
         return false;
+    if (fb2StartupSlice_) {
+        const int end = visiblePages_ > 0 ? visiblePages_ : pages();
+        const int target = turnTarget(page(), delta);
+        if (delta < 0 || (target > page() && target < end))
+            return target != page() && go(target);
+        if (sliceEnd_ >= spineItemText())
+            return target != page() && go(target);
+        diagnostic("fb2-startup-promote", { { "reason", "turn-boundary" } }, false);
+        return setChapterMode(false, appearance::Patch(), size_) && turnInWindow(delta);
+    }
     // On the extra pages after the end of a slice, the next slice is due.
     // prepareAhead() usually did this already.
     if (delta > 0 && pastSliceEnd() && !enterNextSlice())
@@ -2275,7 +2421,7 @@
     if (spread >= 0 || ((!direction || target != page()) && !tail)) {
         auto &document = spread >= 0 ? *full_ : *this;
         PagePreview result;
-        result.image = document.image(target);
+        result.image = document.comicFrameImage(target);
         result.position = document.pageStart(target);
         result.ranges = document.pageRangeRects(target, ranges);
         result.bookmarked = !bookmarkPositions.isEmpty()
@@ -2304,7 +2450,7 @@
             || !preview->turnInWindow(direction))
             return {};
         PagePreview result;
-        result.image = preview->image(preview->page());
+        result.image = preview->frameImage();
         result.position = preview->pageStart(preview->page());
         result.ranges = preview->pageRangeRects(preview->page(), ranges);
         result.bookmarked = !bookmarkPositions.isEmpty()
@@ -2331,6 +2477,8 @@
     auto &source = static_cast<EngineDocument &>(other);
     if (!source.engine_)
         return fail(strings::get("error.no_section_to_preview"));
+    if (source.engine_->getDocFormat() == doc_format_fb2)
+        return openFb2Preview(source, size, error);
     const auto &fields = fontEdit.fields();
     if (!fields.isEmpty()
         && (fields.size() != 1
```

### src/engine/blaze/crengine/src/lvfntman.cpp

```diff
--- upstream/src/engine/blaze/crengine/src/lvfntman.cpp
+++ fork/src/engine/blaze/crengine/src/lvfntman.cpp
@@ -7693,6 +7693,7 @@
 private:
     lString8    _fallbackFontFacesString;  // comma separated list of fallback fonts
     lString8Collection _fallbackFontFaces; // splitted from previous
+    std::vector<std::pair<lString8, lString8>> _fileIdentities;
     LVFontRegistry      _registry;         // physical face registry
     LVFontSelector      _font_selector;    // font matching/selection (see LVFontSelector)
     LVFontInstanceCache _instance_cache;   // exact-match instance cache
@@ -7731,6 +7732,17 @@
     #endif
     LVMutex   _lock;
 public:
+
+    void SetFontFileIdentity(lString8 path, lString8 identity) override {
+        FONT_MAN_GUARD
+        for (auto &entry : _fileIdentities) {
+            if (entry.first == path) {
+                entry.second = identity;
+                return;
+            }
+        }
+        _fileIdentities.emplace_back(path, identity);
+    }
 
     void SetContentAddressedFontDirectory(lString8 directory) override {
         FONT_MAN_GUARD
@@ -7759,6 +7771,8 @@
                         && face.file_path.startsWith(_contentAddressedFontPrefix);
                 lUInt32 h = copied ? face.file_path.substr(_contentAddressedFontPrefix.length()).getHash()
                                    : face.file_path.getHash();
+                for (const auto &entry : _fileIdentities)
+                    if (entry.first == face.file_path) { h = entry.second.getHash(); break; }
                 h = h * 31 + (lUInt32)face.face_index;
                 h = h * 31 + face.typeface.getHash(); // family name: changes if a face is moved to another family
                 h = h * 31 + (lUInt32)(unsigned)(int)face._wght_min;
```

### src/reading/appearance_settings.cpp

```diff
--- upstream/src/reading/appearance_settings.cpp
+++ fork/src/reading/appearance_settings.cpp
@@ -1,5 +1,7 @@
+#include "reading/locale_font_roles.h"
 #include "reading/reading_progress.h"
 #include "appearance_settings.h"
+#include "menu_status.h"
 #include "features.h"
 #include "support/qt_compat.h"
 #include "page_navigation.h"
@@ -74,6 +76,7 @@
 {
     if (preferences.contains("schema") && preferences.value("schema").toDouble(-1) != 1)
         return preferences;
+    migrateLegacyNotes(preferences);
     if (!preferences.contains("bold_reading") && preferences.contains("bionic_reading"))
         preferences["bold_reading"] = preferences.value("bionic_reading");
     preferences.remove("bionic_reading");
@@ -101,6 +104,7 @@
     preferences.remove("smooth_images");
     preferences.remove("heavier_interface_text");
     preferences.remove("native_hide_status_bar");
+    preferences.remove(comicsModeKey); // Per-book only.
     preferences.remove("light_dark_mode_shortcut");
     preferences.remove("columns");
     preferences.remove("column_spacing");
@@ -223,6 +227,7 @@
     choice("header_footer", { "default", "alternative_a", "alternative_b", "phone", "custom" });
     choice("ui_palette", { "grayscale", "blue", "sage", "sepia" });
     choice("default_menu_view", { "none", "seek", "stats", "minimal" });
+    choice(menustatus::preferenceKey, { "session", "book_page" });
     choice("navigation_bar_buttons", { "chapters", "pages" });
     choice("chapter_groups", { "current", "all", "off" });
     choice("page_navigation", { "taps_and_swipes", "taps_only", "swipes_only", "buttons_only" });
@@ -428,9 +433,9 @@
     // Global fallbacks also replace stale values in an existing book's state.
     for (const auto *key : fallbackFontKeys)
         saved[key] = preferences.value(key).toString();
-    const auto face = preferences.value("default_font_face").toString(defaultFontFace);
+    const auto face = kobalt::localeReadingFamily(preferences.value("default_font_face").toString(localeDefaultFontFace()));
     // Publisher is an empty override. The renderer still needs a concrete fallback.
-    saved["default_font_face"] = face.isEmpty() ? QString(defaultFontFace) : face;
+    saved["default_font_face"] = face.isEmpty() ? QString(localeDefaultFontFace()) : face;
     if (!saved.contains("font_face"))
         saved["font_face"] = face;
 }
@@ -438,7 +443,7 @@
 QJsonObject benchmarkTypography()
 {
     return qt::object({ { "font_face", QString() },
-                        { "default_font_face", QStringLiteral("Libron") },
+                        { "default_font_face", QString::fromLatin1(kobalt::localeDefaultFontFace()) },
                         { "font_pixels", defaultFontPixels() },
                         { "line_spacing", 144 },
                         { "line_spacing_version", 1 },
@@ -457,7 +462,7 @@
 QJsonObject typographyDefaults()
 {
     return qt::object(
-            { { "font_face", QString::fromLatin1(defaultFontFace) },
+            { { "font_face", QString::fromLatin1(localeDefaultFontFace()) },
               { "font_pixels", defaultFontPixels() },
               { "line_spacing", defaultLineSpacing },
               { "line_spacing_version", 1 },
```

### src/reading/appearance_settings.h

```diff
--- upstream/src/reading/appearance_settings.h
+++ fork/src/reading/appearance_settings.h
@@ -1,17 +1,30 @@
 #pragma once
+#include "reading/locale_font_roles.h"
 #include "reading/reading_density.h"
 #include <QJsonObject>
 #include <array>
 #include <utility>
 
 namespace kobalt {
-inline constexpr auto defaultFontFace = "Libron";
+inline constexpr auto defaultFontFace = "Libron"; // Legacy English role; use localeDefaultFontFace().
+
 inline constexpr int defaultLineSpacing = 150;
 inline constexpr int maximumLineSpacing = 300;
 inline constexpr int defaultVariableFontWeight = 450;
 inline constexpr int defaultColumnSpacingPercent = 150;
 
 namespace appearance {
+inline constexpr auto comicsModeKey = "comics_reading_mode";
+// Migrate the fork's old format-specific preference once. A valid canonical
+// value (including false) always wins; discard malformed legacy values.
+inline void migrateLegacyNotes(QJsonObject &settings)
+{
+    const auto legacy = settings.value("fb2_inpage_footnotes");
+    if (!settings.value("inpage_footnotes").isBool() && legacy.isBool())
+        settings["inpage_footnotes"] = legacy;
+    settings.remove("fb2_inpage_footnotes");
+}
+
 inline constexpr std::array<int, 4> dictionaryFontSizes{ 80, 100, 120, 140 };
 
 inline bool validDictionaryFontSize(int percent)
@@ -80,7 +93,7 @@
 QJsonObject normalizationSettings(const QJsonObject &settings);
 QString normalizationPreset(const QJsonObject &settings);
 QJsonObject normalizationPresetSettings(const QString &preset);
-inline constexpr std::array<const char *, 40> keys{ "line_spacing_version",
+inline constexpr std::array<const char *, 41> keys{ comicsModeKey, "line_spacing_version",
                                                     "font_pixels",
                                                     "line_spacing",
                                                     "paragraph_spacing",
```

### src/reading/features.h

```diff
--- upstream/src/reading/features.h
+++ fork/src/reading/features.h
@@ -5,7 +5,7 @@
 inline constexpr const char *keys[] = {
     "disable_navigate",        "disable_stats",    "disable_annotations",
     "disable_bookmarks",       "disable_kosync",   "disable_words",
-    "disable_highlight_links", "disable_activity", "disable_menu_book_progress"
+    "disable_highlight_links", "disable_activity", "disable_menu_book_progress", "disable_dark_mode", "disable_comics"
 };
 
 enum Feature {
@@ -17,7 +17,7 @@
     Words,
     HighlightLinks,
     Activity,
-    MenuBookProgress
+    MenuBookProgress, DarkMode, Comics
 };
 
 // Settings > System > Developer. Debug mode shows the Debug tab, the debug
@@ -47,20 +47,22 @@
     if ((!enabled(preferences, Navigate) && view == "seek")
         || (!enabled(preferences, Stats) && view == "stats"))
         preferences["default_menu_view"] = QStringLiteral("minimal");
-    if (!enabled(preferences, Navigate))
-        preferences.remove("navigation_bar_buttons");
-    if (!enabled(preferences, Stats)) {
-        preferences.remove("dense_stats_chart");
-        preferences.remove("stats_word_scope");
-    }
-    if (!enabled(preferences, Annotations)) {
-        preferences.remove("minimal_annotation_mode");
-        preferences.remove("annotation_interaction");
-    }
+    // Only dependent options belong here, never feature flags themselves.
+    // Removals are independent, so their order does not affect normalization.
+    struct ResetRule { Feature feature; const char *option; };
+    static constexpr ResetRule resetRules[] = {
+        { Navigate, "navigation_bar_buttons" },
+        { Stats, "dense_stats_chart" },
+        { Stats, "stats_word_scope" },
+        { Annotations, "minimal_annotation_mode" },
+        { Annotations, "annotation_interaction" },
+        { Words, "save_looked_up_words" },
+    };
+    for (const auto &rule : resetRules)
+        if (!enabled(preferences, rule.feature))
+            preferences.remove(rule.option);
     if (!enabled(preferences, Annotations) && !enabled(preferences, Bookmarks)
         && !enabled(preferences, Words))
         preferences.remove("marks_sort");
-    if (!enabled(preferences, Words))
-        preferences.remove("save_looked_up_words");
 }
 } // namespace kobalt::features
```

### src/reading/reader_session.cpp

```diff
--- upstream/src/reading/reader_session.cpp
+++ fork/src/reading/reader_session.cpp
@@ -119,6 +119,24 @@
 }
 } // namespace
 
+// Partial provenance must accompany every frame, including initial/neighbour frames.
+void captureBookCoordinates(QJsonObject &state, Engine &engine)
+{
+    if (const double fraction = engine.bookFraction(); fraction >= 0 || engine.partOfBook()) {
+        state["book_fraction"] = qMax(0.0, fraction);
+        state["whole_book_failed"] = engine.fullDocumentFailed();
+        state["whole_book_ready"] = engine.fullDocumentReady();
+        state["slice_start"] = engine.pageStart(0);
+        const auto rough = engine.roughPages();
+        state["rough_page"] = rough.page;
+        state["rough_pages"] = rough.pages;
+        state["rough_item_page"] = rough.itemPage;
+        state["rough_item_pages"] = rough.itemPages;
+        state["rough_pages_estimated"] = rough.pagesEstimated;
+        state["rough_item_pages_estimated"] = rough.itemPagesEstimated;
+    }
+}
+
 void captureChapters(ReaderFrame &result, Engine &engine, const std::function<bool()> &current)
 {
     const auto chapter = engine.chapterProgress();
@@ -241,19 +259,9 @@
     result.state["main_text_first"] = firstPage;
     result.state["main_text_last"] = lastPage;
     result.chapterTicks = wholeBookTicks(engine, first, after, deferred, current);
-    if (fraction >= 0) {
+    if (fraction >= 0)
         result.chapterPageCount = engine.chapterPageCount(current);
-        result.state["book_fraction"] = fraction;
-        result.state["whole_book_failed"] = engine.fullDocumentFailed();
-        result.state["whole_book_ready"] = wholeBookReady;
-        result.state["slice_start"] = engine.pageStart(0);
-        result.state["rough_page"] = rough.page;
-        result.state["rough_pages"] = rough.pages;
-        result.state["rough_item_page"] = rough.itemPage;
-        result.state["rough_item_pages"] = rough.itemPages;
-        result.state["rough_pages_estimated"] = rough.pagesEstimated;
-        result.state["rough_item_pages_estimated"] = rough.itemPagesEstimated;
-    }
+    captureBookCoordinates(result.state, engine);
 }
 
 namespace {
@@ -348,6 +356,7 @@
 
 void capturePageCoordinates(QJsonObject &state, Engine &engine)
 {
+    captureBookCoordinates(state, engine);
     state["page"] = engine.page();
     state["pages"] = engine.pages();
     state["next_page"] = engine.turnTarget(engine.page(), 1);
@@ -754,7 +763,7 @@
         step.start();
     };
     ReaderFrame result;
-    result.image = engine.image(engine.page());
+    result.image = engine.frameImage();
     result.formattingWarning = pageFormattingWarning(result.image);
     took("image_ms");
     result.markup = captureFrameMarkup(engine, markup, markupGeneration, result.image.cacheKey());
```

### tests/model/font_sources.cpp

```diff
--- upstream/tests/model/font_sources.cpp
+++ fork/tests/model/font_sources.cpp
@@ -6,6 +6,7 @@
 #include "font_fixtures.h"
 #include "support/qt_compat.h"
 
+#include <lvfntman.h>
 #include <QCoreApplication>
 #include <QDir>
 #include <QFile>
@@ -151,6 +152,7 @@
                                  }),
                   bundled.end());
     inputs.sources.sideloadDirectory = kfDirectory;
+    {
     EngineDocument model(inputs);
     bool registered = false;
     for (const auto &font : model.fontCatalog()) {
@@ -194,6 +196,41 @@
         expect(preview.applyAppearance(liveFont), "apply the registered face after opening");
     }
     expect(preview.fontFace() == "KF Libron", "cold preview preserves a live legacy font choice");
+    } // release the last engine document and its global font manager
+
+    // Two independent owners simulate restarts: same decoded bytes, new paths.
+    FontCopies restartCopies;
+    auto restart = inputs;
+    restart.sources.systemFiles = systemFontFiles(root + "/system", restartCopies);
+    expect(restart.sources.systemFiles != inputs.sources.systemFiles,
+           "independent owners get different private paths");
+    const auto layoutHash = [](const EngineFontInputs &fonts) {
+        EngineDocument document(fonts);
+        expect(!document.fontCatalog().isEmpty(), "initialize real engine registry");
+        return fontMan->GetFontListHash(-1);
+    };
+    const auto firstHash = layoutHash(inputs);
+    expect(firstHash == layoutHash(restart),
+           "same decoded firmware bytes retain layout hash across private roots");
+
+    // Preserve valid font metadata but alter content: the complete byte digest
+    // must change even when family/weight/path basename remain identical.
+    QFile sourceFont(QString::fromLocal8Bit(argv[1]));
+    expect(sourceFont.open(QIODevice::ReadOnly), "read system digest fixture");
+    auto changedBytes = sourceFont.readAll();
+    changedBytes.append("content-identity-regression");
+    const auto changedWrapper = QByteArray("QTD") + qCompress(changedBytes);
+    QFile changedSystem(root + "/system/Regular.ttf");
+    expect(changedSystem.open(QIODevice::WriteOnly | QIODevice::Truncate)
+                   && changedSystem.write(changedWrapper) == changedWrapper.size(),
+           "write changed firmware fixture");
+    changedSystem.close();
+    FontCopies changedCopies;
+    auto changedInputs = inputs;
+    changedInputs.sources.systemFiles = systemFontFiles(root + "/system", changedCopies);
+    expect(firstHash != layoutHash(changedInputs),
+           "different bytes with identical font metadata invalidate the layout hash");
+
     auto changed = sources;
     changed.systemFiles.clear();
     expect(!(changed == sources), "prepared font paths participate in source identity");
```
