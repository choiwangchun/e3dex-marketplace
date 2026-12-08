# Monitor · Admin · Lexicon · SMM · Laser

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 연결·로그인·실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다. 이 문서는 로그인·인증 구현을 다루지 않는다.

## 1. Monitor (모듈 0, `mon.exe`)

- `mon.exe`는 launch.bat의 기본 모듈이자 대체 모듈이다. x86 GUI 모듈 호스트이며 독립 배치 계약은 [미확인]이다.
- 시작: `PMLUI/mon/admin/start` L22 → **`!!MonitorStart()`**.
- PML1 `PMLUI/mon`: 28개 파일, 폼 9개.

| 경로 | 역할 |
|---|---|
| `admin/login` | 프로젝트·MDB·모듈 처리, `!!checkModuleName`, `!!login`, `moduleswitch.pmlfnc` |
| `monit/fmdbs` | MDB 선택(목록·필터, `CALLMON MMDBS`) |
| `monit/minstall` L45·50 | `CALLIB XMODULE`, 독립 `ADMIN` 명령으로 ADMIN 전환 |
| `monit/fchupw`, `monit/fdlist` | 비밀번호 변경 폼, DB 목록 폼 |
| `admin/dadmdflts` | 사용자 기본값 PML1 진입점 |

- PML2: `!!loginForms`(`PMLLIB/monitor`), `!!adminForms`(`PMLLIB/admin`), `MONUSERDFLTS.monUserDflts()`(L78).
- 키: `AVEVA.designAdministration.CommandContextTab`(execute 바인딩 없음), `AVEVA.DesignGeneral.CommandCheckAdmin`(→ `chkAdmin` 폼).

**무인 경계**: 모듈 전환(`moduleswitch`, `!!checkModuleName`)은 헤드리스 세션에서 금지한다. 프로세스 모델과 충돌하므로 필요한 모듈로 새 세션을 연다. 로그인·비밀번호 폼은 호출하지 않는다.

## 2. Admin · Lexicon — 2.10 설치본에 독립 EXE 없음

| 항목 | 커널 등록 | 설치본 | 대응 |
|---|---:|---|---|
| Admin | 1 | `adm.exe` **미발견**. 런처는 검색에 실패하면 `mon.exe`로 대체한다 | Monitor의 `minstall` ADMIN 전환 또는 PML·.NET API |
| Lexicon | 68 | `lex.exe` **미발견** | UDA·UDET는 DB API로 **조회만** |
| Dbutil / Make / Rescue | 3 / 4 / 5 | 커널 등록값만 있음 | 대상 아님 |

**DB 조회**

| 목적 | API |
|---|---|
| MDB의 DB 목록 | `MDB.GetDBArray` (Tier 1) |
| 엔지니어링 DB 기본 이름 | `ADMENGINEERINGDATABASES.getBaseName() is STRING` (L2905, Tier 2) |
| 요소 타입의 속성·UDA 목록 | `DbAttribute.GetAllAttributes` |
| UDA 허용값과 설명 | `GetAllowedUDAValuesAndDescriptions` |

- UDA 정의를 담은 근거 데이터: `PMLUI/DRA/data/dictionary.dat`(DRAFT LEXICON DATAL, `UWRL`·`UGRO`·`UDA`), `data/MDS-CPL-UDA.pmlmac`(NEW UDA), `data/mas-upgrade.pmlmac`(NEW TEAM).
- **표준 DB 설치(`install-db`)는 쓰기 영향이 크다.** `minstall` 경로로만 가능하며, 사용자가 대상 DB와 범위를 명시하고 확인했을 때만 진행한다.
- Global 멀티사이트(`GlobalCommands.dll`, `SystemDBHandler.GetExtractDatabases`)는 서비스 사전 조건이 [미확인]이다.

## 3. Schematic Model Manager (모듈 97, `smm.exe`)

- 시작: `PMLUI/smm/admin/macload` → `!!appsmmmain` → `!!fmsys.setMain`. PML1 정적 후보는 `PMLUI/smm/admin/vars` 1개다.
- Addin 16개: `ExplorerAddin`, `MyDataAddin`, `FindAddin`, `AttributesUtility`, `CatalogSearchAddin`, `LinksAddin`, `HistoryAddin`, `ReferenceListAddin`, `EditElements`, `StatusControllerAddin`, `ConnMapAddin`, `InstrumentationImportAddin`, `Aveva.Core.ExcelInterface`, `SVGCompare`, `AvevaNetExportConfigAddin`, `ReportingAddin`.
- UIC 13개(`CoreSchematicMenu.uic`, `Smm{File,Edit,View,Tools,Window,Help}Menu.uic`, `SchematicAIIntegrationAddin.uic`, `ConnMap.uic`, `SchematicCMVModule.uic`, `SchematicCMVModuleSMM.uic`, `SMMSVGCompare.uic` 등). SMM 도구는 208개다.
- DLL: `Aveva.Pdms.SchematicModelManager.{Addin,Command,Common,Pml,UI,Xml}.dll`, `AVEVA.Schematic.Utilities.dll`.

| 기능 | 근거 | 무인 판정 |
|---|---|---|
| 스키매틱 요소 목록 | Dabacon 조회 | Tier 1. DB 타입 노출은 세션에서 확인 |
| **Searches** | `SearchGroup.Load` + `Schematic Model Manager/Searches/*` 정의 | Tier 1 [추론] |
| **Integrator**(계통도 ↔ 3D) | `Integrator.dll`, `IntegratorAddin.dll`, `Integrator.uic`(Button 76 / State 16 / Menu 25), `PMLLIB/integrator`. `integratorInit` 미해석, PML2 후보 0 | Tier 4 |
| **SVGCompare** | `SVGCompare.dll`, `SVGCompare.uic`(Design), `SMMSVGCompare.uic` | Tier 4 |
| ConnMap | `ConnMapAddin.dll`, `ConnMapAddinWrp.dll` | Tier 4 |
| InstrumentationImport | `InstrumentationImportAddin.dll`(Design·Paragon·SMM), `Aveva.coreext.InstrumentationImport.dll` | Addin [미확인] |
| Diagrams | 모듈 98. `diagrams.exe`는 설치본에 없음. `DiagramViewer.uic`(Design, PDF 저장), `Aveva.Diagrams.VisioTools.dll` | 제외 |

Integrator·SVGCompare 결과가 필요하면 사용자 조작이 필요하다고 명시하고, 무인으로는 Searches와 DB 조회로 대체 가능한 부분만 처리한다.

## 4. Laser · 점군 (LFM)

**프로세스 분리**: `laser/LFM.exe`는 **x64 GUI**(AVEVA E3D Point Cloud Manager)다. E3D 본체 x86 프로세스와 같은 프로세스에 로드할 수 없다. 무인 변환 계약은 [미확인]이므로 별도 프로세스로 기동만 다루고(Tier 4), 내부 조작은 자동화하지 않는다.

| 구성 | 내용 |
|---|---|
| .NET Addin | `AVEVA.LaserCommand`(`aveva.LaserCommand.dll`), **`AVEVA.LaserVolumeAddin`**(`aveva.LaserVolumeAddin.dll`). Design·Draw에 등록. `Aveva.LaserManager(.Implementation).dll` |
| UIC | `AVEVA.laser.Buttons.uic`, `AVEVA.laser.Controls.uic` |
| 명령 키 | `AVEVA.Laser.BubbleCommand`, `CentreOfRotationCommand`, `DisplayOptionsCommand`(`LMI` 네이티브 명령, `laserRegionOfInterest`), `DriverCommand`, `EdgeModeCommand`, `FitCommand`, `PipeCommand`, `PipeMeasure`, `PrintPickedPointCommand`, `HyperBubble`, `HyperBubbleColour`, `PointDensity` |
| `lfmpmllib`(39) | **`ZFlaserModelExec.ZFLaserModelExec()`**(`lfmpmllib/design/objects/zflasermodelexec.pmlobj` L43), `ZFlaserModelExec.Blank`, `ZFScanSite.initZFScanSite`, `avaclasherui` 폼 |
| `lfmpdmsui`(9) | `des/addins/ZFlaserModels`(`ZFLaserModel / LFM Laser Model`, `ZFAPPDESLASERMODEL`), `des/clasher/zfbubbleclearhighlite`(`LMI DRIVER`), `mshowcla` |
| 환경 | `evarslfm.bat`(`zfpath`, `PMLLIB`·`PDMSUI`에 LFM 경로 추가), `execute_plant_lfm.bat`(pause 경로 있음 → 직접 실행 금지) |

| 작업 | 경로 | 판정 |
|---|---|---|
| 레이저 모델 실행 | `ZFlaserModelExec.ZFLaserModelExec()` | Tier 2. `zfpath` 환경 필요 |
| 클래시 하이라이트 해제 | `lfmpdmsui/des/clasher/zfbubbleclearhighlite` | Tier 2. 그래픽 대상이라 의미 제한 |
| 레이저 볼륨 목록 | `AVEVA.LaserVolumeAddin` 관련 DB 요소 | Tier 1/4. Addin [미확인] |
| 점군 기반 파이프 생성·측정, 버블, Fit | `AVEVA.Laser.*Command` | Tier 4(뷰 상호작용) |
| 점군 관리 | `laser/LFM.exe` | Tier 4, x64 별도 프로세스 |

점군 볼륨 설정과 ScanSite 선택 객체는 `lfmpmllib`에 있다("Set volume and density of point clouds", "Set and Select ScanSites"). 레이저 데이터 형식은 `.lfd`·`.xyz`다.
