# -*- coding: utf-8 -*-
"""Create String Library rows in the currently open EasyBuilder X project.

EBX `Text.text` / `Button.text` / `Lamp.text` state arrays only accept
`String://Project:ID[n]` references, so the referenced IDs must exist in the
target project BEFORE running the Screen View import (otherwise the strict
import gate reports unresolved_references).

This script drives the EBX UI through agent-desktop + uiautomation:

  String ribbon tab -> 新增字符串 -> double-click row N English cell ->
  clipboard paste -> Enter

Usage:
  python setup_strings.py                       # default 5 state rows
  python setup_strings.py "文本A" "文本B" ...    # arbitrary rows, IDs 0..N-1

Coordinates are window-relative, calibrated for EBX V1.01.376s at DPI 1.25:
  String tab          rel (610, 185)
  新增字符串 button    rel (280, 300)
  row N English cell  rel (520, 376 + 29*N)

Re-calibrate with annotated screenshots if the EBX version/layout changes.
Run with the UI lock held and with the target project open.
"""
import json
import os
import subprocess
import sys
import time

import uiautomation as auto

AGENT_DESKTOP = os.environ.get("AGENT_DESKTOP") or "agent-desktop"

DEFAULT_ROWS = ["运行中", "故障停机", "已待机", "登录", "注销"]

TAB_REL = (610, 185)
ADD_BTN_REL = (280, 300)
CELL_X_REL = 520
ROW0_Y_REL = 376
ROW_STEP = 29


def ad(*args):
    out = subprocess.check_output([AGENT_DESKTOP, *args], text=True)
    return json.loads(out)


def get_window():
    windows = ad("list-windows", "--app", "EasyBuilderX.exe")["data"]
    return next(w for w in windows if "EasyBuilder X" in w.get("title", ""))


def main():
    rows = sys.argv[1:] or DEFAULT_ROWS
    win = get_window()
    ox, oy = int(win["bounds"]["x"]), int(win["bounds"]["y"])
    print(json.dumps({"window": win["id"], "origin": [ox, oy], "rows": rows}, ensure_ascii=False))

    ad("--headed", "focus-window", "--window-id", win["id"])
    time.sleep(0.4)
    # Open the String ribbon tab.
    ad("--headed", "mouse-click", "--xy", "%d,%d" % (ox + TAB_REL[0], oy + TAB_REL[1]))
    time.sleep(1.0)

    for index, text in enumerate(rows):
        ad("--headed", "mouse-click", "--xy", "%d,%d" % (ox + ADD_BTN_REL[0], oy + ADD_BTN_REL[1]))
        time.sleep(0.8)
        y = oy + ROW0_Y_REL + ROW_STEP * index
        ad("--headed", "mouse-click", "--xy", "%d,%d" % (ox + CELL_X_REL, y), "--count", "2")
        time.sleep(1.0)
        auto.SetClipboardText(text)
        time.sleep(0.2)
        auto.PressKey(auto.Keys.VK_CONTROL, 0.1)
        auto.SendKey(auto.Keys.VK_A, 0.1)
        auto.ReleaseKey(auto.Keys.VK_CONTROL, 0.1)
        time.sleep(0.2)
        auto.PressKey(auto.Keys.VK_CONTROL, 0.1)
        auto.SendKey(auto.Keys.VK_V, 0.1)
        auto.ReleaseKey(auto.Keys.VK_CONTROL, 0.1)
        time.sleep(0.5)
        auto.SendKey(auto.Keys.VK_RETURN, 0.1)
        time.sleep(0.5)
        print(json.dumps({"row": index, "text": text}, ensure_ascii=False))

    # Always verify with a screenshot; the caller must confirm cell contents
    # before importing screens that reference these IDs.
    print(json.dumps({"done": True, "verify": "screenshot the String Library table"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
