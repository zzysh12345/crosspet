#!/usr/bin/env python3
"""给 Qoder / Qoder CN 的 hooks 配置添加 CrossPet 条目（角色=qwen 千问娘）。
CrossPet 没有官方 Qoder 支持，这里按它自己的钩子协议手动接。先备份，只增不改。"""
import json, shutil, time, os

HOME = os.path.expanduser("~")
CMD = 'python3 "$HOME/Library/Application Support/CrossPet/crosspet-hook.py" qwen'
ts = time.strftime("%Y%m%d-%H%M%S")

# Qoder 支持的事件（比 Codex 多 Notification/PermissionRequest/SessionEnd/PostToolUseFailure）
EVENTS = {
    "SessionStart":       None,
    "UserPromptSubmit":   None,
    "PreToolUse":         ".*",
    "PostToolUse":        ".*",
    "PostToolUseFailure": ".*",
    "Stop":               None,
    "SubagentStart":      None,
    "SubagentStop":       None,
    "Notification":       ".*",
    "PermissionRequest":  ".*",
    "SessionEnd":         ".*",
}

def add(path):
    if not os.path.exists(path):
        print(f"跳过（不存在）：{path}"); return
    backup = f"{path}.bak-crosspet-qoder-{ts}"
    shutil.copy2(path, backup)
    with open(path) as f:
        cfg = json.load(f)
    hooks = cfg.setdefault("hooks", {})
    added = 0
    for ev, matcher in EVENTS.items():
        arr = hooks.setdefault(ev, [])
        exists = any(
            isinstance(item, dict) and any(
                isinstance(h, dict) and "crosspet-hook.py" in str(h.get("command", ""))
                for h in item.get("hooks", [])
            ) for item in arr
        )
        if exists:
            continue
        entry = {"hooks": [{"type": "command", "command": CMD, "timeout": 5}]}
        if matcher:
            entry["matcher"] = matcher
        arr.append(entry)
        added += 1
    with open(path, "w") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    print(f"已接入 → {path}（新增 {added} 个事件，备份：{backup}）")

add(f"{HOME}/.qoder/settings.json")
add(f"{HOME}/.qoder-cn/settings.json")
print("完成")
