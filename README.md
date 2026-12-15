# 천문사 PC 관리 v1.0.2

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
| `천문사_PC관리_확인.bat` (선택) | 설치가 제대로 됐는지 스스로 30여 가지를 시험 |
| `verify_windows.py` (선택) | 위 확인 배치가 부르는 검사 스크립트 |

프로그램 파일 셋(`bat`·`py`·`json`)은 **항상 같은 폴더**에 두세요.

## 창 구성 (탭 3개)

| 탭 | 하는 일 |
|---|---|
| **① 진단 · 비서 처방** | 진단 보고서 보내기 / 비서가 보낸 목록 확인 / 선택한 것 실행 |
| **② 찌꺼기 청소 · 응급복구** | 임시 파일·브라우저 캐시 한 번에 비우기 / DNS 초기화 / 탐색기 재시작 / 시스템 파일 검사 |
| **③ 시작프로그램 · 프로세스 · 설치앱** | 안에서 다시 세 칸: 시작 프로그램 켜고 끄기 / 메모리·CPU 많이 쓰는 프로세스 보고 끝내기 / 설치된 프로그램 목록과 제거 창 |

창 맨 위에는 **경고 배너**가 있습니다. 디스크 여유 공간이 20GB(또는 전체의 10%)보다 적거나
최근 7일 오류 기록이 50건을 넘거나 같은 오류가 10번 이상 반복되면 빨간 줄로 알려 줍니다.
[상태 다시 확인] 으로 언제든 다시 확인할 수 있습니다.

## 처음 실행

1. 구글 드라이브(PC용)가 켜져 있고 `내 드라이브\천문사_피클_공유함` 이 보이는지 확인합니다.
2. `천문사_PC관리.bat` 을 두 번 누릅니다.
   - 윈도우가 "Windows의 PC 보호" 창을 띄우면 **추가 정보 → 실행** 을 누릅니다.
   - 크롬이 내려받기를 막으면 **유지** 를 누릅니다.
3. 창이 열리면 위쪽에 공유함 경로가 보입니다. 못 찾으면 **[폴더 직접 선택]** 으로
   `천문사_피클_공유함` 폴더를 골라 주세요. 한 번 고르면 기억합니다.
4. **[진단 보고서 보내기]** → 확인 → 1~3분 기다립니다.
   `천문사_피클_공유함\PC관리\pc_report.json` 이 만들어집니다.
5. 피클에게 "진단 보고서 확인해 봐"라고 말하면, 비서가 보고서를 보고
   `PC관리\pc_command.json` 에 처방을 올립니다.
6. 프로그램에서 **[지시 새로고침]** 을 누르면 목록이 뜹니다. (1분마다 스스로도 확인합니다.)
7. 남길 것만 체크하고 **[선택 항목 휴지통으로 삭제]** 또는 **[선택한 처방 실행]** 을 누릅니다.
   - 파일은 **휴지통으로 이동**합니다. 영구 삭제가 아니라 휴지통에서 되살릴 수 있습니다.
   - 결과는 `PC관리\pc_action_result.json` 에 남아 비서도 확인합니다.

## ② 찌꺼기 청소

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
    {"type": "flush_dns"}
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

- `clean_temp` 의 `paths` 는 임시·캐시 폴더(와 그 안쪽)만 허용됩니다. 다른 경로는 실행하지 않습니다.
- `kill_process` 는 핵심 프로세스·이름 불일치를 실행 단계에서 다시 막습니다.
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
py -3 pc_manager.py --dry-run-prescription <지시 파일>   처방을 시험 실행(아무것도 바꾸지 않음)
```

## 기록 위치

- 설정·로그: `%APPDATA%\CheonmunsaPCManager\` (`config.json`, `app.log`,
  `startup_backup.json`, `DisabledStartup\`)
- 실패 시 `app.log` 를 보내 주시면 원인을 바로 찾을 수 있습니다.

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
