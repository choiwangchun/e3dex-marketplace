# PML 브리지 · PML.NET · Standalone 호스트

.NET에서 E3D 세션을 열고(`Standalone`), PML을 실행해 결과를 읽고(`CommandLine.Command`), .NET 타입을 PML에 노출하는(`[PMLNetCallable]`) 경로를 정리했다. 시그니처, 메타데이터 토큰, IL 호출 체인은 설치본에서 확인했다 [관측]. **창 없이 기동이 끝나는지는 미해결(U-08)**이다. 이 문서의 호스트 설계는 실제 기동 검증 전까지 계획안이다.

실모델에서 PML을 실행할 때는 플러그인의 E3D 작업 절차가 제공하는 세션을 먼저 쓴다. 별도 Standalone 호스트는 그 절차로 처리할 수 없는 일괄 작업을 사용자가 명시적으로 요청했을 때 설계한다.

## Standalone 호스트

### 플랫폼 제약 [관측]

- `Aveva.E3D.Standalone.dll`과 `StartUp3D.dll`은 PE32 x86, `il-only`, `32-bit-required`, strong-name 서명 어셈블리다. CLR 메타데이터는 v4.0.30319다.
- `core.dll`과 `Core3D.dll`은 네이티브 x86이다. 따라서 호스트는 **`<PlatformTarget>x86</PlatformTarget>`**으로 빌드한다. AnyCPU+Prefer32Bit는 쓰지 않는다.
- 대상 프레임워크는 `net461`이다. `draw.exe.config`가 요구하는 4.6.1 이상에 맞춘 값이다. Design 계열만 쓰면 4.0 구성(`des.exe.config`)도 충분하다.
- 설치본은 수정하지 않는다. 다음 두 방법으로 프로빙 경로를 재현한다 [추론].
  - `%E3D_ROOT%`를 `ApplicationBase`로 하는 자식 AppDomain을 만든다.
  - `AssemblyResolve` 핸들러가 같은 상대 경로를 탐색한다.
- 첫 호출 전에 네이티브 DLL 검색 경로에 `%E3D_ROOT%`를 추가한다.
- `laser/LFM.exe`는 x64다. 같은 프로세스에 넣지 않는다.

### 세션 수명주기 API [관측]

| API | 토큰 | 사용 |
|---|---|---|
| `static bool Standalone.Start()` | 0x06000004 | 쓰지 않는다. IL에서 `ldc.i4.s 78`(Design)로 고정된다 |
| `static bool Standalone.Start(Hashtable env)` | 0x06000005 | 쓸 수 있다(78 고정) |
| `static bool Standalone.Start(int module)` | 0x06000006 | 쓸 수 있다 |
| **`static bool Standalone.Start(int module, Hashtable env)`** | 0x06000007 | **기본 경로**. 내부 체인은 `StartUp3D.Start3DStandAlone` → `Initialise.E3DAppInit`이다 |
| `Standalone.Open(string, string, string, string)` | 0x06000008 | `[Obsolete]` |
| **`static bool Standalone.Open(project, user, password, mdb, out PdmsMessage msg)`** | 0x06000009 | **기본 경로**. 내부 체인은 `DatabaseService.OpenProject` → `MDBSetup.CreateMDBSetup` → `Project.OpenMDB`이다 |
| **`static void Standalone.Finish()`** | 0x0600000e | **종료 기본 경로** |
| `Standalone.Close()` / `Standalone.Quit()` | — | `[Obsolete]`. 호출하지 않는다 |
| `Standalone.MDB` / `Standalone.Project` 속성 | — | `[Obsolete]`. `Aveva.Core.Database`의 `MDB`·`Project` API를 쓴다 |

`Aveva.Core3D.Standalone.dll`에도 같은 모양의 API가 있다. 모듈 78 상수와 `Start3DStandAlone`·`OpenMDB` 호출 근거는 `Aveva.E3D.Standalone`에만 있으므로 이쪽만 쓴다.

### 표준 순서

```
Start(module, env) ──false──▶ 종료 (호스트 초기화 실패)
  │true
Open(project, user, password, mdb, out PdmsMessage) ──false──▶ 메시지 원문 기록 → Finish() → 종료
  │true
[Tier 1: MDB / DbElement / Search / Spatial / Clasher ...]
[Tier 2: Command.CreateCommand(text) → Run() → GetPMLVariable*()]
  │
Finish()
```

- **모듈 번호**: 세션 시작 시 고정된다. `(project, mdb, module)` 조합마다 프로세스를 하나 둔다 [추론]. 78 이외 번호(33·40·79·81·83·97)를 받는지는 [미확인]이다.
- **환경**: `Start(int, Hashtable)`의 두 번째 인자로 넘기고, 같은 값을 프로세스 환경 변수에도 설정한다. 해시테이블 키 규약은 [미확인]이다. 값은 `evars.bat`이 만드는 환경을 캡처한 프로필에서 가져온다. `AVEVA_DESIGN_EXE`, `PMLUI`, `PMLLIB`이 반드시 있어야 한다. 대화형 pause가 있는 `set_project_evars.bat`은 실행하지 않는다. 프로젝트 변수는 사용자가 미리 준다.
- **스레드**: 모든 E3D 호출은 STA로 초기화한 전용 단일 스레드에서 직렬로 실행한다. 요청마다 제한 시간을 두고, 넘기면 호스트 프로세스를 정리한다.
- **자격 증명**: 비밀번호는 명령행 인자로 받지 않는다. 환경 변수 이름이나 stdin으로 받고, 로그·출력에서 가린다.
- **실패 처리**: `Open`이 false를 반환하면 `PdmsMessage` 원문만 전달하고 재시도하지 않는다. 라이선스 관련 거부도 같은 방식으로 처리하며 해석·우회하지 않는다.
- **쓰기 보호**: 쓰기 요청이 명시되지 않으면 `MDB.Claim`과 `SaveWork`를 호출하지 않는다.

### 골격 (계획안)

```csharp
// <PlatformTarget>x86</PlatformTarget> <TargetFramework>net461</TargetFramework>
// 참조(HintPath = %E3D_ROOT%): Aveva.E3D.Standalone.dll, Aveva.Core.Utilities.dll, Aveva.Core.Database.dll
using System.Collections;
using Aveva.E3D.Standalone;                 // Start(int, Hashtable) 0x06000007
using Aveva.Core.Utilities.CommandLine;     // Command.CreateCommand(string) 0x06000001
using Aveva.Core.Utilities.Messaging;       // PdmsMessage (Open의 out 인자)

static class Host {
  [System.STAThread] static int Main(string[] a) {
    if (System.Environment.Is64BitProcess) return 11;     // x86 필수
    Hashtable env = EnvProfile.Load(a[0]);                // 캡처한 환경 프로필
    if (!Standalone.Start(78, env)) return 10;
    PdmsMessage msg;
    string pw = System.Environment.GetEnvironmentVariable(a[4]); // 비밀번호는 환경 변수 이름으로 받는다
    if (!Standalone.Open(a[1], a[2], pw, a[3], out msg)) {
      Report(msg);                                         // 원문만 전달, 재시도 없음
      Standalone.Finish(); return 20;
    }
    try {
      var c = Command.CreateCommand("!!E3DCLI_PROBE = 'OK'");
      c.Run();                                             // 반환형은 런타임에서 확인
      return c.GetPMLVariableString("!!E3DCLI_PROBE") == "OK" ? 0 : 30;
    } finally { Standalone.Finish(); }
  }
}
```

종료 코드 관례는 다음과 같다.

| 코드 | 의미 |
|---:|---|
| 0 | 성공 |
| 10 | 시작 실패 |
| 11 | 로드·비트수 오류 |
| 20 | 열기 실패(메시지 원문 전달) |
| 30 | PML 오류 |
| 40 | claim 충돌 |
| 60 | 시간 초과 |
| 70 | 헤드리스 미지원 |

## PML 실행 규약

### 브리지 API: `Aveva.Core.Utilities.CommandLine.Command` [관측]

| 멤버 | 토큰 | 역할 |
|---|---|---|
| `static Command CreateCommand(string text)` | 0x06000001 | 명령 텍스트로 인스턴스를 만든다 |
| `Run()` | 0x06000013 | 즉시 실행한다. 반환형은 [미확인] |
| `Queue()` | 0x06000012 | 지연 실행한다. 동기 결과가 필요하면 쓰지 않는다 |
| `GetPMLVariableString/Real/Boolean(string)` | 0x06000011 / 0x06000010 / 0x0600000f | 같은 인스턴스에서 PML 변수를 읽는다 |
| `OutputAndClearError()` | 0x0600000b | 오류를 출력하고 초기화한다. 오류 수집에 쓴다 |
| `GraphicsUpdate`, `FormRefresh` | — | 무인 실행에서 **호출 금지** |
| `ReturnHandler` 이벤트 | — | 결과 수신 후보 [추론] |

### 결과 반환 관례 [추론]

결과는 예약 전역 변수로 받는다.

```
!!E3DCLI_RC   (REAL)    0 = 성공, 그 외 = 오류 코드
!!E3DCLI_OUT  (STRING)  스칼라 결과 또는 결과 파일 경로
!!E3DCLI_ERR  (STRING)  오류 메시지
```

래퍼 예시:

```
!!E3DCLI_RC = 0
!!E3DCLI_ERR = ''
handle any
  <대상 호출식>
elsehandle none
endhandle
```

- 실행한 뒤 `GetPMLVariableReal("!!E3DCLI_RC")`와 `GetPMLVariableString("!!E3DCLI_OUT")`을 읽는다.
- 여러 줄 `CreateCommand`와 `handle` 블록이 지원되는지는 [미확인]이다. 지원되지 않으면 작업 디렉터리에 임시 `.pmlmac`을 만들고 `$M "<경로>"`로 호출한다. `$M` 구문은 설치본 별칭 정의(`$M "%PMLUI%/DES/GEN/$s1"`)에서 확인했다 [관측].
- 결과가 배열이나 표처럼 크면 PML이 JSON이나 CSV를 임시 파일로 쓴다. `!!E3DCLI_OUT`에는 경로만 넣는다.

### 호출 템플릿

| 대상 종류 | 정적 후보 수 | 생성 PML |
|---|---:|---|
| PML2 object-method | 2,889 | `!o = object AVACLASHER()` → `!o.end()` |
| PML2 global-function | 65 | `!!E3DCLI_OUT = !!dbeWorldGet(\|SITE\|)` |
| PML1 매크로(정적 후보) | 347 | `$M "%PMLUI%/des/gen/mwrt"` |
| PML1 매크로(UI 연결) | 4,966 | 기본으로 쓰지 않는다 |
| PML1 매크로(미확정) | 449 | 근거를 확인한 뒤에만 쓴다 |

인자는 PML2 시그니처 원문(예: `define method .fail(!message is STRING)`, `COMPONENTRECONNECT.reconnectEnds(!reconnectEnds is BOOLEAN)`)에 맞춰 형을 검사한다. 형별 표기는 다음과 같다.

| 형 | 표기 |
|---|---|
| `STRING` | 문자열 |
| `REAL` | 숫자 |
| `BOOLEAN` | 참·거짓 |
| `DBREF` | `=refno` 또는 `/NAME` |
| `POSITION` / `DIRECTION` | `E 100 N 200 U 0`, `U` 같은 축 표기 |
| `ARRAY` | 배열 |

### 안전 규칙

- 실행할 텍스트에 다음이 있으면 무인 실행을 거부한다.
  - `show !!`, `PML RELOAD FORM`
  - `loadForm`, `loginForms`
  - `!this.` 가젯 접근
  - `ALPHA`·`GRAPHICS` 창 명령
- 재분류된 20건(동적 폼 로드, 가젯 색상 메서드 등)은 호출하지 않는다.
- `CALL*` 별칭은 정적으로 펼친다. 예를 들어 `CALLP X`는 `$M "%PMLUI%/des/PIPE/X"`(`PMLUI/des/addins/pipe` L25)가 된다. 펼칠 수 없을 때만 해당 모듈의 `admin/vars`를 먼저 실행한다. 이 경로는 UI를 띄울 수 있다 [미확인].
- 메뉴 진입 매크로의 SHOW 분기는 호출하지 않는다. Spooler의 `splMainBarInit` 같은 메인 폼 콜백도 호출하지 않는다.
- 사용자가 준 임의 PML은 내용을 보여 주고 실행 범위를 확인한 뒤에만 실행한다. 쓰기·저장·삭제가 들어 있으면 별도로 확인받는다.

### PML 회귀 시험

pmlunit(`PMLUNITASSERT.fail` 등, `PMLLIB/pmlunit/objects/pmlunitassert.pmlobj` L345 이후)으로 래퍼와 상태 객체를 시험한다. `pmlscan.exe <directory>`는 `pml.index`를 다시 만든다(Tier 3). 설치본의 `PMLLIB/pml.index`는 다시 쓰지 않고, 작업 디렉터리 대상으로만 쓴다.

## PML.NET 연동

### 관측된 규모

| 항목 | 값 |
|---|---|
| 타입에 직접 `[PMLNetCallable]`이 붙은 타입 | 177개(Track 01 68 + Track 02 92 + 게이트웨이 17) |
| 멤버에만 특성이 붙은 소유 타입 | 29개 |
| 특성이 붙은 멤버 | 1,177개 |
| 판별 API | `PMLNetCallable.IsPMLNetCallable` |
| 어셈블리 | `PMLNet.dll`, `PMLNetUtilities.dll` |
| PML 쪽 참조 | `IMPORT` 539건(65종), `USING NAMESPACE` 1,415건, `PMLNetCONTROL` 436건 |
| 상위 IMPORT 대상 | `GridControl` 207, `pmlfileBrowser` 106, `PositionControl` 37, `pmlnetutilities` 16, `ExplorerAddin` 15 |
| DB 관련 노출 타입 | `StatusManagement`, `XmlIONet`, `DbViewIONet` |

### 사용 원칙

- PML에서 .NET 기능을 쓸 때는 이미 `[PMLNetCallable]`로 노출된 순정 타입을 먼저 찾는다. 상태 관리는 `StatusManagement`, XML 입출력은 `XmlIONet`, DB View는 `DbViewIONet`을 검토한다.
- 노출 타입은 PML에서 `IMPORT`로 어셈블리를 불러오고 `USING NAMESPACE`로 이름공간을 지정해 객체로 만든다. 이 패턴은 설치본 PML의 사용 빈도에서 확인했다 [관측]. 개별 타입의 생성자와 멤버 시그니처는 대상 타입별로 확인한다.
- `GridControl`, `pmlfileBrowser` 같은 UI 컨트롤과 `PMLNetCONTROL`은 폼 가젯용이다(Tier 4). 무인 실행에 쓰지 않는다.
- 사용자 정의 .NET 어셈블리를 PML에 노출하려면 별도 배포가 필요하다. 로드 조건은 런타임에서 검증한다 [미확인]. 설치본 디렉터리에 파일을 추가하거나 순정이 아닌 애드온에 의존하지 않는다.

## 정적 근거와 런타임 검증 경계

| 구분 | 확인된 것 [관측] | 확인되지 않은 것 [미확인] |
|---|---|---|
| 세션 | Start/Open/Finish 시그니처·토큰, 모듈 78 상수, 내부 호출 체인, x86 요구 | 창 없이 끝나는지, 78 외 모듈 기동, 환경 해시테이블 키, 다른 애드인 로드 여부 |
| PML 브리지 | `CreateCommand`·`Run`·`GetPMLVariable*`·`OutputAndClearError` 토큰 | `Run()` 반환형, 오류 출력 위치, 여러 줄 명령·`handle` 지원 |
| Tier 1 API | 공개 시그니처와 오버로드, 직접 UI 참조 없음 | 하위 호출의 UI 사용, 결과 객체 필드 의미 |
| 콘솔 변수 | `PDMS_NOGRAPHICS`·`PDMS_NOCONSOLE`·`PDMS_HIDECONSOLE` 문자열 존재 | 실제 효과 |

### 첫 실제 기동 검증(사용자 승인 후)

사전 조건은 다음과 같다. 모두 사용자가 확인한다.

- 정식 라이선스와 실행 승인
- 시험용 프로젝트·MDB, 또는 읽기 전용 실행
- 대화형 데스크톱 세션과 일반 사용자 권한
- 다른 E3D 세션이 실행 중이지 않음

| 단계 | 동작 | 통과 기준 |
|---|---|---|
| 1 | 호스트 비트수·CLR 확인 | x86, CLR 4 |
| 2 | 환경 프로필 적용 | `AVEVA_DESIGN_EXE`, `PMLUI`, `PMLLIB` 존재 |
| 3 | `Start(78, env)` | true, 사용자 조작이 필요한 모달 창 0개 |
| 4 | `Open(...)` | true. false이면 메시지 원문만 기록하고 재시도하지 않는다 |
| 5 | 읽기 전용 Tier 1: `MDB.GetFirstWorld` → `Members` → `GetAsString` | 예외 없이 값 반환 |
| 6 | PML 왕복: 대입 → `Run()` → `GetPMLVariableString` | `"OK"` 수신, 오류 포착 경로 확인 |
| 7 | (선택) 요소 2개에 `Clasher.Check` | 예외 없음 |
| 8 | `Finish()` | 정상 종료, 잔존 프로세스·잠금 없음 |

결과에 따라 다음처럼 진행한다.

- 모두 통과하고 창이 없으면 무인 실행이 가능하다.
- 창은 생기지만 조작이 필요 없으면 데스크톱 세션이 필요하다는 제약을 명시한다.
- 시작이나 열기가 모달 대기로 멈추면 Standalone 경로를 쓰지 않는다. 모듈 EXE를 런처 인자로 띄우는 대체 경로를 검토한다.
- 열기가 권한·라이선스 메시지로 실패하면 사용자가 계정·라이선스를 정상화할 때까지 멈춘다. 우회하지 않는다.

라이선스는 열기의 반환값, 메시지 원문, 소요 시간만 기록한다. 라이선스 구성요소를 추적·후킹·덤프하지 않는다. 좌석 반환 여부는 AVEVA가 제공하는 정식 관리 화면에서 사용자가 확인한다.
