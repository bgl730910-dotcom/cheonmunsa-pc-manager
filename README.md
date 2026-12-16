# 천문사 PC 관리 v1.0.5

피클(비서)과 이 PC가 구글 드라이브 공유함 `천문사_피클_공유함` 을 통해 진단 내용과 정리 처방을
주고받으면서, 컴퓨터 관리까지 한 화면에서 하는 Windows 10/11 용 프로그램입니다.
설치할 것이 없고, 파이썬 표준 라이브러리만 씁니다(외부 패키지 0개).

## 파일

| 파일 | 하는 일 |
|---|---|
| `천문사_PC관리.bat` | 두 번 눌러 실행하는 시작 파일 (파이썬을 찾아 `pc_manager.py` 를 실행) |
| `pc_manager.py` | 프로그램 본체 |
| `version.json` | 버전 표시와 자동 업데이트 안내 |
| `사용법.txt` | 3단계 사용법 |
| `천문사_PC관리_확인.bat` (선택) | 설치가 제대로 됐는지 스스로 70여 가지를 시험 |
| `verify_windows.py` (선택) | 위 확인 배치가 부르는 검사 스크립트 |

프로그램 파일 셋(`bat`·`py`·`json`)은 **항상 같은 폴더**에 두세요.

## 창 구성 (탭 3개)

| 탭 | 하는 일 |
|---|---|
| **① 진단 · 비서 처방** | 진단 보고서 보내기 / 비서가 보낸 목록 확인 / 선택한 것 실행 |
| **② 찌꺼기 청소 · 응급복구** | 안에서 다시 네 칸: 임시 파일·브라우저 캐시 비우기와 응급복구(DNS 초기화·탐색기 재시작·시스템 파일 검사) / **개발·AI 찌꺼기** / **중복·옛날 설치파일** / **RAM 쾌적화** |
| **③ 시작프로그램 · 프로세스 · 설치앱** | 안에서 다시 세 칸: 시작 프로그램 켜고 끄기 / 메모리·CPU 많이 쓰는 프로세스 보고 끝내기 / 설치된 프로그램 목록과 제거 창 |

창 맨 위에는 **경고 배너**가 있습니다. 디스크 여유 공간이 20GB(또는 전체의 10%)보다 적거나
최근 7일 오류 기록이 50건을 넘거나 같은 오류가 10번 이상 반복되면 빨간 줄로 알려 줍니다.
[상태 다시 확인] 으로 언제든 다시 확인할 수 있습니다.

## ② 개발·AI 찌꺼기 (v1.0.3)

AI 도구와 개발 도구가 쌓아 두는 큰 폴더를 찾아 **용량·마지막 사용일·안전도**와 함께 보여 줍니다.

| 안전도 | 뜻 | 예 |
|---|---|---|
| **안전** | 다시 받으면 그만인 캐시 | `.cache\pip`, `.cache\huggingface`, `AppData\Local\npm-cache`, `.gradle\caches`, `.android\cache`, `__pycache__` |
| **주의** | 다시 받거나 다시 빌드해야 함 | `.ollama\models`, `.nuget\packages`, `node_modules`, `build`, `dist`, 오래된 `.venv` |
| **삭제 금지** | 목록에만 보여 주고 지우지 않음 | `AppData\Local\Programs\Ollama`(프로그램 본체) |

- [개발·AI 찌꺼기 찾기] 를 누르면 사용자 폴더와 흔한 개발 폴더를 훑어 **큰 것부터** 보여 줍니다.
- 체크한 것만 [선택 항목 정리] 로 **폴더째** 정리합니다(기본 휴지통, [바로 지우기] 체크 시 즉시 삭제).
- 안전장치
  - 소스 코드 폴더와 `.git` 은 **목록에도 지울 대상에도** 넣지 않습니다.
  - `pyvenv.cfg` 가 없는 `.venv`/`venv` 는 가상환경으로 보지 않습니다.
  - 정해 둔 이름(위 표)과 사용자 폴더 안쪽이 아니면 함수 차원에서 거부합니다.
  - 휴지통으로 옮긴 큰 폴더는 **휴지통을 비워야** 실제 용량이 늘어납니다.

## ② 중복 사본 · 옛날 설치파일 (v1.0.3)

- `다운로드`·`바탕 화면`·`문서` 만 훑습니다(Windows·Program Files 등은 훑지도 않습니다).
- **이름이 비슷한 것만으로는 중복으로 묶지 않습니다.** 크기와 SHA256 해시가 실제로 같을 때만 묶습니다.
  - 같은 내용이면 이름에 `(1)`·`- 복사본`·`copy` 가 붙은 쪽을 **사본**으로, 표시가 없는 쪽을 **원본**으로 남깁니다.
  - 원본 줄은 체크할 수 없습니다(잠금).
- `.exe` `.msi` `.apk` `.zip` `.7z` 중 **30일 넘게 쓰지 않은** 파일을 용량순으로 보여 줍니다(기본은 체크 안 됨).
- 비서 처방으로 지울 때는 지우기 직전에 **같은 내용의 다른 파일이 있는지 다시 확인**합니다(없으면 지우지 않음).

## ② RAM 쾌적화 (v1.0.3)

- 지금 **RAM 사용률·사용 중/전체/남은 메모리**를 보여 줍니다.
- **[지금 쾌적화 (RAM 부스트)]**
  1. 브라우저·프로그램 캐시를 비웁니다(체크 해제 가능 — 다시 받으면 되돌아옴).
  2. 실행 중인 프로그램의 **워킹셋**(`psapi.EmptyWorkingSet`)을 정리합니다. 실패한 프로세스는 예외 없이 건너뜁니다.
  3. **전/후 사용률과 남은 메모리를 그대로** 보여 줍니다(늘지 않았으면 늘지 않았다고 표시).
- 프로그램을 **끝내지는 않습니다**. [유휴 백그라운드 프로그램도 고르기]를 체크하면 메모리를 많이 쓰는
  비핵심 프로그램 목록이 나오고, **고른 것만** 끝낼 수 있습니다.
- 핵심 프로세스 25+종(PID 0·4, explorer·svchost·lsass·csrss·wininit·services·MsMpEng …)과 이 프로그램 자신은
  워킹셋 정리에서도 제외되고, 종료는 언제나 코드에서 막힙니다.

## 처음 실행

1. 구글 드라이브(PC용)가 켜져 있고 `내 드라이브\천문사_피클_공유함` 이 보이는지 확인합니다.
2. `천문사_PC관리.bat` 을 두 번 누릅니다.
   - 윈도우가 "Windows의 PC 보호" 창을 띄우면 **추가 정보 → 실행** 을 누릅니다.
   - 크롬이 내려받기를 막으면 **유지** 를 누릅니다.
3. 창이 열리면 위쪽에 공유함 경로가 보입니다. 못 찾으면 **[폴더 직접 선택]** 으로
   `천문사_피클_공유함` 폴더를 골라 주세요. 한 번 고르면 기억합니다.
4. **[진단 보고서 보내기]** → 확인 → 1~4분 기다립니다.
   `천문사_피클_공유함\PC관리\pc_report.json` 이 만들어집니다.
5. 피클에게 "진단 보고서 확인해 봐"라고 말하면, 비서가 보고서를 보고
   `PC관리\pc_command.json` 에 처방을 올립니다.
6. 프로그램에서 **[지시 새로고침]** 을 누르면 목록이 뜹니다. (1분마다 스스로도 확인합니다.)
7. 남길 것만 체크하고 **[선택 항목 휴지통으로 삭제]** 또는 **[선택한 처방 실행]** 을 누릅니다.
   - 파일은 **휴지통으로 이동**합니다. 영구 삭제가 아니라 휴지통에서 되살릴 수 있습니다.
   - 결과는 `PC관리\pc_action_result.json` 에 남아 비서도 확인합니다.
- 진단 보고서(v1.0.3)에는 `dev_ai_leftovers`(어느 폴더가 몇 GB인지), `duplicate_and_installers`
  (중복 사본·옛날 설치파일과 되찾을 수 있는 양), `memory`(RAM 사용률)가 함께 담깁니다.

## ② 임시 파일·브라우저 캐시

- `%TEMP%`, `C:\Windows\Temp`, `AppData\Local\Temp`, 크롬·엣지 캐시(프로필별 `Cache`,
  `Code Cache`, `GPUCache` …), `CrashDumps`, `INetCache` 를 재어 **합계 용량**을 보여 줍니다.
- 고른 폴더의 **내용만** 비웁니다(폴더 자체는 남김).
- 기본은 **휴지통으로 이동**(되살릴 수 있음)이고, [바로 지우기]를 체크하면 즉시 삭제합니다.
- 안전장치
  - 최근 1시간 안에 손댄 파일은 건너뜁니다(쓰고 있는 파일일 수 있음).
  - 폴더 안에 최근에 쓴 파일이 하나라도 있으면 그 폴더는 통째로 지우지 않습니다.
  - 사용 중이라 지워지지 않은 파일은 실패로 기록만 하고 넘어갑니다(오류창 없음).
  - 위 목록에 없는 경로는 이 기능이 **절대** 건드리지 않습니다.

## ② 응급 복구

| 버튼 | 하는 일 |
|---|---|
| 인터넷 DNS 초기화 | `ipconfig /flushdns` — 인터넷 주소가 안 열릴 때 |
| 탐색기 다시 시작 | 탐색기를 껐다 켭니다(화면이 한 번 깜빡임). 윈도우가 스스로 켜면 중복 실행하지 않습니다 |
| 시스템 파일 검사 | `sfc /scannow` 를 새 창에서 실행. 관리자 권한이 없으면 UAC 확인 창을 띄웁니다(10~30분) |

## ③ 시작 프로그램

- 읽는 곳: `HKCU\...\Run`, `HKCU\...\RunOnce`, `HKLM\...\Run`, `HKLM\...\RunOnce`,
  `HKLM\...\WOW6432Node\...\Run`, 사용자·공용 시작프로그램 폴더
- **[끄기]** 는 사용자 Run 항목과 사용자 시작프로그램 폴더의 바로가기만 됩니다.
  - 레지스트리 항목은 `HKCU\Software\CheonmunsaPCManager\DisabledRun` 백업 키로 옮깁니다.
  - 바로가기는 `%APPDATA%\CheonmunsaPCManager\DisabledStartup\` 으로 옮깁니다.
- **[다시 켜기]** 로 언제든 원래 자리로 되돌립니다(원래 명령·종류 그대로).
- 처방전(`pc_command.json`)의 `disable_startup`·`enable_startup` 에 `kind: "folder"` 와 `path` 를
  적어 보내면 시작프로그램 폴더 항목도 한 번에 끄고 켜며, `kind`·`location` 이 없어도 폴더 경로면 폴더 항목으로 알아봅니다(v1.0.5).
- 공용(HKLM)·공용 시작프로그램 항목은 **보기만** 됩니다(관리자 권한 필요).
- 백신·보안 프로그램(SecurityHealth, Defender 등)은 끄기가 막혀 있습니다.

## ③ 프로세스

- 메모리·CPU 를 많이 쓰는 프로세스 TOP 을 이름·PID·메모리(MB)·CPU(%)·시작 시각과 함께 보여 줍니다.
  탭이 열려 있을 때 8초마다 스스로 새로 읽습니다([자동 새로고침] 체크).
- 고른 것만 **[선택 프로세스 끝내기]** 로 끝냅니다. 정상 종료를 먼저 요청하고,
  그래도 살아 있으면 강제 종료합니다.
- **절대 끝내지 않는 것(코드에서 차단)**: `System`(PID 4), `System Idle Process`, `Registry`,
  `Memory Compression`, `Secure System`, `smss`, `csrss`, `wininit`, `winlogon`, `services`,
  `lsass`, `svchost`, `explorer`, `fontdrvhost`, `dwm`, `audiodg`, `sihost`, `taskhostw`,
  `ctfmon`, `lsaiso`, `MsMpEng`, `NisSrv`, `SecurityHealthService`, `SgrmBroker`, `SmartScreen`
  — 그리고 이 프로그램 자신.
- 요청한 이름과 실제 PID 의 프로세스 이름이 다르면(다른 프로그램이 그 번호를 이어받은 경우)
  끝내지 않고 알려 줍니다.

## ③ 설치된 프로그램

- `HKLM`(64·32비트)와 `HKCU` 의 `Uninstall` 키에서 이름·버전·용량·설치일·제거 명령을 읽어
  용량순/이름순/설치일순으로 보여 줍니다. 시스템 구성요소·업데이트 항목은 기본으로 숨깁니다.
- **[제거]** 는 제조사 제거 프로그램을 엽니다(실제 제거는 그 창에서 진행).
  `MsiExec.exe /I{...}` 는 `/X{...}` 로 바꿔 제거를 시작합니다.
  조용한 제거(QuietUninstallString)는 쓰지 않습니다.
- **[앱 및 기능 열기]** 는 윈도우 설정의 앱 목록을 엽니다.

## 진단 보고서에 담기는 것

- 디스크 전체 용량 / 여유 공간 / 사용률
- 용량을 많이 쓰는 폴더 TOP 30 (숨은 폴더 포함), 대표 폴더별 용량
- 100MB가 넘는 오래된 파일 목록 (마지막 수정일·경과일)
- 메모리를 많이 쓰는 프로그램 TOP 15 / CPU를 많이 쓰는 프로그램 TOP 15
- 시작 프로그램 목록 (레지스트리 Run + 시작프로그램 폴더 + 꺼 둔 항목)
- 최근 7일간 윈도우 오류 기록 요약 (Application / System, 오류·심각)
- **경고(`alerts`)와 판정(`health`)**: 디스크 부족, 오류 다발, 같은 오류 반복
- PC 이름, 사용자, 윈도우·파이썬 버전, 켜 둔 시간, 관리자 권한 여부
- **이 PC의 기능 점검**: 화면(tkinter), PowerShell, 휴지통 API 가 실제로 되는지

구글 드라이브 같은 가상 드라이브는 검사하지 않습니다(느리고 의미가 없어서).

## 비서와 주고받는 파일 (형식)

### PC → 비서 : `PC관리\pc_report.json`
위 진단 보고서. `schema` 는 `cheonmunsa.pc_manager.report`.

### 비서 → PC : `PC관리\pc_command.json`

```json
{
  "schema": "cheonmunsa.pc_manager.command",
  "schema_version": 1,
  "command_id": "cmd-20261215-01",
  "issued_at": "2026-12-15T15:10:00+09:00",
  "diagnosis_summary": "화면에 보여 줄 설명",
  "items": [
    {"id": "1", "path": "C:\\Users\\bgl73\\Downloads\\old.iso", "size": "1.2 GB",
     "reason": "설치가 끝난 이미지", "safety": "safe", "default_checked": true}
  ],
  "actions": [
    {"type": "clean_temp", "mode": "recycle", "paths": ["%TEMP%"]},
    {"type": "disable_startup", "name": "OneDrive", "location": "HKCU\\Run"},
    {"type": "enable_startup", "name": "OneDrive"},
    {"type": "kill_process", "pid": 8123, "name": "chrome"},
    {"type": "flush_dns"},
    {"type": "clean_dev_cache", "safety": "safe", "mode": "recycle"},
    {"type": "clean_duplicates", "paths": ["C:\\Users\\bgl73\\Downloads\\보고서 (1).pdf"]},
    {"type": "ram_boost", "clear_cache": true}
  ]
}
```

- `items`: v1.0.1 과 똑같습니다(휴지통으로 옮길 항목). `actions` 가 없으면 v1.0.1 과 100% 같이 동작합니다.
- `actions` 의 종류

  | type | 필요한 값 | 하는 일 |
  |---|---|---|
  | `clean_temp` | `mode`(`recycle`\|`purge`, 기본 recycle), `paths`(없으면 임시·캐시 전체) | 임시 파일·캐시 비우기 |
  | `disable_startup` | `name`, `location`(기본 `HKCU\Run`) 또는 `path`(바로가기) | 시작 프로그램 끄기(백업 보관) |
  | `enable_startup` | `name` (+ `path`) | 꺼 둔 시작 프로그램 다시 켜기 |
  | `kill_process` | `pid`, `name` (둘 다 필요) | 프로세스 끝내기 |
  | `flush_dns` | 없음 | `ipconfig /flushdns` |
  | `clean_dev_cache` | `safety`(`safe`\|`check`, 기본 safe), `paths`(없으면 그 등급 전체), `mode` | 개발·AI 캐시·모델 폴더 정리(폴더째) |
  | `clean_duplicates` | `paths`(필수), `mode` | 중복 사본·옛날 설치파일 정리(지우기 전 해시 재확인) |
  | `ram_boost` | `clear_cache`(기본 true) | 브라우저 캐시 비우기 + 워킹셋 정리 |

- `clean_temp` 의 `paths` 는 임시·캐시 폴더(와 그 안쪽)만 허용됩니다. 다른 경로는 실행하지 않습니다.
- `kill_process` 는 핵심 프로세스·이름 불일치를 실행 단계에서 다시 막습니다.
- `clean_dev_cache` 의 `paths` 는 정해 둔 개발·AI 캐시 자리(와 그 안쪽)만 허용되고, `삭제 금지` 등급
  (`AppData\Local\Programs\Ollama` 등)과 `.git` 은 실행 단계에서도 거부합니다.
- `clean_duplicates` 의 `paths` 는 다운로드·바탕 화면·문서 안의 파일만 허용되고, 지우기 직전에
  같은 크기·같은 SHA256 파일이 실제로 더 있는지 다시 확인합니다(없으면 지우지 않음).
- 실행 전에 화면에서 사람이 확인 체크를 해야 하고, 체크한 것만 실행됩니다.

### PC → 비서 : `PC관리\pc_action_result.json`

```json
{
  "schema": "cheonmunsa.pc_manager.result",
  "mode": "recycle_bin+actions",
  "succeeded_count": 1, "failed_count": 0, "skipped_count": 0,
  "total_freed_human": "1.2 GB",
  "results": [ ... v1.0.1 과 같은 삭제 결과 ... ],
  "deletions": { ... 같은 내용 한 번 더 ... },
  "actions": {"requested_count": 2, "succeeded_count": 2, "failed_count": 0,
              "results": [{"id": "a1", "type": "flush_dns", "status": "done", "message": "..."}]},
  "actions_succeeded_count": 2
}
```

맨 위쪽 키(`mode`·`results`·`total_freed_bytes` …)는 v1.0.1 과 같은 뜻이라 예전 방식으로 읽어도 됩니다.

## 안전장치 (절대 지워지지 않는 것)

- 드라이브 루트 (`C:\`, `D:\` …)
- `C:\Windows` 와 그 안쪽 전부, `C:\Program Files`, `C:\Program Files (x86)`,
  `C:\ProgramData`, `C:\Windows.old`, `C:\$Recycle.Bin`, `C:\Recovery`
- 사용자 폴더 자체 (`C:\Users\bgl73`), `AppData`, `AppData\Local`, `AppData\Roaming`,
  `Desktop`, `Documents`, `Downloads`, `Pictures`, `Videos`, `Music`, `OneDrive` **폴더 자체**
  (그 안의 파일·하위 폴더는 정리할 수 있습니다)
- 드라이브 바로 아래 폴더 (`C:\Temp` 같은 것) 자체
- 네트워크(UNC) 경로, 바로가기(심볼릭 링크·정션), 와일드카드 경로
- 공유함 폴더와 이 프로그램 폴더
- Windows 핵심 프로세스 (③ 탭 목록 참고)

이 판정은 프로그램 안에서 두 겹(시스템 폴더 목록 + 상위 폴더 깊이 규칙)으로 하고,
삭제 직전에 다시 한 번 확인합니다. 지워지지 않은 항목은 실패로 기록됩니다.

## 자동 업데이트

프로그램을 켤 때 GitHub의 `version.json` 을 확인해서 새 버전이 있으면
`pc_manager.py` 를 내려받아 검사한 뒤 `pc_manager.py.bak` 으로 백업하고 바꿔서 다시 시작합니다.
인터넷이 없거나 파일이 이상하면 아무것도 바꾸지 않고 그대로 실행됩니다.
[업데이트 확인] 버튼으로 직접 확인할 수도 있습니다.

## 명령줄(고급)

```
py -3 pc_manager.py --version              버전만 출력
py -3 pc_manager.py --selftest             안전장치 자체 점검
py -3 pc_manager.py --scan                 화면 없이 진단 보고서만 만들기
py -3 pc_manager.py --check-update         새 버전 확인
py -3 pc_manager.py --check-health         디스크·오류만 빠르게 확인
py -3 pc_manager.py --list-temp            임시·캐시 폴더와 용량 보기
py -3 pc_manager.py --list-startup         시작 프로그램 목록 보기
py -3 pc_manager.py --list-apps            설치된 프로그램 목록 보기
py -3 pc_manager.py --list-dev             개발·AI 찌꺼기 목록 보기
py -3 pc_manager.py --list-duplicates      중복 사본·옛날 설치파일 목록 보기
py -3 pc_manager.py --ram                  지금 RAM 사용률 보기
py -3 pc_manager.py --dry-run-prescription <지시 파일>   처방을 시험 실행(아무것도 바꾸지 않음)
```

## 기록 위치

- 설정·로그: `%APPDATA%\CheonmunsaPCManager\` (`config.json`, `app.log`,
  `startup_backup.json`, `DisabledStartup\`)
- 실패 시 `app.log` 를 보내 주시면 원인을 바로 찾을 수 있습니다.

## v1.0.5 에서 달라진 점

- **시작 프로그램 끄기가 하나도 되지 않던 문제 2가지 수정**(비서가 보낸 `pc_command.json` 27건 전부 실패).
  - **레지스트리 항목** — 끈 항목을 보관하는 백업 키 주소에 `HKCU\` 가 빠져, 있는 항목도
    `레지스트리 위치가 올바르지 않습니다: Software\CheonmunsaPCManager\DisabledRun` 으로 전부 실패했습니다.
    백업 키를 `HKCU\Software\CheonmunsaPCManager\DisabledRun` 로 바로잡아 끄기·다시 켜기가 모두 됩니다.
  - **시작프로그램 폴더 항목** — 처방전의 `kind: "folder"` 를 보지 않고 `location` 만 보아,
    `C:\Users\...\Startup` 폴더 항목을 레지스트리로 잘못 알아보고 `알 수 없는 시작프로그램 위치입니다.`
    로 11건을 막았습니다. 이제 `kind`(`folder`·`startup_folder`·`폴더`)를 먼저 보고, `kind` 가 없어도
    `location` 이 드라이브 경로(`:`)이거나 `\Startup` 이면 폴더 항목으로 알아봅니다.
  - 끈 폴더 항목은 보관 목록에 `사용자 시작프로그램` 같은 원래 자리 이름으로 남습니다.
- 확인 배치(`천문사_PC관리_확인.bat`)에 **시작프로그램 폴더 항목 끄기/다시 켜기(실제 파일)** 와
  **백업 키 하이브 접두사** 시험을 더했습니다.
- 기능·진단 보고서 형식·처방전 형식은 v1.0.4 와 같습니다(버그 수정만).

## v1.0.4 에서 달라진 점

- **① 탭 [선택한 처방 실행] 버튼이 사라지던 문제 수정** — 화면 배율(DPI)이 크거나 창이 작으면
  위쪽 목록 카드가 남은 높이를 다 가져가, 마지막에 붙인 `3. 확인 후 실행` 카드가 0px 로 잘렸습니다.
  이제 이 카드를 **창 바닥에 먼저 고정**해 어떤 화면 크기에서도 버튼이 보입니다.
- 같은 이유로 잘릴 수 있던 곳을 모두 같은 방식(바닥 먼저 고정)으로 바꿨습니다:
  ② 탭 첫 칸의 **응급 복구** 카드, 각 칸의 **[바로 지우기] 체크박스와 안내 줄**, 창 맨 아래 **상태 줄**.
- 진단 요약칸(`height=4` → `3`)을 한 줄 줄여 목록 자리를 늘렸습니다.
- 기능·진단 보고서 형식·처방전은 v1.0.3 과 같습니다(새 기능 없음, 화면 배치만 수정).

## v1.0.3 에서 달라진 점

- **개발·AI 찌꺼기** — Ollama 모델·허깅페이스·pip/npm/Gradle·안드로이드 캐시, 프로젝트 안의
  `node_modules`·`build`·`dist`·`__pycache__`·오래된 `.venv` 를 용량·마지막 사용일·안전도와 함께 보여 주고
  체크한 것만 정리(소스 코드·`.git` 은 목록에도 넣지 않음)
- **중복 사본·옛날 설치파일** — 크기+SHA256 이 같은 것만 중복 판정, 30일 넘은 `.exe`·`.msi`·`.apk`·`.zip`·`.7z`
- **RAM 쾌적화** — 사용률·남은 메모리 표시, 브라우저 캐시 + 워킹셋 정리, 전후 비교 표시
- 진단 보고서에 `dev_ai_leftovers`·`duplicate_and_installers`·`memory` 추가
- 처방전에 `clean_dev_cache`·`clean_duplicates`·`ram_boost` 추가(기존 형식 그대로)
- ② 탭을 하위 칸 4개로 정리(임시·캐시·응급복구 / 개발·AI / 중복·설치파일 / RAM)

## v1.0.2 에서 달라진 점

- 임시 파일·브라우저 캐시 한 번에 청소 (①기능 추가)
- 시작 프로그램 켜기/끄기 + 되돌리기
- 프로세스 실시간 목록과 안전 종료(핵심 프로세스 차단)
- 설치된 프로그램 목록·제조사 제거 창 열기
- 통합 처방전(`actions`) — 휴지통 항목과 추가 조치를 한 번에
- 디스크·반복 오류 경고 배너(보고서에도 `alerts`·`health`)
- 응급 복구 3종(DNS 초기화·탐색기 재시작·시스템 파일 검사)
- 창을 탭 3개로 정리, 휴지통 이동을 100개씩 나눠 실행(긴 명령줄 제한 회피)

## 만든 곳

GitHub: https://github.com/bgl730910-dotcom/cheonmunsa-pc-manager
