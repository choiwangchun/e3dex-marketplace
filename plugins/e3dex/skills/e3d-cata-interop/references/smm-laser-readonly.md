# SMM · Laser 점군 참조 (D12 · D13) 및 Admin 비간섭 경계

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 연결·실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 0. Admin · Monitor · Lexicon · Global (D11) 비간섭 규칙

아래 영역은 **전담 Admin 영역(Tier X)** 으로, 에이전트가 진입·수정·실행하지 않는다.

- 프로젝트·MDB·DB 생성·설치·변경·삭제, Extract/Global 멀티사이트 제어
- 사용자·팀·비밀번호·권한 관리, 모듈 강제 전환(`moduleswitch`, Admin 전환)
- Lexicon UDA/UDET 정의 생성·변경
- Dbutil / Make / Rescue / DICE(DB 무결성 도구) 등 DB 관리 유틸리티

현재 열린 Design/Draw 세션에서 DB 목록이나 UDA 값을 **읽기 전용으로 참고**해야 할 때는 Admin 모듈을 열지 않고 `e3d_work_context` 및 `DbAttribute` 읽기 전용 API만 사용한다.

## 1. Schematic Model Manager (모듈 97, `smm.exe`)

- 시작: `PMLUI/smm/admin/macload` → `!!appsmmmain` → `!!fmsys.setMain`.
- Addin 16개: `ExplorerAddin`, `MyDataAddin`, `FindAddin`, `AttributesUtility`, `CatalogSearchAddin`, `LinksAddin`, `HistoryAddin`, `ReferenceListAddin`, `EditElements`, `StatusControllerAddin`, `ConnMapAddin`, `InstrumentationImportAddin`, `Aveva.Core.ExcelInterface`, `SVGCompare`, `AvevaNetExportConfigAddin`, `ReportingAddin`.
- UIC 13개(`CoreSchematicMenu.uic`, `Smm{File,Edit,View,Tools,Window,Help}Menu.uic`, `SchematicAIIntegrationAddin.uic`, `ConnMap.uic`, `SchematicCMVModule.uic`, `SchematicCMVModuleSMM.uic`, `SMMSVGCompare.uic` 등). SMM 도구는 208개다.
- DLL: `Aveva.Pdms.SchematicModelManager.{Addin,Command,Common,Pml,UI,Xml}.dll`, `AVEVA.Schematic.Utilities.dll`.

| 기능 | 근거 | 무인 판정 |
|---|---|---|
| 스키매틱 요소 목록 조회 | Dabacon 읽기 전용 조회 | Tier 1. DB 타입 노출은 세션에서 확인 |
| **Searches** | `SearchGroup.Load` + `Schematic Model Manager/Searches/*` 정의 | Tier 1 [추론] |
| **Integrator**(계통도 ↔ 3D) | `Integrator.dll`, `IntegratorAddin.dll`, `Integrator.uic`(Button 76 / State 16 / Menu 25), `PMLLIB/integrator`. PML2 후보 0 | Tier 4 (UI 전용) |
| **SVGCompare** | `SVGCompare.dll`, `SVGCompare.uic`(Design), `SMMSVGCompare.uic` | Tier 4 (UI 전용) |
| ConnMap | `ConnMapAddin.dll`, `ConnMapAddinWrp.dll` | Tier 4 (UI 전용) |
| InstrumentationImport | `InstrumentationImportAddin.dll`, `Aveva.coreext.InstrumentationImport.dll` | Addin [미확인] |
| Diagrams | 모듈 98. `diagrams.exe`는 설치본에 없음. `DiagramViewer.uic`(Design, PDF 저장), `Aveva.Diagrams.VisioTools.dll` | 제외 |

Integrator·SVGCompare 결과가 필요하면 사용자 조작이 필요하다고 명시하고, 무인으로는 Searches와 DB 읽기 전용 조회만 처리한다.

## 2. Laser · 점군 (LFM, D13)

**프로세스 분리**: `laser/LFM.exe`는 **x64 GUI**(AVEVA E3D Point Cloud Manager)다. E3D 본체 x86 프로세스와 같은 프로세스에 로드할 수 없다. 무인 변환 계약은 [미확인]이므로 내부 조작은 자동화하지 않는다(Tier 4).

| 구성 | 내용 |
|---|---|
| .NET Addin | `AVEVA.LaserCommand`(`aveva.LaserCommand.dll`), **`AVEVA.LaserVolumeAddin`**(`aveva.LaserVolumeAddin.dll`). Design·Draw에 등록. `Aveva.LaserManager(.Implementation).dll` |
| UIC | `AVEVA.laser.Buttons.uic`, `AVEVA.laser.Controls.uic` |
| 명령 키 | `AVEVA.Laser.BubbleCommand`, `CentreOfRotationCommand`, `DisplayOptionsCommand`(`LMI` 네이티브 명령, `laserRegionOfInterest`), `DriverCommand`, `EdgeModeCommand`, `FitCommand`, `PipeCommand`, `PipeMeasure`, `PrintPickedPointCommand`, `HyperBubble`, `HyperBubbleColour`, `PointDensity` |
| `lfmpmllib`(39) | **`ZFlaserModelExec.ZFLaserModelExec()`**(`lfmpmllib/design/objects/zflasermodelexec.pmlobj` L43), `ZFlaserModelExec.Blank`, `ZFScanSite.initZFScanSite`, `avaclasherui` 폼 |
| `lfmpdmsui`(9) | `des/addins/ZFlaserModels`(`ZFLaserModel / LFM Laser Model`, `ZFAPPDESLASERMODEL`), `des/clasher/zfbubbleclearhighlite`(`LMI DRIVER`), `mshowcla` |
| 환경 | `evarslfm.bat`(`zfpath` 설정). `execute_plant_lfm.bat`(pause 경로 있음 → 직접 실행 금지) |

| 작업 | 경로 | 판정 |
|---|---|---|
| 레이저 모델 실행 | `ZFlaserModelExec.ZFLaserModelExec()` | Tier 2. `zfpath` 환경 필요 |
| 클래시 하이라이트 해제 | `lfmpdmsui/des/clasher/zfbubbleclearhighlite` | Tier 2. 그래픽 대상이라 의미 제한 |
| 레이저 볼륨 목록 조회 | `AVEVA.LaserVolumeAddin` 관련 DB 요소 | Tier 1/4 읽기 전용 |
| 점군 기반 파이프 생성·측정, 버블, Fit | `AVEVA.Laser.*Command` | Tier 4 (뷰 상호작용) |
| 점군 관리 | `laser/LFM.exe` | Tier 4, x64 별도 프로세스 |

레이저 데이터 형식은 `.lfd`·`.xyz`다.
