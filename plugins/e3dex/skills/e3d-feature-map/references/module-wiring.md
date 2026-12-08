# E3D 2.10 모듈 배선

이 문서는 모듈 번호, 기동 EXE와 런처 인자, Addin·UIC·PMLUI 연결, 프로세스 비트수 제약을 정리한다. 근거는 다음 네 가지다.

- `core.dll`의 모듈 등록표(32개 항목)
- 설치 파일 목록
- 런처 BAT(`launch.bat`, `catalogue.bat`, `execute_plant_lfm.bat`)의 분기
- 모듈별 `*Addins.xml`·`*Customization.xml` 선언

모두 정적 해석이다. 실제 로드 결과와 프로젝트별 차이는 [미확인]이다.

## 실행 아키텍처 [관측]

```
모듈 호스트 EXE (x86, GUI): mon · des · dra · draw · iss · smm · spc · cata
  └ .NET 관리 계층 (CLR v4.0.30319, x86 / 32-bit-required)
      ApplicationFramework · Core.Database · Core3D · Addin · PMLNet
      ├ PML 계층: PML1(PMLUI 매크로) · PML2(PMLLIB 객체·함수·폼)
      └ 네이티브 커널(x86): core.dll · Core3D.dll · libgeom · libgm · XBaseDll · mcopy
예외: laser/LFM.exe = x64 별도 프로세스 (Point Cloud Manager)
```

- PE 머신 유형은 x86 431개, x64 62개다. EXE 35개 중 x64는 `laser/LFM.exe` 하나뿐이다.
- `Aveva.E3D.Standalone.dll`, `StartUp3D.dll`, `des.exe`, `dra.exe`, `draw.exe`는 PE32 x86이며 `32-bit-required`다. `core.dll`, `Core3D.dll`은 네이티브 x86이다. **같은 프로세스에 E3D를 로드하는 호스트는 x86이어야 한다**(U-05 해결). AnyCPU+Prefer32Bit 대신 명시적 x86 빌드를 쓴다.
- LFM(x64)은 E3D 커널과 같은 프로세스에 넣지 않는다. 별도 프로세스로만 다룬다.

### EXE별 런타임 구성 [관측]

| 구성 파일 | `supportedRuntime` | `probing privatePath` |
|---|---|---|
| `des.exe.config` | `.NETFramework,Version=v4.0` | `common\Teigha.NET_4.0.1` |
| `dra.exe.config` | `.NETFramework,Version=v4.0` | (없음) |
| `draw.exe.config` | `.NETFramework,Version=v4.6.1` | `common\Teigha.NET_4.0.1;StarsoftSC\EFG;StarsoftSC\WhitespaceEngine;Aveva.WebComputation` |

외부 호스트를 만들 때는 가장 높은 요구치인 .NET Framework 4.6.1(`net461`)에 맞춘다. 설치본을 수정하지 않도록 `%E3D_ROOT%`를 AppBase로 하는 자식 AppDomain이나 `AssemblyResolve`로 같은 상대 경로를 탐색한다 [추론].

## 주요 모듈 매트릭스

| 모듈 | 번호 | 런처 분기 (launch.bat) | 커널 등록 EXE | Addins.xml 순정 선언 | Customization.xml 순정 선언 | PMLUI | 비고 |
|---|---:|---|---|---:|---:|---|---|
| **Monitor** | 0 | `mon.exe` | `mon.exe` | 1 | 3 | `PMLUI/mon` | **Admin 전담 (Tier X — 에이전트 비간섭)** |
| Admin | 1 | `adm.exe` | **미설치** | — | — | — | **Admin 전담 (Tier X — 에이전트 비간섭)** |
| Specon | 17 | 분기 없음 | `spc.exe` | 미확인 | 미확인 | — | 카탈로그·스펙 관리(쓰기 금지, 조회만 현재 세션에서) |
| **Propcon** | 27 | `des.exe -module=27 -modulename=Propcon` | `cata.exe`(`module == 27` 분기) | 미확인 | 미확인 | — | 물성 DB 관리(쓰기 금지) |
| **Isodraft** | 33 | `iss.exe` | `iss.exe` | 10 | 3 | `PMLUI/iso` | |
| Isodraw | 35 | 분기 없음 | `isd.exe`(네이티브 GUI) | 미확인 | 미확인 | — | Isometric Return File 문자열 |
| Dop (DICE) | 37 | — | DB 무결성 도구 | — | — | — | **Admin 전담 (Tier X — 에이전트 실행 금지)** |
| **Draw** | 40 | 분기 없음 | `draw.exe` | 17 | 6 | `PMLUI/DRA` | Addin·사용자화 로드 후 이벤트 루프에 진입한다 |
| Lexicon | 68 | `lex.exe` | **미설치** | — | — | — | **Admin 전담 (Tier X — UDA는 현재 세션 읽기 전용 API로만 조회)** |
| **Model / Design** | 78 | `des.exe` | `des.exe` | 30 | 21 | `PMLUI/des`, `lfmpdmsui/des` | 매개변수 없는 `Standalone.Start()`의 기본값 |
| **Draft** | 79 | `dra.exe` | `dra.exe` | 미확인 | 미확인 | `PMLUI/DRA`(DRAW/DRAFT 공용) | Draft .NET 인터페이스 |
| **Paragon** | 81 | `des.exe -module=81 -modulename=Paragon` | `cata.exe` | 12 | 6 | `PMLUI/cat` | 카탈로그·스펙 관리(쓰기 금지, 현재 세션 읽기 전용 조회만) |
| **Spooler** | 83 | `des.exe -module=83 -modulename=Spooler` | `des.exe` | 12 | 3 | `PMLUI/spl` | |
| **SMM** | 97 | 분기 없음 | `smm.exe` | 16 | 13 | `PMLUI/smm` | Schematic Model Manager |
| Steel Fabricator | 105 | — | `fab.exe` **미설치** | — | — | `PMLUI/fab`(`!!appfabmain`) | Design 세션 PML로만 접근한다 |

"순정 선언" 수는 순정 Addin·UIC만 센 값이다. 설치본의 설정 파일에는 순정이 아닌 항목이 추가돼 있을 수 있다. 이 문서와 스킬은 그런 항목을 다루지 않는다. UIC 파일은 현장에서 수정될 수 있다. 명령 키를 매핑하기 전에 현재 설치본의 UIC에서 다시 확인한다.

### 커널 등록표의 나머지 항목

| 번호 | 모듈 | 등록 EXE | 설치 |
|---:|---|---|---|
| 2 / 3 / 4 / 5 | GlobalAdmin / Dbutil / Make / Rescue | Admin 전담 (Tier X) | 비간섭 |
| 84 / 95 / −1 | Dars / Toolbox / Unset(상태값) | 연결 미확정 | — |
| 90 / 91 / 92 / 93 | HullDesign / MarineDrafting / Outfitting / OutfittingDraft | `marhdes` / `mardra` / `marodes` / `marodra` | 미설치 |
| 98 / 99 | Diagrams / Tags | `diagrams` / `tags` | 미설치 |
| 102 / 103 / 104 / 106 | Core / Core3D / ProjectCreation / StructuralDetailedDesign | `acore` / `coreIIID` / `projectCreation` / `strudetdes` | 미설치 |

등록표는 공유 커널의 목록이다. 실제로 기동할 수 있는 모듈 목록과 다를 수 있다 [미확인].

## 혼동하기 쉬운 쌍

| 쌍 | 판정 | 근거 |
|---|---|---|
| **Draw 40 vs Draft 79** | 서로 다른 EXE다. `draw.exe` = Draw 40, `dra.exe` = Draft 79. launch.bat의 Draft 분기는 `dra.exe`를 선택한다. Draw는 .NET 4.6.1과 StarsoftSC·WebComputation 프로빙이 필요하고 CIE 상호작용 계층을 상속한다. Draft는 .NET 4.0이고 프로빙이 없다. PMLUI는 `PMLUI/DRA`를 공유한다(`floadapp`: DRAW/DRAFT→`CALLDRA`). | U-02 해결 [관측]. 두 EXE가 런타임에 같은 구성을 읽는지는 [미확인] |
| **Isodraft 33 vs Isodraw 35** | `iss.exe`는 관리형 Isodraft 모듈 호스트다. `Isd.exe`는 네이티브 GUI Isodraw다. `isba.exe`는 Isodraft가 아니라 Bocad-3D 유틸리티이며 등록표에 없다. | U-03 부분 해결 |
| **Paragon 81 / Propcon 27 / Specon 17** | 카탈로그·스펙·물성 관리 모듈이다. 에이전트는 이들 모듈을 띄우거나 쓰지 않고, 현재 Design/Draw 세션에서 읽기 전용 조회만 수행한다. | [관측] |
| **Spooler 83** | 별도 EXE가 없다. `des.exe -module=83 -modulename=Spooler`로 기동한다. | [관측] |
| **Monitor 0 / Admin 1 / Lexicon 68** | **Admin 전담 영역(Tier X)** 이다. `adm.exe`·`lex.exe`는 설치본에 없으며, 에이전트는 Monitor·Admin·Lexicon에 진입하거나 전환하지 않는다. | [관측] |

## 런처 인자 조립 [관측]

세 런처 BAT는 모듈마다 같은 형식으로 인자를 조립한다.

```
<EXE> [고정 인자] %moduleArg% %noconsole% %2 %3 %4 %5 %6 %7
    추가 인자가 모두 비면 기본값 graphics
```

- 고정 인자가 있는 분기는 Paragon(`-module=81 -modulename=Paragon`), Propcon(`-module=27 -modulename=Propcon`), Spooler(`-module=83 -modulename=Spooler`)다.
- `launch.bat`, `catalogue.bat`, `execute_plant_lfm.bat`, `set_project_evars.bat`은 적어도 한 경로에서 대화형 pause가 생긴다. 무인 실행에서는 BAT를 직접 호출하지 않는다. BAT가 조립하는 인자를 재현해 허용된 설계자 EXE만 직접 띄운다 [추론].
- `AVEVA_PRODUCT` 값은 런처마다 다르다. `launch.bat`=`3D`, `catalogue.bat`=`CATALOGUE`, `execute_plant_lfm.bat`=`PDMS`다.

## 환경 변수 [관측]

| 출처 | 주요 변수 |
|---|---|
| `evars.bat` | `AVEVA_DESIGN_EXE`(= 설치 디렉터리), `PMLUI`(= `%AVEVA_DESIGN_EXE%PMLUI\`), `PMLLIB`, `AVEVA_DESIGN_PLOTS`, `AVEVA_APPLICATION_DATA`, `AVEVA_DESIGN_DFLTS` 외 |
| `set_aveva_design.bat` | `PDMSUI=%PMLUI%`, `AVEVA_DESIGN_USER`, `AVEVA_DESIGN_WORK` 외 |
| `launch.bat` | `BOCDATA=%BOCDFLTS%bocad\`, `PMLLIB=%PMLLIB%;%BOCDATA%` |
| `SDNF_env.bat` | `SDNFDATA=%AVEVA_DESIGN_DFLTS%SDNF\`, `SDNFMAIN`, `SDNFBLOCKMAPS`, `PMLLIB=%PMLLIB%;%SDNFDATA%` |
| `evarslfm.bat` | `PMLLIB=%zfpath%\lfmpmllib %pmllib%`, `PDMSUI=%zfpath%\lfmpdmsui %pdmsui%` |
| `set_project_evars.bat` | 프로젝트 변수(`<PROJ>000`, `<PROJ>ISO` 등). pause가 있으므로 무인 실행에서는 값을 미리 받아 둔다 |
| `PDMSConsole.exe` 문자열 | `PDMS_NOGRAPHICS`, `PDMS_NOCONSOLE`, `PDMS_HIDECONSOLE`, `PDMS_CONSOLE_LOGF`. 효과는 [미확인] |

## UIC · Addin · PMLUI 연결

### 연결률 [관측]

- 순정 UIC 명령 발생은 2,092건이다. 이 중 명시 Key가 있는 것은 1,376건이고, 그중 1,144건(83.14%)이 구현으로 해석됐다. 경로 분포는 PML 461, .NET 658, Macro 24, Class 1이다.
- 순정 UIC는 57개 파일(루트 49, SMM 8)이다. 도구 2,881개, 명령 선언 2,631건, 고유 Key 1,676개가 있다.
- 활성 7개 모듈의 Addin 선언은 103건이다. DLL이 발견된 것은 101건(98.06%), DLL과 구현이 모두 확인된 것은 96건(93.20%)이다. `IAddin` 구현 타입은 Track 01에서 5개, Track 02에서 31개가 확인됐다.
- Design에 선언된 `AVEVA.IFC.ReaderUI`, `Aveva.ModelSimplification`은 설치 전체에서 정의가 0건이다(U-04).

### 모듈별 순정 Addin · UIC (선언 순서)

| 모듈 | Addins.xml | Customization.xml |
|---|---|---|
| Design | `ExplorerAddin`, `DrawListAddin`, `MyDataAddin`, `HistoryAddin`, `ReferenceListAddin`, `PipeCheckAddin`, `FindAddin`, `LinksAddin`, `AttributesUtility`, `StatusControllerAddin`, `ModelChangesAddin`, `SVGCompare`, `InstrumentationImportAddin`, `AvevaNetExportConfigAddin`, `ReportingAddin`, `MessageAddin`, `IntegratorAddin`, `Aveva.Core.FlexibleExplorer.Addin`, `CommentAddin`, `PipeFabricationAddin`, `AVEVA.LaserCommand`, `AVEVA.LaserVolumeAddin`, `AVEVA.Supports.Presentation.Browser`, `GlobalCommands`, `AVEVA.E3D.DesignInContext`, `AVEVA.IFC.ReaderUI`, `Aveva.IFC.ExplorerAddin`, `DeveloperAddin`, `AVEVA.ERMIntegration.DataExchange`, `Aveva.ModelSimplification` | `AVEVA.laser.Buttons.uic`, `AVEVA.IFC.Explorer.Addin.uic`, `design.uic`, `CoreSchematicMenu.uic`, `$1.uic`(프로젝트 변수, Optional), `SVGCompare.uic`, `AVEVA.Design.cabling/hvac/supports/piping/steelwork/mining.uic`, `Integrator.uic`, `DiagramViewer.uic`, `MessageAddinMenu.uic`, `InstrumentationImportAddin.uic`, `Aveva.Core.FlexibleExplorer.ContextMenus.uic`, `AVEVA.laser.Controls.uic`, `AVEVA.Design.terrain.uic`, `DeveloperTools.uic`, `model.wheel.uic` |
| Draw | `ExplorerAddin`, `HistoryAddin`, `MyDataAddin`, `ReferenceListAddin`, `DrawListAddin`, `FindAddin`, `AttributesUtility`, `StatusControllerAddin`, `LinksAddin`, `MessageAddin`, `AvevaNetExportConfigAddin`, `ReportingAddin`, `AVEVA.LaserCommand`, `AVEVA.LaserVolumeAddin`, `AVEVA.E3D.DesignInContext`, `Aveva.IFC.ExplorerAddin`, `DeveloperAddin` | `AVEVA.IFC.Explorer.Addin.uic`, `draw.uic`, `draw.wheel.uic`, `$1.uic`(Optional), `MessageAddinMenu.uic`, `DeveloperParagonTools.uic` |
| Isodraft | `ExplorerAddin`, `ReferenceListAddin`, `HistoryAddin`, `MyDataAddin`, `FindAddin`, `AttributesUtility`, `AvevaNetExportConfigAddin`, `ReportingAddin`, `MessageAddin`, `AVEVA.Supports.Presentation.Browser` | `Isodraft.uic`(빈 골격), `$1.uic`(Optional), `MessageAddinMenu.uic` |
| Monitor | `MessageAddin` | `monitor.uic`(빈 골격), `$1.uic`(Optional), `MessageWindowCoreMenus.uic` |
| Paragon | `ExplorerAddin`, `MyDataAddin`, `HistoryAddin`, `FindAddin`, `AttributesUtility`, `StatusControllerAddin`, `InstrumentationImportAddin`, `AvevaNetExportConfigAddin`, `ReportingAddin`, `MessageAddin`, `DeveloperAddin`, `AVEVA.ERMIntegration.DataExchange` | `Paragon.uic`, `$1.uic`(Optional), `AVEVA.catalogue.applications.uic`, `MessageAddinMenu.uic`, `InstrumentationImportAddin.uic`, `DeveloperParagonTools.uic` |
| SMM | `ExplorerAddin`, `MyDataAddin`, `FindAddin`, `AttributesUtility`, `CatalogSearchAddin`, `LinksAddin`, `HistoryAddin`, `ReferenceListAddin`, `EditElements`, `StatusControllerAddin`, `ConnMapAddin`, `InstrumentationImportAddin`, `Aveva.Core.ExcelInterface`, `SVGCompare`, `AvevaNetExportConfigAddin`, `ReportingAddin` | `$1.uic`, `CoreSchematicMenu.uic`, `SmmFileMenu/SmmEditMenu/SmmViewMenu/SmmToolsMenu/SmmWindowMenu/SmmHelpMenu.uic`, `SchematicAIIntegrationAddin.uic`, `ConnMap.uic`, `SchematicCMVModule.uic`, `SchematicCMVModuleSMM.uic`, `SMMSVGCompare.uic` |
| Spooler | `ExplorerAddin`, `DrawListAddin`, `MyDataAddin`, `HistoryAddin`, `ReferenceListAddin`, `FindAddin`, `AttributesUtility`, `StatusControllerAddin`, `AvevaNetExportConfigAddin`, `ReportingAddin`, `PipeFabricationAddin`, `MessageAddin` | `spooler.uic`(빈 골격), `$1.uic`, `MessageAddinMenu.uic` |

`Isodraft.uic`, `spooler.uic`, `monitor.uic`는 빈 골격이다. 세 모듈의 UI는 PML1과 PML2를 섞어 쓴다(U-13 해결). Isodraft는 폼 53개와 `!!vprmOptions`를, Spooler는 `!!spooler`와 `!!splMainBarInit`을, Monitor는 `!!MonitorStart()`와 PML1 폼 9개를 쓴다.

### PMLUI 모듈 로더 [관측]

`PMLUI/clib/files/fload`가 세션 모듈을 `!!ModuleBarGet`에 넘겨 Directory와 Command를 얻는다. `floadapp`(L28–58)은 모듈 이름에 따라 synonym을 고른다.

| 모듈 | synonym |
|---|---|
| ISODRAFT | `CALLIA` |
| DRAW / DRAFT | `CALLDRA` |
| PARAGON | `CALLCA` |
| SPOOLER | `CALLSPLA` |

synonym 정의와 Addin 바인딩은 265개다. 호출에서 관측된 `CALL*` 이름은 76종이다. 각 모듈의 `admin/vars` 매크로가 실행돼야 별칭이 정의된다. 예를 들어 `PMLUI/cat/admin/vars` L43은 `CALLG`를 `$M "%PMLUI%/DES/GEN/$s1"`로, `PMLUI/iso/admin/vars` L27–28은 `CALLIG`·`CALLIO`를 정의한다.

### 모듈별 PMLLIB 도메인 귀속

| 모듈 | 주 PMLLIB 폴더 |
|---|---|
| Monitor | `common`, `admin`, `monitor` |
| Design | `common`, `design`, `designchecker`, `assocs`, `psi`, `router`, `structural`, `slh`, `sai`, `supports`, `mining`, `terrain`, `pipefabrication`, `accommodation`, `paragon`, `integrator`, `laser`, `IFC`, `bocad`, `sdnf`, `vnet`, `reviewinterface`, `ermintegration`, `pmlunit` |
| Draft / Draw | `aba`, `draft`, `isodraft`, `isometricadp`, `spooler`, `supports`, `pipefabrication`, `assembly`, `vnet` |
| Isodraft | `design`, `isodraft`, `vnet` |
| Paragon | `common`, `design`, `paragon`, `supports`, `bocad`, `sdnf`, `ermintegration` |
| Spooler | `common`, `spooler`, `vnet` |
| SMM | `smm` |

모듈 귀속이 확인되지 않은 공유 PMLUI 폴더는 `clib`, `data`, `icons`, `intf`, `opsys`, `plots`, `reports`다.

## 자동화 시 모듈 선택

| 작업 | 모듈 | 비고 |
|---|---|---|
| DB 조회·수정, 검색, 클래시, 기하, 분야별 모델링 | Design 78 | 기본값 |
| 도면 생성·갱신 | Draft 79 우선, Draw 40 | Draw는 4.6.1과 추가 프로빙이 필요하다 |
| 아이소 | Isodraft 33 | Design 세션에서 `isoInitialise`가 필요한지는 [미확인] |
| 스풀 | Spooler 83 | |
| 카탈로그·스펙·UDA 조회 | 현재 Design 78 / Draw 40 세션 (읽기 전용) | Paragon 81·Propcon 27·Specon 17 쓰기 금지 |
| Monitor · Admin · Lexicon · Global · DICE | **금지 (Admin 전담 Tier X)** | 에이전트 진입·전환·실행 금지 |
| 계통도 | SMM 97 | |
| 점군 | LFM(x64) 별도 프로세스 | 같은 프로세스에 넣지 않는다 |

모듈 번호는 세션 시작 시 고정된다. 한 프로세스 안에서 모듈을 전환할 수 있다는 근거는 없다. 따라서 `(project, mdb, module)` 조합마다 세션을 하나 둔다 [추론]. `Standalone.Start(int)`가 78이 아닌 번호를 받아들이는지는 [미확인]이다. 실패하면 Design 세션의 PML이나 독립 EXE 경로로 내린다.
