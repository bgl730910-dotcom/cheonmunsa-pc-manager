#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""천문사 PC 관리 — 피클(비서)과 이 PC가 구글 드라이브 공유함으로 연결되는 관리 프로그램.

기능
  1) 진단 보고서(pc_report.json)를 공유함\\PC관리 폴더에 올린다.
  2) 비서가 올린 정리 지시(pc_command.json)를 읽어 체크박스 목록으로 보여 준다.
  3) 사용자가 [선택 항목 휴지통으로 삭제]를 누르면 Windows 휴지통으로 옮기고
     결과(pc_action_result.json)를 남긴다.
  4) GitHub의 version.json 을 확인해 새 버전이 있으면 스스로 업데이트한다.

외부 라이브러리 없음(Python 3.8+ 표준 라이브러리만 사용). Windows 10/11 기준.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import ntpath
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request

# ---------------------------------------------------------------------------
# 상수
# ---------------------------------------------------------------------------

PROGRAM_NAME = "천문사 PC 관리"
PROGRAM_VERSION = "1.0.0"
PROGRAM_ID = "cheonmunsa.pc_manager"
SCHEMA_VERSION = 1

GITHUB_REPO = "bgl730910-dotcom/cheonmunsa-pc-manager"
GITHUB_BRANCH = "main"
RAW_BASE = "https://raw.githubusercontent.com/" + GITHUB_REPO + "/" + GITHUB_BRANCH + "/"
VERSION_URL = RAW_BASE + "version.json"
SCRIPT_URL = RAW_BASE + "pc_manager.py"

SHARE_FOLDER_NAME = "천문사_피클_공유함"
CHANNEL_SUBDIR = "PC관리"
SHARE_WEB_URL = "https://drive.google.com/drive/folders/1L_GbaeppacW_D-Ai3LyF1p2fjEQW-KY_"
DRIVE_SETUP_URL = "https://www.google.com/drive/download/"

REPORT_FILE = "pc_report.json"
COMMAND_FILE = "pc_command.json"
RESULT_FILE = "pc_action_result.json"

LARGE_FILE_MIN = 100 * 1024 * 1024     # 100MB
TOP_FOLDERS = 30
TOP_FILES = 100
MIN_FOLDER_BYTES = 50 * 1024 * 1024    # 폴더 목록에 올릴 최소 크기
SCAN_MAX_SECONDS = 300
DISPLAY_MAX_ITEMS = 300

IS_WINDOWS = os.name == "nt"
NOW_DISPLAY_FMT = "%Y-%m-%d %H:%M:%S"

# 이 프로그램이 다루는 JSON 꼴 이름(비서/PC 공통 약속)
SCHEMA_REPORT = PROGRAM_ID + ".report"
SCHEMA_COMMAND = PROGRAM_ID + ".command"
SCHEMA_RESULT = PROGRAM_ID + ".result"

# 안전장치: 어떤 경우에도 삭제하면 안 되는 이름(드라이브 루트 기준)
PROTECTED_ROOT_NAMES = ("windows", "windows.old", "windows.~bt", "windows.~ws")


# ---------------------------------------------------------------------------
# 작은 도구들
# ---------------------------------------------------------------------------

def now_local_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def human_bytes(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return "-"
    if n < 0:
        return "-"
    units = ("B", "KB", "MB", "GB", "TB")
    i = 0
    while n >= 1024.0 and i < len(units) - 1:
        n /= 1024.0
        i += 1
    if i == 0:
        return "%d %s" % (int(n), units[i])
    return "%.1f %s" % (n, units[i])


def human_age(days):
    if days is None:
        return "-"
    if days < 1:
        return "오늘"
    if days < 31:
        return "%d일 전" % int(days)
    if days < 365:
        return "%d개월 전" % int(days // 30)
    return "%.1f년 전" % (days / 365.0)


def parse_size(value):
    """'1.2 GB', '800MB', 12345 같은 값을 바이트 정수로 바꾼다. 실패하면 0."""
    if value is None:
        return 0
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        try:
            return max(0, int(value))
        except (ValueError, OverflowError):
            return 0
    text = str(value).strip().replace(",", "").replace(" ", "").upper()
    if not text:
        return 0
    m = re.match(r"^([0-9]*\.?[0-9]+)([KMGTP]?I?B?)$", text)
    if not m:
        m2 = re.match(r"^([0-9]*\.?[0-9]+)", text)
        if not m2:
            return 0
        try:
            return max(0, int(float(m2.group(1))))
        except ValueError:
            return 0
    try:
        num = float(m.group(1))
    except ValueError:
        return 0
    unit = m.group(2) or "B"
    unit = unit.replace("I", "")  # KiB -> KB
    power = {"B": 0, "KB": 1, "MB": 2, "GB": 3, "TB": 4, "PB": 5}.get(unit, 0)
    return max(0, int(num * (1024 ** power)))


def config_dir():
    override = os.environ.get("CHEONMUNSA_CONFIG_DIR")
    if override:
        return override
    if IS_WINDOWS:
        base = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA")
        if base:
            return os.path.join(base, "CheonmunsaPCManager")
    return os.path.join(os.path.expanduser("~"), ".config", "cheonmunsa-pc-manager")


def log_path():
    return os.path.join(config_dir(), "app.log")


def log_line(message):
    """진단용 로그. 실패해도 절대 예외를 밖으로 내보내지 않는다."""
    line = "%s | %s" % (datetime.datetime.now().strftime(NOW_DISPLAY_FMT), message)
    try:
        os.makedirs(config_dir(), exist_ok=True)
        p = log_path()
        try:
            if os.path.getsize(p) > 1024 * 1024:
                os.replace(p, p + ".1")
        except OSError:
            pass
        with open(p, "a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
    except Exception:
        pass
    try:
        print(line)
    except Exception:
        pass


def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default


def write_json_atomic(path, data, indent=2):
    """같은 폴더에 임시 파일로 쓴 뒤 교체한다. 교체가 막히면 직접 쓰기로 넘어간다."""
    text = json.dumps(data, ensure_ascii=False, indent=indent)
    folder = os.path.dirname(path) or "."
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        pass
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".cm-", suffix=".tmp", dir=folder)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
        return path
    except Exception:
        if tmp:
            try:
                os.remove(tmp)
            except OSError:
                pass
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path


def read_config():
    data = load_json(os.path.join(config_dir(), "config.json"), {})
    return data if isinstance(data, dict) else {}


def save_config(patch):
    current = read_config()
    current.update(patch or {})
    try:
        write_json_atomic(os.path.join(config_dir(), "config.json"), current)
    except Exception as exc:
        log_line("설정 저장 실패: %s" % exc)
    return current


def open_in_explorer(path):
    """탐색기(또는 해당 OS 파일 관리자)로 폴더를 연다."""
    if not path:
        return False
    try:
        if IS_WINDOWS:
            os.startfile(path)  # noqa: S606  (Windows 전용)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return True
    except Exception as exc:
        log_line("폴더 열기 실패: %s" % exc)
        return False


# ---------------------------------------------------------------------------
# 경로 판정 (삭제 안전장치)
#
# 삭제 대상은 언제나 Windows 경로이므로, 이 파일 안의 '안전 판정'은 OS와 상관없이
# ntpath 로 계산한다. 덕분에 리눅스에서도 Windows와 똑같은 판정 결과를 시험할 수 있다.
# ---------------------------------------------------------------------------

def win_norm(path):
    """비교용 정규화: 구분자 통일 + 대소문자 무시 + . / .. 해소."""
    if not isinstance(path, str):
        return ""
    text = path.strip().strip('"').strip("'")
    if not text:
        return ""
    return ntpath.normcase(ntpath.normpath(text))


def tidy_path(path, env=None):
    """실제 파일 접근에 쓸 경로로 다듬는다(따옴표·앞뒤 공백·끝 백슬래시·환경변수)."""
    if not isinstance(path, str):
        return ""
    text = expand_win_vars(path.strip().strip('"').strip("'"), env)
    if not text:
        return ""
    text = ntpath.normpath(text) if IS_WINDOWS else os.path.normpath(text)
    if len(text) > 3 and (text.endswith("\\") or text.endswith("/")):
        text = text.rstrip("\\/")
    return text


def expand_win_vars(path, env=None):
    """%TEMP% 같은 Windows 환경변수를 직접 풀어 준다(리눅스 시험에서도 동일 동작)."""
    env = os.environ if env is None else env
    if not isinstance(path, str) or "%" not in path:
        return path
    out = path
    for _ in range(5):
        m = re.search(r"%([A-Za-z0-9_()\s]+)%", out)
        if not m:
            break
        name = m.group(1)
        value = env.get(name)
        if value is None:
            break
        out = out[:m.start()] + str(value) + out[m.end():]
    return out


def user_profile(env=None):
    env = os.environ if env is None else env
    for name in ("USERPROFILE", "HOME"):
        v = env.get(name)
        if v:
            return v
    try:
        return os.path.expanduser("~")
    except Exception:
        return ""


def _env_path(env, *names):
    for name in names:
        v = env.get(name)
        if v:
            return v
    return ""


def system_protected_trees(env=None):
    """폴더와 그 안쪽 전체를 삭제 금지하는 목록(시스템 핵심)."""
    env = os.environ if env is None else env
    sysroot = _env_path(env, "SystemRoot", "windir") or "C:\\Windows"
    sysdrive = _env_path(env, "SystemDrive") or ntpath.splitdrive(sysroot)[0] or "C:"
    root = ntpath.join(sysdrive + "\\", "")
    items = [
        sysroot,
        _env_path(env, "ProgramFiles") or "C:\\Program Files",
        _env_path(env, "ProgramFiles(x86)") or "C:\\Program Files (x86)",
        _env_path(env, "ProgramW6432"),
        _env_path(env, "ProgramData") or "C:\\ProgramData",
        ntpath.join(sysdrive + "\\", "System Volume Information"),
        ntpath.join(sysdrive + "\\", "Recovery"),
        ntpath.join(sysdrive + "\\", "$Recycle.Bin"),
        ntpath.join(sysdrive + "\\", "Windows.old"),
        ntpath.join(sysdrive + "\\", "$WINDOWS.~BT"),
        ntpath.join(sysdrive + "\\", "$SysReset"),
        ntpath.join(root, "Users", "Public"),
        ntpath.join(root, "Users", "Default"),
        ntpath.join(root, "Users", "Default User"),
        ntpath.join(root, "Users", "All Users"),
        ntpath.join(root, "PerfLogs"),
        ntpath.join(root, "Config.Msi"),
        ntpath.join(root, "Boot"),
        ntpath.join(root, "EFI"),
    ]
    return [p for p in items if p]


def system_protected_self(env=None):
    """그 폴더 자체만 삭제 금지하는 목록(안쪽 파일은 허용)."""
    env = os.environ if env is None else env
    prof = user_profile(env)
    items = []
    sysdrive = _env_path(env, "SystemDrive") or "C:"
    items.append(ntpath.join(sysdrive + "\\", "Users"))
    if prof:
        items += [
            prof,
            ntpath.join(prof, "AppData"),
            ntpath.join(prof, "Desktop"),
            ntpath.join(prof, "Documents"),
            ntpath.join(prof, "Downloads"),
            ntpath.join(prof, "Pictures"),
            ntpath.join(prof, "Videos"),
            ntpath.join(prof, "Music"),
            ntpath.join(prof, "OneDrive"),
            ntpath.join(prof, "Google 드라이브"),
            ntpath.join(prof, "Google Drive"),
        ]
    appdata = _env_path(env, "APPDATA")
    localappdata = _env_path(env, "LOCALAPPDATA")
    for p in (appdata, localappdata):
        if p:
            items.append(p)
    if localappdata:
        # AppData\Local 자체는 통째로 지울 수 없지만, 그 안의 Temp 폴더는 정리 대상으로 허용한다.
        items.append(ntpath.join(localappdata, "LocalLow"))
        items.append(ntpath.join(localappdata, "Packages"))
        items.append(ntpath.join(localappdata, "Microsoft"))
    if appdata:
        items.append(ntpath.join(appdata, "Microsoft"))
    return [p for p in items if p]


def _is_under(child_norm, parent_norm):
    if not child_norm or not parent_norm:
        return False
    if child_norm == parent_norm:
        return True
    parent_norm = parent_norm.rstrip("\\")
    return child_norm.startswith(parent_norm + "\\")


def check_deletable(path, protect_extra=(), env=None, check_exists=False):
    """이 경로를 휴지통으로 옮겨도 되는지 판정한다.

    돌려주는 값: (허용여부, 이유, 정규화된경로)
    """
    env = os.environ if env is None else env
    if not isinstance(path, str) or not path.strip():
        return False, "경로가 비어 있습니다.", ""

    raw = expand_win_vars(path.strip().strip('"').strip("'"), env)
    if not raw:
        return False, "경로가 비어 있습니다.", ""

    if raw.startswith("\\\\") or raw.startswith("//"):
        return False, "네트워크(UNC) 경로는 삭제할 수 없습니다.", win_norm(raw)

    drive, tail = ntpath.splitdrive(raw)
    if not drive:
        return False, "드라이브가 있는 절대 경로가 아닙니다.", win_norm(raw)
    if not ntpath.isabs(raw):
        return False, "드라이브가 있는 절대 경로가 아닙니다.", win_norm(raw)

    norm = win_norm(raw)
    if not norm:
        return False, "경로를 해석할 수 없습니다.", ""
    if "*" in norm or "?" in norm:
        return False, "와일드카드가 들어 있는 경로는 삭제할 수 없습니다.", norm

    drive_root = win_norm(drive + "\\")
    if norm == drive_root or norm == drive_root.rstrip("\\"):
        return False, "드라이브 루트는 삭제할 수 없습니다.", norm

    for tree in system_protected_trees(env):
        tn = win_norm(tree)
        if _is_under(norm, tn):
            return False, "Windows 시스템 폴더(%s)는 삭제할 수 없습니다." % tree, norm

    for selfp in system_protected_self(env):
        sn = win_norm(selfp)
        if norm == sn:
            return False, "너무 상위 폴더(%s)는 통째로 삭제할 수 없습니다." % selfp, norm

    # 드라이브 루트 바로 아래 폴더(C:\Temp 처럼)는 통째로 지우지 않는다.
    rel = norm[len(drive_root):] if norm.startswith(drive_root) else norm
    parts = [p for p in rel.split("\\") if p]
    if len(parts) < 2:
        return False, "드라이브 바로 아래 폴더는 통째로 삭제할 수 없습니다.", norm
    if len(parts) >= 1 and parts[0].lower() in PROTECTED_ROOT_NAMES:
        return False, "Windows 시스템 폴더는 삭제할 수 없습니다.", norm

    for extra in protect_extra or ():
        en = win_norm(extra)
        if en and _is_under(norm, en):
            return False, "이 프로그램이나 공유함 폴더는 삭제할 수 없습니다.", norm

    if check_exists:
        if not os.path.exists(raw):
            return False, "이미 없는 경로입니다.", norm
        try:
            if os.path.islink(raw):
                return False, "바로가기(심볼릭 링크·정션)는 삭제할 수 없습니다.", norm
        except OSError:
            pass
    return True, "", norm


def depth_of(path):
    drive, tail = ntpath.splitdrive(path)
    parts = [p for p in tail.split("\\") if p]
    return len(parts)


# ---------------------------------------------------------------------------
# 공유함 폴더 찾기
# ---------------------------------------------------------------------------

SHARE_PARENTS = ("내 드라이브", "My Drive", "Google Drive", "GoogleDrive", "Google 드라이브")


def _share_candidates(env=None):
    env = os.environ if env is None else env
    out = []
    letters = [chr(c) for c in range(ord("C"), ord("Z") + 1)]
    # 1) 이전에 성공했던 폴더
    cfg = read_config().get("share_dir")
    if cfg:
        out.append(cfg)
    # 2) G: 우선
    order = ["G"] + [x for x in letters if x != "G"]
    for letter in order:
        base = letter + ":\\"
        for parent in SHARE_PARENTS:
            out.append(ntpath.join(base, parent, SHARE_FOLDER_NAME))
        out.append(ntpath.join(base, SHARE_FOLDER_NAME))
    prof = user_profile(env)
    if prof:
        for parent in SHARE_PARENTS:
            out.append(ntpath.join(prof, parent, SHARE_FOLDER_NAME))
    return out


def find_share_dir(env=None):
    """천문사_피클_공유함 폴더를 찾는다. 못 찾으면 None."""
    env = os.environ if env is None else env
    override = env.get("CHEONMUNSA_PC_SHARE")
    if override:
        p = override
        return p if os.path.isdir(p) else None
    seen = set()
    for cand in _share_candidates(env):
        key = win_norm(cand)
        if not key or key in seen:
            continue
        seen.add(key)
        try:
            if cand and os.path.isdir(cand):
                return cand
        except OSError:
            continue
    return None


def channel_dir(share_dir, create=True):
    """공유함\\PC관리 폴더 경로(없으면 만든다)."""
    if not share_dir:
        return None
    path = os.path.join(share_dir, CHANNEL_SUBDIR)
    if create:
        try:
            os.makedirs(path, exist_ok=True)
        except OSError as exc:
            log_line("PC관리 폴더 만들기 실패: %s" % exc)
            return None
    return path


# ---------------------------------------------------------------------------
# PC 기본 정보 / 디스크
# ---------------------------------------------------------------------------

def pc_identity():
    info = {
        "hostname": "",
        "user": "",
        "platform": platform.platform(),
        "os_version": platform.version(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "uptime_seconds": None,
    }
    try:
        info["hostname"] = platform.node()
    except Exception:
        pass
    try:
        info["user"] = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    except Exception:
        pass
    try:
        if IS_WINDOWS:
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.GetTickCount64.restype = ctypes.c_ulonglong
            info["uptime_seconds"] = int(k32.GetTickCount64() // 1000)
        else:
            with open("/proc/uptime", "r", encoding="utf-8") as f:
                info["uptime_seconds"] = int(float(f.read().split()[0]))
    except Exception:
        pass
    return info


def get_disks():
    """고정 디스크 목록과 여유 공간."""
    out = []
    if IS_WINDOWS:
        try:
            import ctypes
            k32 = ctypes.windll.kernel32
            mask = int(k32.GetLogicalDrives())
            for i in range(26):
                if not (mask >> i) & 1:
                    continue
                root = chr(ord("A") + i) + ":\\"
                try:
                    dtype = int(k32.GetDriveTypeW(ctypes.c_wchar_p(root)))
                except Exception:
                    dtype = 0
                if dtype not in (2, 3):
                    continue
                try:
                    usage = shutil.disk_usage(root)
                except OSError:
                    continue
                total = int(usage.total)
                used = int(usage.used)
                out.append({
                    "root": root,
                    "kind": "fixed" if dtype == 3 else "removable",
                    "total_bytes": total,
                    "used_bytes": used,
                    "free_bytes": int(usage.free),
                    "percent_used": round(used * 100.0 / total, 1) if total else 0.0,
                    "total_human": human_bytes(total),
                    "free_human": human_bytes(usage.free),
                })
        except Exception as exc:
            log_line("디스크 정보 실패: %s" % exc)
    else:
        try:
            usage = shutil.disk_usage("/")
            out.append({
                "root": "/",
                "kind": "fixed",
                "total_bytes": int(usage.total),
                "used_bytes": int(usage.used),
                "free_bytes": int(usage.free),
                "percent_used": round(usage.used * 100.0 / usage.total, 1) if usage.total else 0.0,
                "total_human": human_bytes(usage.total),
                "free_human": human_bytes(usage.free),
            })
        except Exception as exc:
            log_line("디스크 정보 실패: %s" % exc)
    return out


# ---------------------------------------------------------------------------
# 용량 스캔
# ---------------------------------------------------------------------------

def scan_roots():
    """스캔 시작 폴더들."""
    env = os.environ.get("CHEONMUNSA_SCAN_ROOTS")
    if env:
        return [p for p in env.split(os.pathsep) if p]
    roots = []
    if IS_WINDOWS:
        for d in get_disks():
            if d.get("kind") == "fixed":
                roots.append(d["root"])
    else:
        prof = user_profile()
        roots.append(prof or os.path.expanduser("~"))
    prof = user_profile()
    if prof and not any(win_norm(prof).startswith(win_norm(r.rstrip("\\") + "\\")) for r in roots):
        if os.path.isdir(prof):
            roots.append(prof)
    return roots


def scan_excluded(share_dir=None):
    """스캔에서 건너뛸 폴더들."""
    excluded = []
    env = os.environ.get("CHEONMUNSA_SCAN_EXCLUDE")
    if env:
        excluded += [p for p in env.split(os.pathsep) if p]
    if IS_WINDOWS:
        for name in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "ProgramData"):
            v = os.environ.get(name)
            if v:
                excluded.append(v)
        sysdrive = os.environ.get("SystemDrive") or "C:"
        excluded.append(os.path.join(sysdrive + "\\", "$Recycle.Bin"))
        excluded.append(os.path.join(sysdrive + "\\", "System Volume Information"))
        for name in ("Windows.old", "$WINDOWS.~BT", "$WINDOWS.~WS", "$SysReset", "Recovery"):
            excluded.append(os.path.join(sysdrive + "\\", name))
    else:
        excluded += ["/proc", "/sys", "/dev", "/run", "/snap"]
    if share_dir:
        excluded.append(share_dir)
    return excluded


CLOUD_MARKERS = ("내 드라이브", "My Drive", "Google Drive", "Google 드라이브",
                 ".shortcut-targets-by-id")


def looks_like_cloud_drive(root):
    """구글 드라이브 같은 가상 드라이브인지 본다(훑으면 느리고 클라우드 파일을 받아올 수 있음)."""
    if not root or not os.path.isdir(root):
        return False
    for marker in CLOUD_MARKERS:
        try:
            if os.path.isdir(os.path.join(root, marker)):
                return True
        except OSError:
            continue
    return False


def dedupe_roots(roots):
    """다른 폴더 안에 들어 있는 시작 폴더는 뺀다(같은 폴더를 두 번 세지 않게)."""
    cleaned = []
    for r in roots:
        if not r:
            continue
        key = os.path.normcase(os.path.normpath(r))
        if key not in cleaned:
            cleaned.append(key)
    cleaned.sort(key=len)
    kept = []
    for key in cleaned:
        nested = False
        for parent in kept:
            if key == parent or key.startswith(parent.rstrip(os.sep) + os.sep):
                nested = True
                break
        if not nested:
            kept.append(key)
    return kept


def scan_roots_limited(share_dir=None):
    """스캔할 폴더에서 클라우드 가상 드라이브를 뺀다."""
    system_drive = (os.environ.get("SystemDrive") or "C:").lower()
    out = []
    skipped = []
    for r in scan_roots():
        if not r or not os.path.isdir(r):
            continue
        drive = ntpath.splitdrive(r)[0].lower()
        if looks_like_cloud_drive(r):
            skipped.append(r)
            continue
        if share_dir and drive and drive != system_drive and \
                _is_under(win_norm(share_dir), win_norm(r)):
            skipped.append(r)
            continue
        out.append(r)
    return dedupe_roots(out), skipped


SYSTEM_FILE_SKIP = {"pagefile.sys", "hiberfil.sys", "swapfile.sys", "dumpstack.log",
                    "dumpstack.log.tmp", "bootmgr", "bootnxt"}


def _is_reparse(entry):
    try:
        if entry.is_symlink():
            return True
        st = entry.stat(follow_symlinks=False)
        attrs = getattr(st, "st_file_attributes", 0) or 0
        return bool(attrs & 0x400)  # FILE_ATTRIBUTE_REPARSE_POINT
    except OSError:
        return True


def scan_tree(roots, excluded=(), max_seconds=SCAN_MAX_SECONDS,
              large_min=LARGE_FILE_MIN, progress=None):
    """폴더별 용량과 100MB 이상 파일을 한 번의 순회로 모은다."""
    started = time.time()
    sizes = {}
    order = []
    large_files = []
    errors = []
    stats = {"dirs": 0, "files": 0, "truncated": False, "seconds": 0.0}
    excl = [win_norm(p) for p in excluded if p]
    excluded_hit = set()

    roots = dedupe_roots(roots)
    for root in roots:
        if stats["truncated"]:
            break
        stack = [root]
        while stack:
            if (time.time() - started) > max_seconds:
                stats["truncated"] = True
                break
            current = stack.pop()
            own = 0
            try:
                with os.scandir(current) as entries:
                    for entry in entries:
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                if _is_reparse(entry):
                                    continue
                                norm = win_norm(entry.path)
                                skip = False
                                for ex in excl:
                                    if _is_under(norm, ex):
                                        excluded_hit.add(ex)
                                        skip = True
                                        break
                                if skip:
                                    continue
                                stack.append(entry.path)
                            elif entry.is_file(follow_symlinks=False):
                                if entry.name.lower() in SYSTEM_FILE_SKIP:
                                    continue
                                st = entry.stat(follow_symlinks=False)
                                size = int(st.st_size)
                                own += size
                                stats["files"] += 1
                                if size >= large_min:
                                    large_files.append({
                                        "path": entry.path,
                                        "bytes": size,
                                        "mtime": float(st.st_mtime),
                                    })
                        except OSError:
                            continue
            except OSError as exc:
                errors.append({"path": current, "error": str(exc)})
            sizes[current] = sizes.get(current, 0) + own
            order.append(current)
            stats["dirs"] += 1
            if progress and stats["dirs"] % 100 == 0:
                try:
                    progress(stats)
                except Exception:
                    pass

    # 자식 → 부모 순서로 합산
    for path in reversed(order):
        parent = os.path.dirname(path)
        if parent and parent in sizes:
            sizes[parent] += sizes.get(path, 0)

    stats["seconds"] = round(time.time() - started, 1)
    stats["scanned_bytes"] = int(sum(sizes.get(r, 0) for r in roots))
    return {
        "sizes": sizes,
        "large_files": large_files,
        "errors": errors[:50],
        "stats": stats,
        "excluded_hit": sorted(excluded_hit),
    }


def _protect_extra(share_dir, program_dir):
    extra = []
    if share_dir:
        extra.append(share_dir)
    if program_dir:
        extra.append(program_dir)
    extra.append(config_dir())
    return extra


def annotate_path(path, share_dir=None, program_dir=None):
    allowed, reason, _norm = check_deletable(
        path, protect_extra=_protect_extra(share_dir, program_dir))
    item = {"path": path, "deletable": bool(allowed)}
    if not allowed:
        item["protected_reason"] = reason
    item["cloud_synced"] = is_cloud_path(path)
    return item


CLOUD_FOLDER_NAMES = ("onedrive", "google 드라이브", "google drive", "dropbox",
                      "내 드라이브", "my drive", "naver mybox", "mybox", "icloud drive")


def is_cloud_path(path):
    """클라우드 동기화 폴더 안의 경로인지(지우면 클라우드에서도 지워지므로 '확인 필요')."""
    if not isinstance(path, str):
        return False
    low = win_norm(path)
    for name in CLOUD_FOLDER_NAMES:
        if "\\" + name + "\\" in low or low.endswith("\\" + name):
            return True
    return False


def list_top_folders(sizes, roots, share_dir=None, program_dir=None,
                     limit=TOP_FOLDERS, min_bytes=MIN_FOLDER_BYTES):
    """큰 폴더 TOP N. 상위 폴더가 이미 목록에 있으면 그 아래는 따로 올리지 않는다."""
    root_keys = set()
    for r in roots:
        root_keys.add(os.path.normcase(os.path.normpath(r)))
    candidates = []
    for path, size in sizes.items():
        if not path:
            continue
        if os.path.normcase(os.path.normpath(path)) in root_keys:
            continue
        if size < min_bytes:
            continue
        candidates.append((size, path))
    candidates.sort(key=lambda x: (-x[0], x[1]))
    picked = []
    picked_keys = []
    for size, path in candidates:
        key = os.path.normcase(os.path.normpath(path))
        nested = False
        for pk in picked_keys:
            if key == pk or key.startswith(pk + os.sep):
                nested = True
                break
        if nested:
            continue
        entry = {
            "path": path,
            "bytes": int(size),
            "size_human": human_bytes(size),
            "depth": depth_of(path),
        }
        entry.update(annotate_path(path, share_dir, program_dir))
        picked.append(entry)
        picked_keys.append(key)
        if len(picked) >= limit:
            break
    return picked


def hotspot_paths(env=None):
    """비서가 꼭 봐야 하는 대표 폴더들."""
    env = os.environ if env is None else env
    prof = user_profile(env)
    items = []
    if prof:
        rels = [
            (".ollama", "로컬 AI 모델 보관함"),
            (".cache", "프로그램 임시 캐시"),
            (".cache\\huggingface", "AI 모델 캐시"),
            ("AppData\\Local\\Temp", "윈도우 임시 파일"),
            ("AppData\\Local", "프로그램 데이터"),
            ("AppData\\Local\\Packages", "스토어 앱 데이터"),
            ("AppData\\Local\\Microsoft\\Edge", "엣지 브라우저 캐시"),
            ("AppData\\Local\\Google\\Chrome", "크롬 브라우저 캐시"),
            ("AppData\\Roaming", "프로그램 설정"),
            ("Downloads", "다운로드"),
            ("Documents", "문서"),
            ("Desktop", "바탕 화면"),
            ("Videos", "동영상"),
            ("Pictures", "사진"),
        ]
        for rel, desc in rels:
            items.append((ntpath.join(prof, rel), desc))
    temp = _env_path(env, "TEMP", "TMP")
    if temp:
        items.append((temp, "윈도우 임시 파일(환경변수)"))
    return items


def collect_hotspots(sizes, env=None, share_dir=None, program_dir=None):
    out = []
    seen = set()
    for path, desc in hotspot_paths(env):
        norm = win_norm(path)
        if not norm or norm in seen:
            continue
        seen.add(norm)
        exists = os.path.exists(path)
        size = sizes.get(path)
        if size is None and exists:
            size = quick_dir_size(path)
        if not exists and size is None:
            continue
        entry = {
            "path": path,
            "label": desc,
            "exists": bool(exists),
            "bytes": int(size or 0),
            "size_human": human_bytes(size or 0),
        }
        entry.update(annotate_path(path, share_dir, program_dir))
        out.append(entry)
    return out


def quick_dir_size(path, max_seconds=20.0):
    """핫스팟처럼 따로 잰 폴더의 크기(시간 제한 있음)."""
    total = 0
    started = time.time()
    try:
        for dirpath, dirnames, filenames in os.walk(path, onerror=lambda e: None):
            if time.time() - started > max_seconds:
                break
            for name in filenames:
                try:
                    total += os.stat(os.path.join(dirpath, name)).st_size
                except OSError:
                    continue
    except Exception:
        pass
    return total


def old_large_files(large_files, limit=TOP_FILES, share_dir=None, program_dir=None):
    now = time.time()
    items = []
    for f in large_files:
        try:
            age_days = max(0.0, (now - f["mtime"]) / 86400.0)
            modified = datetime.datetime.fromtimestamp(f["mtime"]).strftime(NOW_DISPLAY_FMT)
        except (ValueError, OSError, OverflowError):
            age_days = None
            modified = ""
        entry = {
            "path": f["path"],
            "bytes": int(f["bytes"]),
            "size_human": human_bytes(f["bytes"]),
            "modified_at": modified,
            "age_days": round(age_days, 1) if age_days is not None else None,
            "age_human": human_age(age_days),
            "stale": bool(age_days is not None and age_days >= 180),
        }
        entry.update(annotate_path(f["path"], share_dir, program_dir))
        items.append(entry)
    items.sort(key=lambda x: (-x["bytes"], x["path"]))
    return items[:limit]


# ---------------------------------------------------------------------------
# PowerShell 실행 도우미
# ---------------------------------------------------------------------------

def _ps_quote(text):
    return str(text).replace("'", "''")


RECYCLE_ONE_DIR = ("[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('%s',"
                   "[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,"
                   "[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)")
RECYCLE_ONE_FILE = ("[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('%s',"
                    "[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,"
                    "[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)")


def build_recycle_script(entries):
    """휴지통 이동 지시를 '반복문 없는 나열문'으로 만든다(반복문·JSON 없이).

    아이템마다 `try { ...; Write-Output 'ok:<id>' } catch { Write-Output ('err:<id> ' + 메시지) }`
    한 줄씩만 쓰므로 PowerShell 문법 오류 위험이 가장 적다.
    """
    lines = ["$ErrorActionPreference = 'Continue'",
             "try { Add-Type -AssemblyName Microsoft.VisualBasic | Out-Null } catch { }"]
    for entry in entries:
        path = _ps_quote(entry.get("path") or "")
        template = RECYCLE_ONE_DIR if entry.get("is_dir") else RECYCLE_ONE_FILE
        call = template % path
        eid = _ps_quote(entry.get("id") or "")
        lines.append("try { %s; Write-Output 'ok:%s' } catch { Write-Output ('err:%s ' + $_.Exception.Message) }"
                     % (call, eid, eid))
    return "\n".join(lines)


def parse_recycle_output(text):
    """'ok:1' / 'err:2 메시지' 줄을 읽어 {'1': (True, ''), '2': (False, '메시지')} 로."""
    result = {}
    for raw in str(text or "").splitlines():
        line = raw.strip()
        if line.startswith("ok:"):
            rid = line[3:].strip()
            if rid:
                result[rid] = (True, "")
        elif line.startswith("err:"):
            body = line[4:].strip()
            parts = body.split(" ", 1)
            rid = parts[0].strip()
            message = parts[1].strip() if len(parts) > 1 else ""
            if rid:
                result[rid] = (False, message or "휴지통으로 옮기지 못했습니다.")
    return result


def run_powershell(script, timeout=120):
    """PowerShell 스크립트를 UTF-16LE Base64(-EncodedCommand)로 실행한다."""
    if not IS_WINDOWS:
        return False, "", "Windows 전용 기능입니다."
    exe = "powershell.exe"
    try:
        encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    except Exception as exc:
        return False, "", "스크립트 인코딩 실패: %s" % exc
    cmd = [exe, "-NoProfile", "-NonInteractive", "-STA",
           "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
           "-EncodedCommand", encoded]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except FileNotFoundError:
        return False, "", "PowerShell을 찾지 못했습니다."
    except subprocess.TimeoutExpired:
        return False, "", "PowerShell 응답이 없습니다(시간 초과 %d초)." % timeout
    except Exception as exc:
        return False, "", str(exc)
    out = (proc.stdout or b"").decode("utf-8", "replace").strip()
    err = (proc.stderr or b"").decode("utf-8", "replace").strip()
    if proc.returncode != 0:
        return False, out, err or ("PowerShell 종료 코드 %d" % proc.returncode)
    return True, out, err


def run_ps_json(script_template, timeout=120):
    """스크립트가 JSON 파일로 결과를 쓰게 하고, 그 파일을 읽어 돌려준다.

    script_template 안의 {OUT} 은 결과 파일 경로로 바뀐다.
    돌려주는 값: (data, error_message)
    """
    if not IS_WINDOWS:
        return None, "Windows 전용 기능입니다."
    tmpdir = tempfile.mkdtemp(prefix="cm-ps-")
    out_path = os.path.join(tmpdir, "out.json")
    try:
        script = script_template.replace("{OUT}", _ps_quote(out_path))
        ok, _out, err = run_powershell(script, timeout=timeout)
        if not ok:
            return None, err or "PowerShell 실행 실패"
        if not os.path.exists(out_path):
            return None, "결과 파일이 만들어지지 않았습니다."
        raw = ""
        with open(out_path, "r", encoding="utf-8-sig") as f:
            raw = f.read().strip()
        if not raw:
            return [], ""
        data = json.loads(raw)
        return data, ""
    except Exception as exc:
        return None, str(exc)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _as_list(data):
    if data is None:
        return []
    if isinstance(data, list):
        return data
    return [data]


# ---------------------------------------------------------------------------
# 프로세스 / 시작 프로그램 / 이벤트 로그
# ---------------------------------------------------------------------------

PROCESS_SCRIPT = r"""
$ErrorActionPreference = 'SilentlyContinue'
$perf = @{}
try {
  Get-CimInstance -ClassName Win32_PerfFormattedData_PerfProc_Process |
    ForEach-Object { try { $perf[[int]$_.IDProcess] = [int]$_.PercentProcessorTime } catch {} }
} catch {}
$list = @()
foreach ($p in (Get-Process)) {
  $cpu = 0
  if ($perf.ContainsKey([int]$p.Id)) { $cpu = $perf[[int]$p.Id] }
  $started = ''
  try { $started = $p.StartTime.ToString('yyyy-MM-dd HH:mm:ss') } catch {}
  $mem = 0
  try { $mem = [math]::Round(([double]$p.WorkingSet64 / 1MB), 1) } catch {}
  $list += [pscustomobject]@{
    name = [string]$p.ProcessName
    pid = [int]$p.Id
    mem_mb = $mem
    cpu_percent = [int]$cpu
    started = [string]$started
  }
}
$result = [pscustomobject]@{
  top_memory = @($list | Sort-Object mem_mb -Descending | Select-Object -First 15)
  top_cpu = @($list | Sort-Object cpu_percent -Descending | Select-Object -First 15)
  process_count = @($list).Count
}
$json = ConvertTo-Json -InputObject $result -Depth 5 -Compress
[System.IO.File]::WriteAllText('{OUT}', $json, (New-Object System.Text.UTF8Encoding($false)))
"""


def get_processes():
    if not IS_WINDOWS:
        return {"status": "unsupported", "top_memory": [], "top_cpu": [], "note": "Windows 전용"}
    data, err = run_ps_json(PROCESS_SCRIPT, timeout=90)
    if data is None:
        return {"status": "error", "error": err, "top_memory": [], "top_cpu": []}
    top_mem = _as_list(data.get("top_memory"))
    top_cpu = _as_list(data.get("top_cpu"))
    return {
        "status": "ok",
        "process_count": data.get("process_count"),
        "top_memory": top_mem,
        "top_cpu": top_cpu,
    }


def get_event_errors(days=7, max_events=400):
    if not IS_WINDOWS:
        return {"status": "unsupported", "items": [], "by_source": [],
                "note": "Windows 전용", "days": days}
    template = r"""
$ErrorActionPreference = 'Stop'
try {
  $start = (Get-Date).AddDays(-%d)
  $events = Get-WinEvent -FilterHashtable @{LogName=@('Application','System'); Level=@(1,2); StartTime=$start} -MaxEvents %d -ErrorAction Stop
  $items = @()
  foreach ($e in $events) {
    $msg = ''
    try { $msg = (($e.Message -split "`r?`n")[0]) } catch {}
    if ($msg.Length -gt 300) { $msg = $msg.Substring(0, 300) }
    $lvl = ''
    try { $lvl = $e.LevelDisplayName } catch {}
    $items += [pscustomobject]@{
      time = $e.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')
      log = [string]$e.LogName
      level = [string]$lvl
      source = [string]$e.ProviderName
      event_id = [int]$e.Id
      message = [string]$msg
    }
  }
  $result = [pscustomobject]@{ ok = $true; items = $items; message = '' }
} catch {
  $result = [pscustomobject]@{ ok = $false; items = @(); message = [string]$_.Exception.Message }
}
$json = ConvertTo-Json -InputObject $result -Depth 5 -Compress
[System.IO.File]::WriteAllText('{OUT}', $json, (New-Object System.Text.UTF8Encoding($false)))
""" % (int(days), int(max_events))
    data, err = run_ps_json(template, timeout=120)
    if data is None:
        return {"status": "error", "error": err, "items": [], "by_source": [], "days": days}
    if not data.get("ok"):
        return {"status": "unavailable", "error": data.get("message", ""),
                "items": [], "by_source": [], "days": days}
    items = _as_list(data.get("items"))
    sources = {}
    logs = {}
    for it in items:
        src = str(it.get("source") or "?")
        sources[src] = sources.get(src, 0) + 1
        lg = str(it.get("log") or "?")
        logs[lg] = logs.get(lg, 0) + 1
    by_source = [{"source": k, "count": v}
                 for k, v in sorted(sources.items(), key=lambda kv: -kv[1])][:20]
    truncated = len(items) >= int(max_events)
    return {
        "status": "ok",
        "days": days,
        "total": len(items),
        "max_events": int(max_events),
        "truncated": truncated,
        "note": ("오류가 %d건을 넘어 최근 %d건만 집계했습니다." % (int(max_events), int(max_events)))
                if truncated else "",
        "by_log": [{"log": k, "count": v} for k, v in sorted(logs.items(), key=lambda kv: -kv[1])],
        "by_source": by_source,
        "items": items[:80],
    }


def _startup_target_exists(command):
    text = str(command or "").strip()
    if not text:
        return False
    candidates = []
    if text.startswith('"'):
        end = text.find('"', 1)
        if end > 0:
            candidates.append(text[1:end])
    else:
        m = re.match(r"^(.+?\.(?:exe|bat|cmd|lnk|com|ps1))(\s|$)", text, re.IGNORECASE)
        if m:
            candidates.append(m.group(1))
        else:
            candidates.append(text.split(" ")[0])
    for cand in candidates:
        cand = expand_win_vars(cand)
        try:
            if os.path.exists(cand):
                return True
        except OSError:
            continue
    return False


def get_startup_items():
    if not IS_WINDOWS:
        return {"status": "unsupported", "run_registry": [], "startup_folder": [],
                "note": "Windows 전용"}
    run_items = []
    errors = []
    try:
        import winreg
        keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU\\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKCU\\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKLM\\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM\\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run", "HKLM\\Run(32)"),
        ]
        for hive, subkey, label in keys:
            try:
                with winreg.OpenKey(hive, subkey) as key:
                    index = 0
                    while True:
                        try:
                            name, value, _kind = winreg.EnumValue(key, index)
                        except OSError:
                            break
                        index += 1
                        run_items.append({
                            "name": str(name),
                            "command": str(value),
                            "location": label,
                            "target_exists": _startup_target_exists(value),
                        })
                        if index > 500:
                            break
            except OSError:
                continue
    except Exception as exc:
        errors.append(str(exc))

    folder_items = []
    folders = []
    appdata = os.environ.get("APPDATA")
    programdata = os.environ.get("ProgramData")
    if appdata:
        folders.append(("사용자 시작프로그램", os.path.join(
            appdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup")))
    if programdata:
        folders.append(("공용 시작프로그램", os.path.join(
            programdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup")))
    for label, folder in folders:
        try:
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                full = os.path.join(folder, name)
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                folder_items.append({
                    "name": name,
                    "path": full,
                    "location": label,
                    "bytes": size,
                })
        except OSError:
            continue

    return {
        "status": "ok" if not errors else "partial",
        "errors": errors,
        "run_registry": run_items[:200],
        "startup_folder": folder_items[:200],
    }


# ---------------------------------------------------------------------------
# 진단 보고서 만들기
# ---------------------------------------------------------------------------

def check_environment():
    """이 PC에서 프로그램의 주요 기능이 준비되어 있는지 확인한다(진단 보고서에도 담김)."""
    info = {
        "python": sys.version.split()[0],
        "os": platform.platform(),
        "tkinter": False,
        "powershell": False,
        "powershell_version": "",
        "recycle_api": False,
        "recycle_message": "",
    }
    try:
        import tkinter  # noqa: F401
        info["tkinter"] = True
    except Exception as exc:
        info["tkinter_error"] = str(exc)
    if not IS_WINDOWS:
        info["note"] = "Windows 전용 확인은 윈도우에서만 됩니다."
        return info
    ok, out, err = run_powershell("$PSVersionTable.PSVersion.ToString()", timeout=30)
    info["powershell"] = bool(ok and out.strip())
    info["powershell_version"] = (out or "").strip()[:20]
    if not info["powershell"]:
        info["recycle_message"] = (err or "PowerShell을 실행하지 못했습니다.")[:300]
        return info
    ok2, out2, err2 = run_powershell(
        "try { Add-Type -AssemblyName Microsoft.VisualBasic | Out-Null; 'ok' } "
        "catch { 'fail: ' + $_.Exception.Message }", timeout=45)
    info["recycle_api"] = bool(ok2 and "ok" in (out2 or ""))
    if not info["recycle_api"]:
        info["recycle_message"] = (out2 or err2 or "").strip()[:300]
    return info


def build_report(share_dir=None, program_dir=None, progress=None,
                 include_processes=True, include_events=True):
    started = time.time()
    warnings = []
    roots, skipped_roots = scan_roots_limited(share_dir)
    if not roots:
        warnings.append("스캔할 폴더를 찾지 못했습니다.")
    if skipped_roots:
        warnings.append("구글 드라이브 같은 가상 드라이브는 검사하지 않았습니다: %s"
                        % out_str(skipped_roots))
    excluded = scan_excluded(share_dir)

    def scan_progress(stats):
        if progress:
            try:
                progress("폴더 %d개 · 파일 %d개 확인 중…" % (stats["dirs"], stats["files"]))
            except Exception:
                pass

    tree = scan_tree(roots, excluded=excluded, progress=scan_progress)
    sizes = tree["sizes"]
    stats = tree["stats"]
    if stats.get("truncated"):
        warnings.append("시간이 모자라 일부 폴더는 다 세지 못했습니다(%d초 제한)." % SCAN_MAX_SECONDS)

    big_folders = list_top_folders(sizes, roots, share_dir, program_dir)
    hotspots = collect_hotspots(sizes, share_dir=share_dir, program_dir=program_dir)
    large = old_large_files(tree["large_files"], share_dir=share_dir, program_dir=program_dir)

    if progress:
        try:
            progress("실행 중인 프로그램을 확인하는 중…")
        except Exception:
            pass
    processes = get_processes() if include_processes else {"status": "skipped"}

    if progress:
        try:
            progress("시작 프로그램을 확인하는 중…")
        except Exception:
            pass
    startup = get_startup_items()

    if progress:
        try:
            progress("최근 7일 오류 기록을 확인하는 중…")
        except Exception:
            pass
    events = get_event_errors() if include_events else {"status": "skipped"}

    disks = get_disks()
    report = {
        "schema": SCHEMA_REPORT,
        "schema_version": SCHEMA_VERSION,
        "generated_at": now_local_iso(),
        "generated_at_unix": int(time.time()),
        "program": {
            "name": PROGRAM_NAME,
            "version": PROGRAM_VERSION,
            "github": GITHUB_REPO,
            "channel_dir": channel_dir(share_dir, create=False),
        },
        "pc": pc_identity(),
        "environment": check_environment(),
        "share_dir": share_dir,
        "disks": disks,
        "big_folders": big_folders,
        "hotspots": hotspots,
        "old_large_files": large,
        "processes": processes,
        "startup": startup,
        "event_errors_7d": events,
        "scan": {
            "roots": roots,
            "skipped_roots": skipped_roots,
            "excluded": excluded,
            "dirs": stats.get("dirs"),
            "files": stats.get("files"),
            "scanned_bytes": stats.get("scanned_bytes"),
            "scanned_human": human_bytes(stats.get("scanned_bytes") or 0),
            "seconds": stats.get("seconds"),
            "truncated": stats.get("truncated"),
            "errors": tree["errors"],
        },
        "warnings": warnings,
        "elapsed_seconds": round(time.time() - started, 1),
    }
    return report


def write_report_file(report, share_dir):
    target_dir = channel_dir(share_dir)
    if not target_dir:
        raise RuntimeError("공유함의 PC관리 폴더를 열 수 없습니다.")
    path = os.path.join(target_dir, REPORT_FILE)
    try:
        write_json_atomic(path, report)
    except OSError as exc:
        raise RuntimeError("공유함에 보고서를 쓰지 못했습니다(디스크 공간 부족 또는 권한 문제). %s" % exc)
    return path


# ---------------------------------------------------------------------------
# 비서 지시(pc_command.json) 읽기
# ---------------------------------------------------------------------------

def normalize_command(raw, share_dir=None, program_dir=None, env=None):
    """비서가 보낸 지시를 화면에 쓸 수 있는 꼴로 다듬는다. 형식이 조금 달라도 받아 준다."""
    if not isinstance(raw, dict):
        raise ValueError("지시 파일이 JSON 객체가 아닙니다.")
    items_in = raw.get("items")
    if items_in is None:
        items_in = raw.get("목록") or []
    if not isinstance(items_in, list):
        items_in = [items_in]

    summary = raw.get("diagnosis_summary")
    if summary is None:
        summary = raw.get("summary") or raw.get("진단요약") or ""
    summary = str(summary)

    protect = _protect_extra(share_dir, program_dir)
    items = []
    seen_paths = {}
    for index, entry in enumerate(items_in):
        if isinstance(entry, str):
            entry = {"path": entry}
        if not isinstance(entry, dict):
            continue
        path = entry.get("path") or entry.get("경로") or ""
        path = tidy_path(str(path).strip(), env)
        if not path:
            continue
        item_id = entry.get("id")
        if item_id is None or str(item_id).strip() == "":
            item_id = str(index + 1)
        item_id = str(item_id)

        size = entry.get("size_bytes")
        if size is None:
            size = entry.get("size")
        size_bytes = parse_size(size)

        safety = str(entry.get("safety") or "").strip().lower()
        if safety not in ("safe", "check"):
            safety = "check"

        default_checked = entry.get("default_checked")
        if not isinstance(default_checked, bool):
            default_checked = False

        allowed, reason, norm = check_deletable(path, protect_extra=protect, env=env,
                                                check_exists=False)
        kind = "missing"
        try:
            if path and os.path.exists(path):
                kind = "folder" if os.path.isdir(path) else "file"
        except OSError:
            kind = "unknown"

        if path and norm in seen_paths:
            allowed = False
            reason = "같은 경로가 이미 목록에 있습니다(#%s)." % seen_paths[norm]
        elif norm:
            seen_paths[norm] = item_id

        if not allowed:
            default_checked = False

        items.append({
            "id": item_id,
            "path": path,
            "size_bytes": int(size_bytes),
            "size_human": human_bytes(size_bytes),
            "reason": str(entry.get("reason") or entry.get("이유") or ""),
            "safety": safety,
            "default_checked": bool(default_checked),
            "deletable": bool(allowed),
            "blocked_reason": "" if allowed else reason,
            "kind": kind,
        })

    return {
        "schema": raw.get("schema") or SCHEMA_COMMAND,
        "schema_version": raw.get("schema_version") or SCHEMA_VERSION,
        "command_id": str(raw.get("command_id") or ""),
        "issued_at": str(raw.get("issued_at") or ""),
        "diagnosis_summary": summary,
        "items": items,
        "raw_keys": sorted([k for k in raw.keys()])[:30],
    }


def load_command(share_dir, program_dir=None, env=None):
    """공유함\\PC관리\\pc_command.json 을 읽는다. 없으면 None."""
    folder = channel_dir(share_dir, create=False)
    if not folder:
        return None, None
    path = os.path.join(folder, COMMAND_FILE)
    if not os.path.exists(path):
        return None, path
    raw = load_json(path, None)
    if raw is None:
        raise ValueError("지시 파일을 읽을 수 없습니다(JSON 형식 확인 필요).")
    return normalize_command(raw, share_dir=share_dir, program_dir=program_dir, env=env), path


# ---------------------------------------------------------------------------
# 휴지통으로 옮기기
# ---------------------------------------------------------------------------

def _recycle_via_powershell(entries, timeout=None):
    """entries: [{'id','path','is_dir'}] → ({id: (ok, message)}, 오류메시지)"""
    if not IS_WINDOWS:
        return {}, "Windows가 아니어서 휴지통을 사용할 수 없습니다."
    if not entries:
        return {}, ""
    if timeout is None:
        timeout = min(900, 90 + 20 * max(1, len(entries)))
    script = build_recycle_script(entries)
    ok, out, err = run_powershell(script, timeout=timeout)
    parsed = parse_recycle_output(out)
    if not parsed:
        return {}, err or "휴지통 처리 결과를 받지 못했습니다."
    if not ok and not parsed:
        return {}, err or "PowerShell 실행 실패"
    return parsed, ""


def measure_size(path, limit_seconds=20.0):
    try:
        if os.path.isfile(path):
            return int(os.path.getsize(path))
        if os.path.isdir(path):
            return int(quick_dir_size(path, max_seconds=limit_seconds))
    except OSError:
        pass
    return 0


def execute_deletions(items, share_dir=None, program_dir=None, dry_run=False,
                      progress=None, env=None):
    """선택된 항목을 휴지통으로 옮긴다. 실제로 지워지지 않은 것은 실패로 남긴다."""
    protect = _protect_extra(share_dir, program_dir)
    results = []
    usable = []
    seen = set()

    ordered = sorted(items, key=lambda it: len(str(it.get("path") or "")))
    for item in ordered:
        item_id = str(item.get("id") or "")
        path = tidy_path(str(item.get("path") or ""), env)
        allowed, reason, norm = check_deletable(path, protect_extra=protect, env=env,
                                                check_exists=True)
        if not allowed:
            results.append({
                "id": item_id, "path": path, "status": "skipped",
                "size_bytes": 0, "size_human": human_bytes(0), "message": reason,
            })
            continue
        if norm in seen:
            results.append({
                "id": item_id, "path": path, "status": "skipped",
                "size_bytes": 0, "size_human": human_bytes(0),
                "message": "같은 경로가 이미 목록에 있습니다.",
            })
            continue
        nested_parent = None
        for other in usable:
            if norm.startswith(other["norm"] + "\\"):
                nested_parent = other
                break
        if nested_parent is not None:
            results.append({
                "id": item_id, "path": path, "status": "skipped",
                "size_bytes": 0, "size_human": human_bytes(0),
                "message": "상위 항목에 이미 포함되어 있습니다(#%s)." % nested_parent["id"],
            })
            continue
        seen.add(norm)
        is_dir = os.path.isdir(path)
        size = measure_size(path)
        usable.append({"id": item_id, "path": path, "norm": norm,
                       "is_dir": is_dir, "size_bytes": size})

    total_requested = len(usable)
    if dry_run:
        for entry in usable:
            results.append({
                "id": entry["id"], "path": entry["path"], "status": "deleted",
                "size_bytes": entry["size_bytes"],
                "size_human": human_bytes(entry["size_bytes"]),
                "message": "[시험 실행] 실제로 옮기지 않았습니다.",
            })
    elif usable:
        ps_results, err = _recycle_via_powershell(usable)
        for entry in usable:
            ok, message = ps_results.get(entry["id"], (False, ""))
            still_there = False
            try:
                still_there = os.path.exists(entry["path"])
            except OSError:
                still_there = False
            if ok and not still_there:
                status = "deleted"
                message = ""
            elif ok and still_there:
                status = "failed"
                message = message or "휴지통으로 옮기지 못했습니다."
            else:
                status = "failed"
                if not ps_results:
                    message = err or "휴지통으로 옮기지 못했습니다."
                message = message or "휴지통으로 옮기지 못했습니다."
            results.append({
                "id": entry["id"], "path": entry["path"], "status": status,
                "size_bytes": entry["size_bytes"] if status == "deleted" else 0,
                "size_human": human_bytes(entry["size_bytes"] if status == "deleted" else 0),
                "message": message,
            })
            if progress:
                try:
                    progress(entry["path"], status)
                except Exception:
                    pass

    deleted = [r for r in results if r["status"] == "deleted"]
    failed = [r for r in results if r["status"] == "failed"]
    skipped = [r for r in results if r["status"] == "skipped"]
    return {
        "executed_at": now_local_iso(),
        "mode": "dry_run" if dry_run else "recycle_bin",
        "requested_count": total_requested,
        "succeeded_count": len(deleted),
        "failed_count": len(failed),
        "skipped_count": len(skipped),
        "total_freed_bytes": int(sum(r["size_bytes"] for r in deleted)),
        "total_freed_human": human_bytes(sum(r["size_bytes"] for r in deleted)),
        "results": results,
    }


def write_result_file(result, share_dir, command=None):
    folder = channel_dir(share_dir)
    if not folder:
        raise RuntimeError("공유함의 PC관리 폴더를 열 수 없습니다.")
    payload = {
        "schema": SCHEMA_RESULT,
        "schema_version": SCHEMA_VERSION,
        "program": {"name": PROGRAM_NAME, "version": PROGRAM_VERSION},
        "command_id": (command or {}).get("command_id", "") if isinstance(command, dict) else "",
        "issued_at": (command or {}).get("issued_at", "") if isinstance(command, dict) else "",
    }
    payload.update(result)
    path = os.path.join(folder, RESULT_FILE)
    write_json_atomic(path, payload)
    return path


# ---------------------------------------------------------------------------
# 버전 비교와 자동 업데이트
# ---------------------------------------------------------------------------

def parse_version(value):
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    text = text.lstrip("vV")
    parts = re.split(r"[.\-+_ ]+", text)
    numbers = []
    for part in parts:
        m = re.match(r"^(\d+)$", part)
        if not m:
            break
        numbers.append(int(m.group(1)))
    if not numbers:
        return None
    while len(numbers) < 3:
        numbers.append(0)
    return tuple(numbers)


def is_newer(remote_version, local_version):
    remote = parse_version(remote_version)
    local = parse_version(local_version)
    if remote is None or local is None:
        return False
    width = max(len(remote), len(local))
    remote = remote + (0,) * (width - len(remote))
    local = local + (0,) * (width - len(local))
    return remote > local


def http_get(url, timeout=15, max_bytes=8 * 1024 * 1024, bust_cache=True):
    request_url = url
    if bust_cache:
        sep = "&" if "?" in url else "?"
        request_url = url + sep + "_=" + str(int(time.time()))
    request = urllib.request.Request(
        request_url,
        headers={"User-Agent": "%s/%s (Windows)" % (PROGRAM_ID, PROGRAM_VERSION),
                 "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError("받은 파일이 너무 큽니다.")
    return data


def check_update(local_version=None, version_url=None):
    local_version = local_version or PROGRAM_VERSION
    info = {"status": "ok", "local_version": local_version, "remote_version": "",
            "newer": False, "notes": "", "download_url": SCRIPT_URL, "error": ""}
    try:
        raw = http_get(version_url or VERSION_URL, timeout=12, bust_cache=version_url is None)
        data = json.loads(raw.decode("utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("version.json 형식이 올바르지 않습니다.")
        remote = str(data.get("version") or "")
        if not remote:
            raise ValueError("version.json 에 version 이 없습니다.")
        info["remote_version"] = remote
        info["notes"] = str(data.get("notes") or "")
        info["download_url"] = str(data.get("download_url") or SCRIPT_URL)
        info["released_at"] = str(data.get("released_at") or "")
        info["newer"] = is_newer(remote, local_version)
    except urllib.error.URLError as exc:
        info["status"] = "offline"
        info["error"] = "인터넷에 연결하지 못했습니다(%s)." % getattr(exc, "reason", exc)
    except Exception as exc:
        info["status"] = "error"
        info["error"] = str(exc)
    return info


def extract_version_from_source(text):
    m = re.search(r'^PROGRAM_VERSION\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
    return m.group(1) if m else ""


def apply_update(download_url=None, expected_version=None, target_path=None,
                 restart=False, backup=True, timeout=40, bust_cache=True):
    """새 pc_manager.py 를 받아 검사한 뒤 백업하고 교체한다."""
    result = {"status": "error", "message": "", "backup_path": "", "target": "",
              "new_version": "", "restarted": False}
    target = target_path or os.path.abspath(__file__)
    result["target"] = target
    try:
        raw = http_get(download_url or SCRIPT_URL, timeout=timeout, bust_cache=bust_cache)
        if not raw:
            raise ValueError("내려받은 파일이 비어 있습니다.")
        text = raw.decode("utf-8")
        if "PROGRAM_VERSION" not in text or "def main" not in text:
            raise ValueError("내려받은 파일이 이 프로그램이 아닙니다.")
        downloaded_version = extract_version_from_source(text)
        if expected_version and downloaded_version and \
                parse_version(downloaded_version) != parse_version(expected_version):
            raise ValueError("내려받은 파일의 버전(%s)이 안내된 버전(%s)과 다릅니다."
                             % (downloaded_version, expected_version))
        compile(text, target, "exec")

        folder = os.path.dirname(target) or "."
        backup_path = target + ".bak"
        if backup:
            try:
                shutil.copy2(target, backup_path)
                result["backup_path"] = backup_path
            except Exception as exc:
                raise ValueError("기존 파일을 백업하지 못했습니다(%s)." % exc)

        tmp = target + ".new"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, target)
        result["status"] = "updated"
        result["new_version"] = downloaded_version or (expected_version or "")
        result["message"] = "새 버전 %s 로 바뀌었습니다." % (result["new_version"] or "?")
        if restart:
            result["restarted"] = restart_program()
    except Exception as exc:
        result["status"] = "error"
        result["message"] = str(exc)
    return result


def restart_program(target_path=None):
    target = target_path or os.path.abspath(__file__)
    try:
        args = [sys.executable, target] + [a for a in sys.argv[1:]]
        subprocess.Popen(args, cwd=os.path.dirname(target) or None,
                         close_fds=True,
                         creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        return True
    except Exception as exc:
        log_line("다시 시작 실패: %s" % exc)
        return False


def update_guard_recent(version, within_seconds=900):
    state = load_json(os.path.join(config_dir(), "update_state.json"), {}) or {}
    if str(state.get("version")) != str(version):
        return False
    try:
        when = float(state.get("unix") or 0)
    except (TypeError, ValueError):
        return False
    return (time.time() - when) < within_seconds


def update_guard_mark(version):
    try:
        write_json_atomic(os.path.join(config_dir(), "update_state.json"),
                          {"version": str(version), "unix": time.time()})
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 자체 점검(사용자 PC에서도 돌려 볼 수 있는 최소 검사)
# ---------------------------------------------------------------------------

def self_test(verbose=True):
    checks = []

    def check(name, condition, detail=""):
        checks.append((name, bool(condition), detail))
        if verbose:
            print(("  [통과] " if condition else "  [실패] ") + name + ("" if condition else " — " + str(detail)))

    env = {"USERPROFILE": "C:\\Users\\bgl73", "SystemRoot": "C:\\Windows",
           "SystemDrive": "C:", "ProgramFiles": "C:\\Program Files",
           "ProgramFiles(x86)": "C:\\Program Files (x86)", "ProgramData": "C:\\ProgramData",
           "APPDATA": "C:\\Users\\bgl73\\AppData\\Roaming",
           "LOCALAPPDATA": "C:\\Users\\bgl73\\AppData\\Local",
           "TEMP": "C:\\Users\\bgl73\\AppData\\Local\\Temp"}

    blocked = [
        "C:\\", "C:\\Windows", "C:\\Windows\\System32", "C:\\Windows\\Temp",
        "c:\\windows\\system32\\kernel32.dll", "C:\\Program Files\\SomeApp",
        "C:\\ProgramData\\x", "C:\\Users\\bgl73", "C:\\Users\\bgl73\\AppData",
        "C:\\Users\\bgl73\\AppData\\Local", "C:\\Users\\bgl73\\Downloads",
        "C:\\Temp", "\\\\nas\\share\\file.txt", "relative\\path",
        "C:\\Users\\bgl73\\..\\..\\Windows", "C:\\Windows.old\\Windows",
    ]
    allowed = [
        "C:\\Users\\bgl73\\AppData\\Local\\Temp",
        "C:\\Users\\bgl73\\AppData\\Local\\Temp\\old.tmp",
        "C:\\Users\\bgl73\\Downloads\\3gb-file.iso",
        "C:\\Temp\\my-old-folder",
        "C:\\Users\\bgl73\\.ollama\\models\\blob.bin",
    ]
    for path in blocked:
        ok, reason, _norm = check_deletable(path, env=env)
        check("삭제 차단: " + path, not ok, reason or "차단되지 않음")
    for path in allowed:
        ok, reason, _norm = check_deletable(path, env=env)
        check("삭제 허용: " + path, ok, reason)

    check("버전 비교 1.0.1 > 1.0.0", is_newer("1.0.1", "1.0.0"))
    check("버전 비교 1.0.10 > 1.0.9", is_newer("1.0.10", "1.0.9"))
    check("버전 비교 같은 값", not is_newer("1.0.0", "1.0.0"))
    check("금액/용량 파싱 1.5GB", parse_size("1.5 GB") == 1610612736, parse_size("1.5 GB"))

    sample = {"diagnosis_summary": "시험", "items": [
        {"id": "1", "path": "C:\\Users\\bgl73\\Downloads\\a.iso", "size": "1.5 GB",
         "reason": "오래된 파일", "safety": "safe", "default_checked": True},
        {"id": "2", "path": "C:\\Windows\\System32", "size": 1, "safety": "safe"},
    ]}
    cmd = normalize_command(sample, env=env)
    check("지시 파싱: 항목 2개", len(cmd["items"]) == 2, len(cmd["items"]))
    check("지시 파싱: 시스템 경로 차단", cmd["items"][1]["deletable"] is False)
    check("지시 파싱: 용량 변환", cmd["items"][0]["size_bytes"] == 1610612736,
          cmd["items"][0]["size_bytes"])

    tmpdir = tempfile.mkdtemp(prefix="cm-self-")
    try:
        target = os.path.join(tmpdir, "pc_report.json")
        write_json_atomic(target, {"한글": "값", "path": "C:\\Users\\bgl73\\바탕 화면"})
        back = load_json(target, None)
        check("JSON 왕복(한글 경로)", isinstance(back, dict) and
              back.get("path") == "C:\\Users\\bgl73\\바탕 화면", back)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    failed = [c for c in checks if not c[1]]
    if verbose:
        print("")
        print("자체 점검: %d개 중 %d개 통과" % (len(checks), len(checks) - len(failed)))
    return len(failed) == 0, checks


# ---------------------------------------------------------------------------
# 화면(GUI)
# ---------------------------------------------------------------------------

def load_tk():
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog
        return tk, ttk, messagebox, filedialog
    except Exception as exc:
        return None, None, None, str(exc)


def hide_console_window():
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 0)
    except Exception:
        pass


BG = "#f5f6f8"
CARD = "#ffffff"
INK = "#1f2328"
MUTED = "#5b6470"
ACCENT = "#1a5fb4"
WARN = "#b3261e"
OK = "#1b6e2f"


class PCManagerApp(object):
    """천문사 PC 관리 창."""

    def __init__(self, tk, ttk, messagebox, filedialog, root, share_dir=None):
        self.tk = tk
        self.ttk = ttk
        self.messagebox = messagebox
        self.filedialog = filedialog
        self.root = root
        self.share_dir = share_dir or find_share_dir()
        self.command = None
        self.command_path = None
        self.rows = []
        self.busy = False
        self.command_mtime = 0.0
        self.program_dir = os.path.dirname(os.path.abspath(__file__))

        root.title("%s v%s" % (PROGRAM_NAME, PROGRAM_VERSION))
        root.geometry("1080x760")
        root.minsize(880, 600)
        try:
            root.configure(bg=BG)
        except Exception:
            pass
        self._setup_style()
        self._build()
        self.root.after(200, self._startup)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # -- 화면 구성 --------------------------------------------------------
    def _setup_style(self):
        style = self.ttk.Style()
        if not IS_WINDOWS:
            try:
                style.theme_use("clam")
            except Exception:
                pass
        try:
            family = "Malgun Gothic" if IS_WINDOWS else "Helvetica"
            style.configure(".", font=(family, 10), background=BG, foreground=INK)
            style.configure("TFrame", background=BG)
            style.configure("Card.TFrame", background=CARD, relief="flat")
            style.configure("TLabel", background=BG, foreground=INK)
            style.configure("Card.TLabel", background=CARD, foreground=INK)
            style.configure("Muted.TLabel", background=BG, foreground=MUTED)
            style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
            style.configure("Title.TLabel", font=(family, 15, "bold"), background=BG, foreground=INK)
            style.configure("Section.TLabel", font=(family, 11, "bold"), background=CARD, foreground=INK)
            style.configure("TButton", font=(family, 10), padding=(10, 6))
            style.configure("Accent.TButton", font=(family, 11, "bold"), padding=(12, 8))
            style.configure("Danger.TButton", font=(family, 11, "bold"), padding=(12, 8))
            style.configure("TCheckbutton", background=CARD, font=(family, 10))
            style.configure("Card.TCheckbutton", background=CARD, font=(family, 10))
        except Exception:
            pass

    def _card(self, parent, pad=12):
        tk = self.tk
        outer = tk.Frame(parent, bg=CARD, highlightbackground="#dcdfe4",
                         highlightthickness=1, bd=0)
        inner = tk.Frame(outer, bg=CARD)
        inner.pack(fill="both", expand=True, padx=pad, pady=pad)
        return outer, inner

    def _build(self):
        tk = self.tk
        # 머리글
        head = tk.Frame(self.root, bg=BG)
        head.pack(fill="x", padx=16, pady=(14, 6))
        tk.Label(head, text="%s v%s" % (PROGRAM_NAME, PROGRAM_VERSION),
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 16, "bold"),
                 bg=BG, fg=INK).pack(side="left")
        self.lbl_update = tk.Label(head, text="", bg=BG, fg=MUTED,
                                   font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 9))
        self.lbl_update.pack(side="right")

        # 공유함 줄
        share_card, share_in = self._card(self.root, pad=10)
        share_card.pack(fill="x", padx=16, pady=(0, 8))
        line1 = tk.Frame(share_in, bg=CARD)
        line1.pack(fill="x")
        tk.Label(line1, text="공유함", bg=CARD, fg=INK,
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 10, "bold")).pack(side="left")
        self.lbl_share = tk.Label(line1, text="찾는 중…", bg=CARD, fg=MUTED, anchor="w",
                                  justify="left", wraplength=620)
        self.lbl_share.pack(side="left", padx=(8, 8), fill="x", expand=True)
        self.btn_pick = tk.Button(line1, text="폴더 직접 선택", command=self.on_pick_share,
                                  bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=4)
        self.btn_pick.pack(side="right")
        self.btn_find = tk.Button(line1, text="다시 찾기", command=self.refresh_share,
                                  bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=4)
        self.btn_find.pack(side="right", padx=(0, 6))
        line2 = tk.Frame(share_in, bg=CARD)
        line2.pack(fill="x", pady=(6, 0))
        self.btn_open_share = tk.Button(line2, text="공유함 폴더 열기", command=self.on_open_share,
                                        bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=4)
        self.btn_open_share.pack(side="left")
        self.btn_open_web = tk.Button(line2, text="공유함 웹으로 열기", command=self.on_open_web,
                                      bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=4)
        self.btn_open_web.pack(side="left", padx=(6, 0))
        self.lbl_last_report = tk.Label(line2, text="", bg=CARD, fg=MUTED)
        self.lbl_last_report.pack(side="right")

        # 진단
        diag_card, diag_in = self._card(self.root)
        diag_card.pack(fill="x", padx=16, pady=(0, 8))
        row = tk.Frame(diag_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="1. 진단 보고서", bg=CARD, fg=INK,
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 11, "bold")).pack(side="left")
        self.btn_scan = tk.Button(row, text="진단 보고서 보내기", command=self.on_scan,
                                  bg=ACCENT, fg="white", relief="flat", bd=0,
                                  padx=16, pady=7,
                                  font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 10, "bold"))
        self.btn_scan.pack(side="right")
        self.progress = self.ttk.Progressbar(diag_in, mode="indeterminate")
        self.progress.pack(fill="x", pady=(8, 4))
        self.lbl_scan = tk.Label(diag_in, text="이 PC의 용량·프로그램·오류 기록을 정리해 비서에게 보냅니다. (1~3분)",
                                 bg=CARD, fg=MUTED, anchor="w", justify="left", wraplength=980)
        self.lbl_scan.pack(fill="x")

        # 비서 지시
        cmd_card, cmd_in = self._card(self.root)
        cmd_card.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        row2 = tk.Frame(cmd_in, bg=CARD)
        row2.pack(fill="x")
        tk.Label(row2, text="2. 비서가 보낸 정리 지시", bg=CARD, fg=INK,
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 11, "bold")).pack(side="left")
        self.btn_refresh_cmd = tk.Button(row2, text="지시 새로고침", command=self.on_refresh_command,
                                         bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=5)
        self.btn_refresh_cmd.pack(side="right")
        self.lbl_cmd_meta = tk.Label(row2, text="", bg=CARD, fg=MUTED)
        self.lbl_cmd_meta.pack(side="right", padx=(0, 10))

        self.txt_summary = tk.Text(cmd_in, height=4, wrap="word", bd=0, relief="flat",
                                   bg="#fbfcfd", fg=INK, padx=8, pady=6,
                                   font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 10))
        self.txt_summary.pack(fill="x", pady=(8, 8))
        self.txt_summary.configure(state="disabled")

        list_wrap = tk.Frame(cmd_in, bg=CARD)
        list_wrap.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(list_wrap, bg=CARD, highlightthickness=0, bd=0)
        scroll = tk.Scrollbar(list_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.items_frame = tk.Frame(self.canvas, bg=CARD)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.items_frame, anchor="nw")
        self.items_frame.bind("<Configure>", self._on_items_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._on_wheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

        # 실행
        act_card, act_in = self._card(self.root)
        act_card.pack(fill="x", padx=16, pady=(0, 14))
        row3 = tk.Frame(act_in, bg=CARD)
        row3.pack(fill="x")
        tk.Label(row3, text="3. 확인 후 삭제", bg=CARD, fg=INK,
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 11, "bold")).pack(side="left")
        self.btn_delete = tk.Button(row3, text="선택 항목 휴지통으로 삭제", command=self.on_delete,
                                    bg=WARN, fg="white", relief="flat", bd=0, padx=16, pady=7,
                                    font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 10, "bold"))
        self.btn_delete.pack(side="right")
        self.btn_update = tk.Button(row3, text="업데이트 확인", command=self.on_check_update,
                                    bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=6)
        self.btn_update.pack(side="right", padx=(0, 8))
        self.lbl_selection = tk.Label(act_in, text="선택된 항목이 없습니다.", bg=CARD, fg=MUTED,
                                      anchor="w", justify="left", wraplength=980)
        self.lbl_selection.pack(fill="x", pady=(8, 0))
        self.lbl_status = tk.Label(self.root, text="준비되었습니다.", bg=BG, fg=MUTED, anchor="w",
                                   justify="left", wraplength=1020)
        self.lbl_status.pack(fill="x", padx=18, pady=(0, 8))

    def _on_items_configure(self, event=None):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except Exception:
            pass

    def _on_canvas_configure(self, event=None):
        try:
            self.canvas.itemconfigure(self.canvas_window, width=event.width)
        except Exception:
            pass

    def _on_wheel(self, event):
        try:
            delta = int(-1 * (event.delta / 120)) if IS_WINDOWS else int(-1 * event.delta)
            self.canvas.yview_scroll(delta, "units")
        except Exception:
            pass

    # -- 상태 표시 --------------------------------------------------------
    def set_status(self, text, color=MUTED):
        try:
            self.lbl_status.configure(text=text, fg=color)
        except Exception:
            pass

    def set_busy(self, busy, message=None):
        self.busy = busy
        state = "disabled" if busy else "normal"
        for btn in (getattr(self, "btn_scan", None), getattr(self, "btn_delete", None),
                    getattr(self, "btn_update", None), getattr(self, "btn_refresh_cmd", None),
                    getattr(self, "btn_pick", None), getattr(self, "btn_find", None)):
            try:
                if btn is not None:
                    btn.configure(state=state)
            except Exception:
                pass
        if busy:
            try:
                self.progress.start(12)
            except Exception:
                pass
        else:
            try:
                self.progress.stop()
            except Exception:
                pass
        if message:
            self.set_status(message)

    # -- 시작 처리 --------------------------------------------------------
    def _startup(self):
        self.refresh_share()
        self.on_refresh_command(quiet=True)
        self._refresh_last_report()
        if "--no-update" not in sys.argv:
            threading.Thread(target=self._auto_update, daemon=True).start()
        threading.Thread(target=self._env_check, daemon=True).start()
        self._poll_command()

    def _env_check(self):
        try:
            info = check_environment()
        except Exception:
            return
        if IS_WINDOWS and not info.get("recycle_api"):
            message = info.get("recycle_message") or "알 수 없는 이유"
            log_line("휴지통 기능 확인 실패: %s" % message)
            self._ui(self.set_status,
                     "주의 — 이 PC에서 휴지통 기능을 확인하지 못했습니다. "
                     "[진단 보고서 보내기]는 그대로 되고, 삭제만 안 될 수 있습니다. (%s)" % message,
                     WARN)
        elif IS_WINDOWS and not info.get("tkinter"):
            self._ui(self.set_status, "화면 도구(tkinter)가 없습니다. 파이썬을 다시 설치해 주세요.", WARN)

    def _auto_update(self):
        info = check_update()
        if info.get("newer") and not update_guard_recent(info.get("remote_version")):
            remote = info.get("remote_version")
            update_guard_mark(remote)
            self._ui(self.set_status, "새 버전 %s 를 내려받는 중…" % remote)
            result = apply_update(download_url=info.get("download_url"),
                                  expected_version=remote, restart=True)
            if result.get("status") == "updated":
                log_line("자동 업데이트 성공: %s" % result.get("new_version"))
                if result.get("restarted"):
                    self._ui(self._quit_for_restart)
                    return
            else:
                log_line("자동 업데이트 실패: %s" % result.get("message"))
                self._ui(self.lbl_update.configure,
                         {"text": "업데이트 실패: %s" % result.get("message", "")[:60], "fg": WARN})
        elif info.get("status") == "ok":
            self._ui(self.lbl_update.configure,
                     {"text": "최신 버전입니다 (v%s)" % info.get("remote_version"), "fg": OK})

    def _quit_for_restart(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def _ui(self, func, *args, **kwargs):
        """다른 스레드에서 화면을 건드릴 때 쓰는 도우미."""
        try:
            self.root.after(0, lambda: func(*args, **kwargs))
        except Exception:
            pass

    # -- 공유함 ----------------------------------------------------------
    def refresh_share(self):
        share = find_share_dir()
        self.share_dir = share
        if share:
            channel = channel_dir(share)
            text = share
            if channel:
                text = share + "  (지시함: PC관리)"
            try:
                self.lbl_share.configure(text=text, fg=INK)
            except Exception:
                pass
            save_config({"share_dir": share})
        else:
            try:
                self.lbl_share.configure(
                    text="찾지 못했습니다. 구글 드라이브 프로그램이 켜져 있는지 확인한 뒤 [다시 찾기]를 누르거나 "
                         "[폴더 직접 선택]으로 천문사_피클_공유함 폴더를 골라 주세요.",
                    fg=WARN)
            except Exception:
                pass
        return share

    def on_pick_share(self):
        try:
            folder = self.filedialog.askdirectory(title="천문사_피클_공유함 폴더를 선택하세요")
        except Exception:
            folder = ""
        if not folder:
            return
        normalized = folder.replace("/", "\\").rstrip("\\")
        if ntpath.basename(normalized).lower() != SHARE_FOLDER_NAME.lower():
            self.set_status("폴더 이름이 천문사_피클_공유함 이 아닙니다. 그 폴더를 골라 주세요.", WARN)
            return
        self.share_dir = normalized
        save_config({"share_dir": normalized})
        self.refresh_share()
        self.on_refresh_command(quiet=True)
        self.set_status("공유함 폴더를 기억했습니다: %s" % normalized, OK)

    def on_open_share(self):
        share = self.share_dir or find_share_dir()
        if not share:
            self.set_status("공유함 폴더를 먼저 찾아 주세요.", WARN)
            return
        open_in_explorer(share)

    def on_open_web(self):
        try:
            import webbrowser
            webbrowser.open(SHARE_WEB_URL)
        except Exception:
            self.set_status("웹 브라우저를 열지 못했습니다. 주소: " + SHARE_WEB_URL, WARN)

    def _refresh_last_report(self):
        if not self.share_dir:
            return
        folder = channel_dir(self.share_dir, create=False)
        if not folder:
            return
        path = os.path.join(folder, REPORT_FILE)
        try:
            if os.path.exists(path):
                mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                self.lbl_last_report.configure(
                    text="마지막 진단 보고서: " + mtime.strftime("%m-%d %H:%M"))
        except Exception:
            pass

    # -- 진단 ------------------------------------------------------------
    def on_scan(self):
        if self.busy:
            return
        share = self.share_dir or find_share_dir()
        if not share:
            self.messagebox.showwarning(
                "공유함을 찾지 못했습니다",
                "구글 드라이브(내 드라이브\\천문사_피클_공유함) 폴더를 찾지 못했습니다.\n"
                "구글 드라이브 프로그램이 실행 중인지 확인한 뒤 [다시 찾기]를 누르거나,\n"
                "[폴더 직접 선택]으로 폴더를 골라 주세요.")
            return
        self.share_dir = share
        if self.messagebox.askokcancel(
                "진단 보고서 만들기",
                "이 PC의 디스크·큰 폴더·큰 오래된 파일·실행 프로그램·시작 프로그램·최근 7일 오류 기록을\n"
                "정리해 공유함의 PC관리 폴더에 올립니다.\n\n"
                "1~3분쯤 걸릴 수 있고, 그동안 창을 닫지 마세요. 시작할까요?"):
            self.set_busy(True, "진단 중입니다…")
            threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        try:
            report = build_report(self.share_dir, self.program_dir,
                                  progress=lambda text: self._ui(self._set_scan_label, text))
            path = write_report_file(report, self.share_dir)
            self._ui(self._scan_done, path, report)
        except Exception as exc:
            log_line("진단 실패: %s\n%s" % (exc, traceback.format_exc()))
            self._ui(self._scan_failed, str(exc))
        finally:
            self._ui(self.set_busy, False)

    def _set_scan_label(self, text):
        try:
            self.lbl_scan.configure(text=text, fg=MUTED)
        except Exception:
            pass

    def _scan_done(self, path, report):
        disks = report.get("disks") or []
        disk_text = ""
        for d in disks[:3]:
            disk_text += " %s %s 사용(%s 남음)" % (d.get("root", ""), d.get("percent_used", "?"),
                                                  d.get("free_human", "?"))
        self._refresh_last_report()
        self.set_status("진단 보고서를 공유함에 올렸습니다: %s\n이제 비서에게 \"진단 보고서 확인해 봐\"라고 말씀해 주세요."
                        % path, OK)
        try:
            self.lbl_scan.configure(text="마지막 진단: %s ·%s" % (
                datetime.datetime.now().strftime("%m-%d %H:%M"), disk_text), fg=MUTED)
        except Exception:
            pass

    def _scan_failed(self, message):
        self.set_status("진단에 실패했습니다: %s" % message, WARN)
        self.messagebox.showerror("진단 실패", message)

    # -- 비서 지시 -------------------------------------------------------
    def on_refresh_command(self, quiet=False):
        share = self.share_dir or find_share_dir()
        if not share:
            if not quiet:
                self.set_status("공유함을 찾지 못해 지시를 읽을 수 없습니다.", WARN)
            return
        try:
            command, path = load_command(share, self.program_dir)
        except Exception as exc:
            self.set_status("지시 파일을 읽지 못했습니다: %s" % exc, WARN)
            return
        self.command_path = path
        if command is None:
            self.command = None
            self._render_empty()
            if not quiet:
                self.set_status("아직 비서가 보낸 정리 지시가 없습니다. [진단 보고서 보내기]를 먼저 눌러 주세요.")
            return
        self.command = command
        try:
            self.command_mtime = os.path.getmtime(path) if path else 0.0
        except OSError:
            self.command_mtime = 0.0
        self._render_command(command)
        if not quiet:
            count = len(command.get("items") or [])
            self.set_status("비서의 지시를 읽었습니다. 항목 %d개. 확인할 것만 체크한 뒤 [선택 항목 휴지통으로 삭제]를 눌러 주세요."
                            % count)

    def _render_empty(self):
        try:
            self.txt_summary.configure(state="normal")
            self.txt_summary.delete("1.0", "end")
            self.txt_summary.insert("1.0",
                                    "아직 비서가 보낸 정리 지시가 없습니다.\n"
                                    "위의 [진단 보고서 보내기]를 눌러 이 PC 상태를 먼저 보내 주세요. "
                                    "제가 보고서를 보고 정리할 만한 항목을 골라 여기에 올려 드립니다.")
            self.txt_summary.configure(state="disabled")
            self.lbl_cmd_meta.configure(text="")
        except Exception:
            pass
        for row in self.rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.rows = []
        self.lbl_selection.configure(text="선택된 항목이 없습니다.", fg=MUTED)

    def _render_command(self, command):
        summary = command.get("diagnosis_summary") or "비서가 보낸 요약이 없습니다."
        try:
            self.txt_summary.configure(state="normal")
            self.txt_summary.delete("1.0", "end")
            self.txt_summary.insert("1.0", summary)
            self.txt_summary.configure(state="disabled")
            meta = []
            if command.get("issued_at"):
                meta.append("보낸 시각 " + str(command.get("issued_at"))[:16].replace("T", " "))
            if command.get("command_id"):
                meta.append("지시 " + str(command.get("command_id")))
            self.lbl_cmd_meta.configure(text=" · ".join(meta))
        except Exception:
            pass

        for row in self.rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.rows = []

        items = command.get("items") or []
        if not items:
            label = self.tk.Label(self.items_frame,
                                  text="이번 지시에는 정리할 항목이 없습니다.",
                                  bg=CARD, fg=MUTED, anchor="w", justify="left")
            label.pack(fill="x", pady=6)
            self.rows.append({"frame": label, "var": None, "item": None})
            self._update_selection_summary()
            return

        shown = items[:DISPLAY_MAX_ITEMS]
        for item in shown:
            self._add_row(item)
        if len(items) > len(shown):
            more = self.tk.Label(self.items_frame,
                                 text="…그 밖에 %d개 항목은 표시하지 않았습니다." % (len(items) - len(shown)),
                                 bg=CARD, fg=MUTED, anchor="w")
            more.pack(fill="x", pady=(4, 0))
            self.rows.append({"frame": more, "var": None, "item": None})
        self._update_selection_summary()

    def _add_row(self, item):
        tk = self.tk
        frame = tk.Frame(self.items_frame, bg=CARD)
        frame.pack(fill="x", pady=2)
        var = tk.IntVar(value=1 if item.get("default_checked") else 0)
        deletable = bool(item.get("deletable"))
        check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                               state=("normal" if deletable else "disabled"),
                               command=self._update_selection_summary)
        check.pack(side="left", anchor="n", pady=(2, 0))
        body = tk.Frame(frame, bg=CARD)
        body.pack(side="left", fill="x", expand=True)
        head = tk.Frame(body, bg=CARD)
        head.pack(fill="x")
        badge = "[안전]" if item.get("safety") == "safe" else "[확인 필요]"
        color = OK if item.get("safety") == "safe" else "#8a5a00"
        tk.Label(head, text="%s  %s" % (item.get("size_human") or "-", badge),
                 bg=CARD, fg=color, font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 9, "bold")
                 ).pack(side="left")
        tk.Label(head, text="  #%s" % item.get("id"), bg=CARD, fg=MUTED,
                 font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 9)).pack(side="left")
        path_label = tk.Label(body, text=item.get("path") or "(경로 없음)", bg=CARD, fg=INK,
                              anchor="w", justify="left", wraplength=850,
                              font=("Consolas" if IS_WINDOWS else "Courier", 9))
        path_label.pack(fill="x")
        reason = item.get("reason") or ""
        if not deletable:
            reason = "삭제 불가 — " + (item.get("blocked_reason") or "안전장치에 걸렸습니다.")
        if reason:
            tk.Label(body, text=reason, bg=CARD, fg=(WARN if not deletable else MUTED),
                     anchor="w", justify="left", wraplength=850,
                     font=("Malgun Gothic" if IS_WINDOWS else "Helvetica", 9)).pack(fill="x")
        self.rows.append({"frame": frame, "var": var, "item": item, "check": check})

    def _selected_items(self):
        out = []
        for row in self.rows:
            var = row.get("var")
            item = row.get("item")
            if var is None or item is None:
                continue
            try:
                if int(var.get()) == 1:
                    out.append(item)
            except Exception:
                continue
        return out

    def _update_selection_summary(self):
        try:
            selected = self._selected_items()
            if not selected:
                self.lbl_selection.configure(text="선택된 항목이 없습니다.", fg=MUTED)
                return
            total = sum(int(i.get("size_bytes") or 0) for i in selected)
            blocked = [i for i in selected if not i.get("deletable")]
            text = "선택 %d개 · 합계 %s (휴지통으로 옮깁니다. 영구 삭제가 아닙니다.)" % (
                len(selected), human_bytes(total))
            if blocked:
                text += "  ※ 삭제 불가 항목 %d개는 실행에서 빠집니다." % len(blocked)
            self.lbl_selection.configure(text=text, fg=INK)
        except Exception:
            pass

    # -- 삭제 ------------------------------------------------------------
    def on_delete(self):
        if self.busy:
            return
        share = self.share_dir or find_share_dir()
        if not share:
            self.messagebox.showwarning("공유함 없음", "공유함 폴더를 먼저 찾아 주세요.")
            return
        selected = [i for i in self._selected_items() if i.get("deletable")]
        if not selected:
            self.messagebox.showinfo("선택 없음", "삭제할 항목을 먼저 체크해 주세요.")
            return
        total = sum(int(i.get("size_bytes") or 0) for i in selected)
        if not self.messagebox.askyesno(
                "휴지통으로 옮길까요?",
                "선택한 %d개 항목(합계 %s)을 Windows 휴지통으로 옮깁니다.\n\n"
                "· 영구 삭제가 아니므로 휴지통에서 되살릴 수 있습니다.\n"
                "· 옮긴 결과는 공유함에 기록되어 비서도 확인합니다.\n\n"
                "진행할까요?" % (len(selected), human_bytes(total))):
            return
        self.set_busy(True, "휴지통으로 옮기는 중입니다…")
        threading.Thread(target=self._delete_worker, args=(selected, share), daemon=True).start()

    def _delete_worker(self, selected, share):
        try:
            result = execute_deletions(selected, share, self.program_dir)
            path = write_result_file(result, share, self.command)
            self._ui(self._delete_done, result, path)
        except Exception as exc:
            log_line("삭제 실패: %s\n%s" % (exc, traceback.format_exc()))
            self._ui(self._delete_failed, str(exc))
        finally:
            self._ui(self.set_busy, False)

    def _delete_done(self, result, path):
        ok = result.get("succeeded_count", 0)
        fail = result.get("failed_count", 0)
        skipped = result.get("skipped_count", 0)
        self.set_status("휴지통으로 %d개 옮김(%s). 실패 %d개, 건너뜀 %d개. 결과를 공유함에 기록했습니다."
                        % (ok, result.get("total_freed_human", "-"), fail, skipped),
                        OK if not fail else WARN)
        # 지운 항목은 목록에서 뺀다
        done_ids = set()
        for r in result.get("results") or []:
            if r.get("status") == "deleted":
                done_ids.add(str(r.get("id")))
        if done_ids and self.command:
            remaining = [i for i in (self.command.get("items") or []) if str(i.get("id")) not in done_ids]
            self.command["items"] = remaining
            self._render_command(self.command)
        if fail:
            messages = [r for r in (result.get("results") or []) if r.get("status") == "failed"][:5]
            detail = "\n".join("%s — %s" % (r.get("path"), r.get("message")) for r in messages)
            self.messagebox.showwarning("일부만 옮겼습니다",
                                        "휴지통으로 못 옮긴 항목이 %d개 있습니다.\n\n%s" % (fail, detail))

    def _delete_failed(self, message):
        self.set_status("삭제 중 문제가 생겼습니다: %s" % message, WARN)
        self.messagebox.showerror("삭제 실패", message)

    # -- 업데이트 --------------------------------------------------------
    def on_check_update(self):
        if self.busy:
            return
        def worker():
            info = check_update()
            self._ui(self._update_checked, info)
        threading.Thread(target=worker, daemon=True).start()

    def _update_checked(self, info):
        if info.get("status") != "ok":
            self.lbl_update.configure(text="업데이트 확인 실패", fg=MUTED)
            self.messagebox.showwarning("업데이트 확인",
                                        info.get("error") or "업데이트를 확인하지 못했습니다.")
            return
        if not info.get("newer"):
            self.lbl_update.configure(text="최신 버전입니다 (v%s)" % info.get("remote_version"), fg=OK)
            self.messagebox.showinfo("업데이트 확인",
                                     "이미 최신 버전입니다.\n현재 v%s / 최신 v%s"
                                     % (PROGRAM_VERSION, info.get("remote_version")))
            return
        notes = info.get("notes") or ""
        if not self.messagebox.askyesno(
                "새 버전이 있습니다",
                "새 버전 v%s 가 있습니다. (현재 v%s)\n%s\n\n"
                "지금 내려받아 바꿀까요? 기존 파일은 pc_manager.py.bak 로 백업됩니다."
                % (info.get("remote_version"), PROGRAM_VERSION, ("\n" + notes) if notes else "")):
            return
        self.set_busy(True, "새 버전을 내려받는 중입니다…")
        def worker():
            result = apply_update(download_url=info.get("download_url"),
                                  expected_version=info.get("remote_version"), restart=True)
            self._ui(self._update_applied, result)
        threading.Thread(target=worker, daemon=True).start()

    def _update_applied(self, result):
        self.set_busy(False)
        if result.get("status") == "updated":
            self.messagebox.showinfo("업데이트 완료",
                                     "새 버전 %s 로 바뀌었습니다.\n프로그램을 다시 시작합니다."
                                     % result.get("new_version"))
            self._quit_for_restart()
        else:
            self.messagebox.showerror("업데이트 실패", result.get("message") or "알 수 없는 오류")

    # -- 주기 확인 -------------------------------------------------------
    def _poll_command(self):
        try:
            if self.command_path and os.path.exists(self.command_path):
                mtime = os.path.getmtime(self.command_path)
                if mtime > (self.command_mtime or 0) + 0.5:
                    self.on_refresh_command(quiet=True)
                    self.set_status("비서가 새 정리 지시를 올렸습니다. 목록을 확인해 주세요.", ACCENT)
        except Exception:
            pass
        try:
            self.root.after(60000, self._poll_command)
        except Exception:
            pass

    def on_close(self):
        try:
            self.root.destroy()
        except Exception:
            pass


def run_gui(share_dir=None):
    tk, ttk, messagebox, filedialog = load_tk()
    if tk is None:
        print("[안내] 이 파이썬에는 tkinter(화면 도구)가 없습니다. 파이썬을 다시 설치하면서 "
              "'tcl/tk and IDLE' 항목을 체크해 주세요.")
        return 3
    root = tk.Tk()
    app = PCManagerApp(tk, ttk, messagebox, filedialog, root, share_dir=share_dir)
    if "--no-hide-console" not in sys.argv:
        root.after(1200, hide_console_window)
    root.mainloop()
    return 0


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------

def out_str(items):
    return ", ".join(str(x) for x in items)


def cli_scan(share_dir=None, out_path=None, echo=print):
    share = share_dir or find_share_dir()
    if not share and not out_path:
        echo("공유함 폴더를 찾지 못했습니다. --share 로 지정하거나 --out 으로 저장 위치를 주세요.")
        return 2
    report = build_report(share, os.path.dirname(os.path.abspath(__file__)),
                          progress=lambda text: echo("  " + text))
    if out_path:
        write_json_atomic(out_path, report)
        echo("진단 보고서: %s" % out_path)
    else:
        echo("진단 보고서: %s" % write_report_file(report, share))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description="%s v%s" % (PROGRAM_NAME, PROGRAM_VERSION))
    parser.add_argument("--version", action="store_true", help="버전만 출력하고 끝냅니다.")
    parser.add_argument("--selftest", action="store_true", help="자체 점검을 실행합니다.")
    parser.add_argument("--scan", action="store_true", help="화면 없이 진단 보고서만 만듭니다.")
    parser.add_argument("--out", default="", help="--scan 결과를 저장할 파일 경로")
    parser.add_argument("--share", default="", help="공유함 폴더 경로를 직접 지정")
    parser.add_argument("--check-update", action="store_true", help="새 버전이 있는지 확인만 합니다.")
    parser.add_argument("--apply-update", action="store_true", help="새 버전을 내려받아 교체합니다.")
    parser.add_argument("--no-update", action="store_true", help="시작할 때 자동 업데이트를 하지 않습니다.")
    parser.add_argument("--no-hide-console", action="store_true", help="검은 콘솔 창을 숨기지 않습니다.")
    parser.add_argument("--dry-run-delete", default="", help="지시 파일로 삭제를 시험 실행합니다(실제 삭제 없음).")
    args = parser.parse_args(argv)

    if args.version:
        print("%s %s" % (PROGRAM_NAME, PROGRAM_VERSION))
        return 0
    if args.selftest:
        ok, _checks = self_test()
        return 0 if ok else 1
    if args.check_update:
        info = check_update()
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if info.get("status") == "ok" else 1
    if args.apply_update:
        info = check_update()
        if not info.get("newer"):
            print("이미 최신입니다. (%s)" % info.get("remote_version"))
            return 0
        result = apply_update(download_url=info.get("download_url"),
                              expected_version=info.get("remote_version"), restart=False)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("status") == "updated" else 1
    if args.scan:
        return cli_scan(args.share or None, args.out or None)
    if args.dry_run_delete:
        share = args.share or find_share_dir()
        command, path = load_command(share, os.path.dirname(os.path.abspath(__file__)))
        if command is None:
            print("지시 파일이 없습니다: %s" % path)
            return 2
        result = execute_deletions(command.get("items") or [], share,
                                   os.path.dirname(os.path.abspath(__file__)), dry_run=True)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    log_line("%s v%s 시작" % (PROGRAM_NAME, PROGRAM_VERSION))
    try:
        return run_gui(args.share or None)
    except Exception as exc:
        log_line("치명 오류: %s\n%s" % (exc, traceback.format_exc()))
        try:
            import ctypes
            if IS_WINDOWS:
                ctypes.windll.user32.MessageBoxW(
                    None, "%s\n\n자세한 내용: %s" % (exc, log_path()),
                    "%s 오류" % PROGRAM_NAME, 0x10)
        except Exception:
            pass
        raise


if __name__ == "__main__":
    sys.exit(main())
