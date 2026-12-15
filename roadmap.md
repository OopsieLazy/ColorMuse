# LeColorMuse: focused release roadmap

**Reviewed:** 14 December 2026  
**Status:** early Windows desktop prototype; no public launch decisions made

This roadmap favors a useful, low-maintenance release over a large feature set. Treat “LeColorMuse” as the current product name, not a cleared brand. This is planning guidance, not legal or tax advice.

## Product bet

A crowded market already offers generic palette generation. LeColorMuse is only worth releasing if it helps visual artists make and carry forward a usable palette—not just display another color wheel. The narrow initial promise should be: **choose a base colour, explore a few artist-oriented variations, and take the results into the art workflow.**

Do not start a web version, cloud service, accounts, analytics, subscriptions, or a Store launch to validate this. The current desktop prototype is enough to test the product idea.

## Go/no-go gates

### Gate 1 — Is the name usable?

**Current recommendation: review the name before public launch.** “LeColorMuse” distinguishes the project from the exact-name “ColorMuse” palette generator from required.com and “Color Muse” hardware/app and color-measurement products from Variable, but it still contains the same prominent wording. This creates possible search confusion and does not establish trademark clearance. Search relevant trademark databases and get professional advice if investing in the name; choose a more distinctive name if the risk or discoverability looks unacceptable. LeColorMuse is the current working name.

### Gate 2 — Can the app legally be distributed?

The prototype uses PyQt6. PyQt6 is offered under GPLv3 or a commercial license, not LGPL. Before distributing binaries, choose a compatible open-source model and meet its source/notice obligations, obtain the applicable commercial licenses, or evaluate a toolkit migration and its compliance burden. A free download or optional tip does not remove these obligations. Add the chosen license and third-party notices before beta distribution.

References: [PyQt6 licensing](https://www.riverbankcomputing.com/static/Docs/PyQt6/introduction.html#license), [Riverbank license FAQ](https://riverbankcomputing.com/commercial/license-faq), [Qt for Python licensing](https://doc.qt.io/qtforpython-6/licenses.html).

### Gate 3 — Is there an artist-useful minimum?

Before inviting testers, the app should:

- Explain the existing Current, Editorial, and Mathematical modes in plain language.
- Let users quickly compare generated colours and copy at least HEX values.
- Handle grayscale and very light/dark base colours sensibly.
- Have a basic README with run/build instructions, contact route, privacy statement, and license.
- Be tested by a handful of artists on real tasks. Ask whether they used the output and what they would otherwise use—not just whether they like the idea.

**Go** only if testers can complete a useful task, the app behaves reliably, and the name/license gates have an acceptable answer. Otherwise, fix the narrowest problem or stop; do not broaden the roadmap by default.

## Small feature sequence

1. **Trustworthy prototype:** explain the three current modes; fix visible UI polish, errors, sizing, and keyboard access.
2. **Useful handoff:** add a palette preview plus copy/export for HEX/RGB. Save/history can wait unless testers say they need it immediately.
3. **One artist-specific improvement:** test adjustable highlight/shadow variations or another clearly named role-based mode with artists; build only the one that solves a demonstrated problem.
4. **Beta package:** pin dependencies, provide a reproducible Windows build, test it on a clean Windows machine, and publish version notes and a checksum.

Defer additional harmony menus, complex perceptual controls, cloud features, mobile/web ports, paid unlocks, and Microsoft Store submission until feedback justifies them.

## Low-overhead release and support

- Use **one canonical project page** for screenshots, what the app does, download link, version notes, privacy/license information, and contact.
- For a small beta, link to a versioned GitHub Release rather than building custom binary hosting or an installer pipeline. A simple Windows folder build is acceptable for early testers; improve packaging only when installation friction is real.
- If offering support, use **one optional Ko-fi tip link** on the project page/README. Do not promise rewards or unlock features. Ko-fi currently lists 0% platform fee for one-time tips in its Free mode, with payment processor fees still applying; check its current settings and terms. Keep records: Canadian tax treatment depends on circumstances, and CRA guidance says creator tips/donations can be reportable income.
- Do not add a donation button inside a Microsoft Store build without checking the current Store payment policy. The Store is a later choice, not a launch requirement.

References: [Ko-fi fees](https://help.ko-fi.com/hc/en-us/articles/360002506494-Does-Ko-fi-take-a-fee), [CRA platform income](https://www.canada.ca/en/revenue-agency/programs/about-canada-revenue-agency-cra/compliance/platform-economy/social-media-influencers.html), [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).

## One discovery experiment

Use **one channel at a time**: invite a few artists directly for feedback, then share a working download in one relevant community that explicitly permits project posts. Make the post a short demo of a real art task, disclose that it is your project, and ask a specific feedback question. Do not mass-post or treat launch votes/download counts as product validation. Keep the project page as the single destination. If that first channel yields no useful feedback, learn why before adding another channel.

## Relationship to LeMuse and the portfolio

Keep LeColorMuse and LeMuse as separate projects with separate descriptions and downloads. Present them side by side on the existing portfolio’s Code page, with cross-links and a clear “tools I build” framing; do not bundle them or make either app a feature of the other. LeMuse’s Are.na-based reference stream and LeColorMuse’s palette exploration are adjacent creative tools, not one product. Because their names are similar, make the distinct purposes obvious in page titles, descriptions, icons, and screenshots. Link to Are.na content rather than republishing/embed-hosting it on a combined landing page unless the applicable content/API permissions are clear.

## Implementation notes for agents (handoff, updated 14 December 2026)

**Files**

- `main.py` — PyQt6 window, `QColorDialog` embedded as a widget, palette modes, swatch rows, eyedropper wiring. Editable UI tokens sit at the top: `GOLDEN_RATIO`, `GAP_TIGHT` (the other gaps derive from it: `GAP_ROW`, `GAP_SECTION`, `GAP_PANEL`), `WINDOW_PADDING`, `SWATCH_LABEL_WIDTH`, `SWATCH_PREVIEW_SIZE`, `SWATCH_BORDER`, `PALETTE_MODES`, `PALETTE_ROLES` (top to bottom; must match `generate_palette()` keys), `HIDE_PICKER_PREVIEW`. There is no window-size token: the window opens at its content size.
- `eyedropper.py` — full-screen overlay over a frozen screen grab, magnifier loupe, hex strip, live palette strip. All look/layout tokens are at the top (`LOUPE_*`, `SHOW_HEX_BAR`, `BAR_*`, `HEX_*`, `SWATCH_*`, `SHOW_PALETTE_STRIP`, `STRIP_CHIP_*`, `CROSSHAIR_*`, `RING_COLOR`). `hex_font()` shrinks the font if the hex would overflow.
- `titlebar_module.py` — frameless title bar, label “LeColorMuse”. Tokens: `TITLE_BAR_PADDING` (8 px left, top and right, so Min/Close clear the window edge) and `TITLE_BAR_HEIGHT`.
- `style.qss` — dark chrome stylesheet loaded in `main.py` `__main__` only. It cannot style `QColorDialog` internals.
- `README` — public description plus the “Using the palettes in other apps” plugin findings.

**Window layout (14 December 2026)**

The content is one row. The colour picker is on the left. On the right, a side panel holds `Palette:` + dropdown + Eyedropper button in one line, then the five swatch rows stacked (`PALETTE_ROLES` order). The panel is shorter than the picker, so it is centred vertically against it: 122 px above and 122 px below, rather than all the empty space underneath. The side panel's right edge lines up with the Close button. There is no fixed window size: it opens at its content size, 779×421 px with real fonts (the original stacked layout was 600×536 px). A two-column row under the picker was tried in between (664×471 px) and rejected.

Spacing follows the golden ratio, each step being the previous one × 1.618, starting from `GAP_TIGHT` = 3: 3 px label to chip and between the controls, 5 px between swatch rows and under the title bar, 8 px controls to swatches and as window padding, 13 px picker to side panel. Measured with real fonts on a laid-out but never shown window.

The picker is added with `AlignTop`, the side panel with `AlignVCenter`, and the panel's own layout uses `AlignTop` so its two blocks keep their natural height. Without those flags the panel stretches to the picker's height and the rows spread out.

**Branches and publishing (14 December 2026)**

The work is a stack of ten branches, each holding one commit, newest last: `chore/ignore-build-artifacts`, `feat/lecolorMuse-rename`, `feat/palette-modes`, `feat/dark-theme`, `feat/eyedropper`, `refactor/ui-tokens`, `feat/palette-side-panel`, `docs/release-roadmap`, `fix/titlebar-button-padding`, `docs/handoff-status`. Each branch builds on the one before it. All ten are pushed to `origin` (github.com/OopsieLazy/ColorMuse); `main` there is still at the merge of pull request #1. No pull requests have been opened yet. Open one per branch and merge in the order above with merge commits; squash-merging a stacked branch makes the next pull request show the earlier commits again. The GitHub command-line tool is not installed, so pull requests are opened in the browser.

**Running and checking**

- Run with `python main.py` on Windows with PyQt6 installed.
- Headless check: set `QT_QPA_PLATFORM=offscreen`, create `MainWindow`, call `show()` and `app.processEvents()`. Offscreen fonts differ from Windows, so its window is much wider; trust it for behaviour, not for size.
- To test the eyedropper headlessly, replace `eyedropper.image` with a filled `QImage` and send `QMouseEvent` and `QKeyEvent` objects through `QApplication.sendEvent`.
- Real-font layout without opening a window: create `MainWindow` on the normal platform, call `ensurePolished()`, `adjustSize()` and `window.layout.activate()`, then `setGeometry(widget.rect())` on every nested layout. `window.grab()` then renders it.
- `MainWindow` keeps its content layout in `self.layout`, so `window.layout()` raises `TypeError`; call `QWidget.layout(window)` instead.
- Every feature commit in the stack was checked this way: it imports, builds the window, switches palette mode and, where present, runs the eyedropper preview and cancel path. The title bar commit was checked by measurement and render only.

**Eyedropper flow**

1. `pick_btn` → `MainWindow.start_eyedropper()` saves `self.color_before_pick` and creates an `Eyedropper`.
2. Overlay grabs the screen under the cursor up front and covers that monitor (`FramelessWindowHint | WindowStaysOnTopHint | Tool`). It must be full-screen: a small always-on-top window or `grabMouse()` on a `Tool` window does not reliably get events outside itself on Windows.
3. `mouseMoveEvent` → `hovered(QColor)` → `preview_picked()` → `update_color_preview(color)`, which returns the palette; the app pushes it into the overlay with `eyedropper.set_palette()`. The overlay is a frozen picture covering the screen, so the app's own rows are invisible while it is open — the live preview has to be drawn inside the overlay. The swatch rows still update underneath, but the `QColorDialog` picker is left untouched (routing hover via `setCurrentColor` was tried and reverted — it moved the picker on every pixel).
4. Left click → `picked(QColor)` → `apply_picked()` → `setCurrentColor`, which fires `currentColorChanged` and commits picker + palette through the normal path. Right click or Esc → `cancelled` → `cancel_picked()` → `update_color_preview(self.color_before_pick)`, restoring the rows without touching the picker.
5. `color_at()` maps logical widget coords to device pixels via `shot.devicePixelRatio()`.
6. Below the 45 px magnifier glass sits one dark block, 64 px wide and centred (9.5 px overhang each side): the hex strip (64×18, original size) on top and the live palette strip (64×18, one chip per role in `generate_palette()` order: Primary, Accent, Secondary, Light, Dark) under it. `loupe_rect()` clamps so the whole block stays on screen. `hex_font()` shrinks the point size only if the hex would overflow the 44 px text area. Verified by sending real mouse-move/key/click events to the overlay: the strip equalled `generate_palette()` for the hovered colour, Esc restored the app rows, and a click committed. Segoe UI 7 pt bold `#FFFFFF` is 35 px → fits at 7 pt; offscreen fallback shrinks to 4 pt.

**Traps already hit (do not regress)**

- `QRectF(QPointF, QPointF)` is top-left/bottom-right, not top-left/size; use `QSizeF`.
- Do not reintroduce global `QLabel`/`QSpinBox` QSS rules or dialog-wide styling — they break the picker.
- `HIDE_PICKER_PREVIEW` and the dark picker palette rely on Qt private class names `QtPrivate::QColorShowLabel`, `QtPrivate::QColorPicker`, `QtPrivate::QColorLuminancePicker` (marked `shortcut:` in `main.py`). `WindowText` on the luminance picker is both the bar strip and the value arrow, so the arrow is invisible against the dark end; V is readable in the spin boxes.
- The luminance bar frame is drawn by `qDrawShadePanel()` from the palette roles; dark roles hide the old light strip.

**Known limits / unverified**

- All automated checks ran headless (`QT_QPA_PLATFORM=offscreen`), except the layout numbers above; real-display screen grab, DPI scaling, and multi-monitor picking are unverified. The overlay covers only the monitor the pick starts on.
- Hover regenerates the palette on every changed pixel; throttle if palette maths gets heavier.
- Whether the frameless window can be resized by dragging has not been checked.
- `__pycache__/`, `*.pyc` and `snapshots/` are ignored by `.gitignore`; `.idea/` is still tracked and was left alone.

**Open questions for the user**

- Centring: the side panel is centred vertically against the picker. The dropdown and Eyedropper button already span the panel's full width because `Palette:` is in the same line, so centring only those two would mean moving the label. The user was asked which was meant and has not answered.
- The centred panel, the title bar padding and the eyedropper have only been measured and rendered by an agent, never seen on a real screen.
- The ten pull requests still have to be opened and merged by the user.

**How the user likes to work**

- Any value that changes the look goes in a token block at the top of its file.
- Change only what was asked. Unrequested layout changes were rejected every time: a stock light dialog, a two-column swatch row, and a palette dropdown stacked over the Eyedropper button.
- Keep research and reports in the conversation rather than in new documents; this roadmap is the exception.
- Take a file snapshot in `snapshots/` before a risky change.
- Split work into small commits on separate branches, and ask before pushing or merging.

**Restore point**

- `snapshots/2026-12-14_good-build/` holds `main.py`, `eyedropper.py`, `titlebar_module.py`, `style.qss`, `README`, `roadmap.md` as they were before the overlay palette strip and the side-panel layout were added (600 px window, Palette/Eyedropper row and five stacked swatch rows below the picker, hex block centred under the magnifier). Copy those files back to undo everything after it. It is a plain file copy, not a commit, and the folder is ignored by `.gitignore`. The branches above are finer restore points: each is one working state.

**Next feature steps** (from the sequence above): value ladder + painting role names + click-to-copy hex.

## Later—not launch blockers

Consider broader harmony choices, adjustable warm/cool shadow and highlight shifts, perceptual colour calculations, saved palettes, app-specific exports, code signing, an installer, and Microsoft Store distribution only when tester feedback, a chosen name/license, and maintenance capacity support them. Keep the project free-first and avoid recurring operational obligations unless a real audience asks for them.
