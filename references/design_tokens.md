# Applying the visual system

Resolve `resource("examples", "tokens.py")` for the exact values and `resource("examples", "theme.py")` for the live QSS, font and elevation helpers. Use the same tokens for delegates, custom charts and feedback. Before implementing, inspect the relevant rendered pattern with an absolute path such as `resource("docs", "screenshots", "light.png")` or `resource("docs", "screenshots", "controls-dark.png")`.

## Choose a shell for the task

| Work | Starting pattern | Preserve |
| --- | --- | --- |
| Small utility, importer or converter | Standalone Export preferences | One obvious action, connected labels, inline validation, scrollable body |
| Editor, creative tool or IDE | Toolbar, central document and optional inspector | Canvas area, shortcuts, undo, focus and panel visibility |
| Library or file manager | Projects and Activity | Search, typed sorting, current selection, breadcrumb and split positions |
| Configuration | Settings and Controls | Group by user task, explain changes, allow cancellation and retain preferences |
| Analytics | Overview | A small set of comparable measures, one dominant trend and a supporting breakdown |

Keep page structure separate from styling. Do not add analytics, mock metrics, account controls or extra navigation to fill a utility window. Carry the typography, surface contrast, icon rhythm, focus behavior and spacing into the app's existing workflow.

## Composition

- Use the system sans-serif with Inter first if installed. At ordinary scale use 27 logical pixels for page titles, 19 for section titles, 15 for medium card titles, 30 for key numbers, 14 for body, 13 for secondary text and 12 for metadata. Prefer semibold page titles and numbers. Scale with user font settings. Avoid uppercase navigation and long headings.
- Start with 24–32 outer margins, 16–20 panel padding, 16 between panels and 8 between related controls. Use a 4-unit rhythm. Aim for 36–40 tall controls, 40–44 navigation rows and 40–48 table rows. Compact mode reduces padding before reducing legibility.
- Use 6-unit corners on icon tiles and badges, 8 on buttons, fields and navigation rows, 14 on panels and 16 on floating content. Keep native window frames. Reserve circles for avatars, indicator knobs and circular controls.
- Use a deep navy rail with grouped outline icons, subdued dividers and a blue current item with an extra geometric cue. Prefer a 224-unit sidebar, a 68-unit icon rail at intermediate widths and a toolbar menu on narrow windows. Keep all commands accessible in every mode.
- Use outline SVGs at 16, 20 or 24 logical units with consistent strokes. Group an icon with its label and a quiet tint. For icon-only actions provide names, keyboard access and tooltips. Never present a decorative glyph as an enabled action.
- Let surface tone and a single thin border separate repeated panels. Apply the card shadow sparingly. The elevation tokens provide blur, vertical offset and alpha for cards, menus and dialogs. Let the platform render native popup shadows. For custom floating content allow room for the effect and avoid nested graphics effects.

## State and contrast contract

Use ink for essential text and quiet for smaller supporting text. Secondary is suitable on tested surfaces. Muted is for nonessential decoration. Use each semantic accent for marks and its foreground/background pair for readable text. Do not assume a palette accent is safe for small type. Pair status color with a label. Use a line style or shape to distinguish related plot series.

| Interaction | Treatment |
| --- | --- |
| Primary | Accent with on-accent text, explicit hover and pressed shades, visible focus |
| Secondary and tertiary | Quiet neutral outline or transparent surface, tonal hover, clear press |
| Destructive | Explicit verb, error foreground, confirmation for irreversible changes |
| Keyboard | Two-unit focus outline. Reserve border space or reduce padding by the border increase. Preserve selection and validation cues |
| Input | Visible buddy, actionable leading or trailing icon when useful, nearby error and accessible description |
| Data | Muted header, thin horizontal rules, aligned numeric values, labeled status badges and distinct selection |
| Pending | Keep the task name visible, disable duplicate submission and restore controls on all terminal paths |

Prefer immediate feedback. If motion improves orientation, keep it around 120–180 ms and honor the platform or app's reduced-motion preference. Check real renders in both themes, including dense, empty and error states. Inspect control corners, glyph alignment, clipping, tab focus, stacking and large blank regions before delivery.

## Responsive sizing and localization

- Target WCAG AA where applicable. Check text at 4.5:1, large text and essential control boundaries at 3:1. Verify selection and keyboard focus against adjacent colors. Pair semantic colors with text or symbols. Keep hit targets at least 24 logical units where feasible.
- Use layouts, stretch and size policies. Budget minimum size from the longest essential controls and the active screen's availableGeometry. Move secondary commands to toolbar overflow, collapse navigation, stack cards, wrap long form rows and scroll content before clipping. Leave dialog actions reachable outside scrolling bodies. Restore expanded layouts when space returns.
- On monitor changes recheck saved window bounds against current screens, including negative origins. Qt 6 scales logical units automatically. Use SVG via QIcon and request pixmaps at the destination device pixel ratio only when rasterizing manually. Avoid legacy high-DPI application flags.
- Translate complete phrases with placeholders, provide plural forms and format numbers and dates with QLocale. Prefer leading/trailing alignment and native layout mirroring. Check Arabic or Hebrew with mixed numbers. Mirror directional artwork only when its meaning changes.
