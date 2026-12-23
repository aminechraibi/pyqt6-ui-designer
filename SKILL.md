---
name: pyqt6-ui-designer
description: Build, review or incrementally redesign Python desktop interfaces with PyQt6 Widgets. Use for new GUIs, visual refreshes, individual components, QSS, light and dark themes, accessibility, responsive layouts and rendering defects.
---

# PyQt6 UI designer

1. Inspect the app entry point, supported versions, resources, models, connections, actions, shortcuts, persisted state and tests. For a redesign, capture the current workflow and baseline. Identify concrete defects and preserve behavior, public interfaces and user data. Reuse project components first. Ask only about decisions that block implementation.
2. Resolve the installed skill once. Obtain the absolute path of this loaded SKILL.md from the skill registry or loader. If missing, locate it in registered installation roots and confirm its frontmatter. Never infer it from the application directory. With that concrete absolute path as `installed_file`, use this resolver or the host equivalent.

```python
from pathlib import Path

manifest = Path(installed_file)
if not manifest.is_absolute() or manifest.name != "SKILL.md":
    raise ValueError("Expected the installed absolute SKILL.md path")
SKILL_ROOT = manifest.resolve(strict=True).parent


def resource(*parts):
    path = SKILL_ROOT.joinpath(*parts).resolve(strict=True)
    path.relative_to(SKILL_ROOT)
    return path
```

3. Load only the needed topics below. Pass the resolved absolute filename to tools. Treat names as resolver arguments, never literal tool paths. Resolve templates, fonts, icons, assets and scripts the same way. Copy needed resources into the target project and anchor runtime paths to its module location or Qt resources. Avoid dependencies on the installed skill at runtime.

| Task | Arguments to resource |
| --- | --- |
| Visual hierarchy and responsive sizing | `"references", "design_tokens.md"` |
| Themes, icons and API checks | `"references", "qss_patterns.md"` |
| Components and architecture | `"references", "component_library.md"` |
| Tests and visual review | `"references", "validation.md"` |

4. For visual work load the design tokens and inspect the closest rendered pattern. Match the primary task with a utility, editor, browser, settings panel or analytics layout. Reuse the shared typography, outline icons, tonal surfaces, semantic badges, focus rings and both themes across screens. Verify uncertain APIs with Context7 and official Qt and PyQt6 docs before use. Implement the smallest complete change. For new work deliver runnable files with dependencies and an entry point. For partial requests match the specified scope.
5. Exercise the changed workflow and inspect actual light, dark and narrow renders. Compare hierarchy, density, focus, disabled and error states against the rendered patterns. Fix regressions. Report design decisions, changed files, run instructions, tests actually executed and any unchecked scenarios.
