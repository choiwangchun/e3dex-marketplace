# Draw · ADP · ABA · 도면 출력

AVEVA E3D 2.10 설치본 정적 분석 근거다. 등급은 [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음이다. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 두 도면 호스트: Draw 40과 Draft 79

| 항목 | Draft (79) | Draw (40) |
|---|---|---|
| 호스트 | `dra.exe`(Draft .NET 인터페이스) | `draw.exe`(.NET 4.6.1, StarsoftSC·WebComputation probing) |
| 구성 | .NET 4.0, probing 없음, launch.bat의 Draft 분기 대상 | CIE 상호작용 계층 상속. `DocumentDraw`·`DocEngineDraw`·`StarCAD`가 CIE `Document`·`DocEngine`·`StarCADUI`를 상속 |
| 무인 기본값 | CLI 설계상 기본 엔진(`--engine draft`) | 2D 상호작용이 필요할 때만 사용 |

- `PMLUI/DRA`는 두 모듈이 공유하는 별칭이다(`floadapp` L28–58: DRAW/DRAFT → `CALLDRA`) [관측]. 두 EXE가 런타임에 같은 구성을 읽는지는 [미확인]이다.
- SD → CIE 직접 AssemblyRef는 59개이고 역방향은 0개다. DLL은 `Aveva.Pdms.SDInteraction.{UI,Engine,Drawing,Runtime,Config,Serialization}.dll`, `Aveva.Pdms.SDInterface(.Implementation/.Mock).dll`, `Aveva.CIE.*`이다.

## 2. Draw UI 표면 — 리본 탭 14개, 명령 390개

- `draw.uic` 구성은 Button 377 / State 59 / Menu 76 / 기타 71, **탭 14**, Instance 540 / Class 1 / Macro 19다. Draw 모듈 전체로는 도구 687개, 탭 선언 16개다. 휠 메뉴는 `draw.wheel.uic`이다.
- **Draw/CIE 명령 390개**: `AVEVA.Draw.*` 고유 278개(.NET 275 + PML 3), `AVEVA.CIE.*` 고유 112개(.NET 111 + PML 1). 참조는 581회(.NET 568, PML 13)다.
- 등록 경로 예: `AVEVA.Draw.CommandPrint_Plot` → `Aveva.Pdms.SDInteraction.UI.dll` `RibbonToolsDraw.Initialize_CreateCAFCommands` → PrintTool. CIE는 `PDMSTool.CreateToolName` → `RibbonTools` 생성자 → `CommandsCollection.Add` 경로다.
- PML 정의 키 4개: `AVEVA.CIE.CommandCopyMoveRotateContextPML`, `AVEVA.Draw.CommandPipeSpoolAdmin`, `AVEVA.Draw.CommandQuickGridPlaneView`, `AVEVA.Draw.Commandmdsdrafting`.
- 기타 Draw 키: `CommandExport`, `CommandDataFiles`, `CommandDataAccessControl`, `CommandDatabaseChanges`, `CommandTextTemplates`, `CommandCreateTextTemplate`, `CommandIsoDirection`, `CommandIsoRevision`, `CommandIsoSearch`. CIE 뷰 키는 `AVEVA.CIE.CommandViewIsoNE/NW/SE/SW`이다.

리본 명령 키는 GUI 진입점이다. 무인 작업에서는 키가 최종적으로 호출하는 PML 매크로·객체 메서드를 찾아 그것을 실행한다.

## 3. Library Manager 9종

| Addin | 대상 라이브러리 |
|---|---|
| `LIBMGEN` | 일반(공통) 라이브러리 [추론] |
| `LIBMSHE` | Sheet |
| `LIBMSYM` | Symbol |
| `LIBMISO` | Isodraft Symbol |
| `LIBMLAB` | Label |
| `LIBMSTY` | Representation Style [추론] |
| `LIBMREP` | Representation Rule [추론] |
| `LIBMDRL` | Drawlist |
| `LIBMTAG` | Tagging |

각 Addin은 `CALLM*` 별칭으로 진입한다. 도면 템플릿 관리는 `DWGTMPLADM / Drawing Template`이다. 라이브러리를 수정하면 그 라이브러리를 참조하는 모든 시트가 영향을 받으므로, 시트 단위 요청을 라이브러리 수정으로 처리하지 않는다.

## 4. ADP (Automatic Drawing Production)

| 영역 | 내용 |
|---|---|
| `PMLUI/DRA/ADDINS/adpcore` | `APPADPCORE`, `CALLADPC`, ABA 초기화 callback |
| `DRA/adpcore` 38 | ADP 코어 매크로. 진입점 `PMLUI/DRA/adpcore/iadpregi`(PML1 후보 5/134) |
| `DRA/adpgdp` 84 | General ADP Toolbar, `fbatupdt` |
| `DRA/adpsched` 8 | 일정·목록 |
| `DRA/adptag` 4 | 태깅 |

| 별칭 | 횟수 | 정의 |
|---|---:|---|
| `CALLADPC` | 345 | `%PMLUI%/DRA/ADPCORE/$S1` |
| `CALLADPG` | 202 | `$M "$:DRADPG$:$S1"` |
| `CALLADPS` | 22 | `$M "$:DRADPS$:$S1"` |
| `CALLADPT` | 8 | `$M "$:DRADPT$:$S1"` |

- `XGDPDRWG`는 CREATE/MODIFY 메뉴 진입점이며 **SHOW 경로가 있다**. 무인 실행은 SHOW 분기를 제외한 하위 매크로로 제한한다.
- 2D 응용: `GEN`(`CALLDRG` 1,387회, `DRA/gen` 470개·폼 109, `isystem`), `DIM`(`CALLDRD`, `DRA/dim` 81), `SYMB`(라벨링, `DRA/symb` 110), `EDRAUGHT`(2D Draughting, `DRA/edraught` 182).
- PML2: `DRAVIEWLIMITS.getViewLimitsArray() is ARRAY`(L552)로 뷰 한계를 읽는다. 폼 묶음은 `!!draftForms`(`PMLLIB/draft`)다.

## 5. ABA (Area Based ADP) — 일괄 도면 공장

Addin은 `LIBMABA / Area Based ADP`, 시작 함수는 `!!abaStartup`("Area-Based ADP Application Startup"), PML1 진입점은 `PMLUI/DRA/Libmaba/ISYSTEM`이다. PML2 후보는 28개다.

**흐름** [추론]: Area 정의(IDLI) → 템플릿 도면·시트·뷰(variant 포함) → 처리 대상 도면 목록 → Process list → Task 실행 → 출력·로그.

| 객체 (`PMLLIB/aba/Objects`) | 역할 |
|---|---|
| `ABADRAWING` / `ABADRAWINGS` | 처리 대상 도면 / 도면 집합 |
| `ABATASK` | 작업 파라미터. `getparam`(L189), `deleteparam(!number is real)`(L211) |
| `ABATASKLIST` | Task 목록 |
| `ABAPROCESSLIST` | 실행할 Process 목록 |
| `ABAVIEW` / `ABAVIEWTASK` | 뷰 단위 작업. Area limits IDLI를 받는 그래픽 리포트 뷰 정의 |
| `ABALABEL` / `ABATAGSIDE` | 배치용 GLAB·SLAB 라벨 / 태깅 배치 기준 뷰 측면 |
| `ABALOGGING` | 로그 파일 기록과 열기·닫기 |
| `ABADEFAULTS` | ABA 기본값 |

**기본 Task** (`PMLLIB/aba/Tasks`)

| Task | 기능 |
|---|---|
| `abaarrange` | 뷰 한계 주위에 라벨 정렬(+ 파라미터 폼 `abaarrange.pmlfrm`) |
| `abapdf` | 모든 시트를 PDF 파일로 생성 |
| `abaplot` | 모든 시트의 plotfile 생성 |
| `abareport` / `abareportall` | 시트 내 라벨 요소 리포트 / 전체 시트 리포트 |
| `abatable` | 시트에 표 생성 |
| `abameasure` / `abanortharrow` | 뷰 한계에 눈금 / 북쪽 화살표 |
| `abahyperplant` | 처리된 도면의 hyperplant 파일 |
| `addlabel` / `SetDrawingName` | 라벨 추가 / 도면 이름 설정 |

**UserTask** (`PMLLIB/aba/UserTasks`): `apsgrids`(그리드 심볼), `apsgriddimn`(그리드 간 치수), `apskeyplan`(키플랜 해칭), `apsequicldimn`(장비 중심선 치수), `apsscale`(뷰 스케일), `abaautonumber`·`abanumberingcode`(자동 번호 형식, `!!abaNumberingCode`), `coregridanno`(코어 그리드 주석 수정).

- 데이터: `asso_products/aba`의 `.datal` 24개(`aps_area` 도면 라이브러리, `aps_tagrule` TRST/TAGRULE).
- 배치 모드: `abaprompt`는 배치 모드에서 프롬프트를 건너뛰도록 일반 프롬프트를 대체한다. 무인 실행 시 이 경로를 쓰고 대화형 프롬프트가 남는지 로그로 확인한다.
- 폼 `abamodifytask.pmlfrm`(L34 init)은 `ABATASK.getparam`을 부른다. 무인 실행은 폼 대신 객체 메서드를 직접 호출한다.

## 6. 도면 출력 경로

| 경로 | 근거 | 무인 판정 |
|---|---|---|
| `DXFOUT` (`PMLLIB/draft/objects/dxfout.pmlobj`) | PML2 설정 객체, 고유 메서드명 53개. `default`·`load`·`save`·`config`, 레이어(`layerZone`·`layerSite`·`layerBack`·`layerOlay`·`layerNote`), 블록(`blockRules`·`nestedBlocks`·`blockSymb`), 그룹(`groupDims`·`groupNote`·`groupFrame`), 매핑(`fontMapping`·`lineTypeMapping`·`colourMapping`), `includeZCoord`, `includeDxfHeader`, `scaleFactor` | Tier 2 |
| `DGNOUT` (`PMLLIB/draft/objects/dgnout.pmlobj`) | PML2 설정 객체, 고유 메서드명 54개. `saveMacro`, `seedFileName`, `units`, 레벨(`levelRules`·`levelPen`·`levelBack`), 매핑(`mapColour`·`mapFont`·`mapLineStyle`·`mapLineWeight`), 제외(`excludeFill`·`excludeSheetFrame`), `shiftX`/`shiftY`, `logFile` | Tier 2 |
| 레거시 메뉴 | `_MBDXFOUTPUT`: Standard `CALLDRG XDXFIT`, Configurable `!!dxfUser`. DGN CE `!!dgnUser`, Plot CE `CALLDRG XPLOTIT` | 폼 표시 경로는 Tier 4 |
| `DrawingExporterAPI.dll` | 공개 CLR 타입 0, PE export 75개(`SvgExporterAPI`, `TiffExporterAPI`, `HpglExporterAPI`). SVG: `Start(path,w,h,…)` → `Export*` → `Finnish()`. TIFF: `Start(int,int)` → `Finish(path)`. HPGL: `Start` → `ExportContour/ExportText` → `Finish()` | C++ 클래스 export라 x86 C++/CLI shim이 필요. 시트 기하를 공급하는 상위 호출자와 무장치 동작은 [미확인] |
| `plotcadc.bat` | `plotfile format printer [modifiers]`, `PLOTCADC`. PDMS plot file → hpgl/ps 프린터 스트림 | Tier 3, pause 없음, 프린터 드라이버 필요 |
| `AutoDraftACAD/adraftde.bat` | `-status`, `-new`, `-update`, `-open`, `-trfile`. `adraftde_auto.bat`은 DWG·DXF 전달 → AutoCAD DWG·상태 파일. 폰트 `AutoDraftFonts` SHP/SHX 266쌍. Addin `EDITOR / AutoDRAFT`(`CALLDRE`) | Tier 3, **외부 AutoCAD 필요**, experimental |
| SVG Viewer | `AvevaSVGViewer.dll`, `SVGDrawingViewer.dll`, `DrawingViewerClasses.dll` | 보기 전용 |

DXF·DGN 설정 객체는 이름·설명·작성자를 저장하는 저장형 구성이다. 프로젝트 표준 구성이 있으면 `load`로 불러 쓰고, 새로 만들면 출력 전에 매핑 값을 보고한다. 최종 DWG 품질 검수는 [PIPING PLAN](../../piping-plan/SKILL.md)의 DWG·PDF 검수 기준을 따른다.

## 7. Tier 4 경계 — Whitespace / CIE

- CIE 2D 상호작용 편집, 라벨 드래그, Whitespace 자동 배치는 **GUI 편집**(Tier 4)이다.
- Whitespace: `StarsoftSC/` 42개(`WhitespaceEngine/Starsoft.Whitespace*.dll`, `Aveva.Whitespace.*.Common.dll`), `Aveva.Whitespace/AVEVA.Whitespace.Client.dll`·`.Data.dll`. `Aveva.WebComputation/`은 172개(AVEVA 11 + 벤더 런타임 161)다.
- 셰이더(`Emboss`·`Grayout`·`RasterImageJig`·`RasterImagePostProcessor`)는 화면 표시용이다.
- 이 기능이 필요하면 사용자 조작이 필요하다고 명시한다. 무인 대체로는 ADP 매크로, ABA `abaarrange`, 라벨 규칙 라이브러리를 검토한다.

## 8. 남은 미확인

- `dra.exe`와 `draw.exe`가 같은 구성을 읽는지.
- `DrawingExporterAPI`가 그래픽 장치 없이 동작하는지, 시트 기하를 넘기는 상위 API가 무엇인지.
- ABA 배치 실행이 완전 무인으로 끝나는지(남은 폼·프롬프트가 없는지).
