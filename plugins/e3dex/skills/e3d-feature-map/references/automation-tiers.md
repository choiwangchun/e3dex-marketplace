# E3D 자동화 Tier와 경계

"이 기능을 자동화할 수 있는가"에 답할 때 쓰는 판정 기준, 근거 표기, Tier 4 대체 패턴, 가드레일을 정리했다. 모든 Tier는 설치본 정적 분석에서 얻은 **후보 판정**이다. 분석 중 E3D 런타임 검증은 0회였다.

## Tier 정의와 규모

| Tier | 의미 | 정적 규모 [관측] |
|---|---|---|
| **1** | 직접 호출 가능한 공개 .NET API. 해당 타입에 직접 GUI 참조가 없다 | 선별 216행 중 187행이 후보다. 이 중 152행은 XML 문서와 공개 시그니처가 정확히 일치한다 |
| **2** | 모듈 세션 안에서 실행하는 PML2 객체·함수나 PML1 매크로 | PML2 후보 2,957개(object-method 2,889, global-function 65, command 1, macro 2). PML1 매크로 5,762개 중 정적 후보 347, UI 연결 4,966, 미확정 449 |
| **3** | 명령행·파일 계약에 정적 근거가 있는 독립 EXE·BAT | EXE 35, BAT 18. 상세 계약은 EXE 32, BAT 17 |
| **4** | 3D 뷰포트, CIE 2D 편집, WinForms 마법사, PML 폼에 결합된 기능 | 콜백 1,726개, 폼 251개. 명령 키 → 폼까지 연결된 경로 52개 |
| **X** | 제외 대상: **Admin 전담 영역(D11 Monitor·Admin·Lexicon·Global·DB 관리 도구), 카탈로그/스펙 쓰기(D10 쓰기), 공유 설치 폴더·`PMLLIB` 수정**, 라이선스·인증 경계, 순정이 아닌 애드온, 배포 전용 파일 | — |

Tier 1 판정은 직접 타입만 본 결과다. 하위 호출이 UI를 쓸 수 있으므로 API마다 헤드리스 동작을 따로 검증해야 한다 [미확인].

## 근거 표기 규칙

| 표기 | 의미 | 답변에서의 취급 |
|---|---|---|
| **[관측]** | 메타데이터, IL, PE 헤더, 설정 선언, 소스 줄에서 직접 확인했다 | 사실로 적는다 |
| **[추론]** | 관측을 조합한 해석, Tier 배정, 그룹화 결과다 | 해석임을 밝히고, 실행 전에 확인할 항목으로 남긴다 |
| **[미확인]** | 런타임 근거가 없거나 계약이 빠졌거나 호출이 해석되지 않았다 | 가능하다고 단정하지 않는다. 시험 방법이나 대체 경로를 제시한다 |

다음 항목은 런타임에서 확인하기 전까지 항상 [미확인]으로 다룬다.

- 창 없이 `Standalone.Start`/`Open`이 끝나는지(U-08 미해결)
- 78이 아닌 모듈 번호로 기동할 수 있는지
- `Command.Run()`의 반환형과 오류가 출력되는 위치
- EXE 종료 코드의 의미
- 도면 Exporter가 장치 없이 동작하는지
- 애드인 컨테이너에 의존하는 .NET 명령이 헤드리스에서 동작하는지

정적 Tier는 "어디를 호출하면 되는가"를 알려 줄 뿐이다. "실제로 무인으로 끝나는가"는 알려 주지 않는다.

## 4-Layer 자동화 구조 [추론 설계]

| Layer | 책임 | 근거 |
|---|---|---|
| A 호스트 | x86 .NET Framework 4.x 프로세스. E3D 어셈블리·네이티브 커널 로드, 환경 변수, `Start → Open → Finish` | `Aveva.E3D.Standalone.dll` x86 `32-bit-required` [관측] |
| B Tier 1 | Dabacon, Search, Spatial, Clasher, Geometry, CSG, Units, Revision 같은 직접 .NET API | 공개 시그니처 [관측] |
| C Tier 2 | `CommandLine.Command.CreateCommand(text).Run()`로 PML을 실행하고 `GetPMLVariable*`로 결과를 읽는다 | 메서드 토큰 [관측] |
| D Tier 3 | 외부 EXE를 stdin 없이 시간 제한을 두고 실행한다. 종료 코드, 출력 파일, 로그로 성공을 판정한다 | EXE 계약 문자열 [관측] |

- E3D 호출은 전용 단일 스레드에서 직렬로 실행한다. 커널의 스레드 모델이 확인되지 않았기 때문이다.
- 요청마다 제한 시간을 두고, 넘기면 세션 프로세스를 정리한다.
- 세부 API는 `e3d-core-db-clash` 스킬의 참고 문서에 있다.

## Tier 2 PML 안전 규칙

- 호출 대상은 정적 후보(PML2 2,957개, PML1 정적 후보 347개)에서 고른다. UI 연결 PML1(4,966개)은 기본으로 쓰지 않는다. 미확정(449개)은 근거를 확인한 뒤에만 쓴다.
- 재분류된 20건은 쓰지 않는다. 예를 들어 `loadForm`의 동적 `PML RELOAD FORM`, `loginForms`, 가젯 색상 메서드가 여기에 속한다.
- 실행할 텍스트에 아래 패턴이 있으면 무인 실행을 거부한다.
  - `show !!폼`
  - `PML RELOAD FORM`
  - `!this.` 가젯 접근
  - `ALPHA`·`GRAPHICS` 창 명령
- `GraphicsUpdate`, `FormRefresh`는 호출하지 않는다.
- PML1의 `CALL*` 별칭은 모듈의 `admin/vars`가 실행돼야 정의된다. 먼저 정적으로 펼친다. 예: `CALLP X` → `$M "%PMLUI%/des/PIPE/X"`. 펼칠 수 없을 때만 해당 모듈의 vars 매크로를 실행한다. 이 경로는 UI를 띄울 수 있다 [미확인].
- 메뉴 진입 매크로에 SHOW 분기가 있으면 SHOW를 뺀 하위 매크로만 호출한다. 예: Draw `XGDPDRWG`.

## Tier 3 실행 파일과 배치

| EXE / BAT | 정적 계약 [관측] | 판정 |
|---|---|---|
| `pdms2sdnf.exe` / `sdnf2pdms.exe` | 매개변수 파일 1개(`Wrong number of arguments (1 expected)`), `SDNF_env.bat` 환경 | 명령행 후보 |
| `Aveva2Bocad.exe` / `Bocad2Aveva.exe` | 매개변수 파일 1개. import 출력에는 `NEW FRMW`·`SBFR`·`GENSEC` 명령이 있다 | 명령행 후보. 출력 확장자는 [미확인] |
| `ImPLANT-I.exe` | `-f <macro filename>`, `-c <macro filename>` | 명령행 후보 |
| `ImPLANT-I2.exe` | `-i [path] -o [path] -m [path] -summary -unicode -h` | 명령행 후보(GUI 서브시스템) |
| `ImPLANT-STL.exe` | `<stl_filename> [-b] [-o <out>] [-r <report>] [-unicode] [-batch] [-?]` | 명령행 후보 |
| `Transc.exe` | `enc-in file-in enc-out file-out [options]`, `-?/-h/-l` | 명령행 후보 (사용자 작업 폴더 로컬 파일 전용; 설치 폴더 금지) |
| `AVMapConverter.exe` | `ProcessArgs list[0..5]` → Src/Tgt 경로·응용·데이터 경로·디버그 필터. `Main`이 `Application.Run`을 호출한다 | 실험적. 창 생성 여부 [미확인] |
| `plotcadc.bat` | `plotfile format printer [modifiers]` → hpgl/ps | 명령행 후보(프린터 드라이버 필요) |
| `mmscmd.bat` | Clash Manager 배치 예제 → log | 실험적 |
| `laser/LFM.exe` (x64) | 무인 계약 [미확인] | Tier 4 취급 |

실행 원칙은 다음과 같다.

- 대화형 pause가 있는 BAT는 직접 실행하지 않는다. `launch.bat`, `catalogue.bat`, `execute_plant_lfm.bat`, `set_project_evars.bat`이 여기에 속한다. 대신 BAT가 조립하는 인자를 재현해 허용된 설계자 EXE만 직접 호출한다. DB 무결성 도구(DICE)와 공유 `PMLLIB` 인덱스 갱신 도구는 Admin 전담(Tier X)이므로 실행하지 않는다.
- stdin은 비우고, 시간 제한을 두고, 하위 프로세스 트리를 함께 정리한다.
- 성공 판정에는 종료 코드만 쓰지 않는다. 종료 코드, 지정 출력 파일의 존재·크기·수정 시각, 로그의 오류 패턴을 모두 확인한다. 종료 코드의 의미는 [미확인]이다.
- 변환기가 E3D 매크로를 생성하면(ImPLANT, Bocad import) 생성된 매크로를 검토한 뒤 Tier 2 경로로 적용한다.

## Tier 4 대체 패턴

GUI 결합 기능은 마우스·키보드 조작이나 화면 캡처로 대신하지 않는다. 콜백이 실제로 호출하는 대상 메서드를 찾아 입력을 명시적으로 넘긴다.

### 콜백 분류

| 등급 | 판정 기준 | 처리 |
|---|---|---|
| **A. Pure target** | 대상이 PML2 정적 후보이고 본문에 `!this.`, `show`, 가젯 참조가 없다 | 대상 메서드를 직접 호출한다. 콜백 인자는 명시 인자로 바꾼다 |
| **B. Form-state target** | 대상이 폼 가젯 값(`!!form.gadget.val`)이나 폼 멤버를 입력으로 쓴다 | **Form-State Shim**으로 처리한다 |
| **C. Pick/graphics input** | 입력이 뷰포트 선택, 커서 위치, 스냅, 하이라이트다 | **Explicit Reference Substitution**으로 처리한다 |
| **D. Command-key replay** | UIC 키가 PML 정의로 연결된다(461건) | PML 명령 문자열로 실행한다. `show` 분기는 정적으로 잘라 낸다 |
| **E. .NET command** | 키가 .NET `Command` 파생 클래스로 연결된다(658건) | 기본으로 미지원이다. 애드인 컨테이너 의존성을 클래스별로 조사한다 |
| **F. Irreducible GUI** | 대화형 스케치, CIE 편집, Whitespace 배치, 카메라·렌더 | 자동화 대상에서 뺀다. 선언형 입력(CSG 사양, 좌표 목록)이 있으면 그것으로 대체하고, 없으면 사용자가 수행할 단계로 남긴다 |

### Form-State Shim (등급 B)

1. 콜백 링크 `{form, line, gadget, event, targets}`에서 대상 메서드를 찾는다.
2. `.pmlfrm` 원문에서 대상 메서드가 읽는 가젯(`!this.<gadget>.val` 등)을 모은다. 가젯 유형(text, option, toggle, list)에 맞춰 파라미터 스키마를 만든다.
3. 가젯 이름을 멤버로 둔 PML 상태 객체를 만든다. 파라미터를 채운 뒤 대상 메서드에 `!this` 대신 넘긴다. 대상이 폼 객체 자체를 요구하지 않을 때만 가능하다. 불가능하면 등급 E로 내린다.
4. 같은 입력으로 GUI 경로와 결과 DB 상태가 같은지 비교한다. 회귀 시험은 `PMLUNITASSERT` 기반 pmlunit으로 한다.
5. 무인 세션에서는 `show !!form`, `PML RELOAD FORM`, `loadForm`/`loginForms`를 실행하지 않는다. 폼 정의 로드가 꼭 필요하면 등급 E/F로 처리한다.

### Explicit Reference Substitution (등급 C)

- 뷰포트 선택은 요소 참조로 바꾼다. 이름이나 refno를 받아 `DbElement.GetElement`로 해석한다.
- 커서 위치·스냅은 좌표(`E x N y U z`)와 방향(`--dir`)으로 받는다. 교차점·거리는 `Line.Intersection`, `Plane.Intersection`, `Position.Distance`로 계산한다.
- 간섭 하이라이트는 `Clasher.Check` 결과(요소 쌍·유형·위치)로 바꿔 보고한다.
- Explorer 트리 탐색은 `DbElement.FirstMember`/`Members`, `Search.Run`으로 바꾼다.
- 마법사 단계는 하나의 파라미터 묶음으로 평탄화한다. 선택 목록은 `DbView.FilteredDataTable`, `TypeFilter.Match`로 미리 계산한다.

### 대표 매핑 [관측된 콜백 → 대상]

| 폼 / 위치 | 가젯·이벤트 | 대상 | 등급 |
|---|---|---|---|
| `avaclasherui.pmlfrm` L120 | `!this` initCall | `AVACLASHER.end` (`avaclasher.pmlobj` L172) | A |
| `pipecreation.pmlfrm` L338 | `applyPipeData` callback | `PIPINGPROCESSDATA.specification` (L135) | B |
| `abamodifytask.pmlfrm` L34 | `abaModifytask` init | `ABATASK.getparam` (L189) | A |
| `hvacsplitting.pmlfrm` L173 | `!this.listMenu` toggle | `GPHPLANE.orientation` (L564) | C |
| `cblCable.pmlfrm` L114 | `specPick` call | `STCHOOSEDATA.getSelTabs` (L652) | C→A |
| `accceilingsupports.pmlfrm` L122 | `searchProfile` callback | `PROFILESELECTION.profileData` (L83) | B |
| `steelbracing.pmlfrm` L51 | `gapTypes` callback | `EDGPICKTYPE.stdElement` (L1502) | C |
| `isodetaillst.pmlfrm` L117 | `!this.switchMenu` toggle | `!!dbeWorldGet` (L33) | A |

### GUI 기능군별 대체

| GUI 기능군 | 대체 공개 메서드 | 패턴 |
|---|---|---|
| 뷰포트 선택·카메라·스냅·회전·하이라이트 | `Clasher.Check`, `Line.Intersection` | C. 카메라 조작은 대체하지 않는다 |
| Model/Draw Wheel | `Command.CreateCommand`, `Command.Run` | D |
| WinForms 마법사·속성 대화상자 | `DbView.FilteredDataTable`, `TypeFilter.Match` | B |
| 대화형 스케치·Draw/CIE 편집 | `CSGTreeBuilder.GetGeometry`, `Line.Intersection` | F(일부는 선언형 대체) |
| Explorer·리본·도킹 창·PML 폼 가젯 | `DbElement.FirstMember`, `Search.Run` | A/B |

## 가드레일

- **Admin·카탈로그 관리 비간섭 (Tier X)**: 프로젝트·MDB·DB 생성/설치/변경, 사용자·팀·권한, Monitor/Admin 모듈 전환, Lexicon UDA 정의, Global 멀티사이트, 카탈로그·스펙·물성 쓰기, DB 무결성 도구(DICE), 공유 `PMLLIB` 수정은 전담 Admin 영역이므로 에이전트가 간섭·실행하지 않는다. 기준 데이터는 현재 세션에서 읽기 전용으로만 조회한다.
- **라이선스·인증**: Tier X다. 공개 세션 API(`Standalone.Open`)만 쓴다. 라이선스 구성요소를 추적·분석·조작하지 않는다. 기동·열기가 거부되면 E3D 메시지 원문만 전달하고 종료한다. 재시도 루프나 대체 인증 경로를 두지 않는다. 첫 실제 기동 검증은 다음 조건을 모두 갖춘 뒤에만 한다.
  - 사용자 승인
  - 정식 라이선스
  - 시험용 프로젝트 또는 읽기 전용 실행

  좌석 반환 여부는 AVEVA가 제공하는 정식 관리 화면에서 사용자가 확인한다.
- **GUI 조작 금지**: 마우스·키보드 자동화, 화면 캡처, 창 클릭으로 E3D를 조작하지 않는다. Tier 4는 위 대체 패턴을 쓰거나 사용자가 수행할 단계로 남긴다.
- **비순정 애드온 제외**: 순정이 아닌 로컬·서드파티 애드온의 DLL·UIC·PML은 의존성, 매핑 대상, 시험 대상 어디에도 넣지 않는다.
- **설치본 무수정**: `%E3D_ROOT%` 아래 파일을 쓰거나 바꾸지 않는다. 생성 PML, 설정, 로그는 작업 전용 디렉터리에 둔다.
- **쓰기 보호**: 쓰기는 사용자가 요청한 범위에서만 한다. 순서는 claim → 수정 → 재조회다. 저장은 권한이 확인된 경우에만 한다. 스킬을 호출했다고 변경·저장·대외 전송 권한이 생기지 않는다.
- **자격 증명**: 비밀번호를 명령행 인자나 로그에 남기지 않는다.

## "자동화 돼?" 답변 체크리스트

1. 기능의 도메인, 모듈, 진입점을 특정했는가?
2. Tier 1/2/3/4/X 중 어디에 해당하며, 근거가 [관측]/[추론]/[미확인] 중 무엇인가?
3. Tier 2라면 대상이 정적 후보이고 UI 패턴이 없는가?
4. Tier 3이라면 pause BAT를 피하고 출력 검증 방법을 정했는가?
5. Tier 4라면 등급 A–F 가운데 무엇이며, 대체 경로나 사용자 수행 단계를 제시했는가?
6. 런타임 검증이 필요한 항목을 따로 적었는가?
