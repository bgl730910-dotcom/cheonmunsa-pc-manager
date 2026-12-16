#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""천문사 PC 관리 — 피클(비서)과 이 PC가 구글 드라이브 공유함으로 연결되는 관리 프로그램.

기능
  1) 진단 보고서(pc_report.json)를 공유함\\PC관리 폴더에 올린다.
  2) 비서가 올린 정리 지시(pc_command.json)를 읽어 체크박스 목록으로 보여 준다.
  3) 사용자가 [선택 항목 휴지통으로 삭제]를 누르면 Windows 휴지통으로 옮기고
     결과(pc_action_result.json)를 남긴다.
  4) GitHub의 version.json 을 확인해 새 버전이 있으면 스스로 업데이트한다.

  [v1.0.2에서 더한 기능] ② 찌꺼기 청소·응급 복구 탭 — 임시 파일·브라우저 캐시를 재어 보여 주고
  한 번에 안전하게 비우며(사용 중인 파일은 건너뛰고 최근 1시간 안에 쓴 파일은 손대지 않는다),
  인터넷 DNS 초기화·탐색기 재시작·시스템 파일 검사(sfc /scannow)를 실행한다.
  ③ 시작프로그램·프로세스·설치 앱 탭 — 시작 프로그램을 끄고 다시 켜며(레지스트리는 백업 키로,
  바로가기는 보관 폴더로 옮겨 둔다), 메모리·CPU 많이 쓰는 프로세스를 실시간으로 보여 주고
  고른 것만 안전하게 끝내며(Windows 핵심 프로세스는 코드에서 절대 막는다), 설치된 프로그램 목록과
  제조사 제거 창·'앱 및 기능' 열기를 제공한다.
  그 밖에 처방전(pc_command.json)에 actions(clean_temp·disable_startup·enable_startup·
  kill_process·flush_dns)를 담아 한 번에 적용할 수 있고, 디스크 여유 공간(20GB·10% 미만)과
  반복되는 윈도우 오류를 창 위쪽 경고 배너와 진단 보고서(alerts·health)로 알린다.

  [v1.0.3에서 더한 기능] ② 탭을 하위 칸으로 나누어
   · 개발·AI 찌꺼기 — Ollama 모델·허깅페이스·pip/npm·Gradle·안드로이드 캐시와 프로젝트 안의
     node_modules·build·dist·__pycache__·오래된 .venv 를 용량·마지막 사용일·안전도(안전/주의/삭제 금지)와
     함께 보여 주고 체크한 것만 휴지통으로 옮긴다. 소스 코드와 .git 은 목록에도 삭제 대상에도 넣지 않는다.
   · 중복·옛날 설치파일 — 다운로드·바탕 화면·문서에서 크기와 SHA256 이 실제로 같은 사본만 중복으로
     묶고, 30일 넘은 .exe .msi .apk .zip .7z 를 찾아 용량순으로 보여 준다(시스템 폴더는 훑지도 않는다).
   · RAM 쾌적화 — 지금 RAM 사용률과 남은 메모리를 보여 주고, [지금 쾌적화]로 브라우저 캐시를 비우고
     프로세스 워킹셋(psapi.EmptyWorkingSet)을 정리한 뒤 전후 메모리를 그대로 보여 준다. 프로그램 종료는
     사용자가 고른 것만 하고 핵심 프로세스 25+종은 그대로 막는다.
  진단 보고서에 dev_ai_leftovers · duplicate_and_installers · memory 가 추가되고, 처방전에
  clean_dev_cache · clean_duplicates · ram_boost 가 늘었다(기존 필드·형식 그대로).

  [v1.0.4에서 고친 것] ① 탭 '3. 확인 후 실행' 카드([선택한 처방 실행] 버튼)가 화면에서 사라지던 문제.
  화면 배율(DPI)이 큰 노트북에서는 위쪽 목록 카드가 남은 높이를 다 가져가, 마지막에 붙인 이 카드가
  0px 로 잘렸다. 이제 바닥에 붙을 카드(3번 카드·② 탭의 응급 복구 카드·각 칸의 체크박스와 안내 줄·
  창 맨 아래 상태 줄)를 남는 높이를 가져가는 칸보다 '먼저' 붙여, 창이 작아도 절대 사라지지 않는다.

  [v1.0.5에서 고친 것] 비서가 보낸 처방전(pc_command.json)의 '시작 프로그램 끄기'가 전부 실패하던 문제 두 가지.
  ① 레지스트리 끄기 — 끈 항목을 보관하는 백업 키 주소에 `HKCU\\` 가 빠져 있어, 있는 항목도
  '레지스트리 위치가 올바르지 않습니다'로 하나도 끄지 못했다. 이제 `HKCU\\Software\\CheonmunsaPCManager\\DisabledRun`
  으로 바로잡아 끄기·다시 켜기가 모두 된다(기존 ③ 탭에서 끈 항목도 그대로 되살아난다).
  ② 시작프로그램 폴더 끄기 — 처방전의 폴더 항목(kind: folder, location: C:\\Users\\...\\Startup)을
  레지스트리 항목으로 잘못 알아보아 '알 수 없는 시작프로그램 위치입니다'로 막혔다. 이제 kind 와 경로를
  함께 보고 폴더 항목으로 제대로 처리하며, 보관 목록에도 '사용자 시작프로그램' 같은 이름으로 남는다.

외부 라이브러리 없음(Python 3.8+ 표준 라이브러리만 사용). Windows 10/11 기준.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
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
PROGRAM_VERSION = "1.0.5"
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

# v1.0.2 — 창 위쪽 경고 배너의 기준
DISK_FREE_MIN_BYTES = 20 * 1024 ** 3      # 20GB 미만이면 경고
DISK_FREE_MIN_PERCENT = 10.0              # 10% 미만이면 경고
DISK_WATCH_BYTES = 30 * 1024 ** 3         # 30GB 미만이면 미리 알림
EVENT_ERROR_WARN_TOTAL = 50               # 최근 7일 오류·심각 50건 이상
EVENT_REPEAT_WARN_COUNT = 10              # 같은 오류가 10번 이상 반복

# v1.0.2 — 임시 파일·캐시 청소
TEMP_MIN_AGE_SECONDS = 3600               # 1시간 안에 손댄 파일은 건너뛴다
TEMP_MAX_ITEMS_PER_FOLDER = 300           # 한 폴더에서 한 번에 옮길 최대 개수
TEMP_MEASURE_SECONDS = 25.0

# v1.0.3 — 개발·AI 찌꺼지 찾기
DEV_MAX_ITEMS = 80                        # 화면·보고서에 올릴 최대 개수
DEV_WALK_DEPTH = 4                        # 프로젝트 안을 내려가 보는 깊이
DEV_WALK_BUDGET_SECONDS = 40.0            # 캐시 폴더 찾기에 쓰는 시간
DEV_MEASURE_SECONDS = 8.0                 # 폴더 하나의 용량을 재는 시간 한계
DEV_MEASURE_BUDGET_SECONDS = 45.0         # 전체 재기 시간 한계(넘으면 목록을 끊는다)
DEV_OLD_VENV_DAYS = 30                    # 오래 쓰지 않은 가상환경만 '주의' 목록에 올린다
DEV_REPORT_MIN_BYTES = 10 * 1024 ** 2     # 보고서에는 10MB 이상만
DEV_REPORT_TOP = 25

# v1.0.3 — 중복 파일·옛날 설치파일
DUP_MIN_BYTES = 1024 ** 2                 # 1MB 미만은 해시를 계산하지 않는다
DUP_MAX_FILES = 60000                     # 한 번에 훑을 파일 수 한계
DUP_BUDGET_SECONDS = 60.0                 # 훑는 시간 한계
DUP_HASH_CHUNK = 1024 ** 2
DUP_VERIFY_BUDGET_SECONDS = 30.0
OLD_INSTALLER_DAYS = 30                   # 30일 넘게 쓰지 않은 설치·압축 파일
OLD_INSTALLER_EXTS = (".exe", ".msi", ".apk", ".zip", ".7z")

# v1.0.3 — RAM 쾌적화
RAM_CANDIDATE_MIN_MB = 80.0               # 유휴 프로그램 후보로 올릴 최소 메모리
RAM_CANDIDATE_LIMIT = 12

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


RECYCLE_CHUNK = 100            # PowerShell 한 번에 넘기는 항목 수(명령줄 길이 제한 대비)
RECYCLE_SCRIPT_LIMIT = 9000    # 이보다 길면 -EncodedCommand 대신 .ps1 파일로 실행


def build_recycle_script(entries):
    """휴지통 이동 지시를 '반복문 없는 나열문'으로 만든다(반복문·JSON 없이).

    아이템마다 `try { ...; Write-Output 'ok:<id>' } catch { Write-Output ('err:<id> ' + 메시지) }`
    한 줄씩만 쓰므로 PowerShell 문법 오류 위험이 가장 적다.
    """
    lines = ["$ErrorActionPreference = 'Continue'",
             "try { Add-Type -AssemblyName Microsoft.VisualBasic | Out-Null; "
             "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }"]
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


# ---------------------------------------------------------------------------
# 레지스트리 (시작 프로그램 · 설치된 앱)
#
# 레지스트리 접근은 모두 REGISTRY 하나를 거친다. 시험에서는 이 객체를 사전(dict)
# 기반 대역으로 바꿔 끼워, 윈도우가 없는 곳에서도 판단 논리를 그대로 시험한다.
# ---------------------------------------------------------------------------

HIVE_NAMES = {
    "HKCU": "HKEY_CURRENT_USER",
    "HKLM": "HKEY_LOCAL_MACHINE",
    "HKCR": "HKEY_CLASSES_ROOT",
    "HKU": "HKEY_USERS",
}


class RegistryBackend(object):
    """레지스트리 읽기/쓰기 도우미. 윈도우가 아니면 available=False 로 조용히 비켜 준다."""

    def __init__(self, available=None):
        self.available = IS_WINDOWS if available is None else bool(available)
        self._winreg = None

    def _mod(self):
        if self._winreg is None:
            import winreg
            self._winreg = winreg
        return self._winreg

    def _split(self, location):
        text = str(location or "")
        head, _sep, rest = text.partition("\\")
        hive = HIVE_NAMES.get(head.strip().upper())
        if not hive or not rest:
            raise ValueError("레지스트리 위치가 올바르지 않습니다: %s" % location)
        return getattr(self._mod(), hive), rest

    def list_values(self, location):
        """[(이름, 값, 종류)] — 없거나 읽을 수 없으면 빈 목록."""
        if not self.available:
            return []
        try:
            root, sub = self._split(location)
            mod = self._mod()
            out = []
            with mod.OpenKey(root, sub) as key:
                index = 0
                while True:
                    try:
                        name, value, kind = mod.EnumValue(key, index)
                    except OSError:
                        break
                    index += 1
                    out.append((str(name), value, int(kind)))
                    if index > 3000:
                        break
            return out
        except Exception:
            return []

    def list_subkeys(self, location):
        if not self.available:
            return []
        try:
            root, sub = self._split(location)
            mod = self._mod()
            out = []
            with mod.OpenKey(root, sub) as key:
                index = 0
                while True:
                    try:
                        name = mod.EnumKey(key, index)
                    except OSError:
                        break
                    index += 1
                    out.append(str(name))
                    if index > 6000:
                        break
            return out
        except Exception:
            return []

    def set_value(self, location, name, value, kind=1):
        """REG_SZ(1) 기본. 돌려주는 값: (성공여부, 오류메시지)"""
        if not self.available:
            return False, "이 PC에서는 레지스트리를 쓸 수 없습니다."
        try:
            root, sub = self._split(location)
            mod = self._mod()
            key = mod.CreateKeyEx(root, sub, 0, mod.KEY_SET_VALUE | mod.KEY_QUERY_VALUE)
            try:
                mod.SetValueEx(key, str(name), 0, int(kind), str(value))
            finally:
                try:
                    key.Close()
                except Exception:
                    pass
            return True, ""
        except Exception as exc:
            return False, str(exc)

    def delete_value(self, location, name):
        if not self.available:
            return False, "이 PC에서는 레지스트리를 쓸 수 없습니다."
        try:
            root, sub = self._split(location)
            mod = self._mod()
            with mod.OpenKey(root, sub, 0, mod.KEY_SET_VALUE) as key:
                mod.DeleteValue(key, str(name))
            return True, ""
        except FileNotFoundError:
            return False, "이미 없는 항목입니다."
        except Exception as exc:
            return False, str(exc)


REGISTRY = RegistryBackend()


# ---------------------------------------------------------------------------
# 경로 잇기 (윈도우 경로 / POSIX 경로 모두)
# ---------------------------------------------------------------------------

def path_norm(path):
    """윈도우 모양 경로는 ntpath, 그 밖은 os.path 로 다듬는다."""
    text = str(path or "")
    if not text:
        return ""
    if IS_WINDOWS or ntpath.splitdrive(text)[0] or "\\" in text:
        return ntpath.normpath(text)
    return os.path.normpath(text)


def join_path(base, *parts):
    text = str(base or "")
    if IS_WINDOWS or ntpath.splitdrive(text)[0] or "\\" in text:
        return ntpath.join(text, *parts)
    return os.path.join(text, *parts)


# ---------------------------------------------------------------------------
# 시작 프로그램 (읽기 · 끄기 · 다시 켜기)
# ---------------------------------------------------------------------------

STARTUP_BACKUP_KEY = r"HKCU\Software\CheonmunsaPCManager\DisabledRun"
STARTUP_BACKUP_FOLDER = "DisabledStartup"

# 끄면 위험한 항목(백신·보안). 목록에 뜨되 [끄기]는 막는다.
STARTUP_BLOCKED_KEYWORDS = ("securityhealth", "windowsdefender", "defender", "msmpeng",
                            "nissrv", "smartscreen")

STARTUP_REGISTRY_LOCATIONS = (
    (r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run", r"HKCU\Run", "user", True),
    (r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce", r"HKCU\RunOnce", "user", False),
    (r"HKLM\Software\Microsoft\Windows\CurrentVersion\Run", r"HKLM\Run", "machine", False),
    (r"HKLM\Software\Microsoft\Windows\CurrentVersion\RunOnce", r"HKLM\RunOnce", "machine", False),
    (r"HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run",
     r"HKLM\Run(32비트)", "machine", False),
)


def startup_location_label(location):
    for loc, label, _scope, _toggle in STARTUP_REGISTRY_LOCATIONS:
        if win_norm(loc) == win_norm(location):
            return label
    return str(location or "")


def startup_registry_toggle_allowed(location):
    """이 위치의 항목을 끌 수 있는지(사용자 Run 만 허용, 나머지는 읽기 전용)."""
    for loc, _label, scope, toggle in STARTUP_REGISTRY_LOCATIONS:
        if win_norm(loc) == win_norm(location):
            if not toggle:
                return False, ("%s 는 이 프로그램에서 끌 수 없습니다"
                               "(관리자 권한이 필요하거나 한 번만 실행되는 항목)."
                               % startup_location_label(loc))
            return True, ""
    return False, "알 수 없는 시작프로그램 위치입니다."


def startup_name_blocked(name):
    low = str(name or "").lower()
    for word in STARTUP_BLOCKED_KEYWORDS:
        if word in low:
            return True, "백신·보안 프로그램(%s)은 끄지 않습니다." % name
    return False, ""


def startup_folder_paths(env=None):
    """[(표시이름, 경로, 범위)] — 사용자/공용 시작프로그램 폴더."""
    env = os.environ if env is None else env
    out = []
    appdata = _env_path(env, "APPDATA")
    programdata = _env_path(env, "ProgramData")
    if appdata:
        out.append(("사용자 시작프로그램", join_path(
            appdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup"), "user"))
    if programdata:
        out.append(("공용 시작프로그램", join_path(
            programdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup"), "machine"))
    return out


def startup_backup_dir(env=None):
    return join_path(config_dir(), STARTUP_BACKUP_FOLDER)


def startup_backup_index_path():
    return join_path(config_dir(), "startup_backup.json")


def _load_startup_index():
    data = load_json(startup_backup_index_path(), {})
    if not isinstance(data, dict):
        return {}
    items = data.get("items")
    return items if isinstance(items, dict) else {}


def _save_startup_index(items):
    try:
        write_json_atomic(startup_backup_index_path(), {"items": items or {}})
        return True
    except Exception as exc:
        log_line("시작프로그램 보관 목록 저장 실패: %s" % exc)
        return False


def _backup_registry_entries(backend):
    """백업 키에 보관된(꺼 둔) 레지스트리 시작프로그램."""
    out = []
    for name, value, kind in backend.list_values(STARTUP_BACKUP_KEY):
        meta = None
        try:
            meta = json.loads(str(value))
        except Exception:
            meta = None
        if not isinstance(meta, dict):
            meta = {"value": str(value), "kind": int(kind) if kind else 1,
                    "location": STARTUP_REGISTRY_LOCATIONS[0][0]}
        out.append({
            "id": "reg|%s|%s" % (meta.get("location", ""), name),
            "kind": "registry",
            "name": str(meta.get("name") or name),
            "command": str(meta.get("value") or ""),
            "location": str(meta.get("location") or ""),
            "location_label": startup_location_label(meta.get("location")),
            "scope": "user",
            "registry_kind": int(meta.get("kind") or 1),
            "enabled": False,
            "from_backup": True,
            "disabled_at": str(meta.get("disabled_at") or ""),
            "target_exists": _startup_target_exists(str(meta.get("value") or "")),
            "toggle_allowed": True,
            "block_reason": "",
        })
    return out


def _backup_folder_entries(env=None):
    """보관 폴더로 옮겨 둔(꺼 둔) 시작프로그램 바로가기."""
    out = []
    index = _load_startup_index()
    for original, meta in index.items():
        if not isinstance(meta, dict):
            continue
        backup_path = str(meta.get("backup") or "")
        if not backup_path or not os.path.exists(backup_path):
            continue
        out.append({
            "id": "folder|%s" % original,
            "kind": "folder",
            "name": str(meta.get("name") or os.path.basename(original)),
            "path": original,
            "backup_path": backup_path,
            "location": str(meta.get("location") or ""),
            "location_label": str(meta.get("location_label") or "사용자 시작프로그램"),
            "scope": "user",
            "enabled": False,
            "from_backup": True,
            "disabled_at": str(meta.get("disabled_at") or ""),
            "bytes": int(meta.get("bytes") or 0),
            "toggle_allowed": True,
            "block_reason": "",
        })
    return out


def get_startup_items(env=None, backend=None):
    """시작 프로그램 전체 목록(켜진 것 + 꺼 둔 것).

    레지스트리 Run/RunOnce(사용자·공용·32비트)와 시작프로그램 폴더를 읽는다.
    """
    backend = backend or REGISTRY
    env = os.environ if env is None else env
    if not backend.available:
        return {
            "status": "unsupported",
            "errors": [],
            "run_registry": [],
            "startup_folder": [],
            "disabled": [],
            "note": "Windows 전용 기능입니다.",
        }

    run_items = []
    errors = []
    for location, label, scope, toggle in STARTUP_REGISTRY_LOCATIONS:
        for name, value, _kind in backend.list_values(location):
            if not str(name).strip():
                continue
            blocked, reason = startup_name_blocked(name)
            run_items.append({
                "id": "reg|%s|%s" % (location, name),
                "kind": "registry",
                "name": str(name),
                "command": str(value),
                "location": location,
                "location_label": label,
                "scope": scope,
                "enabled": True,
                "from_backup": False,
                "target_exists": _startup_target_exists(value),
                "toggle_allowed": bool(toggle) and not blocked,
                "block_reason": reason if blocked else ("" if toggle else
                                "%s 는 관리자 권한이 필요해 끌 수 없습니다." % label),
            })

    folder_items = []
    for label, folder, scope in startup_folder_paths(env):
        try:
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                full = join_path(folder, name)
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                blocked, reason = startup_name_blocked(name)
                allow = scope == "user" and not blocked
                folder_items.append({
                    "id": "folder|%s" % full,
                    "kind": "folder",
                    "name": name,
                    "path": full,
                    "location": folder,
                    "location_label": label,
                    "scope": scope,
                    "bytes": int(size),
                    "enabled": True,
                    "from_backup": False,
                    "toggle_allowed": allow,
                    "block_reason": reason if blocked else ("" if allow else
                                    "공용 시작프로그램은 관리자 권한이 필요해 끌 수 없습니다."),
                })
        except OSError as exc:
            errors.append(str(exc))

    disabled = _backup_registry_entries(backend) + _backup_folder_entries(env)

    return {
        "status": "ok" if not errors else "partial",
        "errors": errors,
        "run_registry": run_items[:300],
        "startup_folder": folder_items[:300],
        "disabled": disabled[:300],
        "counts": {
            "registry": len(run_items),
            "folder": len(folder_items),
            "disabled": len(disabled),
        },
    }


def all_startup_items(data):
    """get_startup_items() 결과를 화면에 그릴 한 줄 목록으로 편다."""
    if not isinstance(data, dict):
        return []
    out = []
    out.extend(data.get("run_registry") or [])
    out.extend(data.get("startup_folder") or [])
    out.extend(data.get("disabled") or [])
    return out


def _unique_backup_target(folder, name):
    base = str(name or "startup.lnk")
    target = join_path(folder, base)
    stem, ext = os.path.splitext(base)
    count = 1
    while os.path.exists(target):
        count += 1
        target = join_path(folder, "%s (%d)%s" % (stem, count, ext))
        if count > 200:
            break
    return target


def disable_startup_item(item, env=None, backend=None):
    """시작 프로그램 끄기 — 레지스트리는 백업 키로, 바로가기는 보관 폴더로 옮긴다."""
    backend = backend or REGISTRY
    env = os.environ if env is None else env
    item = item or {}
    kind = str(item.get("kind") or "registry")
    result = {"id": str(item.get("id") or ""), "kind": kind,
              "name": str(item.get("name") or ""), "status": "failed", "message": ""}

    if item.get("from_backup"):
        result["status"] = "skipped"
        result["message"] = "이미 꺼져 있습니다."
        return result

    if kind == "registry":
        location = str(item.get("location") or "")
        allowed, reason = startup_registry_toggle_allowed(location)
        if not allowed:
            result["status"] = "skipped"
            result["message"] = reason
            return result
        name = str(item.get("name") or "")
        blocked, reason = startup_name_blocked(name)
        if blocked:
            result["status"] = "skipped"
            result["message"] = reason
            return result
        if not backend.available:
            result["status"] = "skipped"
            result["message"] = "이 PC에서는 레지스트리를 쓸 수 없습니다."
            return result
        found = None
        for value_name, value, value_kind in backend.list_values(location):
            if str(value_name).lower() == name.lower():
                found = (str(value_name), str(value), int(value_kind or 1))
                break
        if found is None:
            result["status"] = "skipped"
            result["message"] = "레지스트리에 그 항목이 없습니다(이미 지워졌을 수 있습니다)."
            return result
        payload = json.dumps({
            "name": found[0], "value": found[1], "kind": found[2],
            "location": location, "disabled_at": now_local_iso(),
        }, ensure_ascii=False)
        ok, err = backend.set_value(STARTUP_BACKUP_KEY, found[0], payload, 1)
        if not ok:
            result["message"] = "백업 키에 기록하지 못했습니다: %s" % err
            return result
        ok2, err2 = backend.delete_value(location, found[0])
        if not ok2:
            # 백업만 남고 원본이 그대로면 되돌려 놓는다(중복 방지)
            backend.delete_value(STARTUP_BACKUP_KEY, found[0])
            result["message"] = "원래 자리에서 지우지 못했습니다: %s" % err2
            return result
        still_there = any(str(v[0]).lower() == name.lower() for v in backend.list_values(location))
        backed_up = any(str(v[0]).lower() == name.lower()
                        for v in backend.list_values(STARTUP_BACKUP_KEY))
        if still_there or not backed_up:
            result["message"] = "끈 뒤 확인에 실패했습니다(원래 자리 남음=%s, 백업=%s)." % (
                still_there, backed_up)
            return result
        result["status"] = "done"
        result["message"] = "끕니다 — %s (%s). 언제든 [다시 켜기]로 되돌릴 수 있습니다." % (
            name, startup_location_label(location))
        return result

    # 시작프로그램 폴더의 바로가기
    path = str(item.get("path") or "")
    allowed, reason = _startup_folder_toggle_allowed(path, env)
    if not allowed:
        result["status"] = "skipped"
        result["message"] = reason
        return result
    if not os.path.isfile(path):
        result["status"] = "skipped"
        result["message"] = "그 바로가기 파일이 없습니다."
        return result
    blocked, reason = startup_name_blocked(item.get("name") or os.path.basename(path))
    if blocked:
        result["status"] = "skipped"
        result["message"] = reason
        return result
    backup_folder = startup_backup_dir(env)
    try:
        os.makedirs(backup_folder, exist_ok=True)
    except OSError as exc:
        result["message"] = "보관 폴더를 만들지 못했습니다: %s" % exc
        return result
    target = _unique_backup_target(backup_folder, os.path.basename(path))
    try:
        size = int(os.path.getsize(path))
    except OSError:
        size = 0
    try:
        shutil.move(path, target)
    except Exception as exc:
        result["message"] = "바로가기를 옮기지 못했습니다: %s" % exc
        return result
    index = _load_startup_index()
    index[path] = {
        "name": os.path.basename(path), "backup": target,
        "location": str(item.get("location") or ""),
        "location_label": str(item.get("location_label") or "사용자 시작프로그램"),
        "bytes": size, "disabled_at": now_local_iso(),
    }
    _save_startup_index(index)
    if os.path.exists(path) or not os.path.exists(target):
        result["message"] = "옮긴 뒤 확인에 실패했습니다."
        return result
    result["status"] = "done"
    result["message"] = "끕니다 — %s. 언제든 [다시 켜기]로 되돌릴 수 있습니다." % os.path.basename(path)
    return result


def _startup_folder_toggle_allowed(path, env=None):
    env = os.environ if env is None else env
    norm = win_norm(path)
    if not norm:
        return False, "경로가 비어 있습니다."
    for label, folder, scope in startup_folder_paths(env):
        if _is_under(norm, win_norm(folder)):
            if scope != "user":
                return False, "공용 시작프로그램은 관리자 권한이 필요해 끌 수 없습니다."
            if not norm.startswith(win_norm(folder).rstrip("\\") + "\\"):
                return False, "시작프로그램 폴더 자체는 다룰 수 없습니다."
            return True, ""
    return False, "시작프로그램 폴더 안의 파일이 아닙니다."


def enable_startup_item(item, env=None, backend=None):
    """꺼 둔 시작 프로그램을 원래 자리로 되돌린다."""
    backend = backend or REGISTRY
    env = os.environ if env is None else env
    item = item or {}
    kind = str(item.get("kind") or "registry")
    result = {"id": str(item.get("id") or ""), "kind": kind,
              "name": str(item.get("name") or ""), "status": "failed", "message": ""}

    if not item.get("from_backup"):
        result["status"] = "skipped"
        result["message"] = "이미 켜져 있습니다."
        return result

    if kind == "registry":
        if not backend.available:
            result["status"] = "skipped"
            result["message"] = "이 PC에서는 레지스트리를 쓸 수 없습니다."
            return result
        name = str(item.get("name") or "")
        entry = None
        for value_name, value, value_kind in backend.list_values(STARTUP_BACKUP_KEY):
            if str(value_name).lower() != name.lower():
                continue
            try:
                meta = json.loads(str(value))
            except Exception:
                meta = None
            if not isinstance(meta, dict):
                meta = {"value": str(value), "kind": int(value_kind or 1),
                        "location": STARTUP_REGISTRY_LOCATIONS[0][0]}
            entry = (str(value_name), meta)
            break
        if entry is None:
            result["status"] = "skipped"
            result["message"] = "보관된 항목을 찾지 못했습니다."
            return result
        location = str(entry[1].get("location") or STARTUP_REGISTRY_LOCATIONS[0][0])
        allowed, reason = startup_registry_toggle_allowed(location)
        if not allowed:
            result["status"] = "skipped"
            result["message"] = reason
            return result
        if any(str(v[0]).lower() == name.lower() for v in backend.list_values(location)):
            result["status"] = "skipped"
            result["message"] = "같은 이름의 항목이 이미 켜져 있습니다."
            return result
        ok, err = backend.set_value(location, entry[0],
                                   str(entry[1].get("value") or ""),
                                   int(entry[1].get("kind") or 1))
        if not ok:
            result["message"] = "원래 자리에 다시 넣지 못했습니다: %s" % err
            return result
        backend.delete_value(STARTUP_BACKUP_KEY, entry[0])
        result["status"] = "done"
        result["message"] = "다시 켰습니다 — %s (%s)." % (name, startup_location_label(location))
        return result

    # 바로가기 되돌리기
    original = str(item.get("path") or "")
    index = _load_startup_index()
    meta = index.get(original)
    if not isinstance(meta, dict):
        result["status"] = "skipped"
        result["message"] = "보관 목록에서 그 항목을 찾지 못했습니다."
        return result
    backup_path = str(meta.get("backup") or "")
    if not backup_path or not os.path.exists(backup_path):
        result["status"] = "skipped"
        result["message"] = "보관 폴더에 그 파일이 없습니다."
        return result
    folder = os.path.dirname(original)
    if not os.path.isdir(folder):
        result["message"] = "원래 폴더가 없습니다: %s" % folder
        return result
    if os.path.exists(original):
        result["status"] = "skipped"
        result["message"] = "같은 이름의 바로가기가 이미 있습니다."
        return result
    try:
        shutil.move(backup_path, original)
    except Exception as exc:
        result["message"] = "바로가기를 되돌리지 못했습니다: %s" % exc
        return result
    index.pop(original, None)
    _save_startup_index(index)
    if not os.path.exists(original):
        result["message"] = "되돌린 뒤 확인에 실패했습니다."
        return result
    result["status"] = "done"
    result["message"] = "다시 켰습니다 — %s." % os.path.basename(original)
    return result


# ---------------------------------------------------------------------------
# 프로세스 — 많이 먹는 것 보기 / 고르기 / 안전하게 끝내기
# ---------------------------------------------------------------------------

# 어떤 경우에도 끝내지 않는 Windows 핵심 프로세스(확장자 뺀 소문자 이름).
PROTECTED_PROCESS_NAMES = frozenset("""
system system idle process registry memory compression secure system
smss csrss wininit winlogon services lsass svchost explorer
fontdrvhost dwm audiodg sihost taskhostw ctfmon lsaiso
msmpeng nissrv securityhealthservice sgrmbroker smartscreen
""".split())

PROTECTED_PIDS = frozenset((0, 4))

# 여러 낱말로 된 이름은 split() 로 나뉘므로 따로 더한다.
PROTECTED_PROCESS_NAMES = PROTECTED_PROCESS_NAMES | frozenset(
    ("memory compression", "system idle process", "secure system"))

PID_INFO_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
try {
  $p = Get-Process -Id %d -ErrorAction Stop
  $path = ''
  try { $path = [string]$p.Path } catch {}
  $result = [pscustomobject]@{ ok = $true; pid = [int]$p.Id; name = [string]$p.ProcessName;
                               mem_mb = [double][math]::Round(([double]$p.WorkingSet64 / 1MB), 1);
                               path = $path }
} catch {
  $result = [pscustomobject]@{ ok = $false; pid = %d; name = ''; mem_mb = 0; path = '' }
}
$json = ConvertTo-Json -InputObject $result -Depth 3 -Compress
[System.IO.File]::WriteAllText('{OUT}', $json, (New-Object System.Text.UTF8Encoding($false)))
"""


def process_base_name(name):
    text = str(name or "").strip().lower()
    if text.endswith(".exe"):
        text = text[:-4]
    return text


def is_protected_process(name, pid=None, env=None):
    """(보호여부, 이유). 이 함수가 True 면 종료를 시도조차 하지 않는다."""
    if pid is not None:
        try:
            pid_int = int(pid)
        except (TypeError, ValueError):
            return True, "PID가 올바르지 않습니다."
        if pid_int in PROTECTED_PIDS:
            return True, "Windows 핵심 프로세스(PID %d)는 끝낼 수 없습니다." % pid_int
        if pid_int < 0:
            return True, "PID가 올바르지 않습니다."
        if pid_int == os.getpid():
            return True, "이 프로그램 자신이라 끝낼 수 없습니다."
    base = process_base_name(name)
    if not base:
        return True, "프로세스 이름이 없습니다."
    if base in PROTECTED_PROCESS_NAMES:
        return True, "Windows 핵심 프로세스(%s)는 끝낼 수 없습니다." % name
    if base.startswith("system"):
        return True, "Windows 핵심 프로세스(%s)는 끝낼 수 없습니다." % name
    return False, ""


def pid_info(pid):
    """PID 하나의 이름·메모리·경로. 없거나 윈도우가 아니면 None."""
    if not IS_WINDOWS:
        return None
    try:
        pid_int = int(pid)
    except (TypeError, ValueError):
        return None
    data, _err = run_ps_json(PID_INFO_SCRIPT % (pid_int, pid_int), timeout=30)
    if not isinstance(data, dict):
        return None
    data["ok"] = bool(data.get("ok"))
    return data


def _pid_alive(pid, wait=0.0):
    if wait:
        try:
            time.sleep(float(wait))
        except Exception:
            pass
    info = pid_info(pid)
    return bool(info and info.get("ok"))


def kill_process(pid, name="", path="", dry_run=False, force_wait=2.0, env=None):
    """프로세스 하나를 끝낸다. 핵심 프로세스·이름 불일치는 시도하지 않는다.

    돌려주는 값: {"status": "done" | "failed" | "skipped", "message": ..., "pid": ...}
    """
    result = {"pid": pid, "name": str(name or ""), "status": "failed",
              "message": "", "method": ""}
    try:
        pid_int = int(pid)
    except (TypeError, ValueError):
        result["message"] = "PID가 올바르지 않습니다."
        return result
    protected, reason = is_protected_process(name, pid_int, env=env)
    if protected:
        result["status"] = "skipped"
        result["message"] = reason
        return result
    if dry_run:
        result["status"] = "done"
        result["message"] = "[시험 실행] PID %d 를 실제로 끝내지 않았습니다." % pid_int
        return result
    info = pid_info(pid_int)
    if info is None:
        result["status"] = "skipped"
        result["message"] = ("Windows 전용 기능입니다." if not IS_WINDOWS
                             else "프로세스 정보를 읽지 못했습니다(PowerShell 응답 없음).")
        return result
    if not info.get("ok"):
        result["status"] = "skipped"
        result["message"] = "PID %d 프로세스가 이미 없습니다." % pid_int
        return result
    actual = str(info.get("name") or "")
    if name and process_base_name(actual) != process_base_name(name):
        result["message"] = ("PID %d 는 '%s' 입니다. 요청한 '%s' 와 달라 끝내지 않았습니다."
                             % (pid_int, actual, name))
        return result
    protected, reason = is_protected_process(actual, pid_int, env=env)
    if protected:
        result["status"] = "skipped"
        result["message"] = reason
        return result
    if not IS_WINDOWS:
        result["status"] = "skipped"
        result["message"] = "Windows 전용 기능입니다."
        return result

    _code, out, err = _run_cmd(["taskkill", "/PID", str(pid_int)], timeout=25)
    result["method"] = "정상 종료 요청"
    if _pid_alive(pid_int, force_wait):
        _code2, out2, err2 = _run_cmd(["taskkill", "/F", "/PID", str(pid_int)], timeout=25)
        result["method"] = "강제 종료"
        out, err = out2, err2
    if _pid_alive(pid_int, 1.0):
        result["message"] = ("끝내지 못했습니다. %s" % ((err or out or "").strip()[:300]
                                                    or "응답이 없습니다."))
        return result
    result["status"] = "done"
    result["message"] = "%s (PID %d) 를 끝냈습니다(%s)." % (actual or name, pid_int,
                                                         result["method"])
    return result


# ---------------------------------------------------------------------------
# 설치된 프로그램 (목록 · 제거 창 열기)
# ---------------------------------------------------------------------------

UNINSTALL_LOCATIONS = (
    (r"HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall", "공용(64비트)"),
    (r"HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", "공용(32비트)"),
    (r"HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall", "내 계정"),
)

INSTALLED_MAX = 400


def _display_date(value):
    text = str(value or "").strip()
    if re.match(r"^\d{8}$", text):
        return "%s-%s-%s" % (text[:4], text[4:6], text[6:])
    return text


def split_windows_command(text):
    """따옴표를 지키며 명령줄을 인자 목록으로 나눈다."""
    parts = []
    current = []
    in_quote = False
    for ch in str(text or ""):
        if ch == '"':
            in_quote = not in_quote
            continue
        if ch in " \t" and not in_quote:
            if current:
                parts.append("".join(current))
                current = []
            continue
        current.append(ch)
    if current:
        parts.append("".join(current))
    stripped = []
    for part in parts:
        if part.strip():
            stripped.append(part.strip())
    return stripped


def list_installed_programs(backend=None, include_system=False, limit=INSTALLED_MAX):
    """레지스트리 Uninstall 키에서 설치된 프로그램 목록을 만든다."""
    backend = backend or REGISTRY
    if not backend.available:
        return {"status": "unsupported", "items": [], "count": 0,
                "truncated": False, "errors": [], "note": "Windows 전용 기능입니다."}
    items = []
    errors = []
    seen = set()
    for location, scope_label in UNINSTALL_LOCATIONS:
        for sub in backend.list_subkeys(location):
            full = "%s\\%s" % (location, sub)
            values = {}
            for name, value, kind in backend.list_values(full):
                values[str(name).lower()] = (str(name), value, kind)

            def value_of(key, default=""):
                found = values.get(key)
                if not found:
                    return default
                return found[1]

            display = str(value_of("displayname") or "").strip()
            if not display:
                continue
            try:
                system_component = int(str(value_of("systemcomponent") or "0").strip() or 0)
            except ValueError:
                system_component = 0
            parent_key = str(value_of("parentkeyname") or "").strip()
            if not include_system and (system_component == 1 or parent_key):
                continue
            key = display.lower()
            if key in seen:
                continue
            seen.add(key)
            try:
                size_kb = int(float(str(value_of("estimatedsize") or "0").strip() or 0))
            except ValueError:
                size_kb = 0
            size_bytes = max(0, size_kb) * 1024
            install_date = _display_date(value_of("installdate"))
            uninstall_string = str(value_of("uninstallstring") or "").strip()
            quiet_string = str(value_of("quietuninstallstring") or "").strip()
            item = {
                "id": full,
                "name": display,
                "version": str(value_of("displayversion") or ""),
                "publisher": str(value_of("publisher") or ""),
                "size_bytes": size_bytes,
                "size_human": human_bytes(size_bytes) if size_bytes else "-",
                "install_date": install_date,
                "uninstall_string": uninstall_string,
                "quiet_uninstall_string": quiet_string,
                "location": location,
                "scope": scope_label,
                "system_component": bool(system_component),
            }
            parts, why = uninstall_arguments(item)
            item["uninstall_allowed"] = bool(parts)
            item["block_reason"] = why
            items.append(item)
    items.sort(key=lambda x: (-int(x.get("size_bytes") or 0), str(x.get("name") or "").lower()))
    return {
        "status": "ok" if not errors else "partial",
        "items": items[:limit],
        "count": len(items),
        "truncated": len(items) > limit,
        "errors": errors,
    }


def uninstall_arguments(program):
    """제거 명령을 실행 인자 목록으로 바꾼다(msiexec /I → /X)."""
    program = program or {}
    raw = str(program.get("uninstall_string") or "").strip()
    if not raw:
        return [], "제거 명령(UninstallString)이 없습니다."
    parts = split_windows_command(raw)
    if not parts:
        return [], "제거 명령을 해석하지 못했습니다."
    exe = expand_win_vars(parts[0].strip().strip('"'))
    base = ntpath.basename(exe).lower()
    if base in ("msiexec", "msiexec.exe"):
        for index, part in enumerate(parts[1:], 1):
            if part.upper().startswith("/I"):
                parts[index] = "/X" + part[2:]
                break
        return parts, ""
    if not os.path.isfile(exe):
        return [], "제거 프로그램을 찾지 못했습니다: %s" % exe
    parts[0] = exe
    return parts, ""


def launch_uninstall(program, dry_run=False):
    """제조사 제거 프로그램을 연다(조용한 제거가 아니라 화면이 뜨는 일반 제거)."""
    parts, why = uninstall_arguments(program)
    if not parts:
        return {"status": "failed", "message": why, "command": []}
    if dry_run:
        return {"status": "done", "message": "[시험 실행] 실행할 명령: %s" % " ".join(parts),
                "command": parts}
    if not IS_WINDOWS:
        return {"status": "failed", "message": "Windows 전용 기능입니다.", "command": parts}
    try:
        subprocess.Popen(parts, close_fds=True)
    except Exception as exc:
        return {"status": "failed", "message": "제거 창을 열지 못했습니다: %s" % exc,
                "command": parts}
    return {"status": "done", "command": parts,
            "message": "제거 창을 열었습니다. 화면 안내에 따라 끝까지 진행해 주세요."}


def open_apps_features():
    """Windows '앱 및 기능' 화면을 연다."""
    if not IS_WINDOWS:
        return False, "Windows 전용 기능입니다."
    try:
        os.startfile("ms-settings:appsfeatures")  # noqa: S606
        return True, ""
    except Exception:
        pass
    try:
        subprocess.Popen(["control.exe", "appwiz.cpl"], close_fds=True)
        return True, ""
    except Exception as exc:
        return False, "앱 및 기능 창을 열지 못했습니다: %s" % exc


# ---------------------------------------------------------------------------
# 임시 파일 · 브라우저 캐시 청소
#
# 원칙
#   - 지우는 것은 '임시·캐시 폴더의 내용'뿐이고, 폴더 자체는 남긴다.
#   - 최근 1시간 안에 손댄 파일은 건너뛴다(쓰고 있는 파일일 수 있다).
#   - 사용 중이라 지워지지 않은 파일은 실패로 기록만 하고 넘어간다.
#   - 임시·캐시 폴더 목록에 없는 경로는 이 기능이 절대 건드리지 않는다.
# ---------------------------------------------------------------------------

BROWSER_CACHE_NAMES = ("Cache", "Code Cache", "GPUCache", "DawnCache", "ShaderCache")


def _win_rel_parts(rel):
    """'Google\\Chrome' 같은 상대경로를 낱개 이름으로 나눈다(윈도우·리눅스 모두 같은 결과)."""
    return [p for p in str(rel or "").replace("/", "\\").split("\\") if p]


def _browser_cache_subpaths(base):
    """User Data 아래에 실제로 있는 프로필들의 캐시 폴더 상대경로."""
    subs = []
    profiles = []
    try:
        if os.path.isdir(base):
            for name in sorted(os.listdir(base)):
                full = os.path.join(base, name)
                if not os.path.isdir(full):
                    continue
                if name.lower() == "default" or name.lower().startswith("profile"):
                    profiles.append(name)
    except OSError:
        pass
    if not profiles:
        profiles = ["Default"]
    for profile in profiles:
        for cache_name in BROWSER_CACHE_NAMES:
            path = os.path.join(base, profile, cache_name)
            if os.path.isdir(path):
                subs.append(os.path.join(profile, cache_name))
    return subs


def temp_targets(env=None):
    """정리해도 되는 임시·캐시 폴더 후보 [(경로, 표시이름, 종류)] — 중복 없이."""
    env = os.environ if env is None else env
    raw = []
    temp = _env_path(env, "TEMP", "TMP")
    if temp:
        raw.append((path_norm(temp), "내 임시 파일 (%TEMP%)", "temp"))
    sysroot = _env_path(env, "SystemRoot", "windir") or "C:\\Windows"
    raw.append((join_path(sysroot, "Temp"), "윈도우 임시 파일 (Windows\\Temp)", "temp"))
    local = _env_path(env, "LOCALAPPDATA")
    if local:
        raw.append((join_path(local, "Temp"), "사용자 임시 파일 (AppData\\Local\\Temp)", "temp"))
        raw.append((join_path(local, "CrashDumps"), "프로그램 오류 덤프 (CrashDumps)", "cache"))
        raw.append((join_path(local, "Microsoft", "Windows", "INetCache"),
                    "인터넷 임시 파일 (INetCache)", "cache"))
        for browser_dir, label in (("Google\\Chrome", "크롬"), ("Microsoft\\Edge", "엣지")):
            base = join_path(local, *(_win_rel_parts(browser_dir) + ["User Data"]))
            for sub in _browser_cache_subpaths(base):
                pretty = sub.replace(os.sep, " ").replace("\\", " ")
                raw.append((join_path(base, sub), "%s %s" % (label, pretty), "cache"))

    out = []
    seen = set()
    for path, label, kind in raw:
        if not path:
            continue
        key = win_norm(path)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append((path, label, kind))
    return out


def is_temp_clean_path(path, env=None):
    """임시·캐시 폴더이거나 그 안쪽 경로인지. 여기 없는 경로는 청소 기능이 건드리지 않는다."""
    norm = win_norm(expand_win_vars(str(path or ""), env))
    if not norm:
        return False
    for root, _label, _kind in temp_targets(env):
        root_norm = win_norm(root)
        if root_norm and _is_under(norm, root_norm):
            return True
    return False


def measure_temp_folder(path, min_age=TEMP_MIN_AGE_SECONDS, max_seconds=TEMP_MEASURE_SECONDS):
    """폴더 안 전체 용량과 '오래된 것/최근 것' 크기를 한 번에 잰다."""
    started = time.time()
    now = time.time()
    info = {"bytes": 0, "files": 0, "old_bytes": 0, "old_files": 0,
            "recent_bytes": 0, "recent_files": 0, "truncated": False}
    try:
        for dirpath, dirnames, filenames in os.walk(path, topdown=True,
                                                    onerror=lambda e: None):
            if time.time() - started > max_seconds:
                info["truncated"] = True
                break
            keep = []
            for name in dirnames:
                full = os.path.join(dirpath, name)
                try:
                    if os.path.islink(full):
                        continue
                except OSError:
                    continue
                keep.append(name)
            dirnames[:] = keep
            for name in filenames:
                full = os.path.join(dirpath, name)
                try:
                    st = os.lstat(full)
                except OSError:
                    continue
                size = int(st.st_size)
                info["bytes"] += size
                info["files"] += 1
                if st.st_mtime < now - float(min_age):
                    info["old_bytes"] += size
                    info["old_files"] += 1
                else:
                    info["recent_bytes"] += size
                    info["recent_files"] += 1
    except Exception:
        pass
    info["seconds"] = round(time.time() - started, 1)
    info["bytes_human"] = human_bytes(info["bytes"])
    info["old_human"] = human_bytes(info["old_bytes"])
    return info


def scan_temp_targets(env=None, min_age=TEMP_MIN_AGE_SECONDS):
    """임시·캐시 폴더 목록과 각각의 용량."""
    out = []
    for index, (path, label, kind) in enumerate(temp_targets(env)):
        exists = False
        try:
            exists = os.path.isdir(path)
        except OSError:
            exists = False
        entry = {
            "id": str(index + 1),
            "path": path,
            "label": label,
            "kind": kind,
            "exists": exists,
            "bytes": 0,
            "size_human": "0 B",
            "old_bytes": 0,
            "old_human": "0 B",
            "files": 0,
            "old_files": 0,
            "recent_files": 0,
            "truncated": False,
            "cleanable": False,
            "note": "" if exists else "폴더 없음",
        }
        if exists:
            info = measure_temp_folder(path, min_age=min_age)
            for key in ("bytes", "files", "old_bytes", "old_files", "recent_files", "truncated"):
                entry[key] = info.get(key, entry[key])
            entry["size_human"] = human_bytes(entry["bytes"])
            entry["old_human"] = human_bytes(entry["old_bytes"])
            entry["cleanable"] = entry["old_bytes"] > 0
            if entry["recent_files"]:
                entry["note"] = "최근 1시간 안에 쓴 파일 %d개는 건너뜁니다." % entry["recent_files"]
        out.append(entry)
    return out


def temp_targets_total(targets):
    return int(sum(int(t.get("bytes") or 0) for t in targets or []))


def _dir_size_and_newest(path, max_seconds=3.0):
    """폴더 안 전체 용량과 가장 새로운 파일의 수정 시각(폴더를 지워도 되는지 판단용)."""
    total = 0
    newest = 0.0
    started = time.time()
    try:
        for dirpath, dirnames, filenames in os.walk(path, topdown=True, onerror=lambda e: None):
            if time.time() - started > max_seconds:
                break
            keep = []
            for name in dirnames:
                try:
                    if os.path.islink(os.path.join(dirpath, name)):
                        continue
                except OSError:
                    continue
                keep.append(name)
            dirnames[:] = keep
            for name in filenames:
                try:
                    st = os.lstat(os.path.join(dirpath, name))
                except OSError:
                    continue
                total += int(st.st_size)
                if st.st_mtime > newest:
                    newest = st.st_mtime
    except Exception:
        pass
    return total, newest


def _temp_children(path, min_age, max_items):
    """정리 대상(폴더 바로 아래 항목) 목록. 최근에 쓴 것·바로가기는 건너뛴다."""
    now = time.time()
    cutoff = now - float(min_age)
    entries = []
    skipped_recent = 0
    skipped_other = 0
    try:
        with os.scandir(path) as iterator:
            for entry in iterator:
                try:
                    if entry.is_symlink() or _is_reparse(entry):
                        skipped_other += 1
                        continue
                    st = entry.stat(follow_symlinks=False)
                    is_dir = entry.is_dir(follow_symlinks=False)
                    if is_dir:
                        # 폴더는 그 안에 '최근에 쓴 파일'이 있으면 통째로 지우지 않는다.
                        size, newest = _dir_size_and_newest(entry.path)
                        if newest and newest >= cutoff:
                            skipped_recent += 1
                            continue
                        if not newest and st.st_mtime >= cutoff:
                            skipped_recent += 1
                            continue
                    else:
                        if st.st_mtime >= cutoff:
                            skipped_recent += 1
                            continue
                        size = int(st.st_size)
                    entries.append({"path": entry.path, "name": entry.name,
                                    "is_dir": bool(is_dir), "bytes": int(size)})
                except OSError:
                    skipped_other += 1
                    continue
    except OSError:
        skipped_other += 1
    entries.sort(key=lambda x: -x["bytes"])
    truncated = max(0, len(entries) - int(max_items))
    return entries[:int(max_items)], skipped_recent, skipped_other, truncated


def clean_temp_folder(path, mode="recycle", min_age=None, max_items=None, dry_run=False,
                      env=None):
    """임시·캐시 폴더 하나의 내용을 비운다(폴더 자체는 남긴다).

    mode: "recycle"(휴지통으로) | "purge"(바로 지우기)
    """
    if mode not in ("recycle", "purge"):
        mode = "recycle"
    min_age = TEMP_MIN_AGE_SECONDS if min_age is None else float(min_age)
    max_items = TEMP_MAX_ITEMS_PER_FOLDER if max_items is None else int(max_items)
    result = {
        "path": path, "mode": mode, "status": "skipped", "message": "",
        "candidates": 0, "deleted": 0, "failed": 0, "freed_bytes": 0,
        "freed_human": "0 B", "skipped_recent": 0, "skipped_other": 0,
        "truncated": 0, "failures": [],
    }
    if not is_temp_clean_path(path, env):
        result["message"] = "임시·캐시 폴더가 아니라 건너뜁니다."
        return result
    try:
        if not os.path.isdir(path):
            result["message"] = "폴더가 없습니다."
            return result
    except OSError:
        result["message"] = "폴더를 확인하지 못했습니다."
        return result

    entries, skipped_recent, skipped_other, truncated = _temp_children(path, min_age, max_items)
    result.update({"candidates": len(entries), "skipped_recent": skipped_recent,
                   "skipped_other": skipped_other, "truncated": truncated})
    if not entries:
        result["status"] = "done"
        result["message"] = "지울 것이 없습니다."
        return result

    if dry_run:
        result["status"] = "done"
        result["deleted"] = len(entries)
        result["freed_bytes"] = int(sum(e["bytes"] for e in entries))
        result["freed_human"] = human_bytes(result["freed_bytes"])
        result["message"] = "[시험 실행] %d개(%s)를 지울 예정이었습니다." % (
            len(entries), result["freed_human"])
        return result

    if mode == "purge":
        for entry in entries:
            try:
                if entry["is_dir"]:
                    shutil.rmtree(entry["path"], ignore_errors=False)
                else:
                    os.remove(entry["path"])
            except Exception as exc:
                still = os.path.exists(entry["path"])
                if still:
                    result["failed"] += 1
                    if len(result["failures"]) < 12:
                        result["failures"].append({"path": entry["path"],
                                                   "name": entry["name"],
                                                   "message": str(exc)[:200]})
                    continue
            result["deleted"] += 1
            result["freed_bytes"] += int(entry["bytes"])
    else:
        payload = [{"id": str(index + 1), "path": entry["path"], "is_dir": entry["is_dir"]}
                   for index, entry in enumerate(entries)]
        parsed, err = _recycle_via_powershell(payload)
        for index, entry in enumerate(entries):
            ok, message = parsed.get(str(index + 1), (False, "")) if parsed else (False, err)
            still_there = False
            try:
                still_there = os.path.exists(entry["path"])
            except OSError:
                still_there = False
            if still_there:
                result["failed"] += 1
                if len(result["failures"]) < 12:
                    result["failures"].append({"path": entry["path"], "name": entry["name"],
                                               "message": (message or "사용 중이거나 지울 수 없음")[:200]})
                continue
            result["deleted"] += 1
            result["freed_bytes"] += int(entry["bytes"])

    result["freed_human"] = human_bytes(result["freed_bytes"])
    if result["failed"] and not result["deleted"]:
        result["status"] = "failed"
    else:
        result["status"] = "done"
    bits = []
    if result["deleted"]:
        bits.append("%d개(%s) 정리" % (result["deleted"], result["freed_human"]))
    if result["failed"]:
        bits.append("%d개는 사용 중이라 건너뜀" % result["failed"])
    if skipped_recent:
        bits.append("최근 파일 %d개 건너뜀" % skipped_recent)
    if truncated:
        bits.append("%d개는 다음에" % truncated)
    result["message"] = " · ".join(bits) or "정리할 것이 없습니다."
    return result


def clean_temp_targets(paths, mode="recycle", dry_run=False, env=None,
                       progress=None):
    """고른 임시·캐시 폴더들을 차례로 비운다."""
    results = []
    for path in paths or []:
        one = clean_temp_folder(path, mode=mode, dry_run=dry_run, env=env)
        results.append(one)
        if progress:
            try:
                progress(one)
            except Exception:
                pass
    freed = int(sum(int(r.get("freed_bytes") or 0) for r in results))
    deleted = int(sum(int(r.get("deleted") or 0) for r in results))
    failed = int(sum(int(r.get("failed") or 0) for r in results))
    return {
        "executed_at": now_local_iso(),
        "mode": mode,
        "folders": len(results),
        "deleted_count": deleted,
        "failed_count": failed,
        "freed_bytes": freed,
        "freed_human": human_bytes(freed),
        "results": results,
    }


# ---------------------------------------------------------------------------
# 개발·AI 찌꺼기 (v1.0.3)
#
#   아는 자리(AI 모델·설치 캐시)는 정해진 목록으로, 프로젝트 안의 재생성 캐시
#   (node_modules·build·__pycache__ …)는 정해진 깊이까지만 찾아 용량·마지막 사용일·
#   안전도과 함께 보여 준다. 소스 코드 자체와 .git 은 목록에도 삭제 대상에도 넣지 않는다.
# ---------------------------------------------------------------------------

DEV_SAFETY_LABELS = {"safe": "안전", "check": "주의", "danger": "삭제 금지"}

# (기준 환경변수, 그 아래 경로 조각, 화면 이름, 안전도, 설명)
DEV_KNOWN_SPECS = (
    ("USERPROFILE", (".ollama", "models"), "Ollama AI 모델", "check",
     "지우면 쓰던 모델을 다시 내려받아야 합니다(수 GB~수십 GB)."),
    ("USERPROFILE", (".cache", "huggingface"), "허깅페이스 모델 캐시", "safe",
     "다음에 쓸 때 다시 내려받습니다."),
    ("USERPROFILE", (".cache", "torch"), "PyTorch 모델 캐시", "safe", ""),
    ("USERPROFILE", (".cache", "pip"), "pip 설치 캐시(.cache)", "safe", ""),
    ("USERPROFILE", (".cache", "uv"), "uv 설치 캐시(.cache)", "safe", ""),
    ("LOCALAPPDATA", ("pip", "Cache"), "pip 설치 캐시(AppData)", "safe", ""),
    ("LOCALAPPDATA", ("npm-cache",), "npm 캐시", "safe", ""),
    ("APPDATA", ("npm-cache",), "npm 캐시(Roaming)", "safe", ""),
    ("LOCALAPPDATA", ("Yarn", "Cache"), "Yarn 캐시", "safe", ""),
    ("LOCALAPPDATA", ("pnpm-cache",), "pnpm 캐시", "safe", ""),
    ("USERPROFILE", (".gradle", "caches"), "Gradle 빌드 캐시", "safe",
     "다음 빌드 때 다시 받습니다."),
    ("USERPROFILE", (".android", "cache"), "안드로이드 빌드 캐시", "safe", ""),
    ("USERPROFILE", (".nuget", "packages"), "NuGet 패키지 캐시", "check",
     "다시 받으면 되지만 빌드가 느려질 수 있습니다."),
    ("USERPROFILE", (".cargo", "registry"), "Rust(Cargo) 패키지 캐시", "safe", ""),
    ("USERPROFILE", (".m2", "repository"), "Maven(자바) 패키지 캐시", "check", ""),
    ("USERPROFILE", (".cache", "ms-playwright"), "Playwright 브라우저 캐시", "safe", ""),
    ("LOCALAPPDATA", ("Programs", "Ollama"), "Ollama 프로그램 본체", "danger",
     "프로그램 자체입니다. 목록에만 보여 주고 지우지 않습니다 "
     "(지우려면 ③ 탭 [설치된 프로그램]에서 제거하세요)."),
)

# 프로젝트 안에서 찾을 재생성 캐시 폴더 이름 → (안전도, 설명)
DEV_CACHE_NAMES = {
    "node_modules": ("check", "지우면 그 프로젝트에서 npm install 을 다시 해야 합니다."),
    "__pycache__": ("safe", "파이썬이 다시 만듭니다."),
    ".pytest_cache": ("safe", "시험 기록 캐시입니다."),
    ".mypy_cache": ("safe", ""),
    ".ruff_cache": ("safe", ""),
    ".tox": ("check", ""),
    "build": ("check", "빌드 결과물입니다. 필요하면 다시 빌드해야 합니다."),
    "dist": ("check", "배포용 결과물입니다. 필요하면 다시 만들어야 합니다."),
    ".venv": ("check", "가상환경입니다. 지우면 다시 만들어야 합니다."),
    "venv": ("check", "가상환경입니다. 지우면 다시 만들어야 합니다."),
}

# 이 이름의 폴더 안으로는 내려가지 않는다(느리거나, 사용자 자료·소스·구름 폴더).
DEV_SKIP_DIR_NAMES = frozenset((
    "appdata", "windows", "program files", "program files (x86)", "programdata",
    "$recycle.bin", "system volume information", "onedrive", "google 드라이브",
    "google drive", "내 드라이브", "my drive", ".git", ".hg", ".svn",
    "node_modules", "__pycache__", ".venv", "venv", ".ollama", ".cache", ".gradle",
    ".android", ".nuget", ".cargo", ".m2", "library", "site-packages",
    "third_party", "music", "pictures", "videos", "영상", "사진",
))


def dev_spec_path(base_var, parts, env=None):
    r"""환경변수 기준의 폴더 경로(%USERPROFILE%\.ollama\models 같은 것)."""
    env = os.environ if env is None else env
    if base_var == "USERPROFILE":
        base = user_profile(env)
    else:
        base = _env_path(env, base_var)
    if not base:
        return ""
    return join_path(base, *parts)


def dev_scan_roots(env=None):
    """프로젝트 폴더를 찾아볼 자리(사용자 폴더와 흔한 개발 폴더)."""
    env = os.environ if env is None else env
    prof = user_profile(env)
    raw = []
    if prof:
        raw.append(prof)
        for name in ("Desktop", "Documents", "Downloads", "source", "repos", "projects",
                     "dev", "Dev", "workspace", "PycharmProjects", "VSCodeProjects",
                     "바탕 화면", "문서"):
            raw.append(join_path(prof, name))
    for letter in ("C", "D", "E"):
        for name in ("dev", "Dev", "projects", "work", "Work"):
            raw.append("%s:\\%s" % (letter, name))
    found = []
    keys = []
    for path in raw:
        key = win_norm(path)
        if not key or key in keys:
            continue
        try:
            if not os.path.isdir(path) or looks_like_cloud_drive(path):
                continue
        except OSError:
            continue
        keys.append(key)
        found.append((key, path))
    found.sort(key=lambda kv: len(kv[0]))
    kept = []
    kept_keys = []
    for key, path in found:
        if any(_is_under(key, other) for other in kept_keys):
            continue
        kept_keys.append(key)
        kept.append(path)
    return kept


def _walk_dev_caches(roots, budget=DEV_WALK_BUDGET_SECONDS, max_depth=DEV_WALK_DEPTH):
    """프로젝트 안의 재생성 캐시 폴더를 찾는다(.git·숨김 폴더·구름 폴더는 내려가지 않음)."""
    started = time.time()
    found = []
    truncated = False
    for root in roots or []:
        stack = [(root, 0)]
        while stack:
            if time.time() - started > budget:
                truncated = True
                stack = []
                break
            folder, depth = stack.pop()
            if depth >= int(max_depth):
                continue
            try:
                entries = list(os.scandir(folder))
            except OSError:
                continue
            for entry in entries:
                try:
                    if entry.is_symlink() or not entry.is_dir(follow_symlinks=False):
                        continue
                except OSError:
                    continue
                low = entry.name.lower()
                if low in DEV_CACHE_NAMES:
                    found.append({"path": entry.path, "name": entry.name, "parent": folder})
                    continue
                if low in DEV_SKIP_DIR_NAMES or low.startswith("."):
                    continue
                stack.append((entry.path, depth + 1))
    return found, truncated


def measure_folder(path, max_seconds=DEV_MEASURE_SECONDS):
    """폴더 안 전체 용량·파일 수·가장 새로운 파일 시각(바로가기는 따라가지 않는다)."""
    started = time.time()
    total = 0
    files = 0
    newest = 0.0
    truncated = False
    try:
        for dirpath, dirnames, filenames in os.walk(path, topdown=True,
                                                    onerror=lambda e: None):
            if time.time() - started > max_seconds:
                truncated = True
                break
            keep = []
            for name in dirnames:
                full = os.path.join(dirpath, name)
                try:
                    if os.path.islink(full):
                        continue
                    st = os.lstat(full)
                    if getattr(st, "st_file_attributes", 0) & 0x400:
                        continue
                except OSError:
                    continue
                keep.append(name)
            dirnames[:] = keep
            for name in filenames:
                try:
                    st = os.lstat(os.path.join(dirpath, name))
                except OSError:
                    continue
                total += int(st.st_size)
                files += 1
                if st.st_mtime > newest:
                    newest = st.st_mtime
    except Exception:
        pass
    return {"bytes": total, "files": files, "newest": newest, "truncated": truncated,
            "seconds": round(time.time() - started, 1)}


def _fmt_mtime(ts):
    try:
        return datetime.datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d")
    except Exception:
        return ""


def dev_leftover_items(env=None, deep=True, min_bytes=0, max_items=DEV_MAX_ITEMS,
                       walk_budget=DEV_WALK_BUDGET_SECONDS,
                       measure_budget=DEV_MEASURE_BUDGET_SECONDS):
    """개발·AI 찌꺼기 목록(용량 큰 순서)."""
    env = os.environ if env is None else env
    now = time.time()
    started = time.time()
    items = []
    seen = set()
    over_budget = {"value": False}

    def _add(path, label, safety, note, kind, info=None):
        if not path:
            return
        norm = win_norm(path)
        if not norm or norm in seen:
            return
        if ".git" in [p for p in norm.split("\\") if p]:
            return
        try:
            if not os.path.isdir(path):
                return
        except OSError:
            return
        if time.time() - started > float(measure_budget):
            over_budget["value"] = True
            return
        seen.add(norm)
        info = info or measure_folder(path)
        if not info.get("bytes") and not info.get("files"):
            return
        days = None
        if info.get("newest"):
            days = round((now - float(info["newest"])) / 86400.0, 1)
        deletable = (safety or "check") != "danger"
        items.append({
            "id": "",
            "path": path,
            "label": label,
            "kind": kind,
            "safety": safety,
            "safety_label": DEV_SAFETY_LABELS.get(safety, safety),
            "note": note or "",
            "bytes": int(info.get("bytes") or 0),
            "size_human": human_bytes(info.get("bytes") or 0),
            "files": int(info.get("files") or 0),
            "modified_at": _fmt_mtime(info.get("newest")),
            "days_old": days,
            "age": human_age(days),
            "truncated": bool(info.get("truncated")),
            "deletable": bool(deletable),
            "blocked_reason": "" if deletable else (note or "지우지 않는 항목입니다."),
        })

    for base_var, parts, label, safety, note in DEV_KNOWN_SPECS:
        _add(dev_spec_path(base_var, parts, env), label, safety, note, "known")

    roots = []
    truncated = False
    if deep:
        roots = dev_scan_roots(env)
        found, truncated = _walk_dev_caches(roots, budget=walk_budget)
        for one in found:
            low = str(one.get("name") or "").lower()
            safety, note = DEV_CACHE_NAMES.get(low, ("check", ""))
            info = measure_folder(one["path"])
            if low in (".venv", "venv"):
                try:
                    has_cfg = os.path.exists(os.path.join(one["path"], "pyvenv.cfg"))
                except OSError:
                    has_cfg = False
                if not has_cfg:
                    continue          # 진짜 가상환경이 아니면 건드리지 않는다
                newest = float(info.get("newest") or 0)
                if newest and (now - newest) < DEV_OLD_VENV_DAYS * 86400:
                    continue          # 요즘도 쓰는 가상환경은 올리지 않는다
                days = round((now - newest) / 86400.0, 1) if newest else None
                note = "오래 쓰지 않은 가상환경입니다(마지막 사용 %s)." % human_age(days)
            _add(one["path"], "%s (프로젝트 안)" % one["name"], safety, note, "project",
                 info=info)

    items.sort(key=lambda it: (-int(it["bytes"]), str(it["path"]).lower()))
    if min_bytes:
        items = [it for it in items if int(it["bytes"]) >= int(min_bytes)]
    total = int(sum(int(it["bytes"]) for it in items))
    for index, it in enumerate(items):
        it["id"] = "dev%d" % (index + 1)
    return {
        "status": "ok",
        "scanned_at": now_local_iso(),
        "roots": roots,
        "deep": bool(deep),
        "truncated": bool(truncated or over_budget["value"]),
        "seconds": round(time.time() - started, 1),
        "count": len(items),
        "total_bytes": total,
        "total_human": human_bytes(total),
        "items": items[:int(max_items)],
        "safety_labels": dict(DEV_SAFETY_LABELS),
    }


def _has_drive(path):
    """'C:\\...' 처럼 드라이브가 붙은 경로인지(윈도우 경로 판정용)."""
    try:
        return bool(ntpath.splitdrive(str(path or ""))[0])
    except Exception:
        return False


def is_dev_clean_path(path, env=None):
    """(허용여부, 이유). 개발·AI 찌꺼기로 정해 둔 자리만 지울 수 있다."""
    env = os.environ if env is None else env
    norm = win_norm(expand_win_vars(str(path or ""), env))
    if not norm:
        return False, "경로가 비어 있습니다."
    if ".git" in [p for p in norm.split("\\") if p]:
        return False, ".git 폴더는 지울 수 없습니다."
    for base_var, parts, _label, safety, note in DEV_KNOWN_SPECS:
        root = dev_spec_path(base_var, parts, env)
        rn = win_norm(root)
        if rn and _is_under(norm, rn):
            if safety == "danger":
                return False, note or "프로그램 본체라 지울 수 없습니다."
            return True, ""
    segments = [p for p in norm.split("\\") if p]
    target_idx = None
    for index in range(len(segments) - 1, 2, -1):
        if segments[index] in DEV_CACHE_NAMES:
            target_idx = index
            break
    if target_idx is None:
        return False, "개발·AI 찌꺼기로 정해 둔 폴더가 아닙니다."
    leaf = segments[target_idx]
    grade = DEV_CACHE_NAMES.get(leaf)
    if not grade:
        return False, "개발·AI 찌꺼기로 정해 둔 폴더가 아닙니다."
    if grade[0] == "danger":
        return False, grade[1] or "지우지 않는 폴더입니다."
    if len(segments) < 4:
        return False, "너무 상위 폴더는 통째로 지울 수 없습니다."
    lead = "\\" if norm.startswith("\\") else ""
    target_norm = lead + "\\".join(segments[:target_idx + 1])
    roots = dev_scan_roots(env)
    if not any(_is_under(target_norm, win_norm(r)) for r in roots):
        return False, "프로젝트(사용자) 폴더 안이 아니라 지울 수 없습니다."
    if leaf in (".venv", "venv"):
        venv_dir = path if target_idx == len(segments) - 1 else target_norm
        try:
            real = tidy_path(venv_dir, env)
            if not os.path.exists(os.path.join(real, "pyvenv.cfg")):
                return False, "가상환경(pyvenv.cfg)이 확인되지 않아 지울 수 없습니다."
        except OSError:
            return False, "가상환경인지 확인하지 못했습니다."
    return True, ""


def _remove_path(path, mode="recycle", is_dir=None, timeout=None):
    """한 경로를 휴지통으로 옮기거나(mode=recycle) 바로 지운다(mode=purge)."""
    if is_dir is None:
        try:
            is_dir = os.path.isdir(path)
        except OSError:
            is_dir = False
    if mode == "purge":
        try:
            if is_dir:
                shutil.rmtree(path, ignore_errors=False)
            else:
                os.remove(path)
        except Exception as exc:
            if os.path.exists(path):
                return False, str(exc)[:200]
        return True, ""
    parsed, err = _recycle_via_powershell(
        [{"id": "1", "path": path, "is_dir": bool(is_dir)}], timeout=timeout)
    ok, message = parsed.get("1", (False, err)) if parsed else (False, err)
    try:
        still = os.path.exists(path)
    except OSError:
        still = False
    if still:
        return False, (message or err or "지우지 못했습니다(사용 중일 수 있음).")[:200]
    return True, ""


def clean_dev_leftovers(paths, mode="recycle", dry_run=False, env=None,
                        protect_extra=(), progress=None):
    """고른 개발·AI 찌꺼기 폴더를 통째로 정리한다(폴더 자체를 지운다)."""
    if mode not in ("recycle", "purge"):
        mode = "recycle"
    results = []
    for raw in paths or []:
        path = tidy_path(str(raw or ""), env)
        one = {"path": path, "mode": mode, "status": "skipped", "message": "",
               "bytes": 0, "freed_bytes": 0, "freed_human": "0 B"}
        allowed, reason = is_dev_clean_path(path, env)
        if allowed and (IS_WINDOWS or _has_drive(path)):
            ok2, reason2, _norm = check_deletable(path, protect_extra=protect_extra,
                                                  env=env, check_exists=True)
            if not ok2:
                allowed, reason = False, reason2
        if not allowed:
            one["message"] = reason or "안전장치에 걸려 건너뜁니다."
            results.append(one)
            if progress:
                try:
                    progress(one)
                except Exception:
                    pass
            continue
        info = measure_folder(path)
        one["bytes"] = int(info.get("bytes") or 0)
        if dry_run:
            one["status"] = "done"
            one["freed_bytes"] = one["bytes"]
            one["freed_human"] = human_bytes(one["bytes"])
            one["message"] = "[시험 실행] %s 를 지울 예정이었습니다." % one["freed_human"]
        else:
            ok, message = _remove_path(path, mode=mode, is_dir=True)
            if ok:
                one["status"] = "done"
                one["freed_bytes"] = one["bytes"]
                one["freed_human"] = human_bytes(one["bytes"])
                one["message"] = "%s 정리했습니다." % one["freed_human"]
            else:
                one["status"] = "failed"
                one["message"] = message or "지우지 못했습니다."
        results.append(one)
        if progress:
            try:
                progress(one)
            except Exception:
                pass
    freed = int(sum(int(r.get("freed_bytes") or 0) for r in results))
    deleted = len([r for r in results if r.get("status") == "done"])
    failed = len([r for r in results if r.get("status") == "failed"])
    return {
        "executed_at": now_local_iso(),
        "mode": mode,
        "folders": len(results),
        "deleted_count": deleted,
        "failed_count": failed,
        "freed_bytes": freed,
        "freed_human": human_bytes(freed),
        "results": results,
    }


# ---------------------------------------------------------------------------
# 중복 파일 · 옛날 설치파일 (v1.0.3)
#
#   이름에 (1)·복사본이 붙었다는 것만으로 중복이라고 하지 않는다.
#   크기와 SHA256 해시가 실제로 같을 때만 '같은 파일'로 묶는다.
# ---------------------------------------------------------------------------

COPY_MARKER_RE = re.compile(r"(\(\d+\)|\[\d+\]|-\s*(복사본|copy|사본)|_\d+$|\bcopy\b)",
                            re.IGNORECASE)

DUP_SKIP_WALK_NAMES = frozenset((
    "$recycle.bin", "system volume information", "windows", "program files",
    "program files (x86)", "programdata", "appdata", ".git", ".svn", ".hg",
    "node_modules", "google 드라이브", "google drive", "내 드라이브", "my drive",
))


def duplicate_root_candidates(env=None):
    """중복·설치파일을 찾아볼 자리(있는지와 상관없이 정해 둔 이름 그대로)."""
    env = os.environ if env is None else env
    prof = user_profile(env)
    if not prof:
        return []
    cands = [join_path(prof, name) for name in ("Downloads", "Desktop", "Documents")]
    cands += [join_path(prof, "OneDrive", name)
              for name in ("Downloads", "Desktop", "Documents")]
    out = []
    seen = set()
    for path in cands:
        key = win_norm(path)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(path)
    return out


def duplicate_roots(env=None):
    """중복·설치파일을 찾아볼 자리(사용자의 다운로드·바탕 화면·문서)."""
    out = []
    for path in duplicate_root_candidates(env):
        try:
            if os.path.isdir(path):
                out.append(path)
        except OSError:
            continue
    return out


def _is_cloud_placeholder(st):
    """OneDrive 같은 구름 전용 파일인지(읽으면 그제서야 내려받는 파일)."""
    attrs = getattr(st, "st_file_attributes", 0) or 0
    return bool(attrs & (0x1000 | 0x400000))   # OFFLINE | RECALL_ON_DATA_ACCESS


def _collect_files(roots, budget=DUP_BUDGET_SECONDS, min_bytes=1):
    """(파일 목록, 시간이 모자랐는지) — 바로가기는 따라가지 않는다."""
    started = time.time()
    files = []
    truncated = False
    for root in roots or []:
        if truncated and time.time() - started > budget:
            break
        for dirpath, dirnames, filenames in os.walk(root, topdown=True,
                                                    onerror=lambda e: None):
            if time.time() - started > budget:
                truncated = True
                break
            keep = []
            for name in dirnames:
                full = os.path.join(dirpath, name)
                if name.lower() in DUP_SKIP_WALK_NAMES:
                    continue
                try:
                    if os.path.islink(full):
                        continue
                except OSError:
                    continue
                keep.append(name)
            dirnames[:] = keep
            for name in filenames:
                full = os.path.join(dirpath, name)
                try:
                    if os.path.islink(full):
                        continue
                    st = os.lstat(full)
                except OSError:
                    continue
                size = int(st.st_size)
                if size < max(1, int(min_bytes)):
                    continue
                if _is_cloud_placeholder(st):
                    continue
                files.append({"path": full, "name": name, "size": size,
                              "mtime": float(st.st_mtime)})
                if len(files) >= DUP_MAX_FILES:
                    truncated = True
                    break
            if len(files) >= DUP_MAX_FILES:
                break
    return files, truncated


def file_sha256(path, max_seconds=None):
    """파일의 SHA256(읽을 수 없으면 빈 문자열)."""
    digest = hashlib.sha256()
    started = time.time()
    try:
        with open(path, "rb") as f:
            while True:
                if max_seconds and time.time() - started > max_seconds:
                    return ""
                chunk = f.read(DUP_HASH_CHUNK)
                if not chunk:
                    break
                digest.update(chunk)
    except Exception:
        return ""
    return digest.hexdigest()


def _copy_marker_rank(name):
    return 1 if COPY_MARKER_RE.search(str(name or "")) else 0


def _file_entry(f, reason=""):
    days = None
    if f.get("mtime"):
        days = round((time.time() - float(f["mtime"])) / 86400.0, 1)
    size = int(f.get("size") or 0)
    return {"id": "", "path": f.get("path"), "name": f.get("name"),
            "size_bytes": size, "size_human": human_bytes(size),
            "modified_at": _fmt_mtime(f.get("mtime")), "days_old": days,
            "age": human_age(days), "reason": reason}


def _duplicate_groups(files, min_bytes=DUP_MIN_BYTES, budget=DUP_BUDGET_SECONDS):
    """크기와 SHA256 이 모두 같은 파일만 묶는다(이름만 비슷한 것은 묶지 않는다)."""
    started = time.time()
    by_size = {}
    for f in files or []:
        if int(f.get("size") or 0) < int(min_bytes):
            continue
        by_size.setdefault(int(f["size"]), []).append(f)
    groups = []
    for size in sorted(by_size, reverse=True):
        bucket = by_size[size]
        if len(bucket) < 2:
            continue
        if time.time() - started > budget:
            break
        by_hash = {}
        for f in bucket:
            digest = file_sha256(f["path"])
            if not digest:
                continue
            by_hash.setdefault(digest, []).append(f)
        for digest, same in by_hash.items():
            if len(same) < 2:
                continue
            same = sorted(same, key=lambda x: (_copy_marker_rank(x["name"]),
                                               float(x.get("mtime") or 0),
                                               len(str(x["name"]))))
            keep = same[0]
            copies = same[1:]
            groups.append({
                "id": "",
                "hash": digest,
                "size_bytes": size,
                "size_human": human_bytes(size),
                "keep": _file_entry(keep, reason="원본으로 둡니다"),
                "copies": [_file_entry(c, reason="원본과 내용이 같은 파일")
                           for c in copies],
                "copies_count": len(copies),
                "wasted_bytes": size * len(copies),
                "wasted_human": human_bytes(size * len(copies)),
            })
    groups.sort(key=lambda g: -int(g["wasted_bytes"]))
    for index, group in enumerate(groups):
        group["id"] = "dup%d" % (index + 1)
        for j, copy in enumerate(group["copies"]):
            copy["id"] = "%s-c%d" % (group["id"], j + 1)
    return groups


def _old_installer_items(files, days=OLD_INSTALLER_DAYS):
    """30일 넘게 쓰지 않은 설치·압축 파일(.exe .msi .apk .zip .7z)."""
    cutoff = time.time() - float(days) * 86400.0
    items = []
    for f in files or []:
        name = str(f.get("name") or "")
        ext = os.path.splitext(name)[1].lower()
        if ext not in OLD_INSTALLER_EXTS:
            continue
        if float(f.get("mtime") or 0) > cutoff:
            continue
        entry = _file_entry(f, reason="%d일 넘게 쓰지 않은 설치·압축 파일" % int(days))
        entry["ext"] = ext
        items.append(entry)
    items.sort(key=lambda x: -int(x["size_bytes"]))
    for index, item in enumerate(items):
        item["id"] = "old%d" % (index + 1)
    return items


def duplicate_and_installers(env=None, roots=None, min_bytes=DUP_MIN_BYTES,
                            days=OLD_INSTALLER_DAYS, budget=DUP_BUDGET_SECONDS,
                            max_groups=50, max_installers=60):
    """중복 사본과 옛날 설치파일을 한 번에 찾는다."""
    env = os.environ if env is None else env
    roots = duplicate_roots(env) if roots is None else list(roots)
    files, truncated = _collect_files(roots, budget=budget)
    groups = _duplicate_groups(files, min_bytes=min_bytes, budget=budget)
    installers = _old_installer_items(files, days=days)
    wasted = int(sum(int(g.get("wasted_bytes") or 0) for g in groups))
    inst_bytes = int(sum(int(i.get("size_bytes") or 0) for i in installers))
    return {
        "status": "ok",
        "scanned_at": now_local_iso(),
        "roots": roots,
        "scanned_files": len(files),
        "truncated": bool(truncated),
        "bytes_scanned": int(sum(int(f.get("size") or 0) for f in files)),
        "days": int(days),
        "min_bytes": int(min_bytes),
        "extensions": list(OLD_INSTALLER_EXTS),
        "duplicates": {
            "groups": groups[:int(max_groups)],
            "group_count": len(groups),
            "copies_count": int(sum(len(g.get("copies") or []) for g in groups)),
            "total_wasted_bytes": wasted,
            "total_wasted_human": human_bytes(wasted),
        },
        "old_installers": {
            "items": installers[:int(max_installers)],
            "count": len(installers),
            "total_bytes": inst_bytes,
            "total_human": human_bytes(inst_bytes),
        },
        "reclaimable_bytes": wasted + inst_bytes,
        "reclaimable_human": human_bytes(wasted + inst_bytes),
    }


def is_duplicate_clean_path(path, env=None):
    """(허용여부, 이유). 다운로드·바탕 화면·문서 안의 파일만 지울 수 있다."""
    env = os.environ if env is None else env
    norm = win_norm(expand_win_vars(str(path or ""), env))
    if not norm:
        return False, "경로가 비어 있습니다."
    if ".git" in [p for p in norm.split("\\") if p]:
        return False, ".git 폴더는 지울 수 없습니다."
    for root in duplicate_root_candidates(env):
        rn = win_norm(root)
        if rn and norm != rn and _is_under(norm, rn):
            return True, ""
    return False, "다운로드·바탕 화면·문서 폴더 안의 파일만 지울 수 있습니다."


def _has_identical_copy(path, roots, budget=DUP_VERIFY_BUDGET_SECONDS):
    """(확인여부, 이유). 같은 크기·같은 SHA256 파일이 실제로 더 있는지 다시 확인한다."""
    try:
        size = int(os.path.getsize(path))
    except OSError:
        return False, "파일을 읽을 수 없습니다."
    digest = file_sha256(path)
    if not digest:
        return False, "해시를 계산하지 못했습니다."
    started = time.time()
    for root in roots or []:
        for dirpath, dirnames, filenames in os.walk(root, topdown=True,
                                                    onerror=lambda e: None):
            if time.time() - started > budget:
                return False, "시간이 모자라 중복 여부를 확인하지 못했습니다."
            dirnames[:] = [d for d in dirnames if d.lower() not in DUP_SKIP_WALK_NAMES]
            for name in filenames:
                full = os.path.join(dirpath, name)
                if os.path.normcase(os.path.abspath(full)) == os.path.normcase(os.path.abspath(path)):
                    continue
                try:
                    if os.path.islink(full) or int(os.path.getsize(full)) != size:
                        continue
                except OSError:
                    continue
                if file_sha256(full) == digest:
                    return True, ""
    return False, "같은 내용의 다른 파일이 확인되지 않아 지우지 않습니다(중복이 아닐 수 있음)."


def clean_duplicate_files(paths, mode="recycle", dry_run=False, env=None,
                         verify=False, protect_extra=(), progress=None, roots=None):
    """고른 중복 사본·옛날 설치파일을 휴지통으로 옮기거나 지운다."""
    if mode not in ("recycle", "purge"):
        mode = "recycle"
    env = os.environ if env is None else env
    if roots is None:
        roots = duplicate_roots(env)
    results = []
    for raw in paths or []:
        path = tidy_path(str(raw or ""), env)
        one = {"path": path, "mode": mode, "status": "skipped", "message": "",
               "bytes": 0, "freed_bytes": 0, "freed_human": "0 B"}
        allowed, reason = is_duplicate_clean_path(path, env)
        if allowed and (IS_WINDOWS or _has_drive(path)):
            ok2, reason2, _norm = check_deletable(path, protect_extra=protect_extra,
                                                  env=env, check_exists=True)
            if not ok2:
                allowed, reason = False, reason2
        if allowed:
            try:
                if not os.path.isfile(path):
                    allowed, reason = False, "파일이 아닙니다."
            except OSError:
                allowed, reason = False, "파일을 확인하지 못했습니다."
        if allowed and verify:
            okv, why = _has_identical_copy(path, roots)
            if not okv:
                allowed, reason = False, why
        if not allowed:
            one["message"] = reason or "안전장치에 걸려 건너뜁니다."
            results.append(one)
            if progress:
                try:
                    progress(one)
                except Exception:
                    pass
            continue
        try:
            size = int(os.path.getsize(path))
        except OSError:
            size = 0
        one["bytes"] = size
        if dry_run:
            one["status"] = "done"
            one["freed_bytes"] = size
            one["freed_human"] = human_bytes(size)
            one["message"] = "[시험 실행] %s 를 지울 예정이었습니다." % one["freed_human"]
        else:
            ok, message = _remove_path(path, mode=mode, is_dir=False)
            if ok:
                one["status"] = "done"
                one["freed_bytes"] = size
                one["freed_human"] = human_bytes(size)
                one["message"] = "%s 정리했습니다." % one["freed_human"]
            else:
                one["status"] = "failed"
                one["message"] = message or "지우지 못했습니다."
        results.append(one)
        if progress:
            try:
                progress(one)
            except Exception:
                pass
    freed = int(sum(int(r.get("freed_bytes") or 0) for r in results))
    deleted = len([r for r in results if r.get("status") == "done"])
    failed = len([r for r in results if r.get("status") == "failed"])
    return {
        "executed_at": now_local_iso(),
        "mode": mode,
        "files": len(results),
        "deleted_count": deleted,
        "failed_count": failed,
        "freed_bytes": freed,
        "freed_human": human_bytes(freed),
        "results": results,
    }


# ---------------------------------------------------------------------------
# RAM 쾌적화 (v1.0.3)
#
#   지금 RAM 사용률과 남은 메모리를 보여 주고, 버튼 한 번으로
#   브라우저·프로그램 캐시 비우기 + 프로세스 워킹셋 정리(EmptyWorkingSet)를 한다.
#   프로세스를 끝내는 일은 사용자가 따로 고른 것만 하고, 핵심 프로세스 25+종은 그대로 막는다.
# ---------------------------------------------------------------------------

ALL_PROCESS_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
try {
  $list = @()
  foreach ($p in (Get-Process -ErrorAction SilentlyContinue)) {
    $mem = 0
    try { $mem = [math]::Round(([double]$p.WorkingSet64 / 1MB), 1) } catch {}
    $list += [pscustomobject]@{ name = [string]$p.ProcessName; pid = [int]$p.Id; mem_mb = $mem }
  }
  $result = [pscustomobject]@{ ok = $true; items = $list; message = '' }
} catch {
  $result = [pscustomobject]@{ ok = $false; items = @(); message = [string]$_.Exception.Message }
}
$json = ConvertTo-Json -InputObject $result -Depth 4 -Compress
[System.IO.File]::WriteAllText('{OUT}', $json, (New-Object System.Text.UTF8Encoding($false)))
"""


def ram_status():
    """지금 RAM 사용률·사용 가능 메모리."""
    info = {"total_bytes": 0, "available_bytes": 0, "used_bytes": 0,
            "percent_used": 0.0, "source": "", "checked_at": now_local_iso()}
    if IS_WINDOWS:
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong),
                            ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            mem = MEMORYSTATUSEX()
            mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                total = int(mem.ullTotalPhys)
                avail = int(mem.ullAvailPhys)
                info.update({"total_bytes": total, "available_bytes": avail,
                             "used_bytes": max(0, total - avail),
                             "percent_used": float(mem.dwMemoryLoad),
                             "source": "GlobalMemoryStatusEx"})
        except Exception as exc:
            info["error"] = str(exc)[:200]
    if not info["total_bytes"]:
        total = 0
        avail = 0
        try:
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        total = int(line.split()[1]) * 1024
                    elif line.startswith("MemAvailable:"):
                        avail = int(line.split()[1]) * 1024
        except Exception:
            total = 0
        if total:
            info.update({"total_bytes": total, "available_bytes": avail,
                         "used_bytes": max(0, total - avail),
                         "percent_used": round(max(0, total - avail) * 100.0 / total, 1),
                         "source": "meminfo"})
    for key in ("total", "available", "used"):
        info[key + "_human"] = human_bytes(info.get(key + "_bytes") or 0)
    info["status"] = "ok" if info["total_bytes"] else "unsupported"
    info["free_percent"] = (round(float(info["available_bytes"]) * 100.0 / info["total_bytes"], 1)
                            if info["total_bytes"] else 0.0)
    return info


def get_all_processes(timeout=90):
    """이름·PID·메모리 목록(워킹셋 정리 대상 고르기용)."""
    if not IS_WINDOWS:
        return {"status": "unsupported", "items": [], "note": "Windows 전용"}
    data, err = run_ps_json(ALL_PROCESS_SCRIPT, timeout=timeout)
    if data is None:
        return {"status": "error", "items": [], "error": err}
    if not data.get("ok"):
        return {"status": "error", "items": [], "error": data.get("message", "")}
    items = []
    for row in _as_list(data.get("items")):
        try:
            pid = int(row.get("pid"))
        except (TypeError, ValueError):
            continue
        items.append({"name": str(row.get("name") or ""), "pid": pid,
                      "mem_mb": float(row.get("mem_mb") or 0)})
    return {"status": "ok", "items": items, "count": len(items)}


def empty_working_sets(pids, dry_run=False):
    """프로세스 워킹셋 정리(psapi.EmptyWorkingSet). 실패는 예외 없이 건너뛴다."""
    wanted = []
    for raw in pids or []:
        try:
            wanted.append(int(raw))
        except (TypeError, ValueError):
            continue
    result = {"status": "skipped", "attempted": 0, "succeeded": 0, "failed": 0,
              "skipped_protected": 0, "message": "", "errors": []}
    # 핵심 PID(0·4)와 이 프로그램 자신은 무슨 일이 있어도 건드리지 않는다.
    safe_pids = []
    for pid in wanted:
        if pid in PROTECTED_PIDS or pid == os.getpid():
            result["skipped_protected"] += 1
            continue
        safe_pids.append(pid)
    wanted = safe_pids
    if dry_run:
        result["status"] = "done"
        result["attempted"] = len(wanted)
        result["message"] = "[시험 실행] 프로세스 %d개의 워킹셋을 정리할 예정이었습니다." % len(wanted)
        return result
    if not IS_WINDOWS:
        result["message"] = "Windows 전용 기능이라 건너뜁니다."
        return result
    try:
        import ctypes
        from ctypes import wintypes
    except Exception as exc:
        result["message"] = "ctypes를 쓸 수 없습니다: %s" % exc
        return result
    try:
        psapi = ctypes.WinDLL("psapi")
        kernel32 = ctypes.WinDLL("kernel32")
        psapi.EmptyWorkingSet.argtypes = [wintypes.HANDLE]
        psapi.EmptyWorkingSet.restype = wintypes.BOOL
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
    except Exception as exc:
        result["message"] = "Windows 메모리 함수를 준비하지 못했습니다: %s" % str(exc)[:200]
        return result
    for pid in wanted:
        handle = None
        for access in (0x0100 | 0x0400, 0x0100 | 0x1000):
            try:
                handle = kernel32.OpenProcess(access, False, int(pid))
            except Exception:
                handle = None
            if handle:
                break
        if not handle:
            result["failed"] += 1
            continue
        try:
            ok = bool(psapi.EmptyWorkingSet(handle))
        except Exception as exc:
            ok = False
            if len(result["errors"]) < 5:
                result["errors"].append("%s: %s" % (pid, str(exc)[:80]))
        finally:
            try:
                kernel32.CloseHandle(handle)
            except Exception:
                pass
        result["attempted"] += 1
        if ok:
            result["succeeded"] += 1
        else:
            result["failed"] += 1
    result["status"] = "done"
    result["message"] = "워킹셋 정리: 성공 %d개 · 실패 %d개 · 건너뜀(핵심) %d개" % (
        result["succeeded"], result["failed"], result["skipped_protected"])
    return result


def ram_boost_candidates(env=None, limit=RAM_CANDIDATE_LIMIT,
                         min_mb=RAM_CANDIDATE_MIN_MB, procs=None):
    """메모리를 많이 쓰는 '비핵심' 프로그램 후보(사용자가 골라야만 끝낸다)."""
    env = os.environ if env is None else env
    data = procs if procs is not None else get_all_processes()
    out = []
    for row in data.get("items") or []:
        name = str(row.get("name") or "")
        pid = row.get("pid")
        mem = float(row.get("mem_mb") or 0)
        if mem < float(min_mb):
            continue
        if is_protected_process(name, pid, env)[0]:
            continue
        out.append({"name": name, "pid": pid, "mem_mb": mem,
                    "mem_human": "%.0f MB" % mem})
    out.sort(key=lambda x: -float(x["mem_mb"]))
    return out[:int(limit)]


def ram_boost(clear_cache=True, kill_pids=None, dry_run=False, env=None, progress=None):
    """원클릭 RAM 쾌적화. 실행 전후 사용 가능 메모리를 그대로 보여 준다."""
    env = os.environ if env is None else env
    if progress:
        try:
            progress("지금 RAM 상태를 확인하는 중…")
        except Exception:
            pass
    before = ram_status()
    cache_summary = None
    steps = []
    if clear_cache:
        targets = [t for t in scan_temp_targets(env)
                   if t.get("kind") == "cache" and t.get("cleanable")]
        if targets:
            cache_summary = clean_temp_targets([t["path"] for t in targets], mode="purge",
                                               dry_run=dry_run, env=env)
            steps.append({"step": "cache",
                          "ok": True,
                          "message": "브라우저·프로그램 캐시 %d곳에서 %s 정리"
                                     % (int(cache_summary.get("folders") or 0),
                                        cache_summary.get("freed_human") or "0 B")})
        else:
            steps.append({"step": "cache", "ok": True, "message": "비울 캐시가 없습니다."})
    procs = get_all_processes()
    pids = []
    for row in procs.get("items") or []:
        pid = row.get("pid")
        if is_protected_process(row.get("name"), pid, env)[0]:
            continue
        try:
            pids.append(int(pid))
        except (TypeError, ValueError):
            continue
    working = empty_working_sets(pids, dry_run=dry_run)
    steps.append({"step": "working_set", "ok": working.get("status") == "done",
                  "message": working.get("message") or ""})
    killed = []
    for raw in kill_pids or []:
        try:
            pid = int(raw)
        except (TypeError, ValueError):
            continue
        info = pid_info(pid) or {}
        name = str(info.get("name") or "")
        one = kill_process(pid, name, dry_run=dry_run, env=env)
        killed.append({"pid": pid, "name": name or "(이름 확인 안 됨)",
                       "status": one.get("status"), "message": one.get("message")})
    if not dry_run:
        time.sleep(1.2)          # 윈도우가 메모리를 정리할 시간을 잠깐 준다
    after = ram_status()
    freed = int(after.get("available_bytes") or 0) - int(before.get("available_bytes") or 0)
    bits = ["RAM 사용률 %.0f%% → %.0f%%" % (float(before.get("percent_used") or 0),
                                          float(after.get("percent_used") or 0)),
            "사용 가능 %s → %s" % (before.get("available_human") or "-",
                                 after.get("available_human") or "-")]
    if freed > 0:
        bits.append("%s 늘었습니다" % human_bytes(freed))
    else:
        bits.append("늘어난 여유는 없습니다(이미 충분하거나 다른 프로그램이 다시 씀)")
    if cache_summary and int(cache_summary.get("freed_bytes") or 0):
        bits.append("캐시 %s 정리" % cache_summary.get("freed_human"))
    if int(working.get("succeeded") or 0):
        bits.append("워킹셋 %d개 정리" % int(working.get("succeeded") or 0))
    done_kills = [k for k in killed if k.get("status") == "done"]
    if done_kills:
        bits.append("프로그램 %d개 종료" % len(done_kills))
    return {
        "status": "done",
        "executed_at": now_local_iso(),
        "mode": "dry_run" if dry_run else "boost",
        "before": before,
        "after": after,
        "freed_bytes": freed,
        "freed_human": human_bytes(freed) if freed > 0 else "0 B",
        "cache": cache_summary,
        "working_set": working,
        "killed": killed,
        "steps": steps,
        "message": " · ".join(bits),
    }


# ---------------------------------------------------------------------------
# 응급 복구 (DNS 초기화 · 탐색기 재시작 · 시스템 파일 검사)
# ---------------------------------------------------------------------------

def _decode_bytes(raw):
    data = raw or b""
    for encoding in ("utf-8", "cp949", "mbcs"):
        try:
            return data.decode(encoding)
        except Exception:
            continue
    return data.decode("utf-8", "replace")


def _run_cmd(args, timeout=60):
    """명령 하나를 조용히 실행한다. (종료코드, 표준출력, 표준에러)"""
    try:
        proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except FileNotFoundError:
        return -1, "", "명령을 찾지 못했습니다: %s" % (args[0] if args else "")
    except subprocess.TimeoutExpired:
        return -1, "", "응답이 없습니다(시간 초과 %d초)." % int(timeout)
    except Exception as exc:
        return -1, "", str(exc)
    return (int(proc.returncode), _decode_bytes(proc.stdout).strip(),
            _decode_bytes(proc.stderr).strip())


def flush_dns(timeout=40):
    """인터넷 주소(DNS) 캐시를 비운다 — ipconfig /flushdns."""
    if not IS_WINDOWS:
        return {"status": "skipped", "ok": False, "output": "",
                "message": "Windows 전용 기능입니다."}
    code, out, err = _run_cmd(["ipconfig", "/flushdns"], timeout=timeout)
    output = (out or err or "")[-800:]
    ok = code == 0
    return {
        "status": "done" if ok else "failed",
        "ok": ok,
        "returncode": code,
        "output": output,
        "message": ("DNS 캐시를 비웠습니다." if ok else
                    "DNS 캐시를 비우지 못했습니다(코드 %s). %s" % (code, (err or out)[:200])),
    }


def explorer_running():
    if not IS_WINDOWS:
        return False
    code, out, _err = _run_cmd(["tasklist", "/fi", "imagename eq explorer.exe", "/nh"],
                               timeout=20)
    return code == 0 and "explorer.exe" in (out or "").lower()


def restart_explorer(timeout=40):
    """탐색기(작업 표시줄·바탕 화면)를 껐다 켠다."""
    if not IS_WINDOWS:
        return {"status": "skipped", "ok": False,
                "message": "Windows 전용 기능입니다."}
    _run_cmd(["taskkill", "/f", "/im", "explorer.exe"], timeout=20)
    try:
        time.sleep(1.0)
    except Exception:
        pass
    if explorer_running():
        return {"status": "done", "ok": True,
                "message": "탐색기를 다시 시작했습니다(윈도우가 스스로 켰습니다)."}
    try:
        subprocess.Popen(["explorer.exe"], close_fds=True)
    except Exception as exc:
        return {"status": "failed", "ok": False,
                "message": ("탐색기를 다시 켜지 못했습니다: %s\n"
                            "Ctrl+Shift+Esc → 파일 → 새 작업 실행 → explorer.exe 를 해 보세요."
                            % exc)}
    for _ in range(12):
        try:
            time.sleep(0.5)
        except Exception:
            pass
        if explorer_running():
            return {"status": "done", "ok": True,
                    "message": "탐색기를 다시 켰습니다(화면이 한 번 깜빡이는 것이 정상입니다)."}
    return {"status": "failed", "ok": False,
            "message": ("탐색기를 다시 켰지만 확인하지 못했습니다. 작업 표시줄이 안 보이면 "
                        "Ctrl+Shift+Esc → 파일 → 새 작업 실행 → explorer.exe 를 실행해 주세요.")}


def is_admin():
    if not IS_WINDOWS:
        return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def open_sfc_console(elevate=True):
    """sfc /scannow 를 새 창에서 실행한다(관리자 권한이 없으면 UAC 로 올린다)."""
    if not IS_WINDOWS:
        return {"status": "skipped", "ok": False, "message": "Windows 전용 기능입니다."}
    new_console = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    if is_admin():
        try:
            subprocess.Popen(["cmd.exe", "/k", "sfc /scannow"], creationflags=new_console)
        except Exception as exc:
            return {"status": "failed", "ok": False,
                    "message": "검사 창을 열지 못했습니다: %s" % exc}
        return {"status": "done", "ok": True, "elevated": False,
                "message": ("새 창에서 Windows 시스템 파일 검사를 시작했습니다. "
                            "10~30분 걸리고, 끝날 때까지 그 창을 닫지 마세요.")}
    if not elevate:
        return {"status": "skipped", "ok": False,
                "message": ("시스템 파일 검사는 관리자 권한이 필요합니다. "
                            "이 프로그램을 [관리자 권한으로 실행]한 뒤 다시 눌러 주세요.")}
    try:
        import ctypes
        code = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe",
                                                   "/k sfc /scannow", None, 1)
    except Exception as exc:
        return {"status": "failed", "ok": False,
                "message": "관리자 권한 창을 열지 못했습니다: %s" % exc}
    if int(code) > 32:
        return {"status": "done", "ok": True, "elevated": True,
                "message": ("관리자 권한 확인 창이 뜨면 [예]를 눌러 주세요. "
                            "그 창에서 시스템 파일 검사가 시작됩니다(10~30분).")}
    return {"status": "failed", "ok": False,
            "message": "관리자 권한 창을 열지 못했습니다(코드 %s)." % int(code)}


# ---------------------------------------------------------------------------
# 용량·오류 경고 (상단 배너)
# ---------------------------------------------------------------------------

def _system_disk(disks, env=None):
    env = os.environ if env is None else env
    want = (_env_path(env, "SystemDrive") or "C:").lower().rstrip("\\")
    fallback = None
    for disk in disks or []:
        root = str(disk.get("root") or "")
        drive = ntpath.splitdrive(root)[0].lower().rstrip("\\")
        if disk.get("kind") not in (None, "fixed"):
            continue
        if fallback is None:
            fallback = disk
        if drive and drive == want:
            return disk
    return fallback


def _repeating_events(events, min_count=EVENT_REPEAT_WARN_COUNT, limit=3):
    counts = {}
    for item in (events or {}).get("items") or []:
        source = str(item.get("source") or "?")
        event_id = str(item.get("event_id") or "?")
        key = (source, event_id)
        counts[key] = counts.get(key, 0) + 1
    repeats = [(key, count) for key, count in counts.items() if count >= int(min_count)]
    repeats.sort(key=lambda pair: -pair[1])
    out = []
    for (source, event_id), count in repeats[:limit]:
        out.append({"source": source, "event_id": event_id, "count": count})
    return out


def collect_alerts(disks, events, env=None):
    """디스크 여유 공간과 반복 오류를 보고 상단 경고를 만든다."""
    alerts = []
    disk = _system_disk(disks, env)
    disk_info = {}
    if disk:
        free = int(disk.get("free_bytes") or 0)
        total = int(disk.get("total_bytes") or 0)
        percent = (free * 100.0 / total) if total else 0.0
        disk_info = {"root": disk.get("root"), "free_bytes": free,
                     "total_bytes": total, "free_percent": round(percent, 1),
                     "free_human": human_bytes(free), "total_human": human_bytes(total)}
        if free < DISK_FREE_MIN_BYTES or percent < DISK_FREE_MIN_PERCENT:
            alerts.append({
                "code": "disk_low",
                "level": "critical",
                "title": "디스크 여유 공간이 부족합니다",
                "message": ("%s 디스크 여유 공간이 %s 남았습니다(전체 %s). "
                            "20GB·10%%보다 적어 PC가 느려지거나 프로그램 설치·업데이트가 "
                            "실패할 수 있습니다. 아래 [찌꺼기 청소] 탭에서 임시 파일을 먼저 비워 보세요."
                            % (disk.get("root"), human_bytes(free), human_bytes(total))),
                "detail": disk_info,
            })
        elif free < DISK_WATCH_BYTES:
            alerts.append({
                "code": "disk_watch",
                "level": "warning",
                "title": "디스크 여유 공간을 지켜보세요",
                "message": ("%s 디스크 여유 공간이 %s 남았습니다(전체 %s, %s%%). "
                            "20GB 아래로 내려가기 전에 정리해 두면 좋습니다."
                            % (disk.get("root"), human_bytes(free), human_bytes(total),
                               round(percent, 1))),
                "detail": disk_info,
            })

    event_info = {}
    status = str((events or {}).get("status") or "")
    if status == "ok":
        total_events = int((events or {}).get("total") or 0)
        repeats = _repeating_events(events)
        event_info = {"total": total_events, "days": (events or {}).get("days"),
                      "repeats": repeats}
        if total_events >= EVENT_ERROR_WARN_TOTAL:
            alerts.append({
                "code": "event_many",
                "level": "warning",
                "title": "윈도우 오류 기록이 많습니다",
                "message": ("최근 %s일 동안 오류·심각 기록이 %d건입니다. 같은 문제가 되풀이되고 "
                            "있을 수 있습니다. 진단 보고서를 보내 주시면 원인을 찾아 드리겠습니다."
                            % ((events or {}).get("days") or 7, total_events)),
                "detail": event_info,
            })
        if repeats:
            top = repeats[0]
            alerts.append({
                "code": "event_repeat",
                "level": "warning",
                "title": "같은 오류가 반복되고 있습니다",
                "message": ("'%s' 오류(%s)가 %d번 반복됐습니다. "
                            "진단 보고서를 보내 주시면 정확한 원인을 짚어 드리겠습니다."
                            % (top.get("source"), top.get("event_id"), top.get("count"))),
                "detail": event_info,
            })

    level = "ok"
    for alert in alerts:
        if alert.get("level") == "critical":
            level = "critical"
            break
        if alert.get("level") == "warning":
            level = "warning"
    return {
        "level": level,
        "checked_at": now_local_iso(),
        "alerts": alerts,
        "disk": disk_info,
        "event": event_info,
        "thresholds": {
            "disk_free_min_bytes": DISK_FREE_MIN_BYTES,
            "disk_free_min_percent": DISK_FREE_MIN_PERCENT,
            "event_error_warn_total": EVENT_ERROR_WARN_TOTAL,
            "event_repeat_warn_count": EVENT_REPEAT_WARN_COUNT,
        },
    }


def quick_health(env=None):
    """진단 전체를 돌리지 않고 디스크·오류만 빠르게 확인한다(켤 때 배너용)."""
    try:
        disks = get_disks()
    except Exception:
        disks = []
    try:
        events = get_event_errors()
    except Exception as exc:
        events = {"status": "error", "items": [], "total": None, "error": str(exc)}
    return collect_alerts(disks, events, env)


def alert_banner_text(health, max_items=2):
    """배너에 넣을 짧은 글. 경고가 없으면 빈 문자열."""
    alerts = (health or {}).get("alerts") or []
    if not alerts:
        return ""
    lines = []
    for alert in alerts[:max_items]:
        head = "⚠ " if alert.get("level") == "critical" else "· "
        lines.append(head + str(alert.get("message") or alert.get("title") or ""))
    if len(alerts) > max_items:
        lines.append("· 그 밖에 경고 %d건 (진단 보고서를 보내면 자세히 확인합니다)"
                     % (len(alerts) - max_items))
    return "\n".join(lines)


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
        "admin": is_admin(),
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
                 include_processes=True, include_events=True, include_leftovers=True):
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

    # v1.0.3 — 개발·AI 찌꺼기 / 중복·설치파일 / RAM 상태도 보고서에 담는다.
    if include_leftovers:
        if progress:
            try:
                progress("개발·AI 찌꺼기를 찾는 중…")
            except Exception:
                pass
        dev = dev_leftover_items()
    else:
        dev = {"status": "skipped", "items": []}
    dev_block = {
        "status": dev.get("status"),
        "scanned_at": dev.get("scanned_at"),
        "count": dev.get("count"),
        "total_bytes": dev.get("total_bytes"),
        "total_human": dev.get("total_human"),
        "truncated": dev.get("truncated"),
        "min_bytes": DEV_REPORT_MIN_BYTES,
        "roots": dev.get("roots") or [],
        "safety_labels": DEV_SAFETY_LABELS,
        "items": [
            {"id": it.get("id"), "label": it.get("label"), "path": it.get("path"),
             "bytes": it.get("bytes"), "size_human": it.get("size_human"),
             "files": it.get("files"), "safety": it.get("safety"),
             "safety_label": it.get("safety_label"),
             "modified_at": it.get("modified_at"), "age": it.get("age"),
             "note": it.get("note"), "kind": it.get("kind"),
             "deletable": it.get("deletable")}
            for it in (dev.get("items") or [])
            if int(it.get("bytes") or 0) >= DEV_REPORT_MIN_BYTES
        ][:DEV_REPORT_TOP],
    }

    if include_leftovers:
        if progress:
            try:
                progress("중복 파일·옛날 설치파일을 찾는 중…")
            except Exception:
                pass
        dup = duplicate_and_installers(budget=45.0, max_groups=15, max_installers=20)
    else:
        dup = {"status": "skipped"}
    dup_block = {
        "status": dup.get("status"),
        "scanned_at": dup.get("scanned_at"),
        "roots": dup.get("roots"),
        "scanned_files": dup.get("scanned_files"),
        "truncated": dup.get("truncated"),
        "days": dup.get("days"),
        "reclaimable_bytes": dup.get("reclaimable_bytes"),
        "reclaimable_human": dup.get("reclaimable_human"),
        "duplicates": dup.get("duplicates"),
        "old_installers": dup.get("old_installers"),
    }
    memory = ram_status()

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
    health = collect_alerts(disks, events)
    for alert in health.get("alerts") or []:
        warnings.append(str(alert.get("message") or alert.get("title") or ""))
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
        "dev_ai_leftovers": dev_block,
        "duplicate_and_installers": dup_block,
        "memory": memory,
        "processes": processes,
        "startup": startup,
        "event_errors_7d": events,
        "alerts": health.get("alerts") or [],
        "health": health,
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

    actions = normalize_actions(raw.get("actions") or raw.get("처방"), env=env)
    return {
        "schema": raw.get("schema") or SCHEMA_COMMAND,
        "schema_version": raw.get("schema_version") or SCHEMA_VERSION,
        "command_id": str(raw.get("command_id") or ""),
        "issued_at": str(raw.get("issued_at") or ""),
        "diagnosis_summary": summary,
        "items": items,
        "actions": actions,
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

def run_powershell_file(script, timeout=120):
    """PowerShell 스크립트를 임시 .ps1 파일로 만들어 실행한다(긴 스크립트용).

    -EncodedCommand 는 길이 제한(약 32KB)에 걸릴 수 있어, 임시파일을 많이 다룰 때는
    이쪽으로 넘긴다.
    """
    if not IS_WINDOWS:
        return False, "", "Windows 전용 기능입니다."
    tmpdir = tempfile.mkdtemp(prefix="cm-psf-")
    path = os.path.join(tmpdir, "do.ps1")
    try:
        with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
            f.write(str(script))
        cmd = ["powershell.exe", "-NoProfile", "-NonInteractive", "-STA",
               "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", path]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return False, "", "PowerShell 응답이 없습니다(시간 초과 %d초)." % timeout
    except Exception as exc:
        return False, "", str(exc)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    out = _decode_bytes(proc.stdout).strip()
    err = _decode_bytes(proc.stderr).strip()
    if proc.returncode != 0:
        return False, out, err or ("PowerShell 종료 코드 %d" % proc.returncode)
    return True, out, err


def _recycle_via_powershell(entries, timeout=None):
    """entries: [{'id','path','is_dir'}] → ({id: (ok, message)}, 오류메시지)"""
    if not IS_WINDOWS:
        return {}, "Windows가 아니어서 휴지통을 사용할 수 없습니다."
    if not entries:
        return {}, ""
    parsed = {}
    errors = []
    # 명령줄 길이 제한을 피하려고 한 번에 100개씩 나누어 실행한다.
    for start in range(0, len(entries), RECYCLE_CHUNK):
        chunk = entries[start:start + RECYCLE_CHUNK]
        script = build_recycle_script(chunk)
        if len(script) > RECYCLE_SCRIPT_LIMIT:
            ok, out, err = run_powershell_file(script, timeout=timeout or 180)
        else:
            ok, out, err = run_powershell(
                script, timeout=timeout or min(900, 90 + 20 * max(1, len(chunk))))
        for key, value in parse_recycle_output(out).items():
            parsed[key] = value
        if not ok:
            errors.append(err or "PowerShell 실행 실패")
    if not parsed:
        return {}, (errors[0] if errors else "휴지통 처리 결과를 받지 못했습니다.")
    return parsed, (errors[0] if errors else "")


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
# 통합 처방전 (pc_command.json 의 actions)
#
# v1.0.1 의 items(휴지통으로 옮길 항목)는 그대로 두고, 그 옆에 actions 를 더한다.
# actions 가 없는 예전 지시서는 v1.0.1 과 똑같이 동작한다(하위 호환).
#
#   actions: [
#     {"type": "clean_temp", "mode": "recycle", "paths": ["%TEMP%"]},
#     {"type": "disable_startup", "name": "OneDrive", "location": "HKCU\\Run"},
#     {"type": "enable_startup",  "name": "OneDrive"},
#     {"type": "kill_process", "pid": 8123, "name": "chrome"},
#     {"type": "flush_dns"}
#   ]
# ---------------------------------------------------------------------------

ACTION_TYPES = ("clean_temp", "disable_startup", "enable_startup", "kill_process", "flush_dns",
                "clean_dev_cache", "clean_duplicates", "ram_boost")
ACTION_MAX = 50

ACTION_TYPE_LABELS = {
    "clean_temp": "임시 파일 정리",
    "disable_startup": "시작 프로그램 끄기",
    "enable_startup": "시작 프로그램 다시 켜기",
    "kill_process": "프로세스 끝내기",
    "flush_dns": "인터넷 DNS 캐시 비우기",
    "clean_dev_cache": "개발·AI 찌꺼기 정리",
    "clean_duplicates": "중복·옛날 설치파일 정리",
    "ram_boost": "RAM 쾌적화",
}


def _action_type_of(entry):
    if isinstance(entry, str):
        return str(entry).strip().lower().replace("-", "_").replace(" ", "_")
    if isinstance(entry, dict):
        for key in ("type", "action", "종류", "처방"):
            value = entry.get(key)
            if value:
                return str(value).strip().lower().replace("-", "_").replace(" ", "_")
    return ""


def _action_paths(entry):
    raw = entry.get("paths")
    if raw is None:
        raw = entry.get("path") or entry.get("경로")
    if raw is None:
        return []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    out = []
    for item in raw:
        text = tidy_path(str(item or ""))
        if text:
            out.append(text)
    return out


FOLDER_KIND_WORDS = ("folder", "startup_folder", "folder_shortcut", "shortcut",
                     "폴더", "시작프로그램 폴더", "바로가기")
REGISTRY_KIND_WORDS = ("registry", "reg", "run", "레지스트리")


def startup_folder_label(target, env=None):
    """시작프로그램 폴더 경로에 붙는 이름(사용자/공용). 모르면 '시작프로그램 폴더'."""
    env = os.environ if env is None else env
    norm = win_norm(target)
    if norm:
        for label, folder, _scope in startup_folder_paths(env):
            base = win_norm(folder)
            if norm == base or _is_under(norm, base):
                return label
    return "시작프로그램 폴더"


def _startup_kind_of(entry):
    """레지스트리 항목인지 시작프로그램 폴더 항목인지 판단한다.

    v1.0.5 — 비서가 보낸 처방전은 kind("folder"/"registry")를 적어 보낸다. 그것을
    보지 않고 location 만 보면, 시작프로그램 폴더 항목(location = C:\\Users\\...\\Startup,
    path = ...\\xxx.vbs)이 레지스트리로 잘못 잡혀 '알 수 없는 시작프로그램 위치'로 막힌다.
    """
    explicit = str(entry.get("kind") or entry.get("종류") or "").strip().lower()
    location = str(entry.get("location") or entry.get("위치") or "").strip()
    path = str(entry.get("path") or entry.get("경로") or "").strip()
    loc_low = location.lower()
    # 레지스트리 위치에는 드라이브 문자(:)가 들어가지 않는다. location 이 폴더 경로면 폴더 항목.
    if loc_low in FOLDER_KIND_WORDS:
        return "folder"
    if location and (":" in loc_low or "\\startup" in loc_low or loc_low.endswith("\\시작프로그램")):
        return "folder"
    if explicit in FOLDER_KIND_WORDS:
        return "folder"
    if explicit in REGISTRY_KIND_WORDS:
        return "registry"
    if location and ("\\run" in loc_low or loc_low.startswith(("hkcu", "hklm", "hkcr", "hku"))):
        return "registry"
    if path and not location:
        return "folder"
    return "registry"


def _normalize_location(value):
    text = str(value or "").strip()
    if not text:
        return r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
    for loc, label, _scope, _toggle in STARTUP_REGISTRY_LOCATIONS:
        if text.lower() in (label.lower(), loc.lower()):
            return loc
    if text.lower() in ("hkcu\\run", "hkcu_run", "run", "사용자 run"):
        return r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
    return text


def normalize_action(entry, index=0, env=None):
    """처방 한 줄을 화면에 쓸 수 있는 꼴로 다듬는다. 알아볼 수 없으면 None."""
    if not isinstance(entry, (str, dict)):
        return None
    if isinstance(entry, str):
        entry = {"type": entry}
    kind = _action_type_of(entry)
    if not kind:
        return None
    action_id = entry.get("id")
    if action_id is None or str(action_id).strip() == "":
        action_id = "a%d" % (index + 1)
    action = {
        "id": str(action_id),
        "type": kind,
        "title": ACTION_TYPE_LABELS.get(kind, "알 수 없는 처방(%s)" % kind),
        "detail": "",
        "params": {},
        "safety": "check",
        "default_checked": False,
        "executable": False,
        "blocked_reason": "",
        "reason": str(entry.get("reason") or entry.get("이유") or ""),
    }
    if kind not in ACTION_TYPES:
        action["title"] = "알 수 없는 처방: %s" % kind
        action["blocked_reason"] = "이 버전이 모르는 처방 종류입니다."
        return action

    raw_default = entry.get("default_checked")
    if isinstance(raw_default, bool):
        action["default_checked"] = raw_default

    if kind == "clean_temp":
        mode = str(entry.get("mode") or entry.get("방식") or "recycle").strip().lower()
        if mode in ("purge", "delete", "지우기", "바로", "permanent"):
            mode = "purge"
        else:
            mode = "recycle"
        paths = _action_paths(entry)
        accepted = []
        rejected = []
        for path in paths:
            if is_temp_clean_path(path, env):
                accepted.append(path)
            else:
                rejected.append(path)
        if paths and not accepted:
            action["blocked_reason"] = ("임시·캐시 폴더가 아닌 경로라 실행하지 않습니다: %s"
                                        % ", ".join(rejected[:3]))
        action["params"] = {"mode": mode, "paths": accepted}
        action["safety"] = "safe" if mode == "recycle" else "check"
        label = "휴지통으로" if mode == "recycle" else "바로 지우기"
        if accepted:
            action["detail"] = "대상 %d곳 · %s" % (len(accepted), label)
        else:
            action["detail"] = "대상: 임시 파일·브라우저 캐시 전체 · %s" % label
        if rejected:
            action["detail"] += " (임시 폴더가 아닌 %d곳은 제외)" % len(rejected)
        action["executable"] = bool(accepted) or not paths
        return action

    if kind in ("disable_startup", "enable_startup"):
        name = str(entry.get("name") or entry.get("이름") or "").strip()
        kind_of = _startup_kind_of(entry)
        location = _normalize_location(entry.get("location") or entry.get("위치"))
        path = str(entry.get("path") or entry.get("경로") or "").strip()
        label = (startup_location_label(location) if kind_of == "registry"
                 else startup_folder_label(path or location, env))
        action["params"] = {"name": name, "location": location, "kind": kind_of, "path": path,
                            "location_label": label}
        if not name and not path:
            action["blocked_reason"] = "무엇을 켜거나 끌지(이름)가 없습니다."
            return action
        if kind_of == "folder" and not path:
            action["blocked_reason"] = "시작프로그램 폴더 항목은 바로가기 경로(path)가 필요합니다."
            return action
        blocked, reason = startup_name_blocked(name or os.path.basename(path))
        if blocked:
            action["blocked_reason"] = reason
        if kind_of == "registry":
            allowed, why = startup_registry_toggle_allowed(location)
            if not allowed:
                action["blocked_reason"] = why
        if kind == "enable_startup":
            action["safety"] = "safe"
        if action["blocked_reason"]:
            return action
        action["executable"] = True
        action["detail"] = "%s (%s)" % (name or os.path.basename(path),
                                        label)
        return action

    if kind == "kill_process":
        name = str(entry.get("name") or entry.get("이름") or "").strip()
        raw_pid = entry.get("pid")
        try:
            pid = int(raw_pid)
        except (TypeError, ValueError):
            pid = None
        action["params"] = {"pid": pid, "name": name}
        if pid is None:
            action["blocked_reason"] = "PID가 없습니다."
            return action
        if not name:
            action["blocked_reason"] = "프로세스 이름이 없습니다(PID만으로는 끝내지 않습니다)."
            return action
        protected, reason = is_protected_process(name, pid, env)
        if protected:
            action["blocked_reason"] = reason
            return action
        action["executable"] = True
        action["detail"] = "%s (PID %d)" % (name, pid)
        return action

    # v1.0.3 — 개발·AI 찌꺼기 / 중복·설치파일 / RAM 쾌적화
    if kind == "clean_dev_cache":
        mode = str(entry.get("mode") or entry.get("방식") or "recycle").strip().lower()
        if mode in ("purge", "delete", "지우기", "바로", "permanent"):
            mode = "purge"
        else:
            mode = "recycle"
        bucket = str(entry.get("safety") or entry.get("grade") or entry.get("등급") or "").strip().lower()
        if bucket in ("안전", "safe", "안전한"):
            bucket = "safe"
        elif bucket in ("주의", "check", "확인"):
            bucket = "check"
        else:
            bucket = "safe"          # 등급을 안 적으면 안전 등급만
        paths = _action_paths(entry)
        accepted = []
        rejected = []
        for path in paths:
            ok, _why = is_dev_clean_path(path, env)
            if ok:
                accepted.append(path)
            else:
                rejected.append(path)
        action["params"] = {"mode": mode, "paths": accepted, "safety": bucket}
        action["safety"] = "safe" if mode == "recycle" else "check"
        label = "휴지통으로" if mode == "recycle" else "바로 지우기"
        if accepted:
            action["detail"] = "대상 %d곳 · %s" % (len(accepted), label)
        else:
            action["detail"] = "%s 등급 개발·AI 캐시 전체 · %s" % (
                DEV_SAFETY_LABELS.get(bucket, bucket), label)
        if rejected:
            action["detail"] += " (정해 둔 자리가 아닌 %d곳은 제외)" % len(rejected)
        if paths and not accepted:
            action["blocked_reason"] = "개발·AI 찌꺼기로 정해 둔 폴더가 아니라 실행하지 않습니다."
            return action
        action["executable"] = True
        return action

    if kind == "clean_duplicates":
        mode = str(entry.get("mode") or entry.get("방식") or "recycle").strip().lower()
        if mode in ("purge", "delete", "지우기", "바로", "permanent"):
            mode = "purge"
        else:
            mode = "recycle"
        paths = _action_paths(entry)
        accepted = []
        rejected = []
        for path in paths:
            ok, _why = is_duplicate_clean_path(path, env)
            if ok:
                accepted.append(path)
            else:
                rejected.append(path)
        action["params"] = {"mode": mode, "paths": accepted, "verify": True}
        action["safety"] = "safe" if mode == "recycle" else "check"
        if not paths:
            action["blocked_reason"] = "지울 파일 경로가 없습니다."
            return action
        label = "휴지통으로" if mode == "recycle" else "바로 지우기"
        action["detail"] = "중복·옛날 설치파일 %d개 · %s" % (len(accepted), label)
        if rejected:
            action["detail"] += " (다운로드·바탕 화면·문서 밖 %d개 제외)" % len(rejected)
        if not accepted:
            action["blocked_reason"] = "다운로드·바탕 화면·문서 폴더 안의 파일만 지울 수 있습니다."
            return action
        action["executable"] = True
        return action

    if kind == "ram_boost":
        clear_cache = entry.get("clear_cache")
        if not isinstance(clear_cache, bool):
            clear_cache = True
        action["params"] = {"clear_cache": clear_cache}
        action["safety"] = "safe"
        action["detail"] = "브라우저 캐시 비우기 + 프로세스 워킹셋 정리"
        if not IS_WINDOWS:
            action["detail"] += " (이 PC에서는 Windows 전용)"
        action["executable"] = True
        return action

    # flush_dns
    action["safety"] = "safe"
    action["detail"] = "ipconfig /flushdns"
    if not IS_WINDOWS:
        action["detail"] += " (이 PC에서는 Windows 전용)"
    action["executable"] = True
    return action


def normalize_actions(raw_actions, env=None, limit=ACTION_MAX):
    """지시서의 actions 배열을 목록으로. 형식이 조금 달라도 받아 준다."""
    if raw_actions is None:
        return []
    if isinstance(raw_actions, (str, dict)):
        raw_actions = [raw_actions]
    if not isinstance(raw_actions, list):
        return []
    out = []
    for index, entry in enumerate(raw_actions):
        if len(out) >= limit:
            break
        try:
            action = normalize_action(entry, index, env)
        except Exception as exc:
            log_line("처방 한 줄 해석 실패: %s" % exc)
            continue
        if action is not None:
            out.append(action)
    return out


def execute_action(action, dry_run=False, env=None):
    """처방 한 줄 실행. 돌려주는 값: {"status": "done"|"failed"|"skipped", ...}"""
    action = action or {}
    kind = str(action.get("type") or "")
    result = {
        "id": str(action.get("id") or ""),
        "type": kind,
        "title": str(action.get("title") or ACTION_TYPE_LABELS.get(kind, kind)),
        "status": "skipped",
        "message": "",
        "freed_bytes": 0,
    }
    if not action.get("executable"):
        result["message"] = action.get("blocked_reason") or "안전장치에 걸려 실행하지 않습니다."
        return result
    params = action.get("params") or {}
    try:
        if kind == "clean_temp":
            mode = str(params.get("mode") or "recycle")
            paths = params.get("paths") or []
            if not paths:
                paths = [t["path"] for t in scan_temp_targets(env) if t.get("cleanable")]
            if not paths:
                result["status"] = "done"
                result["message"] = "지울 임시 파일이 없습니다."
                return result
            summary = clean_temp_targets(paths, mode=mode, dry_run=dry_run, env=env)
            result["freed_bytes"] = int(summary.get("freed_bytes") or 0)
            if dry_run:
                result["status"] = "done"
                result["message"] = ("[시험 실행] %d곳에서 %s 를 지울 예정이었습니다."
                                     % (summary.get("folders", 0), summary.get("freed_human")))
            else:
                result["status"] = "done" if summary.get("deleted_count") else "skipped"
                result["message"] = ("%d곳 %d개 %s 정리 (건너뜀 %d개)"
                                     % (summary.get("folders", 0), summary.get("deleted_count"),
                                        summary.get("freed_human"), summary.get("failed_count")))
            return result

        if kind in ("disable_startup", "enable_startup"):
            item = {
                "kind": params.get("kind") or "registry",
                "name": params.get("name") or "",
                "location": params.get("location") or "",
                "location_label": params.get("location_label") or "",
                "path": params.get("path") or "",
            }
            if kind == "disable_startup":
                if dry_run:
                    result["status"] = "done"
                    result["message"] = "[시험 실행] %s 를 끌 예정이었습니다." % item["name"]
                    return result
                one = disable_startup_item(item, env=env)
            else:
                item["from_backup"] = True
                if dry_run:
                    result["status"] = "done"
                    result["message"] = "[시험 실행] %s 를 다시 켤 예정이었습니다." % item["name"]
                    return result
                one = enable_startup_item(item, env=env)
            result["status"] = one.get("status") or "failed"
            result["message"] = one.get("message") or ""
            return result

        if kind == "kill_process":
            one = kill_process(params.get("pid"), params.get("name"), dry_run=dry_run, env=env)
            result["status"] = one.get("status") or "failed"
            result["message"] = one.get("message") or ""
            return result

        if kind == "flush_dns":
            if dry_run:
                result["status"] = "done"
                result["message"] = "[시험 실행] ipconfig /flushdns 를 실행할 예정이었습니다."
                return result
            one = flush_dns()
            result["status"] = one.get("status") or "failed"
            result["message"] = one.get("message") or ""
            return result

        if kind == "clean_dev_cache":
            mode = str(params.get("mode") or "recycle")
            paths = params.get("paths") or []
            if not paths:
                bucket = str(params.get("safety") or "safe")
                found = dev_leftover_items(env) or {}
                paths = [it.get("path") for it in (found.get("items") or [])
                         if it.get("safety") == bucket and it.get("deletable")]
            if not paths:
                result["status"] = "done"
                result["message"] = "정리할 개발·AI 찌꺼기가 없습니다."
                return result
            summary = clean_dev_leftovers(paths, mode=mode, dry_run=dry_run, env=env)
            result["freed_bytes"] = int(summary.get("freed_bytes") or 0)
            if dry_run:
                result["status"] = "done"
                result["message"] = ("[시험 실행] %d곳 %s 를 지울 예정이었습니다."
                                     % (summary.get("folders", 0), summary.get("freed_human")))
            else:
                result["status"] = "done" if summary.get("deleted_count") else "skipped"
                result["message"] = ("%d곳 %s 정리 (실패 %d곳)"
                                     % (summary.get("deleted_count", 0),
                                        summary.get("freed_human"),
                                        summary.get("failed_count", 0)))
            return result

        if kind == "clean_duplicates":
            mode = str(params.get("mode") or "recycle")
            paths = params.get("paths") or []
            if not paths:
                result["message"] = "지울 파일 경로가 없습니다."
                return result
            summary = clean_duplicate_files(paths, mode=mode, dry_run=dry_run, env=env,
                                            verify=bool(params.get("verify", True)))
            result["freed_bytes"] = int(summary.get("freed_bytes") or 0)
            if dry_run:
                result["status"] = "done"
                result["message"] = ("[시험 실행] %d개 %s 를 지울 예정이었습니다."
                                     % (summary.get("deleted_count", 0),
                                        summary.get("freed_human")))
            else:
                result["status"] = "done" if summary.get("deleted_count") else "skipped"
                result["message"] = ("%d개 %s 정리 (실패 %d개)"
                                     % (summary.get("deleted_count", 0),
                                        summary.get("freed_human"),
                                        summary.get("failed_count", 0)))
            return result

        if kind == "ram_boost":
            one = ram_boost(clear_cache=bool(params.get("clear_cache", True)),
                            dry_run=dry_run, env=env)
            result["status"] = "done"
            result["message"] = one.get("message") or ""
            result["freed_bytes"] = max(0, int(one.get("freed_bytes") or 0))
            return result
    except Exception as exc:
        log_line("처방 실행 실패(%s): %s" % (kind, exc))
        result["status"] = "failed"
        result["message"] = str(exc)
        return result
    result["message"] = "이 버전이 모르는 처방입니다: %s" % kind
    return result


def empty_action_result():
    return {"executed_at": now_local_iso(), "mode": "actions", "requested_count": 0,
            "succeeded_count": 0, "failed_count": 0, "skipped_count": 0,
            "total_freed_bytes": 0, "total_freed_human": "0 B", "results": []}


def execute_actions(actions, dry_run=False, env=None, progress=None):
    """고른 처방들을 차례로 실행하고 결과를 모은다."""
    results = []
    for action in actions or []:
        one = execute_action(action, dry_run=dry_run, env=env)
        results.append(one)
        if progress:
            try:
                progress(one)
            except Exception:
                pass
    done = [r for r in results if r.get("status") == "done"]
    failed = [r for r in results if r.get("status") == "failed"]
    skipped = [r for r in results if r.get("status") == "skipped"]
    freed = int(sum(int(r.get("freed_bytes") or 0) for r in done))
    return {
        "executed_at": now_local_iso(),
        "mode": "dry_run" if dry_run else "actions",
        "requested_count": len(results),
        "succeeded_count": len(done),
        "failed_count": len(failed),
        "skipped_count": len(skipped),
        "total_freed_bytes": freed,
        "total_freed_human": human_bytes(freed),
        "results": results,
    }


def empty_deletion_result(mode="recycle_bin"):
    return {"executed_at": now_local_iso(), "mode": mode, "requested_count": 0,
            "succeeded_count": 0, "failed_count": 0, "skipped_count": 0,
            "total_freed_bytes": 0, "total_freed_human": "0 B", "results": []}


def run_prescription(items, actions, share_dir=None, program_dir=None, dry_run=False,
                     progress=None, env=None):
    """휴지통 이동(items)과 추가 조치(actions)를 한 번에 실행하고 결과를 합친다.

    맨 위쪽 키(mode·results·total_freed_bytes …)는 v1.0.1 과 같은 뜻으로 두어,
    예전 방식으로 읽는 쪽도 그대로 쓸 수 있게 한다.
    """
    items = items or []
    actions = actions or []
    if items:
        deletion = execute_deletions(items, share_dir, program_dir, dry_run=dry_run, env=env)
    else:
        deletion = empty_deletion_result("dry_run" if dry_run else "recycle_bin")
    if actions:
        action_result = execute_actions(actions, dry_run=dry_run, env=env)
    else:
        action_result = empty_action_result()

    combined = dict(deletion)
    combined["deletions"] = deletion
    combined["actions"] = action_result
    combined["action_results"] = action_result.get("results") or []
    combined["actions_succeeded_count"] = action_result.get("succeeded_count", 0)
    combined["actions_failed_count"] = action_result.get("failed_count", 0)
    combined["actions_skipped_count"] = action_result.get("skipped_count", 0)
    combined["actions_freed_bytes"] = action_result.get("total_freed_bytes", 0)
    combined["acted_at"] = now_local_iso()
    if items and actions:
        combined["mode"] = "dry_run+actions" if dry_run else "recycle_bin+actions"
    elif actions:
        combined["mode"] = "dry_run" if dry_run else "actions"
    return combined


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

    # --- v1.0.2: 시작 프로그램 끄기·다시 켜기 (가짜 레지스트리로 시험) ---

    class _FakeRegistry(object):
        available = True

        def __init__(self):
            self.data = {}

        def list_values(self, location):
            return list(self.data.get(location, []))

        def list_subkeys(self, location):
            return list(self.data.get("sub:" + location, []))

        def set_value(self, location, name, value, kind=1):
            self.data.setdefault(location, []).append((str(name), str(value), int(kind)))
            return True, ""

        def delete_value(self, location, name):
            self.data[location] = [v for v in self.data.get(location, []) if v[0] != name]
            return True, ""

    fake = _FakeRegistry()
    run_loc = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
    fake.data[run_loc] = [("OneDrive", '"C:\\Users\\bgl73\\OneDrive.exe" /background', 1)]
    start_data = get_startup_items(env=env, backend=fake)
    check("시작프로그램 읽기", len(start_data["run_registry"]) == 1, start_data["run_registry"])
    first_item = (start_data["run_registry"] or [{}])[0]
    check("사용자 Run 은 끌 수 있음", first_item.get("toggle_allowed") is True, first_item)
    off = disable_startup_item(first_item, env=env, backend=fake)
    check("시작프로그램 끄기", off.get("status") == "done", off)
    check("끄면 원래 자리에서 사라짐", not fake.data.get(run_loc), fake.data.get(run_loc))
    after = get_startup_items(env=env, backend=fake)
    check("꺼 둔 항목으로 보임", len(after["disabled"]) == 1, after["disabled"])
    again = enable_startup_item((after["disabled"] or [{}])[0], env=env, backend=fake)
    check("시작프로그램 다시 켜기", again.get("status") == "done", again)
    check("다시 켜면 원래 자리로", len(fake.data.get(run_loc) or []) == 1, fake.data.get(run_loc))
    fake2 = _FakeRegistry()
    fake2.data[r"HKLM\Software\Microsoft\Windows\CurrentVersion\Run"] = [("X", "x.exe", 1)]
    hklm_data = get_startup_items(env=env, backend=fake2)
    check("공용(HKLM) 항목은 끄기 막힘",
          (hklm_data["run_registry"] or [{}])[0].get("toggle_allowed") is False,
          hklm_data["run_registry"])

    # --- v1.0.2: 핵심 프로세스 종료 차단 ---
    check("차단: explorer", is_protected_process("explorer.exe", 1234)[0])
    check("차단: svchost", is_protected_process("svchost.exe", 1000)[0])
    check("차단: System(PID 4)", is_protected_process("System", 4)[0])
    check("차단: lsass", is_protected_process("lsass.exe", 700)[0])
    check("허용: notepad", not is_protected_process("notepad", 4321)[0])
    check("차단: 이 프로그램 자신", is_protected_process("python", os.getpid())[0])
    check("PID 4 종료 시도 차단", kill_process(4, "System", dry_run=True)["status"] == "skipped")
    check("일반 프로세스 시험 실행", kill_process(4321, "notepad", dry_run=True)["status"] == "done")

    # --- v1.0.2: 설치된 프로그램 목록 ---
    fake3 = _FakeRegistry()
    uninst_base = r"HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall"
    fake3.data["sub:" + uninst_base] = ["{GUID-1}", "{GUID-2}"]
    fake3.data[uninst_base + "\\{GUID-1}"] = [
        ("DisplayName", "테스트 프로그램", 1),
        ("DisplayVersion", "1.2.3", 1),
        ("EstimatedSize", 524288, 4),
        ("InstallDate", "20260102", 1),
        ("UninstallString", "MsiExec.exe /I{GUID-1}", 1),
    ]
    fake3.data[uninst_base + "\\{GUID-2}"] = [("DisplayName", "숨김", 1),
                                               ("SystemComponent", 1, 4)]
    apps = list_installed_programs(backend=fake3)
    check("설치 앱 목록(SystemComponent 제외)", apps["count"] == 1, apps)
    first_app = (apps["items"] or [{}])[0]
    check("설치 앱 용량", first_app.get("size_bytes") == 524288 * 1024, first_app.get("size_bytes"))
    check("설치 앱 설치일", first_app.get("install_date") == "2026-01-02",
          first_app.get("install_date"))
    check("설치 앱 제거 명령", first_app.get("uninstall_allowed") is True, first_app.get("block_reason"))
    msi_parts, _msi_why = uninstall_arguments({"uninstall_string": "MsiExec.exe /I{ABC}"})
    check("msiexec /I 를 /X 로", bool(msi_parts) and "/X{ABC}" in msi_parts, msi_parts)
    check("따옴표 명령 나누기",
          split_windows_command(r'"C:\Program Files\a.exe" /x "b c"')
          == [r"C:\Program Files\a.exe", "/x", "b c"],
          split_windows_command(r'"C:\Program Files\a.exe" /x "b c"'))

    # --- v1.0.2: 임시 파일 청소 ---
    tmp2 = tempfile.mkdtemp(prefix="cm-temp-")
    try:
        old_file = os.path.join(tmp2, "old.tmp")
        new_file = os.path.join(tmp2, "new.tmp")
        with open(old_file, "wb") as f:
            f.write(b"x" * 2048)
        with open(new_file, "wb") as f:
            f.write(b"y" * 1024)
        past = time.time() - 7200
        os.utime(old_file, (past, past))
        env2 = dict(env)
        env2["TEMP"] = tmp2
        env2["TMP"] = tmp2
        check("임시 폴더 안쪽은 청소 허용", is_temp_clean_path(old_file, env2))
        check("시스템 폴더는 청소 차단", not is_temp_clean_path(r"C:\Windows\System32", env2))
        check("임시 폴더 밖은 청소 차단", not is_temp_clean_path(r"C:\Users\bgl73\Documents", env2))
        measured = scan_temp_targets(env2)
        temp_entry = [t for t in measured if t["path"] == os.path.normpath(tmp2)]
        check("임시 용량 재기", bool(temp_entry) and temp_entry[0]["bytes"] == 3072, temp_entry)
        dry = clean_temp_folder(tmp2, mode="purge", env=env2, dry_run=True)
        check("임시 청소 시험 실행", dry["deleted"] == 1 and os.path.exists(old_file), dry)
        real = clean_temp_folder(tmp2, mode="purge", env=env2)
        check("임시 청소 실제", real["deleted"] == 1 and not os.path.exists(old_file), real)
        check("최근 파일은 남김", os.path.exists(new_file))
    finally:
        shutil.rmtree(tmp2, ignore_errors=True)

    # --- v1.0.2: 용량·오류 경고 ---
    roomy = collect_alerts([{"root": "C:/", "kind": "fixed",
                             "total_bytes": 256 * 1024 ** 3, "free_bytes": 100 * 1024 ** 3}],
                           {"status": "ok", "total": 0, "items": [], "days": 7})
    check("여유 충분하면 경고 없음", roomy["level"] == "ok", roomy)
    tight = collect_alerts([{"root": "C:/", "kind": "fixed",
                             "total_bytes": 256 * 1024 ** 3, "free_bytes": 5 * 1024 ** 3}],
                           {"status": "ok", "total": 0, "items": [], "days": 7})
    check("디스크 부족 경고", tight["level"] == "critical" and bool(tight["alerts"]), tight)
    repeated = collect_alerts([{"root": "C:/", "kind": "fixed",
                                "total_bytes": 256 * 1024 ** 3, "free_bytes": 100 * 1024 ** 3}],
                              {"status": "ok", "total": 60, "days": 7,
                               "items": [{"source": "App", "event_id": 1000}] * 12})
    check("반복 오류 경고",
          any(a.get("code") == "event_repeat" for a in repeated["alerts"]), repeated)

    # --- v1.0.2: 통합 처방전 ---
    recipe = normalize_command({"diagnosis_summary": "처방 시험", "items": [],
                                "actions": [{"type": "flush_dns"},
                                            {"type": "kill_process", "pid": 4321,
                                             "name": "notepad"},
                                            {"type": "kill_process", "pid": 4,
                                             "name": "System"}]},
                               env=env)
    check("처방 파싱 3개", len(recipe["actions"]) == 3, recipe["actions"])
    check("핵심 프로세스 처방은 막힘", recipe["actions"][2].get("executable") is False,
          recipe["actions"][2])
    run_all = run_prescription([], recipe["actions"], env=env, dry_run=True)
    check("통합 처방 실행 결과", run_all["actions"]["requested_count"] == 3 and
          run_all["actions"]["succeeded_count"] == 2, run_all["actions"])
    check("처방 결과 하위 호환 키", all(k in run_all for k in ("mode", "results", "deletions",
                                                           "actions", "total_freed_bytes")),
          sorted(run_all.keys()))
    blocked_recipe = normalize_command({"items": [],
                                        "actions": [{"type": "clean_temp",
                                                      "paths": ["C:\\Windows\\System32"]},
                                                     {"type": "disable_startup", "name": "X",
                                                      "location": "HKLM\\Run"}]},
                                       env=env)
    check("임시 폴더 밖 처방 청소 막힘",
          blocked_recipe["actions"][0].get("executable") is False, blocked_recipe["actions"][0])
    check("공용 시작프로그램 처방 막힘",
          blocked_recipe["actions"][1].get("executable") is False, blocked_recipe["actions"][1])

    # --- v1.0.3: 개발·AI 찌꺼기 ---
    tmp3 = tempfile.mkdtemp(prefix="cm-dev-")
    try:
        dev_env = dict(env)
        dev_env["USERPROFILE"] = tmp3
        dev_env["LOCALAPPDATA"] = os.path.join(tmp3, "AppData", "Local")
        dev_env["APPDATA"] = os.path.join(tmp3, "AppData", "Roaming")
        models = os.path.join(tmp3, ".ollama", "models")
        os.makedirs(models)
        with open(os.path.join(models, "blob.bin"), "wb") as f:
            f.write(b"m" * 4096)
        node_modules = os.path.join(tmp3, "proj", "node_modules")
        os.makedirs(os.path.join(node_modules, "pkg"))
        with open(os.path.join(node_modules, "index.js"), "wb") as f:
            f.write(b"j" * 2048)
        git_dir = os.path.join(tmp3, "proj", ".git", "objects")
        os.makedirs(git_dir)
        with open(os.path.join(git_dir, "pack"), "wb") as f:
            f.write(b"g" * 1024)
        src_dir = os.path.join(tmp3, "proj", "src")
        os.makedirs(src_dir)
        with open(os.path.join(src_dir, "main.py"), "wb") as f:
            f.write(b"s" * 512)
        data = dev_leftover_items(env=dev_env)
        paths = [it["path"] for it in data["items"]]
        check("개발·AI 목록: Ollama 모델 찾기",
              any(p.replace("\\", "/").endswith(".ollama/models") for p in paths), paths)
        check("개발·AI 목록: node_modules 찾기",
              any(p.replace("\\", "/").endswith("node_modules") for p in paths), paths)
        check("개발·AI 목록: .git 은 나오지 않음", not any(".git" in p for p in paths), paths)
        check("개발·AI 목록: 소스 폴더는 나오지 않음",
              not any(p.replace("\\", "/").endswith("/src") for p in paths), paths)
        ollama_item = [it for it in data["items"] if it["label"] == "Ollama AI 모델"]
        check("Ollama 모델은 '주의' 등급", bool(ollama_item) and ollama_item[0]["safety"] == "check",
              ollama_item)
        ok_models, _why = is_dev_clean_path(models, dev_env)
        check("AI 모델 캐시는 지울 수 있음", ok_models)
        ok_git, why_git = is_dev_clean_path(os.path.join(tmp3, "proj", ".git"), dev_env)
        check(".git 은 지울 수 없음", not ok_git, why_git)
        ok_src, why_src = is_dev_clean_path(src_dir, dev_env)
        check("소스 폴더는 지울 수 없음", not ok_src, why_src)
        ok_win, _why_win = is_dev_clean_path("C:\\Windows\\Temp\\x", dev_env)
        check("Windows 폴더는 개발 청소도 막힘", not ok_win)
        ollama_prog = dev_spec_path("LOCALAPPDATA", ("Programs", "Ollama"), dev_env)
        ok_prog, why_prog = is_dev_clean_path(ollama_prog, dev_env)
        check("Ollama 프로그램 본체는 지울 수 없음", not ok_prog, why_prog)
        fake_venv = os.path.join(tmp3, "proj", ".venv")
        os.makedirs(fake_venv)
        ok_venv, why_venv = is_dev_clean_path(fake_venv, dev_env)
        check("pyvenv.cfg 없는 .venv 는 막힘", not ok_venv, why_venv)
        dry_dev = clean_dev_leftovers([models], mode="purge", dry_run=True, env=dev_env)
        check("개발 캐시 시험 실행은 지우지 않음",
              dry_dev["deleted_count"] == 1 and os.path.isdir(models), dry_dev)
        real_dev = clean_dev_leftovers([node_modules], mode="purge", env=dev_env)
        check("개발 캐시 실제 정리", real_dev["deleted_count"] == 1 and
              not os.path.exists(node_modules), real_dev)
        check("소스 폴더는 그대로", os.path.isdir(src_dir))
        check("빈 폴더는 지우지 않아도 오류 없음",
              clean_dev_leftovers([], mode="recycle", env=dev_env)["deleted_count"] == 0)
    finally:
        shutil.rmtree(tmp3, ignore_errors=True)

    # --- v1.0.3: 중복 판정은 크기+해시가 같을 때만 ---
    tmp4 = tempfile.mkdtemp(prefix="cm-dup-")
    try:
        dup_env = dict(env)
        dup_env["USERPROFILE"] = tmp4
        downloads = os.path.join(tmp4, "Downloads")
        os.makedirs(downloads)
        same_a = os.path.join(downloads, "영수증.pdf")
        same_b = os.path.join(downloads, "영수증 (1).pdf")
        diff = os.path.join(downloads, "영수증 (2).pdf")
        for path, payload in ((same_a, b"a" * 4096), (same_b, b"a" * 4096),
                              (diff, b"b" * 4096)):
            with open(path, "wb") as f:
                f.write(payload)
        old_time = time.time() - 40 * 86400
        for path in (same_a, same_b, diff):
            os.utime(path, (old_time, old_time))
        installer = os.path.join(downloads, "setup_old.zip")
        with open(installer, "wb") as f:
            f.write(b"z" * (2 * 1024 * 1024))
        os.utime(installer, (old_time, old_time))
        fresh = os.path.join(downloads, "new.zip")
        with open(fresh, "wb") as f:
            f.write(b"n" * 4096)
        found = duplicate_and_installers(env=dup_env, min_bytes=1024)
        groups = found["duplicates"]["groups"]
        check("중복: 해시가 같은 1쌍만 묶임", len(groups) == 1 and groups[0]["copies_count"] == 1, groups)
        kept = groups[0]["keep"]["name"] if groups else ""
        check("중복: (1)이 붙은 쪽이 사본", kept == "영수증.pdf", kept)
        check("중복: 이름만 비슷하고 내용이 다르면 제외",
              all(c["name"] != "영수증 (2).pdf" for c in (groups[0]["copies"] if groups else [])),
              groups)
        check("옛날 설치파일 1개", found["old_installers"]["count"] == 1, found["old_installers"])
        check("최근 압축파일은 제외",
              all(i["name"] != "new.zip" for i in found["old_installers"]["items"]))
        ok_out, why_out = is_duplicate_clean_path(os.path.join(tmp4, "System32", "x.exe"), dup_env)
        check("중복 정리: 정해 둔 폴더 밖은 막힘", not ok_out, why_out)
        ok_in, _why_in = is_duplicate_clean_path(same_b, dup_env)
        check("중복 정리: 다운로드 안 파일은 허용", ok_in)
        dry_dup = clean_duplicate_files([same_b], mode="purge", dry_run=True, env=dup_env)
        check("중복 정리 시험 실행은 그대로",
              dry_dup["deleted_count"] == 1 and os.path.exists(same_b), dry_dup)
        verify_no = clean_duplicate_files([diff], mode="purge", verify=True, env=dup_env)
        check("해시 확인: 중복 아닌 파일은 지우지 않음",
              verify_no["deleted_count"] == 0 and os.path.exists(diff), verify_no)
        verify_yes = clean_duplicate_files([same_b], mode="purge", verify=True, env=dup_env)
        check("해시 확인: 진짜 중복은 정리",
              verify_yes["deleted_count"] == 1 and not os.path.exists(same_b), verify_yes)
        check("원본은 그대로", os.path.exists(same_a))
    finally:
        shutil.rmtree(tmp4, ignore_errors=True)

    # --- v1.0.3: RAM 쾌적화 ---
    ram = ram_status()
    check("RAM 상태 읽기", ram.get("status") in ("ok", "unsupported"), ram)
    if ram.get("total_bytes"):
        check("RAM 사용률 0~100",
              0 <= float(ram.get("percent_used") or 0) <= 100, ram.get("percent_used"))
    check("워킹셋 정리 시험 실행",
          empty_working_sets([os.getpid(), 4], dry_run=True).get("status") == "done")
    check("워킹셋 정리: 핵심 PID 는 건너뜀",
          empty_working_sets([4], dry_run=False).get("status") in ("done", "skipped"))
    boost = ram_boost(clear_cache=False, dry_run=True, env=env)
    check("RAM 부스트 시험 실행",
          boost.get("status") == "done" and "RAM 사용률" in (boost.get("message") or ""),
          boost.get("message"))
    check("RAM 부스트: 전후 기록", isinstance(boost.get("before"), dict) and
          isinstance(boost.get("after"), dict))

    # --- v1.0.3: 늘어난 처방(clean_dev_cache · clean_duplicates · ram_boost) ---
    dev_action = normalize_action({"type": "clean_dev_cache"}, 0, env=env)
    check("처방: 개발 캐시 정리", dev_action.get("executable") is True and
          (dev_action.get("params") or {}).get("safety") == "safe", dev_action)
    blocked_dev = normalize_action({"type": "clean_dev_cache", "paths": ["C:\\Windows\\System32"]},
                                   0, env=env)
    check("처방: Windows 폴더 개발청소 막힘", blocked_dev.get("executable") is False, blocked_dev)
    dup_action = normalize_action({"type": "clean_duplicates",
                                   "paths": ["C:\\Users\\bgl73\\Downloads\\영수증 (1).pdf"]},
                                  0, env=env)
    check("처방: 중복 정리", dup_action.get("executable") is True, dup_action)
    blocked_dup = normalize_action({"type": "clean_duplicates", "paths": ["C:\\Windows\\a.zip"]},
                                   0, env=env)
    check("처방: 시스템 경로 중복청소 막힘", blocked_dup.get("executable") is False, blocked_dup)
    ram_action = normalize_action({"type": "ram_boost"}, 0, env=env)
    check("처방: RAM 부스트", ram_action.get("executable") is True, ram_action)
    check("처방: RAM 부스트 시험 실행",
          execute_action(ram_action, dry_run=True, env=env).get("status") == "done")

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


def merge_process_rows(data):
    """메모리 TOP 과 CPU TOP 을 PID 기준으로 합쳐 한 목록으로 만든다."""
    if not isinstance(data, dict):
        return []
    rows = []
    seen = set()
    for key in ("top_memory", "top_cpu"):
        for row in data.get(key) or []:
            if not isinstance(row, dict):
                continue
            try:
                pid = int(row.get("pid"))
            except (TypeError, ValueError):
                continue
            if pid in seen:
                continue
            seen.add(pid)
            try:
                mem = float(row.get("mem_mb") or 0)
            except (TypeError, ValueError):
                mem = 0.0
            try:
                cpu = int(row.get("cpu_percent") or 0)
            except (TypeError, ValueError):
                cpu = 0
            rows.append({"pid": pid, "name": str(row.get("name") or ""),
                         "mem_mb": mem, "cpu_percent": cpu,
                         "started": str(row.get("started") or "")})
    rows.sort(key=lambda r: (-r["mem_mb"], -r["cpu_percent"], r["name"].lower()))
    return rows


def process_row_text(row):
    bits = ["%s (PID %d)" % (row.get("name") or "?", int(row.get("pid") or 0)),
            "메모리 %s" % ("%.0f MB" % float(row.get("mem_mb") or 0)),
            "CPU %d%%" % int(row.get("cpu_percent") or 0)]
    if row.get("started"):
        bits.append("시작 " + str(row.get("started")))
    return " · ".join(bits)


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
        self.extra_rows = []
        self.busy = False
        self.proc_busy = False
        self.command_mtime = 0.0
        self.program_dir = os.path.dirname(os.path.abspath(__file__))
        self.health = None
        self.temp_targets = []
        self.temp_rows = []
        self.startup_rows = []
        self.proc_rows = []
        self.app_rows = []
        self.apps = []
        self.app_sort = "size"
        self.dev_data = None
        self.dev_rows = []
        self.dup_data = None
        self.dup_rows = []
        self.ram = None
        self.ram_rows = []
        self.ram_job = False
        self.loaded = {"temp": False, "startup": False, "apps": False,
                       "dev": False, "dup": False, "ram": False}
        self.family = "Malgun Gothic" if IS_WINDOWS else "Helvetica"

        root.title("%s v%s" % (PROGRAM_NAME, PROGRAM_VERSION))
        root.geometry("1120x740")
        root.minsize(900, 600)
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
            family = self.family
            style.configure(".", font=(family, 10), background=BG, foreground=INK)
            style.configure("TFrame", background=BG)
            style.configure("Card.TFrame", background=CARD, relief="flat")
            style.configure("TLabel", background=BG, foreground=INK)
            style.configure("Card.TLabel", background=CARD, foreground=INK)
            style.configure("Muted.TLabel", background=BG, foreground=MUTED)
            style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
            style.configure("Title.TLabel", font=(family, 15, "bold"), background=BG,
                            foreground=INK)
            style.configure("Section.TLabel", font=(family, 11, "bold"), background=CARD,
                            foreground=INK)
            style.configure("TNotebook", background=BG, borderwidth=0)
            style.configure("TNotebook.Tab", font=(family, 10, "bold"), padding=(14, 8))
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

    def _label(self, parent, text, size=10, bold=False, color=None, bg=CARD,
               wrap=980, anchor="w", mono=False):
        family = "Consolas" if (mono and IS_WINDOWS) else ("Courier" if mono else self.family)
        weight = "bold" if bold else "normal"
        return self.tk.Label(parent, text=text, bg=bg, fg=(color or INK), anchor=anchor,
                             justify="left", wraplength=wrap,
                             font=(family, size, weight))

    def _scroll_area(self, parent, height=None):
        tk = self.tk
        wrap = tk.Frame(parent, bg=CARD)
        wrap.pack(fill="both", expand=True, pady=(6, 0))
        canvas = tk.Canvas(wrap, bg=CARD, highlightthickness=0, bd=0)
        scroll = tk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        if height:
            try:
                canvas.configure(height=int(height))
            except Exception:
                pass
        inner = tk.Frame(canvas, bg=CARD)
        window = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda event, c=canvas: self._sync_scroll(c))
        canvas.bind("<Configure>",
                    lambda event, c=canvas, w=window: self._sync_width(c, w, event))
        canvas.bind("<Enter>", lambda event, c=canvas: self._bind_wheel(c))
        canvas.bind("<Leave>", lambda event: self._unbind_wheel())
        return canvas, inner

    def _build(self):
        self._build_header()
        self._build_share_bar()
        # v1.0.4 — 상태 줄을 창 바닥에 먼저 붙인다.
        #   노트북(탭)을 expand=True 로 먼저 붙이면, 창이 좁거나 DPI 배율이 클 때
        #   뒤에 붙인 상태 줄이 0px 로 밀려 사라진다. 바닥 위젯을 먼저 잡아 둔다.
        self.lbl_status = self._label(self.root, "준비되었습니다.", size=10, color=MUTED,
                                      bg=BG, wrap=1040)
        self.lbl_status.pack(side="bottom", fill="x", padx=18, pady=(0, 8))
        self.notebook = self.ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(4, 6))
        self.tab_diag = self.tk.Frame(self.notebook, bg=BG)
        self.tab_clean = self.tk.Frame(self.notebook, bg=BG)
        self.tab_apps = self.tk.Frame(self.notebook, bg=BG)
        try:
            self.notebook.add(self.tab_diag, text="① 진단 · 비서 처방")
            self.notebook.add(self.tab_clean, text="② 찌꺼기 청소 · 응급복구")
            self.notebook.add(self.tab_apps, text="③ 시작프로그램 · 프로세스 · 설치앱")
            self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        except Exception:
            pass
        self._build_diag_tab()
        self._build_clean_tab()
        self._build_apps_tab()

    def _build_header(self):
        tk = self.tk
        head = tk.Frame(self.root, bg=BG)
        head.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head, text="%s v%s" % (PROGRAM_NAME, PROGRAM_VERSION),
                 font=(self.family, 16, "bold"), bg=BG, fg=INK).pack(side="left")
        self.btn_health = tk.Button(head, text="상태 다시 확인", command=self.on_check_health,
                                    bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=4)
        self.btn_health.pack(side="right")
        self.lbl_update = tk.Label(head, text="", bg=BG, fg=MUTED,
                                   font=(self.family, 9))
        self.lbl_update.pack(side="right", padx=(0, 10))
        self.banner = tk.Label(self.root, text="", bg=BG, fg=WARN, anchor="w", justify="left",
                               wraplength=1060, padx=14, pady=0,
                               font=(self.family, 10, "bold"))
        self.banner.pack(fill="x", padx=16)

    def _build_share_bar(self):
        tk = self.tk
        share_card, share_in = self._card(self.root, pad=10)
        share_card.pack(fill="x", padx=16, pady=(4, 6))
        line1 = tk.Frame(share_in, bg=CARD)
        line1.pack(fill="x")
        tk.Label(line1, text="공유함", bg=CARD, fg=INK,
                 font=(self.family, 10, "bold")).pack(side="left")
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

    # ① 진단 · 비서 처방 --------------------------------------------------
    def _build_diag_tab(self):
        tk = self.tk
        parent = self.tab_diag

        diag_card, diag_in = self._card(parent)
        diag_card.pack(fill="x", padx=16, pady=(8, 6))
        row = tk.Frame(diag_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="1. 진단 보고서", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_scan = tk.Button(row, text="진단 보고서 보내기", command=self.on_scan,
                                  bg=ACCENT, fg="white", relief="flat", bd=0,
                                  padx=16, pady=7, font=(self.family, 10, "bold"))
        self.btn_scan.pack(side="right")
        self.progress = self.ttk.Progressbar(diag_in, mode="indeterminate")
        self.progress.pack(fill="x", pady=(8, 4))
        self.lbl_scan = self._label(
            diag_in, "이 PC의 용량·프로그램·오류 기록을 정리해 비서에게 보냅니다. (1~4분)",
            size=10, color=MUTED, wrap=980)
        self.lbl_scan.pack(fill="x")

        # v1.0.4 — 3번 카드(실행 버튼)를 창 바닥에 '먼저' 붙인다.
        #   예전에는 목록 카드(cmd_card)를 fill="both", expand=True 로 먼저 붙여서,
        #   남은 높이를 목록 카드가 다 가져가고 마지막에 붙인 이 카드가 화면 밖으로
        #   밀려 0px 로 잘렸다(DPI 배율이 큰 노트북에서 [선택한 처방 실행] 버튼이 사라짐).
        #   바닥 위젯을 먼저 잡아 두면 창이 아무리 작아도 이 카드는 남는다.
        act_card, act_in = self._card(parent)
        act_card.pack(side="bottom", fill="x", padx=16, pady=(0, 10))
        row3 = tk.Frame(act_in, bg=CARD)
        row3.pack(fill="x")
        tk.Label(row3, text="3. 확인 후 실행", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_run = tk.Button(row3, text="선택한 처방 실행", command=self.on_run_prescription,
                                 bg=ACCENT, fg="white", relief="flat", bd=0, padx=16, pady=7,
                                 font=(self.family, 10, "bold"))
        self.btn_run.pack(side="right")
        self.btn_delete = tk.Button(row3, text="선택 항목 휴지통으로 삭제", command=self.on_delete,
                                    bg=WARN, fg="white", relief="flat", bd=0, padx=14, pady=7,
                                    font=(self.family, 10, "bold"))
        self.btn_delete.pack(side="right", padx=(0, 8))
        self.btn_update = tk.Button(row3, text="업데이트 확인", command=self.on_check_update,
                                    bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=6)
        self.btn_update.pack(side="right", padx=(0, 8))
        self.lbl_selection = self._label(act_in, "선택된 항목이 없습니다.", size=10,
                                         color=MUTED, wrap=1000)
        self.lbl_selection.pack(fill="x", pady=(8, 0))

        cmd_card, cmd_in = self._card(parent)
        cmd_card.pack(fill="both", expand=True, padx=16, pady=(0, 6))
        row2 = tk.Frame(cmd_in, bg=CARD)
        row2.pack(fill="x")
        tk.Label(row2, text="2. 비서가 보낸 처방", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_refresh_cmd = tk.Button(row2, text="지시 새로고침", command=self.on_refresh_command,
                                         bg="#eceff3", fg=INK, relief="flat", bd=0,
                                         padx=12, pady=5)
        self.btn_refresh_cmd.pack(side="right")
        self.lbl_cmd_meta = tk.Label(row2, text="", bg=CARD, fg=MUTED)
        self.lbl_cmd_meta.pack(side="right", padx=(0, 10))

        self.txt_summary = tk.Text(cmd_in, height=3, wrap="word", bd=0, relief="flat",
                                   bg="#fbfcfd", fg=INK, padx=8, pady=6,
                                   font=(self.family, 10))
        self.txt_summary.pack(fill="x", pady=(8, 8))
        self.txt_summary.configure(state="disabled")

        self.canvas, self.items_frame = self._scroll_area(cmd_in)

    # ② 찌꺼기 청소 · 응급복구 ---------------------------------------------
    def _build_clean_tab(self):
        tk = self.tk
        parent = self.tab_clean
        self.clean_notebook = self.ttk.Notebook(parent)
        self.clean_notebook.pack(fill="both", expand=True, padx=10, pady=(6, 4))
        sub_temp = tk.Frame(self.clean_notebook, bg=BG)
        sub_dev = tk.Frame(self.clean_notebook, bg=BG)
        sub_dup = tk.Frame(self.clean_notebook, bg=BG)
        sub_ram = tk.Frame(self.clean_notebook, bg=BG)
        try:
            self.clean_notebook.add(sub_temp, text="임시 파일 · 응급복구")
            self.clean_notebook.add(sub_dev, text="개발·AI 찌꺼기")
            self.clean_notebook.add(sub_dup, text="중복 · 옛날 설치파일")
            self.clean_notebook.add(sub_ram, text="RAM 쾌적화")
            self.clean_notebook.bind("<<NotebookTabChanged>>", self._on_clean_tab_changed)
        except Exception:
            pass
        self._build_temp_section(sub_temp)
        self._build_dev_section(sub_dev)
        self._build_dup_section(sub_dup)
        self._build_ram_section(sub_ram)

    def _on_clean_tab_changed(self, event=None):
        """② 탭 안의 칸이 바뀌면 RAM 상태를 한 번 읽어 온다(아주 빠름)."""
        try:
            index = int(self.clean_notebook.index("current"))
        except Exception:
            return
        if index == 3 and not self.loaded.get("ram"):
            self.on_ram_refresh()

    def _build_temp_section(self, parent):
        tk = self.tk

        # v1.0.4 — 응급 복구 카드를 창 바닥에 '먼저' 붙인다.
        #   목록 카드(expand=True)를 먼저 붙이면 창이 좁거나 DPI 배율이 클 때 이 카드가 0px 로 잘린다.
        fix_card, fix_in = self._card(parent)
        fix_card.pack(side="bottom", fill="x", padx=16, pady=(0, 10))
        row2 = tk.Frame(fix_in, bg=CARD)
        row2.pack(fill="x")
        tk.Label(row2, text="응급 복구 (먹통일 때)", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_flush = tk.Button(row2, text="인터넷 DNS 초기화", command=self.on_flush_dns,
                                   bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=6)
        self.btn_flush.pack(side="right", padx=(6, 0))
        self.btn_explorer = tk.Button(row2, text="탐색기 다시 시작", command=self.on_restart_explorer,
                                      bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=6)
        self.btn_explorer.pack(side="right", padx=(6, 0))
        self.btn_sfc = tk.Button(row2, text="시스템 파일 검사", command=self.on_sfc,
                                 bg="#eceff3", fg=INK, relief="flat", bd=0, padx=12, pady=6)
        self.btn_sfc.pack(side="right")
        self.lbl_repair = self._label(
            fix_in,
            "· DNS 초기화: 인터넷 주소가 안 열릴 때 (ipconfig /flushdns)\n"
            "· 탐색기 다시 시작: 작업 표시줄·바탕 화면이 멈췄을 때 (화면이 한 번 깜빡입니다)\n"
            "· 시스템 파일 검사: 윈도우가 자꾸 오류를 낼 때 (관리자 권한 확인 창이 뜹니다, 10~30분)",
            size=9, color=MUTED, wrap=1000)
        self.lbl_repair.pack(fill="x", pady=(8, 0))

        temp_card, temp_in = self._card(parent)
        temp_card.pack(fill="both", expand=True, padx=16, pady=(8, 6))
        row = tk.Frame(temp_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="임시 파일 · 브라우저 캐시", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_temp_clean = tk.Button(row, text="선택 폴더 비우기", command=self.on_clean_temp,
                                        bg=ACCENT, fg="white", relief="flat", bd=0,
                                        padx=16, pady=7, font=(self.family, 10, "bold"))
        self.btn_temp_clean.pack(side="right")
        self.btn_temp_scan = tk.Button(row, text="용량 새로 재기", command=self.on_scan_temp,
                                       bg="#eceff3", fg=INK, relief="flat", bd=0,
                                       padx=12, pady=6)
        self.btn_temp_scan.pack(side="right", padx=(0, 8))
        self.lbl_temp_total = self._label(temp_in, "아직 재지 않았습니다. [용량 새로 재기]를 눌러 주세요.",
                                          size=10, color=MUTED, wrap=1000)
        self.lbl_temp_total.pack(fill="x", pady=(6, 0))
        self.lbl_temp_note = self._label(
            temp_in,
            "· 지우는 것은 폴더 안의 내용뿐이고 폴더 자체는 남깁니다.\n"
            "· 최근 1시간 안에 쓴 파일과 브라우저가 쓰고 있는 파일은 건너뜁니다(오류 없이).",
            size=9, color=MUTED, wrap=1000)
        self.lbl_temp_note.pack(side="bottom", fill="x", pady=(4, 0))

        self.var_purge = tk.IntVar(value=0)
        tk.Checkbutton(temp_in, text="휴지통에 넣지 않고 바로 지우기 (되살릴 수 없음 — 빠름)",
                       variable=self.var_purge, bg=CARD, activebackground=CARD,
                       font=(self.family, 9)).pack(side="bottom", anchor="w", pady=(6, 0))
        self.temp_canvas, self.temp_frame = self._scroll_area(temp_in, height=170)

    # ②-1 개발·AI 찌꺼기 ----------------------------------------------------
    def _build_dev_section(self, parent):
        tk = self.tk
        dev_card, dev_in = self._card(parent)
        dev_card.pack(fill="both", expand=True, padx=6, pady=6)
        row = tk.Frame(dev_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="개발·AI 찌꺼기 (AI 모델·설치 캐시·빌드 캐시)", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_dev_clean = tk.Button(row, text="선택 항목 정리", command=self.on_clean_dev,
                                       bg=ACCENT, fg="white", relief="flat", bd=0,
                                       padx=16, pady=7, font=(self.family, 10, "bold"))
        self.btn_dev_clean.pack(side="right")
        self.btn_dev_scan = tk.Button(row, text="개발·AI 찌꺼기 찾기", command=self.on_scan_dev,
                                      bg="#eceff3", fg=INK, relief="flat", bd=0,
                                      padx=12, pady=6)
        self.btn_dev_scan.pack(side="right", padx=(0, 8))
        self.lbl_dev_total = self._label(
            dev_in, "아직 찾지 않았습니다. [개발·AI 찌꺼기 찾기]를 눌러 주세요.",
            size=10, color=MUTED, wrap=980)
        self.lbl_dev_total.pack(fill="x", pady=(6, 0))
        # v1.0.4 — 체크박스·안내 줄을 바닥에 먼저 붙여, 목록 칸이 남는 높이를 가져가도 잘리지 않게 한다.
        self.lbl_dev_note = self._label(
            dev_in,
            "· 소스 코드와 .git 은 목록에도 지울 대상에도 넣지 않습니다.\n"
            "· 안전=다시 받으면 그만인 캐시 / 주의=다시 설치·빌드가 필요할 수 있음 / 삭제 금지=프로그램 본체\n"
            "· 휴지통으로 옮기면 사라진 용량은 [휴지통 비우기]를 해야 실제로 늘어납니다.",
            size=9, color=MUTED, wrap=980)
        self.lbl_dev_note.pack(side="bottom", fill="x", pady=(4, 0))

        self.var_dev_purge = tk.IntVar(value=0)
        tk.Checkbutton(dev_in, text="휴지통에 넣지 않고 바로 지우기 (되살릴 수 없음)",
                       variable=self.var_dev_purge, bg=CARD, activebackground=CARD,
                       font=(self.family, 9)).pack(side="bottom", anchor="w", pady=(6, 0))
        self.dev_canvas, self.dev_frame = self._scroll_area(dev_in, height=250)

    # ②-2 중복 · 옛날 설치파일 ---------------------------------------------
    def _build_dup_section(self, parent):
        tk = self.tk
        dup_card, dup_in = self._card(parent)
        dup_card.pack(fill="both", expand=True, padx=6, pady=6)
        row = tk.Frame(dup_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="중복 사본 · 옛날 설치파일 (다운로드·바탕 화면·문서)", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_dup_clean = tk.Button(row, text="선택 파일 정리", command=self.on_clean_dup,
                                       bg=ACCENT, fg="white", relief="flat", bd=0,
                                       padx=16, pady=7, font=(self.family, 10, "bold"))
        self.btn_dup_clean.pack(side="right")
        self.btn_dup_scan = tk.Button(row, text="중복·설치파일 찾기", command=self.on_scan_dup,
                                      bg="#eceff3", fg=INK, relief="flat", bd=0,
                                      padx=12, pady=6)
        self.btn_dup_scan.pack(side="right", padx=(0, 8))
        self.lbl_dup_total = self._label(
            dup_in, "아직 찾지 않았습니다. [중복·설치파일 찾기]를 눌러 주세요.",
            size=10, color=MUTED, wrap=980)
        self.lbl_dup_total.pack(fill="x", pady=(6, 0))
        # v1.0.4 — 체크박스·안내 줄을 바닥에 먼저 붙여, 목록 칸이 남는 높이를 가져가도 잘리지 않게 한다.
        self.lbl_dup_note = self._label(
            dup_in,
            "· 이름에 (1)이 붙어 있어도 내용(크기·SHA256)이 다르면 중복으로 묶지 않습니다.\n"
            "· 원본으로 둔 파일은 체크할 수 없습니다. 옛날 설치파일은 체크해야만 지우기 목록에 들어갑니다.\n"
            "· Windows·Program Files 같은 시스템 폴더는 찾지도 지우지도 않습니다.",
            size=9, color=MUTED, wrap=980)
        self.lbl_dup_note.pack(side="bottom", fill="x", pady=(4, 0))

        self.var_dup_purge = tk.IntVar(value=0)
        tk.Checkbutton(dup_in, text="휴지통에 넣지 않고 바로 지우기 (되살릴 수 없음)",
                       variable=self.var_dup_purge, bg=CARD, activebackground=CARD,
                       font=(self.family, 9)).pack(side="bottom", anchor="w", pady=(6, 0))
        self.dup_canvas, self.dup_frame = self._scroll_area(dup_in, height=250)

    # ②-3 RAM 쾌적화 --------------------------------------------------------
    def _build_ram_section(self, parent):
        tk = self.tk
        ram_card, ram_in = self._card(parent)
        ram_card.pack(fill="x", padx=6, pady=(6, 6))
        row = tk.Frame(ram_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="RAM 쾌적화", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_ram_boost = tk.Button(row, text="지금 쾌적화 (RAM 부스트)", command=self.on_ram_boost,
                                       bg=ACCENT, fg="white", relief="flat", bd=0,
                                       padx=16, pady=7, font=(self.family, 10, "bold"))
        self.btn_ram_boost.pack(side="right")
        self.btn_ram_refresh = tk.Button(row, text="새로고침", command=self.on_ram_refresh,
                                         bg="#eceff3", fg=INK, relief="flat", bd=0,
                                         padx=12, pady=6)
        self.btn_ram_refresh.pack(side="right", padx=(0, 8))
        self.lbl_ram = self._label(ram_in, "RAM 상태를 확인하는 중…", size=11, bold=True, wrap=980)
        self.lbl_ram.pack(fill="x", pady=(8, 2))
        self.lbl_ram_detail = self._label(
            ram_in,
            "· [지금 쾌적화]는 브라우저·프로그램 캐시를 비우고 실행 중인 프로그램의 워킹셋을 정리합니다.\n"
            "· 프로그램은 종료되지 않습니다. 화면이 잠깐 느려질 수 있지만 곧 돌아옵니다.",
            size=9, color=MUTED, wrap=980)
        self.lbl_ram_detail.pack(fill="x")
        opts = tk.Frame(ram_in, bg=CARD)
        opts.pack(fill="x", pady=(6, 0))
        self.var_ram_cache = tk.IntVar(value=1)
        tk.Checkbutton(opts, text="브라우저 캐시도 함께 비우기 (다시 받으면 되돌아옴)",
                       variable=self.var_ram_cache, bg=CARD, activebackground=CARD,
                       font=(self.family, 9)).pack(side="left")
        self.var_ram_idle = tk.IntVar(value=0)
        tk.Checkbutton(opts, text="유휴 백그라운드 프로그램도 고르기", variable=self.var_ram_idle,
                       command=self.on_load_ram_candidates, bg=CARD, activebackground=CARD,
                       font=(self.family, 9)).pack(side="left", padx=(14, 0))

        idle_card, idle_in = self._card(parent)
        idle_card.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        row2 = tk.Frame(idle_in, bg=CARD)
        row2.pack(fill="x")
        tk.Label(row2, text="메모리를 많이 쓰는 비핵심 프로그램 (고른 것만 종료)", bg=CARD, fg=INK,
                 font=(self.family, 10, "bold")).pack(side="left")
        self.btn_ram_kill = tk.Button(row2, text="고른 프로그램 끝내기",
                                      command=self.on_kill_ram_candidates,
                                      bg=WARN, fg="white", relief="flat", bd=0, padx=14, pady=6,
                                      font=(self.family, 10, "bold"))
        self.btn_ram_kill.pack(side="right")
        self.lbl_ram_idle = self._label(idle_in, "위 칸을 체크하면 목록이 나옵니다.",
                                        size=9, color=MUTED, wrap=980)
        self.lbl_ram_idle.pack(fill="x", pady=(4, 0))
        self.ram_canvas, self.ram_frame = self._scroll_area(idle_in, height=120)

    # ③ 시작프로그램 · 프로세스 · 설치 앱 -----------------------------------
    def _build_apps_tab(self):
        tk = self.tk
        parent = self.tab_apps
        self.apps_notebook = self.ttk.Notebook(parent)
        self.apps_notebook.pack(fill="both", expand=True, padx=16, pady=(8, 10))
        sub_start = tk.Frame(self.apps_notebook, bg=BG)
        sub_proc = tk.Frame(self.apps_notebook, bg=BG)
        sub_apps = tk.Frame(self.apps_notebook, bg=BG)
        try:
            self.apps_notebook.add(sub_start, text="시작 프로그램")
            self.apps_notebook.add(sub_proc, text="프로세스")
            self.apps_notebook.add(sub_apps, text="설치된 프로그램")
        except Exception:
            pass

        start_card, start_in = self._card(sub_start)
        start_card.pack(fill="both", expand=True, padx=6, pady=6)
        row = tk.Frame(start_in, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text="시작 프로그램", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_startup_refresh = tk.Button(row, text="새로고침", command=self.on_refresh_startup,
                                             bg="#eceff3", fg=INK, relief="flat", bd=0,
                                             padx=12, pady=5)
        self.btn_startup_refresh.pack(side="right")
        self.lbl_startup_meta = tk.Label(row, text="", bg=CARD, fg=MUTED)
        self.lbl_startup_meta.pack(side="right", padx=(0, 10))
        self.startup_canvas, self.startup_frame = self._scroll_area(start_in, height=300)

        proc_card, proc_in = self._card(sub_proc)
        proc_card.pack(fill="both", expand=True, padx=6, pady=6)
        row2 = tk.Frame(proc_in, bg=CARD)
        row2.pack(fill="x")
        tk.Label(row2, text="프로세스 (메모리·CPU 많이 쓰는 것)", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_kill = tk.Button(row2, text="선택 프로세스 끝내기", command=self.on_kill_process,
                                  bg=WARN, fg="white", relief="flat", bd=0, padx=14, pady=7,
                                  font=(self.family, 10, "bold"))
        self.btn_kill.pack(side="right")
        self.btn_proc_refresh = tk.Button(row2, text="새로고침", command=self.on_refresh_processes,
                                          bg="#eceff3", fg=INK, relief="flat", bd=0,
                                          padx=12, pady=6)
        self.btn_proc_refresh.pack(side="right", padx=(0, 8))
        self.var_auto = tk.IntVar(value=1)
        tk.Checkbutton(row2, text="자동 새로고침(8초)", variable=self.var_auto, bg=CARD,
                       activebackground=CARD, font=(self.family, 9)).pack(side="right", padx=(0, 10))
        self.lbl_proc_meta = self._label(proc_in, "", size=9, color=MUTED, wrap=1000)
        self.lbl_proc_meta.pack(fill="x", pady=(4, 0))
        self.proc_canvas, self.proc_frame = self._scroll_area(proc_in, height=300)

        app_card, app_in = self._card(sub_apps)
        app_card.pack(fill="both", expand=True, padx=6, pady=6)
        row3 = tk.Frame(app_in, bg=CARD)
        row3.pack(fill="x")
        tk.Label(row3, text="설치된 프로그램", bg=CARD, fg=INK,
                 font=(self.family, 11, "bold")).pack(side="left")
        self.btn_apps_features = tk.Button(row3, text="앱 및 기능 열기", command=self.on_open_apps_features,
                                           bg="#eceff3", fg=INK, relief="flat", bd=0,
                                           padx=12, pady=5)
        self.btn_apps_features.pack(side="right")
        self.btn_apps_load = tk.Button(row3, text="목록 불러오기", command=self.on_load_apps,
                                       bg="#eceff3", fg=INK, relief="flat", bd=0,
                                       padx=12, pady=5)
        self.btn_apps_load.pack(side="right", padx=(0, 8))
        self.btn_sort_size = tk.Button(row3, text="용량순", command=lambda: self.on_sort_apps("size"),
                                       bg="#eceff3", fg=INK, relief="flat", bd=0,
                                       padx=10, pady=4)
        self.btn_sort_size.pack(side="right", padx=(0, 6))
        self.btn_sort_date = tk.Button(row3, text="설치일순", command=lambda: self.on_sort_apps("date"),
                                       bg="#eceff3", fg=INK, relief="flat", bd=0,
                                       padx=10, pady=4)
        self.btn_sort_date.pack(side="right", padx=(0, 6))
        self.btn_sort_name = tk.Button(row3, text="이름순", command=lambda: self.on_sort_apps("name"),
                                       bg="#eceff3", fg=INK, relief="flat", bd=0,
                                       padx=10, pady=4)
        self.btn_sort_name.pack(side="right", padx=(0, 6))
        self.lbl_apps_meta = self._label(app_in, "", size=9, color=MUTED, wrap=1000)
        self.lbl_apps_meta.pack(fill="x", pady=(4, 0))
        self.apps_canvas, self.apps_frame = self._scroll_area(app_in, height=320)

    # -- 스크롤 도우미 ----------------------------------------------------
    def _sync_scroll(self, canvas):
        try:
            canvas.configure(scrollregion=canvas.bbox("all"))
        except Exception:
            pass

    def _sync_width(self, canvas, window, event=None):
        try:
            canvas.itemconfigure(window, width=event.width)
        except Exception:
            pass

    def _bind_wheel(self, canvas):
        try:
            self.canvas.bind_all("<MouseWheel>", lambda event: self._wheel(canvas, event))
        except Exception:
            pass

    def _unbind_wheel(self):
        try:
            self.canvas.unbind_all("<MouseWheel>")
        except Exception:
            pass

    def _wheel(self, canvas, event):
        try:
            delta = int(-1 * (event.delta / 120)) if IS_WINDOWS else int(-1 * event.delta)
            canvas.yview_scroll(delta, "units")
        except Exception:
            pass

    def _on_items_configure(self, event=None):
        self._sync_scroll(self.canvas)

    def _on_canvas_configure(self, event=None):
        self._sync_width(self.canvas, self.canvas_window, event)

    def _on_wheel(self, event):
        self._wheel(self.canvas, event)

    def _on_tab_changed(self, event=None):
        try:
            index = int(self.notebook.index("current"))
        except Exception:
            return
        if index == 1 and not self.loaded["temp"]:
            self.on_scan_temp()
        elif index == 2:
            if not self.loaded["startup"]:
                self.on_refresh_startup()
            if not self.loaded["apps"]:
                self.on_load_apps()
            self.on_refresh_processes(silent=True)

    # -- 상태 표시 --------------------------------------------------------
    def set_status(self, text, color=MUTED):
        try:
            self.lbl_status.configure(text=text, fg=color)
        except Exception:
            pass

    def set_busy(self, busy, message=None):
        self.busy = busy
        state = "disabled" if busy else "normal"
        for name in ("btn_scan", "btn_delete", "btn_run", "btn_update", "btn_refresh_cmd",
                     "btn_pick", "btn_find", "btn_temp_scan", "btn_temp_clean", "btn_flush",
                     "btn_explorer", "btn_sfc", "btn_startup_refresh", "btn_proc_refresh",
                     "btn_kill", "btn_apps_load", "btn_apps_features", "btn_health",
                     "btn_dev_scan", "btn_dev_clean", "btn_dup_scan", "btn_dup_clean",
                     "btn_ram_boost", "btn_ram_refresh", "btn_ram_kill"):
            button = getattr(self, name, None)
            try:
                if button is not None:
                    button.configure(state=state)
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
        threading.Thread(target=self._health_worker, daemon=True).start()
        threading.Thread(target=self._startup_worker, daemon=True).start()
        threading.Thread(target=self._ram_worker, daemon=True).start()
        self._poll_command()
        self._auto_proc_tick()

    def _health_worker(self):
        try:
            health = quick_health()
        except Exception as exc:
            log_line("상태 확인 실패: %s" % exc)
            return
        self._ui(self._show_health, health)

    def on_check_health(self):
        self.set_status("디스크와 오류 기록을 확인하는 중입니다…")
        threading.Thread(target=self._health_worker, daemon=True).start()

    def _show_health(self, health):
        self.health = health
        text = alert_banner_text(health)
        try:
            if text:
                critical = any(a.get("level") == "critical" for a in health.get("alerts") or [])
                self.banner.configure(text=text, pady=8,
                                      bg=("#fde7e9" if critical else "#fff4e5"),
                                      fg=(WARN if critical else "#8a5a00"))
                if not self.busy:
                    self.set_status("위쪽 경고를 확인해 주세요. 자세한 내용은 [진단 보고서 보내기]로 보냅니다.",
                                    WARN if critical else "#8a5a00")
            else:
                self.banner.configure(text="", bg=BG, pady=0)
        except Exception:
            pass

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
                "이 PC의 디스크·큰 폴더·큰 오래된 파일·실행 프로그램·시작 프로그램·최근 7일 오류 기록과\n"
                "개발·AI 찌꺼기·중복 사본·RAM 상태까지 정리해 공유함의 PC관리 폴더에 올립니다.\n\n"
                "1~4분쯤 걸릴 수 있고, 그동안 창을 닫지 마세요. 시작할까요?"):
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
        health = report.get("health") or {}
        if health:
            self._show_health(health)
        added = ""
        alerts = report.get("alerts") or []
        if alerts:
            added = " 경고 %d건도 함께 담았습니다." % len(alerts)
        self.set_status("진단 보고서를 공유함에 올렸습니다: %s%s\n이제 비서에게 "
                        "\"진단 보고서 확인해 봐\"라고 말씀해 주세요." % (path, added), OK)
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
            actions = len(command.get("actions") or [])
            tail = ("추가 조치 %d개" % actions) if actions else "추가 조치 없음"
            self.set_status(
                "비서의 처방을 읽었습니다. 휴지통 항목 %d개 · %s. 확인할 것만 체크한 뒤 "
                "[선택한 처방 실행]을 눌러 주세요." % (count, tail))

    def _clear_rows(self):
        for row in (self.rows or []) + (self.extra_rows or []):
            frame = row.get("frame") if isinstance(row, dict) else row
            try:
                if frame is not None:
                    frame.destroy()
            except Exception:
                pass
        self.rows = []
        self.extra_rows = []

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
        self._clear_rows()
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

        self._clear_rows()

        items = command.get("items") or []
        actions = command.get("actions") or []
        if not items and not actions:
            label = self.tk.Label(self.items_frame,
                                  text="이번 지시에는 정리할 항목도 추가 조치도 없습니다.",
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

        if actions:
            spacer = self.tk.Label(self.items_frame, text="", bg=CARD)
            spacer.pack(fill="x", pady=(10, 0))
            self.extra_rows.append({"frame": spacer})
            head = self.tk.Label(self.items_frame,
                                 text="추가 조치 — 체크한 것만 실행됩니다",
                                 bg=CARD, fg=INK, anchor="w",
                                 font=(self.family, 10, "bold"))
            head.pack(fill="x")
            self.extra_rows.append({"frame": head})
            for action in actions[:ACTION_MAX]:
                self._add_action_row(action)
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
                 bg=CARD, fg=color, font=(self.family, 9, "bold")).pack(side="left")
        tk.Label(head, text="  #%s" % item.get("id"), bg=CARD, fg=MUTED,
                 font=(self.family, 9)).pack(side="left")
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
                     font=(self.family, 9)).pack(fill="x")
        self.rows.append({"frame": frame, "var": var, "item": item, "check": check})

    def _add_action_row(self, action):
        tk = self.tk
        frame = tk.Frame(self.items_frame, bg=CARD)
        frame.pack(fill="x", pady=2)
        runnable = bool(action.get("executable"))
        var = tk.IntVar(value=1 if (action.get("default_checked") and runnable) else 0)
        check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                               state=("normal" if runnable else "disabled"),
                               command=self._update_selection_summary)
        check.pack(side="left", anchor="n", pady=(2, 0))
        body = tk.Frame(frame, bg=CARD)
        body.pack(side="left", fill="x", expand=True)
        head = tk.Frame(body, bg=CARD)
        head.pack(fill="x")
        badge = "[안전]" if action.get("safety") == "safe" else "[확인 필요]"
        color = OK if action.get("safety") == "safe" else "#8a5a00"
        tk.Label(head, text="%s  %s" % (action.get("title") or "조치", badge),
                 bg=CARD, fg=color, font=(self.family, 9, "bold")).pack(side="left")
        tk.Label(head, text="  #%s" % action.get("id"), bg=CARD, fg=MUTED,
                 font=(self.family, 9)).pack(side="left")
        detail = action.get("detail") or ""
        if not runnable:
            detail = "실행 불가 — " + (action.get("blocked_reason") or "안전장치에 걸렸습니다.")
        tk.Label(body, text=detail, bg=CARD, fg=(WARN if not runnable else INK), anchor="w",
                 justify="left", wraplength=850,
                 font=(self.family, 9)).pack(fill="x")
        if action.get("reason"):
            tk.Label(body, text=action.get("reason"), bg=CARD, fg=MUTED, anchor="w",
                     justify="left", wraplength=850,
                     font=(self.family, 9)).pack(fill="x")
        self.extra_rows.append({"frame": frame, "var": var, "item": action, "check": check,
                                "kind": "action"})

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

    def _selected_actions(self):
        out = []
        for row in self.extra_rows:
            if row.get("kind") != "action":
                continue
            var = row.get("var")
            item = row.get("item")
            if var is None or item is None:
                continue
            try:
                if int(var.get()) == 1 and item.get("executable"):
                    out.append(item)
            except Exception:
                continue
        return out

    def _update_selection_summary(self):
        try:
            selected = self._selected_items()
            actions = self._selected_actions()
            if not selected and not actions:
                self.lbl_selection.configure(text="선택된 항목이 없습니다.", fg=MUTED)
                return
            parts = []
            total = sum(int(i.get("size_bytes") or 0) for i in selected)
            if selected:
                parts.append("휴지통으로 %d개 (%s)" % (len(selected), human_bytes(total)))
            if actions:
                parts.append("추가 조치 %d개 (%s)" % (len(actions),
                                                    ", ".join(a.get("title") or "" for a in actions)[:90]))
            text = "선택: " + " + ".join(parts)
            blocked = [i for i in selected if not i.get("deletable")]
            if blocked:
                text += "  ※ 삭제 불가 항목 %d개는 실행에서 빠집니다." % len(blocked)
            self.lbl_selection.configure(text=text, fg=INK)
        except Exception:
            pass

    # -- 삭제 / 처방 실행 -------------------------------------------------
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

    def _drop_done_from_command(self, result):
        done_ids = set()
        for row in result.get("results") or []:
            if row.get("status") == "deleted":
                done_ids.add(str(row.get("id")))
        if done_ids and self.command:
            remaining = [i for i in (self.command.get("items") or [])
                         if str(i.get("id")) not in done_ids]
            self.command["items"] = remaining
            self._render_command(self.command)

    def _delete_done(self, result, path):
        ok = result.get("succeeded_count", 0)
        fail = result.get("failed_count", 0)
        skipped = result.get("skipped_count", 0)
        self.set_status("휴지통으로 %d개 옮김(%s). 실패 %d개, 건너뜀 %d개. 결과를 공유함에 기록했습니다."
                        % (ok, result.get("total_freed_human", "-"), fail, skipped),
                        OK if not fail else WARN)
        self._drop_done_from_command(result)
        if fail:
            messages = [r for r in (result.get("results") or []) if r.get("status") == "failed"][:5]
            detail = "\n".join("%s — %s" % (r.get("path"), r.get("message")) for r in messages)
            self.messagebox.showwarning("일부만 옮겼습니다",
                                        "휴지통으로 못 옮긴 항목이 %d개 있습니다.\n\n%s" % (fail, detail))

    def _delete_failed(self, message):
        self.set_status("삭제 중 문제가 생겼습니다: %s" % message, WARN)
        self.messagebox.showerror("삭제 실패", message)

    def on_run_prescription(self):
        if self.busy:
            return
        share = self.share_dir or find_share_dir()
        if not share:
            self.messagebox.showwarning("공유함 없음", "공유함 폴더를 먼저 찾아 주세요.")
            return
        items = [i for i in self._selected_items() if i.get("deletable")]
        actions = self._selected_actions()
        if not items and not actions:
            self.messagebox.showinfo("선택 없음", "실행할 항목이나 조치를 먼저 체크해 주세요.")
            return
        lines = []
        if items:
            total = sum(int(i.get("size_bytes") or 0) for i in items)
            lines.append("· 휴지통으로 옮기기: %d개 (합계 %s)" % (len(items), human_bytes(total)))
        for action in actions:
            lines.append("· %s — %s" % (action.get("title"), action.get("detail") or ""))
        if not self.messagebox.askyesno(
                "선택한 처방을 실행할까요?",
                "다음을 실행합니다.\n\n%s\n\n"
                "휴지통으로 옮긴 것은 되살릴 수 있고, 결과는 공유함에 기록되어 비서도 확인합니다.\n"
                "진행할까요?" % "\n".join(lines)):
            return
        self.set_busy(True, "선택한 처방을 실행하는 중입니다…")
        threading.Thread(target=self._prescription_worker, args=(items, actions, share),
                         daemon=True).start()

    def _prescription_worker(self, items, actions, share):
        try:
            result = run_prescription(items, actions, share, self.program_dir)
            path = write_result_file(result, share, self.command)
            self._ui(self._prescription_done, result, path)
        except Exception as exc:
            log_line("처방 실행 실패: %s\n%s" % (exc, traceback.format_exc()))
            self._ui(self._prescription_failed, str(exc))
        finally:
            self._ui(self.set_busy, False)

    def _prescription_done(self, result, path):
        act = result.get("actions") or {}
        del_ok = int(result.get("succeeded_count") or 0)
        del_fail = int(result.get("failed_count") or 0)
        act_ok = int(act.get("succeeded_count") or 0)
        act_fail = int(act.get("failed_count") or 0)
        act_skip = int(act.get("skipped_count") or 0)
        bits = []
        if del_ok or del_fail:
            bits.append("휴지통 %d개(%s) 옮김, 실패 %d개"
                        % (del_ok, result.get("total_freed_human", "-"), del_fail))
        if act.get("requested_count"):
            bits.append("추가 조치 성공 %d개, 실패 %d개, 건너뜀 %d개"
                        % (act_ok, act_fail, act_skip))
        if not bits:
            bits.append("실행한 것이 없습니다")
        self.set_busy(False)
        self.set_status(" · ".join(bits) + " — 결과를 공유함에 기록했습니다.",
                        OK if not (del_fail or act_fail) else WARN)

        if self.command:
            gone_items = {str(r.get("id")) for r in (result.get("results") or [])
                          if r.get("status") == "deleted"}
            gone_actions = {str(r.get("id")) for r in (act.get("results") or [])
                            if r.get("status") in ("done", "skipped")}
            self.command["items"] = [i for i in (self.command.get("items") or [])
                                     if str(i.get("id")) not in gone_items]
            self.command["actions"] = [a for a in (self.command.get("actions") or [])
                                       if str(a.get("id")) not in gone_actions]
            self._render_command(self.command)

        problems = []
        for row in (result.get("results") or []):
            if row.get("status") == "failed":
                problems.append("%s — %s" % (row.get("path"), row.get("message")))
        for row in (act.get("results") or []):
            if row.get("status") == "failed":
                problems.append("%s — %s" % (row.get("title"), row.get("message")))
        if problems:
            self.messagebox.showwarning("일부만 끝냈습니다",
                                        "다음 작업이 실패했습니다.\n\n" + "\n".join(problems[:6]))
        if act.get("requested_count"):
            self.on_refresh_startup(quiet=True)
            self.on_refresh_processes(quiet=True)

    def _prescription_failed(self, message):
        self.set_status("처방 실행 중 문제가 생겼습니다: %s" % message, WARN)
        self.messagebox.showerror("처방 실행 실패", message)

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

    # -- ② 임시 파일 청소 --------------------------------------------------
    def on_scan_temp(self):
        if self.busy:
            return
        self.set_busy(True, "임시 파일·캐시 폴더의 용량을 재는 중입니다…")
        threading.Thread(target=self._scan_temp_worker, daemon=True).start()

    def _scan_temp_worker(self):
        try:
            targets = scan_temp_targets()
        except Exception as exc:
            log_line("임시 파일 측정 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "임시 파일 용량을 재지 못했습니다: %s" % exc, WARN)
            return
        self._ui(self._scan_temp_done, targets)

    def _scan_temp_done(self, targets):
        self.loaded["temp"] = True
        self.temp_targets = targets
        self._render_temp(targets)
        self.set_busy(False)
        total = temp_targets_total(targets)
        self.set_status("임시·캐시 폴더 %d곳, 합계 %s. 비울 곳을 체크하고 [선택 폴더 비우기]를 눌러 주세요."
                        % (len(targets), human_bytes(total)))

    def _render_temp(self, targets):
        tk = self.tk
        for row in self.temp_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.temp_rows = []
        total = temp_targets_total(targets)
        old_total = int(sum(int(t.get("old_bytes") or 0) for t in targets or []))
        try:
            self.lbl_temp_total.configure(
                text="임시·캐시 폴더 %d곳 · 합계 %s (그중 1시간 넘은 것 %s)"
                     % (len(targets), human_bytes(total), human_bytes(old_total)),
                fg=INK)
        except Exception:
            pass
        for target in targets:
            frame = tk.Frame(self.temp_frame, bg=CARD)
            frame.pack(fill="x", pady=2)
            cleanable = bool(target.get("cleanable"))
            var = tk.IntVar(value=1 if cleanable else 0)
            check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                                   state=("normal" if cleanable else "disabled"),
                                   command=self._update_temp_summary)
            check.pack(side="left", anchor="n", pady=(2, 0))
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            head = tk.Frame(body, bg=CARD)
            head.pack(fill="x")
            tk.Label(head, text="%s  %s" % (target.get("size_human") or "0 B",
                                            target.get("label") or ""),
                     bg=CARD, fg=(OK if cleanable else MUTED),
                     font=(self.family, 9, "bold")).pack(side="left")
            tk.Label(head, text="  파일 %d개 · 오래된 것 %d개"
                     % (int(target.get("files") or 0), int(target.get("old_files") or 0)),
                     bg=CARD, fg=MUTED, font=(self.family, 9)).pack(side="left")
            tk.Label(body, text=target.get("path") or "", bg=CARD, fg=INK, anchor="w",
                     justify="left", wraplength=820,
                     font=("Consolas" if IS_WINDOWS else "Courier", 9)).pack(fill="x")
            note = target.get("note") or ""
            if note:
                tk.Label(body, text=note, bg=CARD, fg=MUTED, anchor="w", justify="left",
                         wraplength=820, font=(self.family, 9)).pack(fill="x")
            self.temp_rows.append({"frame": frame, "var": var, "item": target, "check": check})
        self._update_temp_summary()

    def _selected_temp(self):
        out = []
        for row in self.temp_rows:
            try:
                if int(row["var"].get()) == 1 and row["item"].get("cleanable"):
                    out.append(row["item"])
            except Exception:
                continue
        return out

    def _purge_mode(self):
        try:
            return "purge" if int(self.var_purge.get()) == 1 else "recycle"
        except Exception:
            return "recycle"

    def _update_temp_summary(self):
        try:
            picked = self._selected_temp()
            if not picked:
                self.set_status("비울 폴더를 먼저 체크해 주세요.")
                return
            total = sum(int(t.get("old_bytes") or 0) for t in picked)
            mode = "바로 지우기" if self._purge_mode() == "purge" else "휴지통으로"
            self.set_status("%d곳 · %s 를 %s 정리합니다." % (len(picked), human_bytes(total), mode))
        except Exception:
            pass

    def on_clean_temp(self):
        if self.busy:
            return
        picked = self._selected_temp()
        if not picked:
            self.messagebox.showinfo("선택 없음", "비울 폴더를 먼저 체크해 주세요.")
            return
        mode = self._purge_mode()
        total = sum(int(t.get("old_bytes") or 0) for t in picked)
        lines = "\n".join("· %s (%s)" % (t.get("label"), t.get("old_human") or "0 B")
                          for t in picked[:8])
        if len(picked) > 8:
            lines += "\n· 그 밖에 %d곳" % (len(picked) - 8)
        how = ("휴지통에 넣지 않고 바로 지웁니다(되살릴 수 없음)"
               if mode == "purge" else "휴지통으로 옮깁니다(되살릴 수 있음)")
        if not self.messagebox.askyesno(
                "임시 파일을 정리할까요?",
                "%d곳, 약 %s 를 %s.\n\n%s\n\n"
                "· 사용 중인 파일은 건너뛰므로 오류가 나지 않습니다.\n"
                "· 폴더 자체는 지우지 않습니다.\n\n진행할까요?"
                % (len(picked), human_bytes(total), how, lines)):
            return
        paths = [t.get("path") for t in picked]
        self.set_busy(True, "임시 파일을 정리하는 중입니다…")
        threading.Thread(target=self._clean_worker, args=(paths, mode, total), daemon=True).start()

    def _clean_worker(self, paths, mode, before_total):
        try:
            summary = clean_temp_targets(paths, mode=mode)
            targets = scan_temp_targets()
        except Exception as exc:
            log_line("임시 파일 정리 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "임시 파일 정리에 실패했습니다: %s" % exc, WARN)
            return
        self._ui(self._clean_done, summary, targets, before_total)

    def _clean_done(self, summary, targets, before_total):
        self.temp_targets = targets
        self._render_temp(targets)
        self.set_busy(False)
        freed = int(summary.get("freed_bytes") or 0)
        deleted = int(summary.get("deleted_count") or 0)
        failed = int(summary.get("failed_count") or 0)
        self.set_status("임시 파일 %d개(%s)를 정리했습니다. 사용 중이라 건너뛴 것 %d개. "
                        "지금 남은 임시·캐시 용량 %s."
                        % (deleted, human_bytes(freed), failed,
                           human_bytes(temp_targets_total(targets))),
                        OK if not failed else WARN)

    # -- ② 개발·AI 찌꺼기 --------------------------------------------------
    def on_scan_dev(self):
        if self.busy:
            return
        self.set_busy(True, "개발·AI 찌꺼기를 찾는 중입니다… (폴더가 많으면 1분쯤 걸립니다)")
        threading.Thread(target=self._scan_dev_worker, daemon=True).start()

    def _scan_dev_worker(self):
        try:
            data = dev_leftover_items()
        except Exception as exc:
            log_line("개발·AI 찌꺼기 찾기 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "개발·AI 찌꺼기를 찾지 못했습니다: %s" % exc, WARN)
            return
        self._ui(self._scan_dev_done, data)

    def _scan_dev_done(self, data):
        self.dev_data = data
        self.loaded["dev"] = True
        self._render_dev(data)
        self.set_busy(False)
        self.set_status("개발·AI 찌꺼기 %d곳, 합계 %s. 지울 곳을 체크하고 [선택 항목 정리]를 눌러 주세요."
                        % (int(data.get("count") or 0), data.get("total_human") or "0 B"))

    def _render_dev(self, data):
        tk = self.tk
        for row in self.dev_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.dev_rows = []
        data = data or {}
        items = data.get("items") or []
        try:
            self.lbl_dev_total.configure(
                text="개발·AI 찌꺼기 %d곳 · 합계 %s%s"
                     % (int(data.get("count") or 0), data.get("total_human") or "0 B",
                        " (찾는 시간이 모자라 일부만 봤습니다)" if data.get("truncated") else ""),
                fg=INK)
        except Exception:
            pass
        for item in items:
            frame = tk.Frame(self.dev_frame, bg=CARD)
            frame.pack(fill="x", pady=2)
            deletable = bool(item.get("deletable"))
            var = tk.IntVar(value=1 if (deletable and item.get("safety") == "safe") else 0)
            check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                                   state=("normal" if deletable else "disabled"),
                                   command=self._update_dev_summary)
            check.pack(side="left", anchor="n", pady=(2, 0))
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            head = tk.Frame(body, bg=CARD)
            head.pack(fill="x")
            grade = item.get("safety") or "check"
            color = OK if grade == "safe" else (WARN if grade == "check" else "#c0392b")
            tk.Label(head, text="%s  [%s] %s" % (item.get("size_human") or "0 B",
                                                 item.get("safety_label") or "",
                                                 item.get("label") or ""),
                     bg=CARD, fg=color, font=(self.family, 9, "bold")).pack(side="left")
            tk.Label(head, text="  파일 %d개 · 마지막 %s"
                     % (int(item.get("files") or 0), item.get("age") or "-"),
                     bg=CARD, fg=MUTED, font=(self.family, 9)).pack(side="left")
            tk.Label(body, text=item.get("path") or "", bg=CARD, fg=INK, anchor="w",
                     justify="left", wraplength=800,
                     font=("Consolas" if IS_WINDOWS else "Courier", 9)).pack(fill="x")
            note = item.get("note") or ""
            if note:
                tk.Label(body, text=note, bg=CARD, fg=MUTED, anchor="w", justify="left",
                         wraplength=800, font=(self.family, 9)).pack(fill="x")
            self.dev_rows.append({"frame": frame, "var": var, "item": item, "check": check})
        if not items:
            tk.Label(self.dev_frame, text="찾은 개발·AI 찌꺼기가 없습니다.", bg=CARD, fg=MUTED,
                     font=(self.family, 9)).pack(anchor="w")
        self._update_dev_summary()

    def _selected_dev(self):
        out = []
        for row in self.dev_rows:
            try:
                if int(row["var"].get()) == 1 and row["item"].get("deletable"):
                    out.append(row["item"])
            except Exception:
                continue
        return out

    def _dev_purge_mode(self):
        try:
            return "purge" if int(self.var_dev_purge.get()) == 1 else "recycle"
        except Exception:
            return "recycle"

    def _update_dev_summary(self):
        try:
            picked = self._selected_dev()
            if not picked:
                self.set_status("정리할 폴더를 먼저 체크해 주세요.")
                return
            total = sum(int(t.get("bytes") or 0) for t in picked)
            self.set_status("%d곳 · %s 를 정리합니다." % (len(picked), human_bytes(total)))
        except Exception:
            pass

    def on_clean_dev(self):
        if self.busy:
            return
        picked = self._selected_dev()
        if not picked:
            self.messagebox.showinfo("선택 없음", "정리할 폴더를 먼저 체크해 주세요.")
            return
        mode = self._dev_purge_mode()
        total = sum(int(t.get("bytes") or 0) for t in picked)
        lines = "\n".join("· %s (%s, %s)" % (t.get("label"), t.get("size_human"),
                                            t.get("path")) for t in picked[:6])
        if len(picked) > 6:
            lines += "\n· 그 밖에 %d곳" % (len(picked) - 6)
        how = ("휴지통에 넣지 않고 바로 지웁니다(되살릴 수 없음)"
               if mode == "purge" else "휴지통으로 옮깁니다(되살릴 수 있음)")
        if not self.messagebox.askyesno(
                "개발·AI 찌꺼기를 정리할까요?",
                "%d곳, 약 %s 를 %s.\n\n%s\n\n"
                "· 폴더 자체를 지웁니다(다시 쓰면 새로 만들어집니다).\n"
                "· 소스 코드와 .git 폴더는 지우지 않습니다.\n\n진행할까요?"
                % (len(picked), human_bytes(total), how, lines)):
            return
        paths = [t.get("path") for t in picked]
        self.set_busy(True, "개발·AI 찌꺼기를 정리하는 중입니다…")
        threading.Thread(target=self._clean_dev_worker, args=(paths, mode), daemon=True).start()

    def _clean_dev_worker(self, paths, mode):
        try:
            summary = clean_dev_leftovers(paths, mode=mode)
            data = dev_leftover_items()
        except Exception as exc:
            log_line("개발·AI 찌꺼기 정리 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "개발·AI 찌꺼기 정리에 실패했습니다: %s" % exc, WARN)
            return
        self._ui(self._clean_dev_done, summary, data)

    def _clean_dev_done(self, summary, data):
        self.dev_data = data
        self._render_dev(data)
        self.set_busy(False)
        self.set_status("개발·AI 찌꺼기 %d곳(%s)을 정리했습니다. 실패 %d곳. 지금 남은 합계 %s."
                        % (int(summary.get("deleted_count") or 0),
                           summary.get("freed_human") or "0 B",
                           int(summary.get("failed_count") or 0),
                           data.get("total_human") or "0 B"),
                        OK if not summary.get("failed_count") else WARN)

    # -- ② 중복 · 옛날 설치파일 --------------------------------------------
    def on_scan_dup(self):
        if self.busy:
            return
        self.set_busy(True, "중복 파일과 옛날 설치파일을 찾는 중입니다… (해시 계산으로 1분쯤 걸립니다)")
        threading.Thread(target=self._scan_dup_worker, daemon=True).start()

    def _scan_dup_worker(self):
        try:
            data = duplicate_and_installers()
        except Exception as exc:
            log_line("중복·설치파일 찾기 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "중복·설치파일을 찾지 못했습니다: %s" % exc, WARN)
            return
        self._ui(self._scan_dup_done, data)

    def _scan_dup_done(self, data):
        self.dup_data = data
        self.loaded["dup"] = True
        self._render_dup(data)
        self.set_busy(False)
        dup = (data or {}).get("duplicates") or {}
        old = (data or {}).get("old_installers") or {}
        self.set_status("중복 사본 %d쌍(%s) · 옛날 설치파일 %d개(%s). 지울 것을 체크하고 "
                        "[선택 파일 정리]를 눌러 주세요."
                        % (int(dup.get("group_count") or 0),
                           dup.get("total_wasted_human") or "0 B",
                           int(old.get("count") or 0), old.get("total_human") or "0 B"))

    def _render_dup(self, data):
        tk = self.tk
        for row in self.dup_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.dup_rows = []
        data = data or {}
        dup = data.get("duplicates") or {}
        old = data.get("old_installers") or {}
        try:
            self.lbl_dup_total.configure(
                text="중복 사본 %d쌍(%s) · 옛날 설치파일 %d개(%s) · 합계 되찾을 수 있는 양 %s"
                     % (int(dup.get("group_count") or 0),
                        dup.get("total_wasted_human") or "0 B",
                        int(old.get("count") or 0), old.get("total_human") or "0 B",
                        data.get("reclaimable_human") or "0 B"),
                fg=INK)
        except Exception:
            pass

        def add_row(kind, title, path, size_bytes, size_human, note, checkable, checked,
                    color=MUTED):
            frame = tk.Frame(self.dup_frame, bg=CARD)
            frame.pack(fill="x", pady=2)
            var = tk.IntVar(value=1 if checked else 0)
            check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                                   state=("normal" if checkable else "disabled"),
                                   command=self._update_dup_summary)
            check.pack(side="left", anchor="n", pady=(2, 0))
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            tk.Label(body, text="%s  %s" % (size_human, title), bg=CARD, fg=color, anchor="w",
                     justify="left", wraplength=820,
                     font=(self.family, 9, "bold")).pack(fill="x")
            tk.Label(body, text=path or "", bg=CARD, fg=INK, anchor="w", justify="left",
                     wraplength=800,
                     font=("Consolas" if IS_WINDOWS else "Courier", 9)).pack(fill="x")
            if note:
                tk.Label(body, text=note, bg=CARD, fg=MUTED, anchor="w", justify="left",
                         wraplength=800, font=(self.family, 9)).pack(fill="x")
            self.dup_rows.append({"frame": frame, "var": var, "check": check,
                                  "item": {"kind": kind, "path": path, "title": title,
                                           "size_bytes": size_bytes, "checkable": checkable}})

        for group in dup.get("groups") or []:
            keep = group.get("keep") or {}
            add_row("keep", "원본으로 둡니다: %s" % (keep.get("name") or ""),
                    keep.get("path") or "", 0, group.get("size_human") or "0 B",
                    "이 파일과 내용이 같은 사본 %d개를 지웁니다."
                    % int(group.get("copies_count") or 0), False, False, color=OK)
            for copy in group.get("copies") or []:
                add_row("copy", "같은 파일 사본: %s" % (copy.get("name") or ""),
                        copy.get("path") or "", int(copy.get("size_bytes") or 0),
                        copy.get("size_human") or "0 B",
                        "원본과 내용이 같습니다 · 마지막 %s" % (copy.get("age") or "-"),
                        True, True, color=WARN)
        for item in old.get("items") or []:
            add_row("installer", "옛날 설치파일: %s" % (item.get("name") or ""),
                    item.get("path") or "", int(item.get("size_bytes") or 0),
                    item.get("size_human") or "0 B",
                    "%s (마지막 %s)" % (item.get("reason") or "", item.get("age") or ""),
                    True, False)
        if not (dup.get("groups") or old.get("items")):
            tk.Label(self.dup_frame, text="중복 사본이나 오래된 설치파일이 없습니다.", bg=CARD,
                     fg=MUTED, font=(self.family, 9)).pack(anchor="w")
        self._update_dup_summary()

    def _selected_dup(self):
        out = []
        for row in self.dup_rows:
            try:
                if int(row["var"].get()) == 1 and row["item"].get("checkable"):
                    out.append(row["item"])
            except Exception:
                continue
        return out

    def _dup_purge_mode(self):
        try:
            return "purge" if int(self.var_dup_purge.get()) == 1 else "recycle"
        except Exception:
            return "recycle"

    def _update_dup_summary(self):
        try:
            picked = self._selected_dup()
            if not picked:
                self.set_status("지울 파일을 먼저 체크해 주세요.")
                return
            total = sum(int(t.get("size_bytes") or 0) for t in picked)
            self.set_status("%d개 · %s 를 정리합니다." % (len(picked), human_bytes(total)))
        except Exception:
            pass

    def on_clean_dup(self):
        if self.busy:
            return
        picked = self._selected_dup()
        if not picked:
            self.messagebox.showinfo("선택 없음", "지울 파일을 먼저 체크해 주세요.")
            return
        mode = self._dup_purge_mode()
        total = sum(int(t.get("size_bytes") or 0) for t in picked)
        lines = "\n".join("· %s (%s)" % (t.get("title"), human_bytes(int(t.get("size_bytes") or 0)))
                          for t in picked[:8])
        if len(picked) > 8:
            lines += "\n· 그 밖에 %d개" % (len(picked) - 8)
        how = ("휴지통에 넣지 않고 바로 지웁니다(되살릴 수 없음)"
               if mode == "purge" else "휴지통으로 옮깁니다(되살릴 수 있음)")
        if not self.messagebox.askyesno(
                "파일을 정리할까요?",
                "%d개, 약 %s 를 %s.\n\n%s\n\n진행할까요?"
                % (len(picked), human_bytes(total), how, lines)):
            return
        paths = [t.get("path") for t in picked]
        self.set_busy(True, "중복·옛날 파일을 정리하는 중입니다…")
        threading.Thread(target=self._clean_dup_worker, args=(paths, mode), daemon=True).start()

    def _clean_dup_worker(self, paths, mode):
        try:
            summary = clean_duplicate_files(paths, mode=mode)
            data = duplicate_and_installers()
        except Exception as exc:
            log_line("중복·설치파일 정리 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "파일 정리에 실패했습니다: %s" % exc, WARN)
            return
        self._ui(self._clean_dup_done, summary, data)

    def _clean_dup_done(self, summary, data):
        self.dup_data = data
        self._render_dup(data)
        self.set_busy(False)
        self.set_status("%d개(%s)를 정리했습니다. 실패 %d개."
                        % (int(summary.get("deleted_count") or 0),
                           summary.get("freed_human") or "0 B",
                           int(summary.get("failed_count") or 0)),
                        OK if not summary.get("failed_count") else WARN)

    # -- ② RAM 쾌적화 ------------------------------------------------------
    def on_ram_refresh(self):
        if self.busy:
            return
        self.ram_job = True
        self.set_busy(True, "RAM 상태를 확인하는 중입니다…")
        threading.Thread(target=self._ram_worker, daemon=True).start()

    def _ram_worker(self):
        try:
            status = ram_status()
        except Exception as exc:
            log_line("RAM 상태 확인 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "RAM 상태를 확인하지 못했습니다: %s" % exc, WARN)
            return
        self._ui(self._show_ram, status)

    def _show_ram(self, status):
        status = status or {}
        self.ram = status
        self.loaded["ram"] = True
        if getattr(self, "ram_job", False):
            self.ram_job = False
            self.set_busy(False)
        percent = float(status.get("percent_used") or 0)
        color = OK if percent < 70 else (WARN if percent < 88 else "#c0392b")
        try:
            self.lbl_ram.configure(
                text="RAM 사용률 %.0f%% · 사용 중 %s / 전체 %s · 사용 가능 %s"
                     % (percent, status.get("used_human") or "-",
                        status.get("total_human") or "-",
                        status.get("available_human") or "-"), fg=color)
        except Exception:
            pass

    def on_ram_boost(self):
        if self.busy:
            return
        try:
            clear_cache = int(self.var_ram_cache.get()) == 1
        except Exception:
            clear_cache = True
        extra = ("\n· 브라우저·프로그램 캐시도 함께 비웁니다." if clear_cache else "")
        if not self.messagebox.askyesno(
                "RAM 쾌적화",
                "지금 RAM을 쾌적하게 정리합니다.\n\n"
                "· 실행 중인 프로그램의 워킹셋을 정리합니다(프로그램은 종료되지 않습니다)."
                "%s\n· 화면이 잠깐 느려질 수 있지만 곧 돌아옵니다.\n\n진행할까요?" % extra):
            return
        self.set_busy(True, "RAM을 쾌적하게 정리하는 중입니다…")
        threading.Thread(target=self._ram_boost_worker, args=(clear_cache,), daemon=True).start()

    def _ram_boost_worker(self, clear_cache):
        try:
            result = ram_boost(clear_cache=clear_cache)
        except Exception as exc:
            log_line("RAM 쾌적화 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "RAM 쾌적화에 실패했습니다: %s" % exc, WARN)
            return
        self._ui(self._ram_boost_done, result)

    def _ram_boost_done(self, result):
        result = result or {}
        self.set_busy(False)
        self._show_ram(result.get("after") or ram_status())
        freed = int(result.get("freed_bytes") or 0)
        self.set_status(result.get("message") or "", OK if freed > 0 else MUTED)
        try:
            self.lbl_ram_detail.configure(text=result.get("message") or "", fg=MUTED)
        except Exception:
            pass
        if self._ram_idle_on():
            self.on_load_ram_candidates()

    def _ram_idle_on(self):
        try:
            return int(self.var_ram_idle.get()) == 1
        except Exception:
            return False

    def on_load_ram_candidates(self):
        if self.busy:
            return
        if not self._ram_idle_on():
            self._render_ram_candidates([])
            return
        self.set_busy(True, "메모리를 많이 쓰는 프로그램을 확인하는 중입니다…")
        threading.Thread(target=self._ram_cand_worker, daemon=True).start()

    def _ram_cand_worker(self):
        try:
            rows = ram_boost_candidates()
        except Exception as exc:
            log_line("RAM 후보 확인 실패: %s" % exc)
            self._ui(self.set_busy, False)
            self._ui(self.set_status, "프로그램 목록을 확인하지 못했습니다: %s" % exc, WARN)
            return
        self._ui(self._render_ram_candidates, rows)

    def _render_ram_candidates(self, rows):
        tk = self.tk
        for row in self.ram_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.ram_rows = []
        self.set_busy(False)
        try:
            if not rows:
                self.lbl_ram_idle.configure(
                    text="지금은 정리할 만한 비핵심 프로그램이 없습니다(핵심 프로그램은 목록에 올리지 않습니다).")
                return
            self.lbl_ram_idle.configure(
                text="고른 프로그램은 즉시 종료됩니다. 저장하지 않은 작업이 없는지 확인하세요.")
        except Exception:
            pass
        for item in rows or []:
            frame = tk.Frame(self.ram_frame, bg=CARD)
            frame.pack(fill="x", pady=2)
            var = tk.IntVar(value=0)
            tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD).pack(
                side="left", anchor="n", pady=(2, 0))
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            tk.Label(body, text="%s  (PID %s)  %s" % (item.get("name"), item.get("pid"),
                                                      item.get("mem_human")),
                     bg=CARD, fg=INK, anchor="w",
                     font=(self.family, 9, "bold")).pack(fill="x")
            self.ram_rows.append({"frame": frame, "var": var, "item": item})

    def _selected_ram_candidates(self):
        out = []
        for row in self.ram_rows:
            try:
                if int(row["var"].get()) == 1:
                    out.append(row["item"])
            except Exception:
                continue
        return out

    def on_kill_ram_candidates(self):
        picked = self._selected_ram_candidates()
        if not picked:
            self.messagebox.showinfo("선택 없음", "끝낼 프로그램을 먼저 체크해 주세요.")
            return
        names = "\n".join("· %s (PID %s)" % (p.get("name"), p.get("pid")) for p in picked[:8])
        if not self.messagebox.askyesno(
                "프로그램 종료",
                "아래 프로그램을 끝냅니다. 저장하지 않은 작업은 사라집니다.\n\n%s\n\n진행할까요?"
                % names):
            return
        pids = [p.get("pid") for p in picked]
        self.set_busy(True, "고른 프로그램을 끝내는 중입니다…")
        threading.Thread(target=self._kill_ram_worker, args=(pids,), daemon=True).start()

    def _kill_ram_worker(self, pids):
        results = []
        for pid in pids or []:
            info = pid_info(pid) or {}
            name = str(info.get("name") or "")
            one = kill_process(pid, name)
            results.append({"pid": pid, "name": name or "?", "status": one.get("status"),
                            "message": one.get("message")})
        self._ui(self._kill_ram_done, results)

    def _kill_ram_done(self, results):
        self.set_busy(False)
        results = results or []
        done = [r for r in results if r.get("status") == "done"]
        self.set_status("프로그램 %d개를 종료했습니다. %d개는 끝내지 못했습니다."
                        % (len(done), len(results) - len(done)),
                        OK if done else WARN)
        self.on_load_ram_candidates()

    # -- ② 응급 복구 ------------------------------------------------------
    def on_flush_dns(self):
        if not self.messagebox.askyesno("인터넷 DNS 초기화",
                                        "인터넷 주소(DNS) 캐시를 비웁니다(ipconfig /flushdns).\n"
                                        "인터넷이 안 열리거나 특정 사이트만 안 열릴 때 효과가 있습니다.\n\n"
                                        "진행할까요?"):
            return
        self.set_busy(True, "DNS 캐시를 비우는 중입니다…")
        def worker():
            one = flush_dns()
            self._ui(self._repair_done, one, "")
        threading.Thread(target=worker, daemon=True).start()

    def on_restart_explorer(self):
        if not self.messagebox.askyesno("탐색기 다시 시작",
                                        "탐색기(작업 표시줄·바탕 화면)를 껐다 켭니다.\n"
                                        "화면이 한 번 깜빡이고, 열어 둔 폴더 창은 닫힙니다.\n"
                                        "저장하지 않은 문서 작업이 있으면 먼저 저장해 주세요.\n\n"
                                        "진행할까요?"):
            return
        self.set_busy(True, "탐색기를 다시 시작하는 중입니다…")
        def worker():
            one = restart_explorer()
            self._ui(self._repair_done, one, "")
        threading.Thread(target=worker, daemon=True).start()

    def on_sfc(self):
        if not self.messagebox.askyesno("시스템 파일 검사",
                                        "Windows 시스템 파일 검사(sfc /scannow)를 새 창에서 시작합니다.\n"
                                        "· 관리자 권한 확인 창이 뜨면 [예]를 눌러 주세요.\n"
                                        "· 10~30분 걸리고, 그 창을 닫으면 검사가 멈춥니다.\n\n"
                                        "진행할까요?"):
            return
        self.set_busy(True, "시스템 파일 검사 창을 여는 중입니다…")
        def worker():
            one = open_sfc_console()
            self._ui(self._repair_done, one, "sfc")
        threading.Thread(target=worker, daemon=True).start()

    def _repair_done(self, one, kind=""):
        self.set_busy(False)
        ok = bool(one.get("ok"))
        message = one.get("message") or ""
        output = one.get("output") or ""
        self.set_status(message + (("\n" + output[-300:]) if output else ""), OK if ok else WARN)
        try:
            self.lbl_repair.configure(text=message, fg=(OK if ok else WARN))
        except Exception:
            pass
        if not ok:
            self.messagebox.showwarning("응급 복구", message or "실행하지 못했습니다.")

    # -- ③ 시작 프로그램 ---------------------------------------------------
    def on_refresh_startup(self, quiet=False):
        if self.busy:
            return
        if not quiet:
            self.set_status("시작 프로그램 목록을 읽는 중입니다…")
        threading.Thread(target=self._startup_worker, daemon=True).start()

    def _startup_worker(self):
        try:
            data = get_startup_items()
        except Exception as exc:
            log_line("시작 프로그램 읽기 실패: %s" % exc)
            data = {"status": "error", "run_registry": [], "startup_folder": [],
                    "disabled": [], "errors": [str(exc)]}
        self._ui(self._render_startup, data)

    def _render_startup(self, data):
        tk = self.tk
        for row in self.startup_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.startup_rows = []
        self.loaded["startup"] = True
        items = all_startup_items(data)
        counts = data.get("counts") or {}
        status = data.get("status")
        try:
            if status == "unsupported":
                self.lbl_startup_meta.configure(text="Windows 전용 기능입니다.")
            else:
                on_count = len([i for i in items if i.get("enabled")])
                off_count = len([i for i in items if not i.get("enabled")])
                self.lbl_startup_meta.configure(
                    text="켜짐 %d개 · 꺼짐 %d개 · 끌 수 없는 항목 %d개"
                         % (on_count, off_count,
                            len([i for i in items if not i.get("toggle_allowed")])))
        except Exception:
            pass
        if not items:
            label = tk.Label(self.startup_frame,
                             text=("Windows 전용 기능입니다." if status == "unsupported"
                                   else "시작 프로그램이 없습니다."),
                             bg=CARD, fg=MUTED, anchor="w")
            label.pack(fill="x", pady=6)
            self.startup_rows.append({"frame": label, "item": None})
            return
        for item in items:
            frame = tk.Frame(self.startup_frame, bg=CARD)
            frame.pack(fill="x", pady=2)
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            head = tk.Frame(body, bg=CARD)
            head.pack(fill="x")
            enabled = bool(item.get("enabled"))
            tk.Label(head, text="[%s]" % ("켜짐" if enabled else "꺼짐"), bg=CARD,
                     fg=(OK if enabled else "#8a5a00"),
                     font=(self.family, 9, "bold")).pack(side="left")
            tk.Label(head, text="  " + str(item.get("name") or ""), bg=CARD, fg=INK,
                     font=(self.family, 9, "bold")).pack(side="left")
            tk.Label(head, text="  · " + str(item.get("location_label") or ""), bg=CARD,
                     fg=MUTED, font=(self.family, 9)).pack(side="left")
            detail = item.get("command") or item.get("path") or ""
            tk.Label(body, text=str(detail)[:160], bg=CARD, fg=MUTED, anchor="w",
                     justify="left", wraplength=760,
                     font=(self.family, 9)).pack(fill="x")
            if item.get("block_reason"):
                tk.Label(body, text=item.get("block_reason"), bg=CARD, fg=MUTED, anchor="w",
                         justify="left", wraplength=760,
                         font=(self.family, 9)).pack(fill="x")
            allowed = bool(item.get("toggle_allowed"))
            button = tk.Button(frame, text=("끄기" if enabled else "다시 켜기"),
                               command=lambda it=item: self.on_toggle_startup(it),
                               bg=("#eceff3" if enabled else "#e6f2e6"), fg=INK, relief="flat",
                               bd=0, padx=10, pady=3, state=("normal" if allowed else "disabled"))
            button.pack(side="right", padx=(8, 0))
            self.startup_rows.append({"frame": frame, "item": item, "button": button})

    def on_toggle_startup(self, item):
        if not item or self.busy:
            return
        name = item.get("name") or ""
        if item.get("enabled"):
            if not self.messagebox.askyesno(
                    "시작 프로그램 끄기",
                    "'%s' 를 컴퓨터를 켤 때 자동으로 실행되지 않게 끕니다.\n"
                    "· 지금 실행 중인 것은 꺼지지 않습니다.\n"
                    "· [다시 켜기]로 언제든 되돌릴 수 있습니다.\n\n진행할까요?" % name):
                return
            mode = "disable"
        else:
            if not self.messagebox.askyesno(
                    "시작 프로그램 다시 켜기",
                    "'%s' 를 다시 자동 실행되게 켭니다.\n\n진행할까요?" % name):
                return
            mode = "enable"
        self.set_busy(True, "시작 프로그램을 %s는 중입니다…" % ("끄" if mode == "disable" else "켜"))
        threading.Thread(target=self._toggle_worker, args=(item, mode), daemon=True).start()

    def _toggle_worker(self, item, mode):
        try:
            one = disable_startup_item(item) if mode == "disable" else enable_startup_item(item)
        except Exception as exc:
            log_line("시작 프로그램 변경 실패: %s" % exc)
            one = {"status": "failed", "message": str(exc)}
        self._ui(self._toggle_done, one, mode)

    def _toggle_done(self, one, mode):
        self.set_busy(False)
        status = one.get("status")
        message = one.get("message") or ""
        color = OK if status == "done" else (WARN if status == "failed" else MUTED)
        self.set_status(message, color)
        if status != "done":
            self.messagebox.showwarning("시작 프로그램", message or "바꾸지 못했습니다.")
        threading.Thread(target=self._startup_worker, daemon=True).start()

    # -- ③ 프로세스 -------------------------------------------------------
    def on_refresh_processes(self, quiet=False):
        if self.busy or self.proc_busy:
            return
        self.proc_busy = True
        if not quiet:
            self.set_status("실행 중인 프로그램 목록을 가져오는 중입니다…")
        threading.Thread(target=self._proc_worker, args=(quiet,), daemon=True).start()

    def _proc_worker(self, quiet=False):
        try:
            data = get_processes()
        except Exception as exc:
            log_line("프로세스 목록 실패: %s" % exc)
            data = {"status": "error", "error": str(exc), "top_memory": [], "top_cpu": []}
        self.proc_busy = False
        self._ui(self._render_processes, data, quiet)

    def _render_processes(self, data, quiet=False):
        tk = self.tk
        checked = set()
        for row in self.proc_rows:
            try:
                if int(row["var"].get()) == 1:
                    checked.add((int(row["item"].get("pid") or 0),
                                 process_base_name(row["item"].get("name"))))
            except Exception:
                continue
        for row in self.proc_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.proc_rows = []
        if data.get("status") != "ok":
            note = data.get("error") or data.get("note") or "목록을 가져오지 못했습니다."
            if data.get("status") == "unsupported":
                note = "Windows 전용 기능입니다."
            label = tk.Label(self.proc_frame, text=note, bg=CARD, fg=MUTED, anchor="w",
                             justify="left", wraplength=900)
            label.pack(fill="x", pady=6)
            self.proc_rows.append({"frame": label, "var": None, "item": None})
            try:
                self.lbl_proc_meta.configure(text=note)
            except Exception:
                pass
            return
        rows = merge_process_rows(data)
        try:
            self.lbl_proc_meta.configure(
                text="전체 %s개 중 메모리·CPU 많이 쓰는 %d개 · 8초마다 자동으로 새로 읽습니다"
                     % (data.get("process_count") or "?", len(rows)))
        except Exception:
            pass
        for row in rows:
            frame = tk.Frame(self.proc_frame, bg=CARD)
            frame.pack(fill="x", pady=1)
            key = (int(row["pid"]), process_base_name(row["name"]))
            protected, reason = is_protected_process(row["name"], row["pid"])
            var = tk.IntVar(value=1 if (key in checked and not protected) else 0)
            check = tk.Checkbutton(frame, variable=var, bg=CARD, activebackground=CARD,
                                   state=("disabled" if protected else "normal"))
            check.pack(side="left")
            text = process_row_text(row)
            tk.Label(frame, text=text, bg=CARD, fg=(MUTED if protected else INK), anchor="w",
                     justify="left", wraplength=860,
                     font=(self.family, 9)).pack(side="left", fill="x", expand=True)
            if protected:
                tk.Label(frame, text="핵심", bg=CARD, fg=WARN,
                         font=(self.family, 8)).pack(side="right")
            self.proc_rows.append({"frame": frame, "var": var, "item": row, "check": check})
        if not quiet:
            self.set_status("프로세스 %d개를 읽었습니다. 끝낼 것을 체크하고 [선택 프로세스 끝내기]를 누르세요."
                            % len(rows))

    def _selected_processes(self):
        out = []
        for row in self.proc_rows:
            try:
                if int(row["var"].get()) == 1 and row["item"]:
                    out.append(row["item"])
            except Exception:
                continue
        return out

    def on_kill_process(self):
        if self.busy:
            return
        picked = self._selected_processes()
        if not picked:
            self.messagebox.showinfo("선택 없음", "끝낼 프로그램을 먼저 체크해 주세요.")
            return
        lines = "\n".join("· %s (PID %s, 메모리 %.0f MB)"
                          % (p.get("name"), p.get("pid"), float(p.get("mem_mb") or 0))
                          for p in picked[:8])
        if not self.messagebox.askyesno(
                "프로세스를 끝낼까요?",
                "다음 프로그램을 끝냅니다.\n\n%s\n\n"
                "· 저장하지 않은 작업은 사라질 수 있습니다.\n"
                "· Windows 핵심 프로세스(탐색기·svchost 등)는 절대 끝내지 않습니다.\n\n"
                "진행할까요?" % lines):
            return
        self.set_busy(True, "프로세스를 끝내는 중입니다…")
        threading.Thread(target=self._kill_worker, args=(picked,), daemon=True).start()

    def _kill_worker(self, picked):
        results = []
        for row in picked:
            try:
                one = kill_process(row.get("pid"), row.get("name"))
            except Exception as exc:
                one = {"status": "failed", "message": str(exc), "pid": row.get("pid"),
                       "name": row.get("name")}
            results.append(one)
        self._ui(self._kill_done, results)

    def _kill_done(self, results):
        self.set_busy(False)
        done = [r for r in results if r.get("status") == "done"]
        failed = [r for r in results if r.get("status") == "failed"]
        skipped = [r for r in results if r.get("status") == "skipped"]
        self.set_status("프로세스 %d개를 끝냈습니다. 실패 %d개, 건너뜀 %d개."
                        % (len(done), len(failed), len(skipped)),
                        OK if not failed else WARN)
        if skipped:
            self.set_status("%d개는 핵심 프로세스라 건너뛰었습니다." % len(skipped), MUTED)
        if failed:
            self.messagebox.showwarning(
                "끝내지 못한 프로세스",
                "\n".join("%s — %s" % (r.get("name"), r.get("message")) for r in failed[:6]))
        self.on_refresh_processes(quiet=True)

    def _process_tab_active(self):
        """③ 탭의 '프로세스' 칸이 보고 있을 때만 자동 새로고침한다."""
        try:
            if int(self.notebook.index("current")) != 2:
                return False
            if int(self.apps_notebook.index("current")) != 1:
                return False
            return True
        except Exception:
            return False

    def _auto_proc_tick(self):
        try:
            if (not self.busy and not self.proc_busy and int(self.var_auto.get()) == 1
                    and self._process_tab_active()):
                self.on_refresh_processes(quiet=True)
        except Exception:
            pass
        try:
            self.root.after(8000, self._auto_proc_tick)
        except Exception:
            pass

    # -- ③ 설치된 프로그램 -------------------------------------------------
    def on_load_apps(self, quiet=False):
        if not quiet:
            self.set_status("설치된 프로그램 목록을 읽는 중입니다…")
        threading.Thread(target=self._apps_worker, daemon=True).start()

    def _apps_worker(self):
        try:
            data = list_installed_programs()
        except Exception as exc:
            log_line("설치 프로그램 목록 실패: %s" % exc)
            data = {"status": "error", "items": [], "count": 0, "errors": [str(exc)]}
        self._ui(self._render_apps, data)

    def on_sort_apps(self, key):
        self.app_sort = key if key in ("size", "name", "date") else "size"
        self._render_apps({"status": "ok", "items": self.apps, "count": len(self.apps),
                           "truncated": False, "errors": []})

    def _render_apps(self, data):
        tk = self.tk
        for row in self.app_rows:
            try:
                row["frame"].destroy()
            except Exception:
                pass
        self.app_rows = []
        self.loaded["apps"] = True
        if data.get("status") == "unsupported":
            label = tk.Label(self.apps_frame, text="Windows 전용 기능입니다.", bg=CARD,
                             fg=MUTED, anchor="w")
            label.pack(fill="x", pady=6)
            self.app_rows.append({"frame": label, "item": None})
            try:
                self.lbl_apps_meta.configure(text="Windows 전용 기능입니다.")
            except Exception:
                pass
            return
        items = list(data.get("items") or [])
        self.apps = items
        if self.app_sort == "name":
            items.sort(key=lambda x: str(x.get("name") or "").lower())
        elif self.app_sort == "date":
            items.sort(key=lambda x: str(x.get("install_date") or ""), reverse=True)
        else:
            items.sort(key=lambda x: -int(x.get("size_bytes") or 0))
        order = {"size": "용량순", "name": "이름순", "date": "설치일순"}.get(self.app_sort, "")
        try:
            self.lbl_apps_meta.configure(
                text="%d개 (표시 %d개) · %s · 제거는 제조사 제거 창에서 직접 진행합니다"
                     % (int(data.get("count") or len(items)), len(items), order))
        except Exception:
            pass
        if not items:
            label = tk.Label(self.apps_frame, text="프로그램을 찾지 못했습니다.", bg=CARD,
                             fg=MUTED, anchor="w")
            label.pack(fill="x", pady=6)
            self.app_rows.append({"frame": label, "item": None})
            return
        for item in items[:150]:
            frame = tk.Frame(self.apps_frame, bg=CARD)
            frame.pack(fill="x", pady=1)
            body = tk.Frame(frame, bg=CARD)
            body.pack(side="left", fill="x", expand=True)
            head = tk.Frame(body, bg=CARD)
            head.pack(fill="x")
            tk.Label(head, text=str(item.get("name") or ""), bg=CARD, fg=INK,
                     font=(self.family, 9, "bold")).pack(side="left")
            extra = []
            if item.get("version"):
                extra.append(str(item.get("version")))
            extra.append(item.get("size_human") or "-")
            if item.get("install_date"):
                extra.append("설치 " + str(item.get("install_date")))
            tk.Label(head, text="  " + " · ".join(extra), bg=CARD, fg=MUTED,
                     font=(self.family, 9)).pack(side="left")
            if item.get("block_reason"):
                tk.Label(body, text=item.get("block_reason"), bg=CARD, fg=MUTED, anchor="w",
                         justify="left", wraplength=760,
                         font=(self.family, 9)).pack(fill="x")
            button = tk.Button(frame, text="제거", command=lambda it=item: self.on_uninstall_app(it),
                               bg="#eceff3", fg=INK, relief="flat", bd=0, padx=10, pady=3,
                               state=("normal" if item.get("uninstall_allowed") else "disabled"))
            button.pack(side="right", padx=(8, 0))
            self.app_rows.append({"frame": frame, "item": item, "button": button})

    def on_uninstall_app(self, item):
        if not item:
            return
        if not self.messagebox.askyesno(
                "제거 창을 열까요?",
                "'%s' 의 제거 프로그램을 엽니다.\n"
                "· 이 프로그램은 제거 창만 열어 드리고, 실제 제거는 그 창에서 진행됩니다.\n"
                "· 제거를 취소하면 아무 일도 일어나지 않습니다.\n\n진행할까요?"
                % (item.get("name") or "")):
            return
        self.set_status("제거 창을 여는 중입니다…")
        threading.Thread(target=self._uninstall_worker, args=(item,), daemon=True).start()

    def _uninstall_worker(self, item):
        try:
            one = launch_uninstall(item)
        except Exception as exc:
            one = {"status": "failed", "message": str(exc)}
        self._ui(self._uninstall_done, one)

    def _uninstall_done(self, one):
        ok = one.get("status") == "done"
        message = one.get("message") or ""
        self.set_status(message, OK if ok else WARN)
        if not ok:
            self.messagebox.showwarning("제거", message or "제거 창을 열지 못했습니다.")

    def on_open_apps_features(self):
        ok, why = open_apps_features()
        if ok:
            self.set_status("Windows '앱 및 기능' 창을 열었습니다.")
        else:
            self.set_status(why or "앱 및 기능 창을 열지 못했습니다.", WARN)

    # -- 주기 확인 -------------------------------------------------------
    def _poll_command(self):
        try:
            if self.command_path and os.path.exists(self.command_path):
                mtime = os.path.getmtime(self.command_path)
                if mtime > (self.command_mtime or 0) + 0.5:
                    self.on_refresh_command(quiet=True)
                    self.set_status("비서가 새 처방을 올렸습니다. 목록을 확인해 주세요.", ACCENT)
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
    parser.add_argument("--dry-run-prescription", default="",
                        help="지시 파일(items+actions)을 통째로 시험 실행합니다(실제 변경 없음).")
    parser.add_argument("--check-health", action="store_true",
                        help="디스크·오류 기록만 빠르게 보고 경고를 출력합니다.")
    parser.add_argument("--list-temp", action="store_true",
                        help="임시·캐시 폴더와 용량을 출력합니다(아무것도 지우지 않음).")
    parser.add_argument("--list-startup", action="store_true", help="시작 프로그램 목록을 출력합니다.")
    parser.add_argument("--list-apps", action="store_true", help="설치된 프로그램 목록을 출력합니다.")
    parser.add_argument("--list-dev", action="store_true",
                        help="개발·AI 찌꺼기 목록을 출력합니다(아무것도 지우지 않음).")
    parser.add_argument("--list-duplicates", action="store_true",
                        help="중복 사본·옛날 설치파일 목록을 출력합니다(아무것도 지우지 않음).")
    parser.add_argument("--ram", action="store_true", help="지금 RAM 사용률을 출력합니다.")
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
    if args.dry_run_prescription:
        share = args.share or find_share_dir()
        folder = channel_dir(share, create=False) if share else None
        path = args.dry_run_prescription
        if path and os.path.isdir(path) and folder:
            path = os.path.join(folder, COMMAND_FILE)
        raw = load_json(path, None) if path and os.path.exists(path) else None
        if raw is None:
            print("지시 파일을 읽을 수 없습니다: %s" % (path or "(경로 없음)"))
            return 2
        command = normalize_command(raw, share_dir=share,
                                   program_dir=os.path.dirname(os.path.abspath(__file__)))
        result = run_prescription(command.get("items") or [], command.get("actions") or [],
                                 share, os.path.dirname(os.path.abspath(__file__)),
                                 dry_run=True)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.check_health:
        health = quick_health()
        print(json.dumps(health, ensure_ascii=False, indent=2))
        print("")
        print(alert_banner_text(health) or "경고 없음")
        return 0
    if args.list_temp:
        targets = scan_temp_targets()
        print(json.dumps(targets, ensure_ascii=False, indent=2))
        print("합계: %s" % human_bytes(temp_targets_total(targets)))
        return 0
    if args.list_startup:
        data = get_startup_items()
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.list_apps:
        data = list_installed_programs()
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.list_dev:
        data = dev_leftover_items()
        print(json.dumps(data, ensure_ascii=False, indent=2))
        print("합계: %s" % (data.get("total_human") or "0 B"))
        return 0
    if args.list_duplicates:
        data = duplicate_and_installers()
        print(json.dumps(data, ensure_ascii=False, indent=2))
        print("되찾을 수 있는 양: %s" % (data.get("reclaimable_human") or "0 B"))
        return 0
    if args.ram:
        print(json.dumps(ram_status(), ensure_ascii=False, indent=2))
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
