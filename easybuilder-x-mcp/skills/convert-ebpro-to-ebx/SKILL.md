---
name: convert-ebpro-to-ebx
description: This skill should be used when converting any EasyBuilder Pro (.cmtp/.emtp) project into an EasyBuilder X (.ebxprj) project, including multi-screen projects. It covers source evidence grading, source-backed partial migration, visual reconstruction from PDF/screenshots, declarative screen specs, batch Screen View JSON import, strict schema/conflict/dry-run/dual-readback gates, Save As and reopen persistence, A0-A7 acceptance, and rollback. It does not claim an official direct converter.
agent_created: true
---

# EBPro → EBX 通用转换

## 1. 适用范围与红线

- Apply to **any** EBPro `.cmtp/.emtp` project and **any number of screens**. Never hard-code one project, one page, one screen name or one socket port.
- Treat source model extraction as the bottleneck. No verified official direct `.cmtp/.emtp → .ebxprj` converter exists.
- Use exactly one claim per run and record it in the manifest:
  - `source_backed`: machine-readable source evidence for object types, geometry, properties, bindings and events;
  - `visual_reconstruction`: geometry and text derived from a PDF/screenshot baseline;
  - `marker`: only 「检视」 overlay `元件 ID / 元件地址` labels; geometry synthetic.
- Never label `visual_reconstruction` or `marker` work as full PASS. Set `acceptance_scope=partial`, `source_model_blocked=true`, and list every missing semantic in `unsupported`.
- Never treat `.ebxobj`, compiled packages, PDF, screenshots or visual similarity as the recovered source object model.

## 2. 输入与输出

Inputs: source `.cmtp/.emtp`; optional official PDF export; optional 「检视」 screenshots; target EBX version/HMI model; user-selected screen list.

Outputs: a disposable `.ebxprj`, one declarative screen spec per screen, intermediate/native JSON, per-screen evidence, a reopen screenshot, `CONVERSION-RESULT.md` and `conversion-manifest.json`.

Record source/target paths, sizes, SHA-256, mtime, versions and tool versions before any operation.

## 3. 决策树

1. Machine-readable object/geometry/property/binding/event evidence exists → `source_backed`; build objects only from that evidence.
2. Only 「检视」 overlay label associations exist → `marker`; use `Rectangle.comment` to carry labels, mark geometry synthetic.
3. Only PDF/screenshots/UI-visible text exist → `visual_reconstruction`; build an editable approximation, never claim source geometry.
4. No usable evidence → `BLOCKED`; do not generate objects.

Additional rules for source evidence are in `references/source-extraction.md`.

## 4. 标准流水线

### Phase 0 — 身份、锁与一次性工程

1. If the workspace provides `coordination/EBX-UI-LOCK.md`, read it; only the current lock owner may touch EBX, UIA, mouse or keyboard. Otherwise enforce single-operator discipline yourself.
2. Recheck processes, window titles, project path, socket registry and unsaved state. Historical PIDs/ports are snapshots only.
3. Create a timestamped run directory and a new disposable `.ebxprj`. Never modify the source or protected projects.

### Phase 1 — 源侧清单

```bash
"$PY" "$SKILL/scripts/source_inventory.py" --source "<source>" --pdf "<pdf>" \
  --pdf-page 1 --render-png "<run>/baseline.png" --output "<run>/source-inventory.json"
```

The script is read-only. Keep the baseline PNG and hashes as the visual contract.

### Phase 2 — 写声明式 spec

Use `assets/screen-spec.template.json`. Put all screens into one spec (`screens: [...]`) or one spec per screen. Follow `references/screen-spec.md` for element types, style fields and `claim` rules.

For `visual_reconstruction`, describe panels as `rectangle` and visible text as `text`. Do not invent `action` entries; record navigation targets in `comment` and `unsupported`.

### Phase 3 — 生成并校验中间 JSON

```bash
"$PY" "$SKILL/scripts/build_screen_from_spec.py" --spec "<spec>" --output-dir "<run>/screens" --force
"$PY" tools/validate_screen_json.py "<run>/screens/<name>.screen.json"
```

The builder maps `text`/`button` to `text_input`, keeps all geometry and style fields, and adds honest comments for non-source claims. When adding a new object family, update the validator, generator, patch, readback comparison and tests together.

### Phase 4 — 实时 Schema、冲突与 dry-run

Use `scripts/batch_import.py --dry-run`. Verify:

1. rediscovered socket port;
2. `getScreenViewJsonSchema` response **unwrapped at `result`** before schema validation;
3. `detectImportConflicts` reports `has_conflicts=false`;
4. dry-run returns `DRY_RUN_OK` with `import:null` (expected).

Stop on the first failing screen. Details in `references/native-screen-view.md`.

### Phase 5 — 真实导入

```bash
"$PY" "$SKILL/scripts/batch_import.py" --screens <screen-jsons> \
  --archives-dir "<run>/archives" --evidence-root "<run>/evidence" \
  --tools-dir "$TOOLS" --port <rediscovered-port> --python "$PY"
```

Require `IMPORT_OK`, `changeset_result.all_ok=true`, non-empty `per_operation`, every operation successful, and all explicit reference fields empty lists. Then require both independent `getViewByScreenName` and `exportScreenView` readbacks with zero differences.

### Phase 6 — 落盘、重开与视觉回读

1. `importScreenView` writes only memory; call `ebx_save_as` or Ctrl+S. Treat `save_required=true` / `project_file_written=false` as not yet persisted.
2. Close EBX and reopen from disk.
3. Fill `assets/verify-config.template.json` and run:

```bash
"$PY" "$SKILL/scripts/verify_reopen.py" --config "<run>/verify-config.json"
```

4. Open each screen and screenshot it. Compare with the baseline PNG: text must be readable, panels complete, no light input-box overlay.
5. Do not close the instance with unsaved changes; record final hash.

### Phase 7 — 验收与报告

Fill `assets/conversion-manifest.template.json` and `assets/CONVERSION-RESULT.template.md`. Map results to A0–A7 in `references/acceptance-and-rollback.md`. Report `PARTIAL` unless every stage passes and `unsupported` is empty.

### Phase 8（可选）— EBPro 多状态迁移

When the source uses EBPro's state selector (S0/S1/S2/…) and controls differ per state:

1. Capture per-state full-page screenshots in EBPro; diff consecutive states; stop at the first state pair with zero page-level difference.
2. Migrate color differences as `lamp` `fill_states` / `font_color_states`; text differences as `lamp` `text_states` with `String://Project:ID[n]` refs.
3. Create the String resources FIRST with `scripts/setup_strings.py` (IDs must exist before import, otherwise unresolved_references blocks the gate).
4. `TextInput` cannot carry state arrays (`states_count_mismatch`); keep single text and record per-state text in `comment` + `unsupported`.
5. Do not emit `readValue` on stateful objects (inactive when `readWriteValueSeparated=false`).
6. Full gate chain still applies: Schema → conflicts → dry-run → import → dual readback → Save As → reopen readback → screenshot.

Capability matrix and JSON contract: `references/native-screen-view.md` §3a, `references/screen-spec.md` 状态字段, `references/visual-reconstruction.md` 多状态迁移.

## 5. 强制门禁

- Schema validation must unpack `result`; outer `ok/result` as schema causes false PASS.
- Colors are `#RRGGBBAA`. `rotation` canonical `"Ndeg"`; `fontSize` canonical `"Npx"`.
- Inline text uses `TextInput`; `Text/Button.text` accepts only `String://...:ID[n]`.
- `Lamp` state arrays (`fill`/`fontColor`/`text` per state) are supported; `text` array items must be `String://...:ID[n]` refs that already exist in the target project. `TextInput` state arrays are rejected (`states_count_mismatch`).
- Pure-text `TextInput` must emit `picture:null` to avoid the system input-box background.
- `IMPORT_OK` alone never proves disk persistence; save and reopen verification is mandatory.
- Dual readback checks selected properties, not full semantic equivalence; supplement with screenshots.
- Anonymous changeset operations are legal; never compare operation count with object count.
- Do not reuse an old port, old PID or old unsaved state as current evidence.

## 6. 多画面与常见坑

Use `references/multi-screen-workflow.md` for screen discovery, unique naming, conflict handling, batch evidence layout and navigation limits. Use `references/visual-reconstruction.md` for baseline rules, known failure modes and screenshot verification.

## 7. 资源

Scripts:

- `scripts/source_inventory.py` — read-only source/PDF identity and optional baseline render.
- `scripts/build_screen_from_spec.py` — declarative spec → `ebx-screen/1.0`.
- `scripts/batch_import.py` — per-screen Schema/conflict/dry-run/import.
- `scripts/verify_reopen.py` — saved-project dual readback.
- `scripts/setup_strings.py` — create String Library rows via UI automation (prerequisite for `text_states` / `Text.text` refs).

References:

- `references/screen-spec.md`
- `references/visual-reconstruction.md`
- `references/multi-screen-workflow.md`
- `references/native-screen-view.md`
- `references/source-extraction.md`
- `references/acceptance-and-rollback.md`
- `references/toolchain.md`

Assets: `assets/screen-spec.template.json`, `assets/conversion-manifest.template.json`, `assets/CONVERSION-RESULT.template.md`, `assets/verify-config.template.json`.

## 8. 窄回归

Run only the narrow suites from the repository root with a Python that has `jsonschema`:

```bash
PYTHONPATH="<repo>" "$PY" -m unittest discover -s "<repo>/tools" -t "<repo>/tools" -p "test_ebx_*.py"
PYTHONPATH="<repo>" "$PY" -m unittest discover -s "<repo>/tools" -t "<repo>/tools" -p "test_validate_*.py"
```

Do not run full `test_*.py` discovery; some tests trigger UIA. 2026-12-05 baseline: 104/104 + 19/19 PASS (includes Lamp state-array and `text_states` coverage). Four live-schema tests skip automatically when `out/` is absent. Re-run on every handoff.
