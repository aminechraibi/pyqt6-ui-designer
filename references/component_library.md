# Component guide

Open only the source needed with `resource("examples", filename)`. Use the named file as the filename argument. Compose these templates with existing controls and controllers.

| Source | Pattern and customization |
| --- | --- |
| `controls.py` | Reuse titled icon tiles, accessible icon buttons, semantic badges, switches, radio groups, slider and spin box in a standalone utility or a larger preferences page. |
| `export.py` | A standalone application shell for the export preview. Only the control state is simulated. |
| `showcase.py` | Studio combines a QMainWindow shell, top toolbar, menu, breadcrumb, exclusive sidebar and stacked pages. Use one action per command across toolbar, menu and shortcuts. Keep a route back when navigation collapses. |
| `components.py` | AdaptiveRow stacks cards. Use panel, label and button with primary, secondary, ghost or danger roles. Add text to status badges. Supply a tooltip and accessible name for icon-only commands. |
| `components.py` | stat takes a title, value and percentage. bar draws a bounded horizontal bar. Include units, a common scale and readable values as in the Activity tab. For trends supply axes, a data table and a text summary. Avoid a plotting dependency for simple comparisons. |
| `overview.py` | Use Trend for sparklines or a current and previous series. Ring shows labeled shares. The sample financial data is illustrative. Reserve this layout for comparison tasks. |
| `catalog.py` | Supply a rectangular model with names and states in the first two columns. DataTable filters names and states, sorts typed values before slicing pages and reports empty results. State filtering uses exact matches. For live changes refresh after updates and preserve selection by stable ID. |
| `components.py` | SettingsPanel emits validated name, category, date, reminder toggle and folder. Connect submitted to a controller. Use QFileDialog.getOpenFileName for individual files and handle cancellation. Pair field errors with focus and accessible descriptions. |
| `components.py` | Toast is a timed, inline notification. Keep actionable errors visible with retry. Palette accepts translated command names mapped to callbacks. Test Return, Escape and focus restoration. |
| `showcase.py` | Activity shows tabs, a splitter, tree view and labeled busy indicator. Add child rows to the first column for hierarchical data. Bind the dock inspector to current selection. Use QMessageBox for confirmation, with a safe default and explicit verbs for destructive actions. |

## Integration

- Retain domain logic and storage outside widgets. Connect intents to controller slots and results to model updates. Store raw numeric and date roles for sorting. Use delegates for cell rendering. For large datasets replace item copies and full scans with QAbstractTableModel, incremental fetching and server-side filters and sorting.
- For blocking I/O, move a parentless QObject worker to a retained QThread. Connect started to work and return results or errors by queued signals. Handle terminal paths with finished, quit and deleteLater. Request interruption cooperatively and defer teardown until the thread stops. Never manipulate widgets or GUI-owned models in a worker. Use a process for CPU-heavy Python work.
- Disable duplicate submissions while pending. Use an indeterminate progress range only while duration is unknown. Restore actions on success, failure and cancellation. Respect reduced motion and avoid continuous redraws.
- Set buddies and mnemonic labels, order Tab and Shift+Tab by task, support standard shortcuts and expose contextual descriptions. Give focus back to the initiating control on dismiss. Keep visibly focused controls in the viewport.
