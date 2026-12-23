# Verification loop

Resolve `resource("examples", "showcase.py")`, `resource("examples", "capture.py")` or `resource("scripts", "validate.py")` before use. Launch package modules with the subprocess working directory explicitly set to SKILL_ROOT and an absolute Python executable. Use the target app's own root when checking its tests.

1. Run existing behavior tests before and after edits. Smoke-test construction, opening and closing dialogs, repeated navigation and teardown. Exercise selection, filtering, pagination and cancellation. Check empty, busy, success and recoverable error paths.
2. Use pytest-qt for keyboard-only traversal, shortcuts, disabled controls and focus after validation. Check accessible names with a screen reader when available. Test both palettes and changes to system preference.
3. Resize through the collapse threshold in both directions. Try narrow and maximized windows, long translations, RTL, increased system font sizes and separate launches with QT_SCALE_FACTOR at 1, 1.25 and 2. Move between physical monitors when available.
4. Capture each state after layout settles. Inspect glyphs, text cutoffs, spacing, contrast, focus, overflow, scroll reachability and blank regions. Compare stable fixtures on an identical Qt, font, style, DPI and OS configuration. Review every difference before updating baselines. Windows offscreen rendering can lack fonts. Use native captures if glyphs appear as boxes.
5. Report executed commands, observed failures and fixes. Distinguish simulated scaling from physical displays and automated contrast checks from an accessibility audit.
