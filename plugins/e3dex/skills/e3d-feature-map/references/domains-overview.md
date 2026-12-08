# E3D 2.10 도메인 개요 (D00–D15)

설치본 정적 분석 결과를 도메인별로 정리했다. 각 도메인은 ① 핵심 기능, ② 진입점(UI 명령 키·UIC / PML / .NET / EXE), ③ 자동화 Tier, ④ 근거 규모 순으로 적는다. Tier 정의와 근거 표기는 [자동화 Tier](automation-tiers.md), 모듈 번호와 기동 경로는 [모듈 배선](module-wiring.md)을 본다.

- 분석 중 E3D 실행은 0회다. 모든 Tier는 정적 판정이다. 무창 기동, 명령 성공, 종료 코드는 [미확인]이다.
- 순정이 아닌 로컬·서드파티 애드온, 라이선스·인증 구성요소는 이 문서에서 다루지 않는다.

## 도메인별 기능 레코드 수

| D00 | D01 | D02 | D03 | D04 | D05 | D06 | D07 | D08 | D09 | D10 | D11 | D12 | D13 | D14 | D15 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 36 | 183 | 20 | 3,602 | 1,198 | 2,228 | 6,434 | 2,562 | 634 | 104 | 800 | 330 | 713 | 224 | 967 | 49 |

## 도메인별 PML 후보 규모

| 도메인 / 기능 | PML2 후보 | PML1 후보 / 전체 | 대표 진입점 |
|---|---:|---:|---|
| D02 PML Engine | 29 | 0 / 0 | `PMLUNITASSERT.fail` |
| D03 Application Framework | 32 | 0 / 5 | `PINS.getData` |
| D04 Shared Services | 454 | 50 / 429 | `GPHPLANE.filled`, `PMLUI/clib/files/udflterr` |
| D05 Model Core | 444 | 70 / 1,094 | `AVACLASHER.end`, `PMLUI/des/gen/mwrt` |
| D06.1 Piping | 177 | 17 / 392 | `COMPONENTRECONNECT.reconnectEnds`, `PMLUI/des/router/msetrloc` |
| D06.2 Equipment | 25 | 5 / 243 | `EQUASSMEMBER.setReferencePlane`, `PMLUI/des/equi/inozstd` |
| D06.3 Structures | 414 | 15 / 720 | `ASLOSTAIR.isModify`, `PMLUI/des/stlwrk/dcladat` |
| D06.3 Structural fabrication | 1 | 0 / 0 | `FABAUTOCOLOUR.fabautocolour` |
| D06.4 HVAC | 4 | 23 / 754 | `HVACSPLITMANAGER.setPlane`, `PMLUI/des/hvacadv/mvalidcompcr` |
| D06.5 Cable Tray | 0 | 0 / 68 | 후보 없음 (`cblChooseTrayComponent` 미해석) |
| D06.6 Cabling System | 10 | 0 / 0 | `CABLEALERT.cableAlert` |
| D06.7 Supports | 228 | 1 / 15 | `MDSACTIVECONTROLDATA.collectBores`, `data/MDS-CPL-UDA.pmlmac` |
| D06.x Discipline-adjacent | 205 | 0 / 0 | `HMHOLETYPEMANAGER.isSelected` |
| D06.x Mining | 63 | 0 / 0 | `MMMCONVEYOR.imperialUnitsDefaults` |
| D06.x Pipe fabrication | 60 | 0 / 0 | `!!pfRotatePosition` |
| D06.x Terrain | 6 | 0 / 0 | `TERRAINDEFINITION.createTerrainDefinition` |
| D07 ABA | 28 | 1 / 2 | `ABATASK.deleteparam`, `PMLUI/DRA/Libmaba/ISYSTEM` |
| D07 ADP | 0 | 5 / 134 | `PMLUI/DRA/adpcore/iadpregi` |
| D07 Draw | 132 | 78 / 1,253 | `DRAVIEWLIMITS.getViewLimitsArray`, `PMLUI/DRA/gen/isystem` |
| D08 Isodraft | 56 | 55 / 329 | `ISODATA.clear`, `PMLUI/iso/opt/ucomt` |
| D09 Spooler | 86 | 3 / 8 | `SPLBENDN.ce`, `PMLUI/spl/admin/binload` |
| D10 Paragon·Catalogue·Spec | 103 | 17 / 223 | `STCHOOSEDATA.getSelTabs`, `PMLUI/cat/gen/eprims` |
| D11 Monitor | 1 | 2 / 27 | `MONUSERDFLTS.monUserDflts`, `PMLUI/mon/admin/dadmdflts` |
| D11 Admin·Lexicon | 83 | 0 / 1 | `ADMENGINEERINGDATABASES.getBaseName` |
| D12 Integrator / Schematic | 0 | 1 / 3 | `PMLUI/smm/admin/vars` (`integratorInit` 미해석) |
| D13 Laser | 5 | 3 / 7 | `ZFlaserModelExec.ZFLaserModelExec` |
| D14 Interop | 311 | 1 / 52 | `IFCEXPORTEROBJ.getTolerance`, `PMLUI/intf/review/mexprep` |

---

## D00 · 네이티브 커널과 런타임 기반

- **① 기능**: 다음 x86 네이티브 라이브러리로 구성된다.
  - DB·명령 커널 `core.dll`, 3D 형상·그래픽 커널 `Core3D.dll`
  - 기하 라이브러리 `libgeom.dll`·`libgm.dll`, 기반 라이브러리 `XBaseDll.dll`, 모델 복사 `mcopy.dll`
  - 렌더 백엔드 `sglAppServ.dll`·`sglDx11.dll`·`sglGl.dll`
  - Marine 계열 `mar.dll`·`TbAg.dll`·`MarAccessor.dll`. Design과 Draw의 hull 초기화기가 참조한다.
- **② 진입점**: export 수는 `TbAg.dll` 33,369, `core.dll` 16,444, `XBaseDll.dll` 14,543, `mar.dll` 13,811, `Core3D.dll` 5,520, `libgm.dll` 2,676, `libgeom.dll` 1,705, `mcopy.dll` 1,423이다.
  - P/Invoke 선언은 4,851건이다. 이 중 2,913건이 export와 정확히 일치한다. 일치 내역은 `core.dll` 1,345, `libgeom.dll` 764, `core3d.dll` 490, `XBaseDll.dll` 255, `mcopy.dll` 31, `AmiDll.dll` 21, `libgm.dll` 6, `E3D.dll` 1이다.
- **③ Tier**: X(직접 호출 대상 아님). Tier 1 .NET API가 P/Invoke로 이 계층을 호출한다.
- **④ 근거**: 기능 레코드 36. `etc/`의 `.port`·`.sbm`·`.sbx`는 메타데이터만 수집했고 의미는 [미확인]이다.

## D01 · Dabacon DB · Project · MDB · Global · Revision/AcceptReject

- **① 기능**: 다음을 다룬다.
  - 프로젝트·MDB 열기와 claim, 요소 식별, 속성 읽기·쓰기, 타입 검사
  - 검색·타입 필터, DB XML 입출력과 XSD 생성, Database View(필터된 DataTable)
  - 리비전 조회(RevisionControl), 승인 변경 반영(AcceptReject), 상태 관리(StatusManagement)
  - Global 멀티사이트(트랜잭션, 잠금·격리 조회, 모듈 ping)
- **② 진입점**:
  - .NET:
    - `Aveva.Core.Database`(공개 타입 168): `DbElement.GetElement`·`SetAttribute`, `DbElementType.IsAttributeValid`, `DbAttribute.GetDbAttribute`, `MDB.Claim`, `Project.OpenMDB`, `DbDouble.ConvertUnits`
    - `Aveva.Core.Database.Filters`(71) `TypeFilter.Match`, `Aveva.Core.Search`(15) `Search.Run`
    - `Aveva.Core.Database.Xml`(40) `DbDocument.GenerateXsdForMdb`·`ImportToDbs`, `Aveva.Core.Database.View`(82) `DbView.FilteredDataTable`
    - `Aveva.Core.RevisionControl`(27) `RevisionControlManager.GetRevisions`, `Aveva.Core.AcceptReject`(12) `ARXmlDataSet.ReplaceContentWithAcceptedChanges`
  - PML.NET 노출 타입: `Aveva.Core.DataManagement.PML.StatusManagement`, `Aveva.Core.Database.Xml.XmlIONet`, `Aveva.Core.Database.View.DbViewIONet`
  - Global: `GlobalCommands.dll`, `Aveva.Core.Global(.Implementation).dll`, `AVEVA.Global.AddIn.*`(`SystemDBHandler.GetExtractDatabases`). UI 키 `AVEVA.Global.CommandGlobal`은 PML `designGlobalFunctions.execute`를 거쳐 `glbModulesPing`·`glbQryLockIsol`·`glbTransactions` 폼으로 이어진다.
  - 커널 등록: GlobalAdmin 2, Dbutil 3, Make 4, Rescue 5. 등록만 확인됐고 EXE 연결은 미확정이다.
- **③ Tier**: DB·검색·XML·View는 1이다. Claim·Revision·Status·AcceptReject는 1→2다. Global은 2/4이며 서비스 전제조건은 [미확인]이다.
- **④ 근거**: 기능 레코드 183. 상세 API는 `e3d-core-db-clash` 스킬의 참고 문서에 있다.

## D02 · PML1 / PML2 / PML.NET 엔진

- **① 기능**: 다음을 지원한다.
  - PML1 매크로 해석과 `CALL*` synonym 디스패치
  - PML2 객체·함수·폼·명령(`.pmlobj`/`.pmlfnc`/`.pmlfrm`/`.pmlcmd`) 실행
  - PML.NET 브리지, `pml.index` 경로 색인, PML 단위 테스트(pmlunit)
- **② 진입점**:
  - .NET → PML 브리지는 `Aveva.Core.Utilities`의 `CommandLine.Command`다. `Command.CreateCommand(text)`로 만든 인스턴스에서 `Run()`과 `GetPMLVariableBoolean/Real/String(string)`을 호출한다.
  - PML.NET:
    - `PMLNet.dll`, `PMLNetUtilities.dll`
    - 타입에 직접 `[PMLNetCallable]`이 붙은 타입은 177개다(Track 01 68 + Track 02 92 + 게이트웨이 17).
    - 멤버에만 특성이 붙은 소유 타입은 29개, 특성이 붙은 멤버는 1,177개다.
  - PML 쪽 참조는 `IMPORT` 539건(65종), `USING NAMESPACE` 1,415건, `PMLNetCONTROL` 436건이다. 상위 IMPORT 대상은 `GridControl` 207, `pmlfileBrowser` 106, `PositionControl` 37이다.
  - 규모:
    - PML2는 소스 6,073, 객체 1,311, 전역 함수 2,840, 메서드 35,367, 명령 698, 폼 선언 1,209다.
    - PML1은 PMLUI 매크로 5,682, 폼 선언 1,430이다. 상위 별칭은 `CALLDCT` 4,498, `CALLIB` 1,921, `CALLDRG` 1,387이다.
  - `pmlscan.exe <directory>`는 `pml.index`를 쓴다(오류 문자열 `PMLSCAN: Requires a <directory> argument`). `PMLLIB/pml.index`는 7,886행이다.
  - pmlunit: `PMLUNITASSERT.fail`(`PMLLIB/pmlunit/objects/pmlunitassert.pmlobj` L345), `TESTASSERT.setup`
- **③ Tier**: 브리지는 1, `pmlscan`은 3이다.
- **④ 근거**: 기능 레코드 20.

## D03 · 응용 프레임워크와 셸

- **① 기능**: 다음을 제공한다.
  - Addin 호스팅, 리본·메뉴(UIC), Explorer·FlexibleExplorer, 도킹 창, 컨텍스트 메뉴, Wheel(Model/Draw)
  - Presentation 컨트롤(DataGrid, PdfControl, Wizard, PMLDBSearchCtrl, DimensionControl)
  - 단위 집합(UnitSets)
- **② 진입점**:
  - DLL: `Aveva.ApplicationFramework(.Implementation/.Presentation...)`, `Aveva.Core.Presentation*`, `Aveva.Core.Explorer.dll`, `ExplorerAddin.dll`, `Aveva.Core.FlexibleExplorer.*`
  - UIC 규모는 파일 57, 도구 2,881, 탭 61, 리본 그룹 349, 컨텍스트 메뉴 도구 112다. 도구는 ButtonTool 1,992, MenuTool 401, StateButtonTool 306이 많다.
  - 공통 명령 키: `AVEVA.Undo`, `AVEVA.Redo`, `AVEVA.SetCE`, `AVEVA.Delete`, `AVEVA.Rename`, `AVEVA.CreateElement`, `AVEVA.NewExplorer`, `AVEVA.CommandLine`, `AVEVA.DeveloperRibbon`
  - Wheel: `model.wheel.uic`(Button 35 / Menu 25), `draw.wheel.uic`
  - UnitSets: `UnitSets.dll`(공개 타입 47: `CompoundUnitsOverride`, `IUnitSetsDatabaseProvider`), `UnitSetsAddin.dll`, `UnitSets.xsd`
- **③ Tier**: 대부분 4(GUI 셸)다. UnitSets는 1/2다. Explorer 탐색은 Tier 1 `DbElement.FirstMember`·`Search.Run`으로 대체한다.
- **④ 근거**: 기능 레코드 3,602.

## D04 · 공유 서비스와 유틸리티

- **① 기능 · 등록 모듈**:

| 서비스 | 어셈블리 | 등록 모듈 |
|---|---|---|
| Find | `FindAddin.dll` | Design, Draw, Isodraft, Paragon, SMM, Spooler |
| MyData / History | `MyDataAddin.dll` / `HistoryAddin.dll` | Design, Draw, Isodraft, Paragon, SMM, Spooler |
| ReferenceList | `ReferenceListAddin.dll` | Design, Draw, Isodraft, SMM, Spooler |
| Links | `LinksAddin.dll` | Design, Draw, SMM |
| Attributes | `AttributesUtility.dll`, `AttributesControl.dll` | Monitor를 뺀 6개 |
| StatusController | `StatusControllerAddin.dll`, PML.NET `StatusManagement` | Design, Draw, Paragon, SMM, Spooler |
| ModelChanges / Comment | `ModelChangesAddin.dll` / `CommentAddin.dll` | Design |
| Reporting | `ReportingAddin.dll`, 템플릿 `PMLUI/reports` 34개(`centre_line.tmp`: PIPE·NAME·PSPEC·HBORE·CLLE) | Monitor를 뺀 6개 |
| DrawList | `DrawListAddin.dll`, `DrawListCommands.dll` | Design, Draw, Spooler |
| MCopy | `MCopyAddin.dll`, `MCopyTools.dll`, 네이티브 `mcopy.dll` | — |
| ExcelInterface | `Aveva.Core.ExcelInterface.dll` | SMM |
| DisplayTextRule | `Aveva.CoreExt.DisplayTextRuleEngine.dll`(`IRuleExecute`) | — |
| Message | `MessageAddin.dll` | SMM을 뺀 6개 |
| CatalogSearch / EditElements | `CatalogSearchAddin.dll` | SMM |
| Developer | `DeveloperAddin.dll`, `DeveloperTools.uic` | Design, Draw, Paragon |

- **② PML 진입점**:
  - `PMLLIB/common`: `!!attlibConstants`, `!!comDbSwitch`, `GPHPLANE.filled`/`.orientation`, `EDGPICKTYPE.stdElement`, `dbeWorldGet`, `dbRefUpdatable`
  - PMLUI `clib`(파일 396, 폼 90): `clib/query`, `clib/rep`, `clib/plot`, `clib/files`
- **③ Tier**: 2(서비스 Addin과 PML)다. DisplayTextRule과 데이터 조회는 1/2다.
- **④ 근거**: 기능 레코드 1,198.

## D05 · 모델 설계 코어

| 기능 | UI 명령 키 | PML | .NET / 기타 |
|---|---|---|---|
| Clasher | `AVEVA.DesignUtilities.CommandClashCheck`, `AVEVA.DesignGeneral.CommandAutoClasher`(→ `CALLCL`) | `AVACLASHER.end`, `avaclasherui` 폼, `PMLUI/des/clasher` 36개 | `Aveva.Core3D.Clasher` `Clasher.Check`·`CheckAll`·`ClashSet.Clashes`. Clash Manager `cmwizard.bat`·`mmscmd.bat` |
| CSG·기하 | — | `PMLUI/des/geom`, `PMLUI/clib/geocal` | `Aveva.Core3D.CSG` `CSGTreeBuilder.GetGeometry`, `Aveva.Core.Geometry` `Position.Distance`·`Line.Intersection` |
| 질량·무게중심·체적 | `AVEVA.DesignUtilities.CommandMassProperties`, `AVEVA.DesignGeneral.CommandDesignVolumeModelCreate`·`SubVolumeModelCreate` | — | — |
| 정합성 검사 | `AVEVA.DesignUtilities.CommandConsistencyCheck` | `PMLUI/des/query`(`ibranq`, `icompq`) | `PipeCheckAddin.dll` |
| 홀·관통부 | `AVEVA.DesignUtilities.CommandHoleManager`·`GeneralManagedHole`·`ManagedHoleReport`·`ModifyHole` | `HMHOLETYPEMANAGER.isSelected` | — |
| 템플릿 | `AVEVA.DesignTemplates.CommandTemplateSearch`·`QueryTemplateProperties` | `PMLUI/des/dtmp` 89개 | — |
| Viewer3D | `AVEVA.DesignView.CommandLookIsometric` | `PMLUI/des/graphics` | `Aveva.Core3D.Viewer3D.Addin.dll`, `Aveva.Core3D.Graphics` |
| DesignChecker / Assocs | — | `PMLLIB/designchecker`, `PMLLIB/assocs` | — |
| 설계 일반 | `AVEVA.DesignGeneral.CommandCreateSite`·`CreateZone`·`DesignCopyElement`·`DataReuse`·`CreateFromStdModelLibrary` | `PMLUI/des/gen` 553개 | `Aveva.Model.Design(.Implementation)`, `Aveva.Modelling`, `Aveva.Model.NameSeq` |

- **③ Tier**: 클래시와 기하는 1, 나머지 설계 워크플로는 2, 뷰포트 선택·스내핑은 4다.
- **④ 근거**: 기능 레코드 2,228.

## D06 · 설계 분야

하위 분야 합계는 파일 3,513, 명령 467, Tier 2 후보 1,206이다. 기능 레코드 6,434건으로 전 도메인 중 가장 많다.

| 분야 | ① 기능 | ② 대표 진입점 | ③ Tier |
|---|---|---|---|
| D06.1 배관 | 파이프·브랜치·컴포넌트 생성·수정·재연결, 보어·스펙 변경, 경사, 분할, 라우터, 표준 어셈블리, CSV 가져오기, 응력 인터페이스, 가공 기계, 관통부, 아이소 표시 | 키 `AVEVA.Pipework.CommandPipeCreate`·`CommandPipeComponentCreate`·`CommandPipeRouter`·`CommandPipeSplitting`·`CommandShowIsometric`. Addin `PIPE`(`CALLP`). PML `COMPONENTRECONNECT.reconnectEnds`, `PIPINGPROCESSDATA.specification`. .NET `Aveva.Model.Piping`, `PipeCheckAddin`, `PipingTablesAddin` | 2 (라우팅 상호작용 4) |
| D06.2 장비 | 표준·라이브러리 장비, 원점 수정, 노즐 생성·수정, 서브 요소, 전기 컴포넌트, DGN/STL Implant, DGN·DXF·MEI 내보내기, 장비 리포트 | 키 `AVEVA.Equipment.CommandCreateStandard`·`CommandNozzleCreate`·`CommandNozzleModify`·`CommandModifyOrigin`·`CommandExportDGN`. Addin `EQUI`(`CALLE`). PML `EQUASSBUILDER`, `EQUASSMEMBER.setReferencePlane` | 2 |
| D06.3 구조 | 그리드·프레임워크, 섹션 연결·해제, 조인트 자동 선택, 피팅·홀, 판넬, 벽·바닥, 계단·사다리·핸드레일, 브레이싱, 구조 가공 | 키 `AVEVA.Steelwork.CommandCreateStructure`·`CommandCreateFramework`·`CommandConnectSection`·`CommandAutomaticJointSelection`. Addin `STLWRK`(`CALLSTL`)·`PANEL`·`CIVIL`·ASL. PML `ASLOSTAIR.isModify`, `steelbracing.pmlfrm`. .NET `Aveva.Interaction.Structural` | 2 |
| D06.4 HVAC | 생성·수정·분할·병합·분기, 덕트 기본값, 그리드, 어셈블리, 스펙 생성기, HVAC 스풀, 표면적·중량·무게중심 | 키 `AVEVA.HVACDesigner.CommandcreateHvac`·`CommandsplitHvac`·`CommandHvacSpool`. Addin `HVACADV`(`CALLHV`). PML `HVACSPLITMANAGER.setPlane` | 2 (대부분 PML1) |
| D06.5 케이블 트레이 | 트레이 브랜치·컴포넌트 생성·연결·라우트 수정, 스펙 수정, 데이터 가져오기 | 키 `AVEVA.CableTray.CommandCableTrayCreate`·`CommandBranchCreate`·`CommandComponentsCreate`. Addin `CABL`(`CALLC`) | 2/4 (PML2 후보 0) |
| D06.6 케이블링 | 케이블·번들·케이블웨이·노드, 풀피트, 채움률 검사, 케이블 가져오기·내보내기 | 키 `AVEVA.CablingSystem.CommandCableCreate`·`CommandFillLevelCheck`·`CommandImportCables`. PML `CABLEALERT.cableAlert`, `CABLELOADER.getHeadings` | 2 |
| D06.7 서포트 | MDS 지지대 생성·정렬·그룹, 행거, 행거 XML, 템플릿 변환, 아이소 설정, 스풀링, MDS ABA 도면 | 키 `AVEVA.MDS.CommandAlignSupports`·`CommandIsometricSettings`·`CommandSpooling`, `AVEVA.Supports.CommandConvertSupports`. Addin `MDS`(`CALLMDS`). PML `MDSACTIVECONTROLDATA.collectBores`. .NET `Aveva.Supports.Implementation.*`, `Aveva.Supports.Presentation.*` | 2 |
| D06.x Terrain | 지형 월드·정의·모델·서피스, 등고선 | 키 `AVEVA.Terrain.CommandTerrainWorldCreate`·`SurfaceCreate`. PML `TERRAINDEFINITION.createTerrainDefinition` | 2 |
| D06.x Mining | 컨베이어·풀리 지지대·프레임 구조·액세서리 | 키 `AVEVA.Mining.CommandConveyorCreate`. PML `MMMCONVEYOR.imperialUnitsDefaults` | 2 |
| D06.x Pipe Fabrication | 배관 가공 모델링, 스풀 도면 삽입, 굽힘 기계 NC | `PipeFabricationAddin.dll`(Design·Spooler), PML `!!pfRotatePosition`, 키 `AVEVA.Pipework.CommandFabMachineMgr` | 2 |
| D06.x Accommodation·Assembly | 거주구 천장 지지대, 어셈블리 | `accceilingsupports.pmlfrm` → `PROFILESELECTION.profileData`, `PMLLIB/assembly` | 2 |

UIC는 `AVEVA.Design.piping/steelwork/hvac/cabling/supports/terrain/mining.uic`이다. Steel Fabricator(커널 105)의 `fab.exe`는 설치본에 없다. 이 기능은 Design 세션의 PML(`!!appfabmain`)로만 접근한다.

## D07 · Draw / Draft · ADP · ABA · CIE · Exporter

- **① 기능**: 도면·시트·뷰 생성과 업데이트, 치수, 라벨·태깅, 심볼, 2D 드래프팅을 제공한다. 라이브러리(시트·심볼·라벨·스타일·Drawlist·Isodraft 심볼)를 관리한다. ADP, ABA, AutoDRAFT, CIE 2D 편집, Whitespace 배치, 인쇄·플롯과 SVG/TIFF/HPGL 내보내기를 지원한다.
- **② 진입점**:
  - 호스트는 `draw.exe`(Draw 40)와 `dra.exe`(Draft 79)다.
  - `draw.uic`에는 탭 14, Instance 540이 있다. Draw·CIE 고유 명령 키는 390개다(`AVEVA.Draw.*` 278 + `AVEVA.CIE.*` 112). 이 중 .NET 등록이 386개, PML 정의가 4개다. PML 정의 키는 `AVEVA.CIE.CommandCopyMoveRotateContextPML`, `AVEVA.Draw.CommandPipeSpoolAdmin`, `AVEVA.Draw.CommandQuickGridPlaneView`, `AVEVA.Draw.Commandmdsdrafting`이다.
  - 기타 키: `AVEVA.Draw.CommandExport`, `CommandPrint_Plot`, `CommandIsoSearch`, CIE 뷰 `AVEVA.CIE.CommandViewIsoNE/NW/SE/SW`
  - ADP: `PMLUI/DRA/ADDINS/adpcore`(`CALLADPC`), `adpgdp`(`fbatupdt`), 진입점 `iadpregi`, synonym `CALLADPG/ADPS/ADPT`
  - ABA: `PMLLIB/aba` `ABATASK.getparam`/`deleteparam`, `abaarea.pmlfrm`, `asso_products/aba` `.datal` 24개
  - Library Manager: `LIBMGEN`·`LIBMSHE`·`LIBMSYM`·`LIBMISO`·`LIBMLAB`·`LIBMSTY`·`LIBMREP`·`LIBMDRL`·`LIBMTAG`, `DWGTMPLADM`
  - PML2 진입점은 `DRAVIEWLIMITS.getViewLimitsArray`와 `!!draftForms`다. `DRA/gen`의 `XGDPDRWG`는 CREATE/MODIFY 메뉴 진입점이며 SHOW 경로가 있다.
  - `DrawingExporterAPI.dll`은 공개 CLR 타입이 0개다. PE export 75개에 `SvgExporterAPI`·`TiffExporterAPI`·`HpglExporterAPI`가 있다. 장치 없이 생성 가능한지는 [미확인]이다.
  - AutoDRAFT: `AutoDraftACAD/adraftde.bat`(`-status`, `-new`, `-update`, `-open`, `-trfile`). 외부 AutoCAD가 필요하다.
  - 플롯: `plotcadc.bat`(plotfile format printer → hpgl/ps)
- **③ Tier**: 도면 생성·업데이트·출력, ADP·ABA는 2다. CIE 2D 편집·라벨·Whitespace 배치는 4다. Exporter는 2다(장치 요구 [미확인]).
- **④ 근거**: 기능 레코드 2,562.

## D08 · Isodraft

- **① 기능**: System/Trim 아이소메트릭 생성, 배치 아이소, 옵션(관리·주석·치수), DETAIL 출력, Du Pont 표준 스케치, 아이소 심볼 라이브러리, VPRM 옵션, Isometric ADP를 지원한다.
- **② 진입점**:
  - 호스트는 `iss.exe`(Isodraft 33)다. `Isd.exe`(Isodraw 35)는 네이티브 GUI이며 "Isometric Return File" 문자열이 있다. `isba.exe`는 Isodraft가 아니라 Bocad 제품 유틸리티다.
  - PML1 `PMLUI/iso`는 파일 330개, 폼 53개다.
    - `gen/fsysiso`: System/Trim Isometric(`CALLIG FSYSISO`)
    - `opt`: 197개(`fadmin`, `fanno`, `ucomt`), 치수 옵션 `opt/fdime`
    - `gen/xbatchiso`: `.plt` 존재 확인, `DETAIL` 명령에 `PIPE` 전달
    - `caps/batiso`: Du Pont 배치
  - PML2 `ISODATA.clear`, `ISOBRCO.addBrco`, `isoInitialise`, `!!vprmOptions`(조건부 로드). Synonym `CALLIA`·`CALLIG`·`CALLIO`(913)·`CALLCAPS`
  - Draw 연계 키 `AVEVA.Draw.CommandCreateIsoDraftSymbLib`·`ExportIsodraftSymbLib`·`IsoAdpVisibility`, `AVEVA.Pipework.CommandShowIsometric`, `AVEVA.MDS.CommandIsometricSettings`
- **③ Tier**: 2(+3?). 무인 배치 워크플로는 [미확인]이다.
- **④ 근거**: 기능 레코드 634.

## D09 · Spooler

- **① 기능**: 배관 스풀 정의·탐색·생성, 스풀 도면, 선적 체적, 조회·설정 유틸리티, AVEVA NET 스풀 내보내기를 지원한다.
- **② 진입점**:
  - 기동은 `des.exe -module=83 -modulename=Spooler`다.
  - PML1 `PMLUI/spl/gen/fsystem`이 메인 폼 `!!spooler`와 callback `!!splMainBarInit`을 정의한다. `admin/binload`, `admin/edefaults`, `gen/rebuilddbar`도 있다.
  - PML2는 `!!splCreateAction`, `!!splNavigate`, `SPLBENDN.ce`다(`PMLLIB/spooler` 80개 파일).
  - Addin은 `SpoolerAddins.xml`(12개)에 선언된다. `PipeFabricationAddin`, `DrawListAddin`이 포함된다.
  - 연계 키 `AVEVA.Draw.CommandPipeSpoolAdmin`, `AVEVA.HVACDesigner.CommandHvacSpool`, `AVEVA.MDS.CommandSpooling`
- **③ Tier**: 2. 메인 폼 callback은 UI 경로이므로 무인 실행 대상이 아니다.
- **④ 근거**: 기능 레코드 104.

## D10 · Paragon · 카탈로그·스펙 · Propcon · Specon

- **① 기능**: 카탈로그·카테고리·파트 월드·파트 패밀리·데이터셋을 다룬다. 파이프·노즐·프로파일 스펙과 스펙 월드, 볼트 테이블, COCO 테이블, 섹션·강재 카테고리, 심볼 셋, 텍스트, 표면 처리, GMSS, 표현 규칙, 조인트 스펙 가져오기, MDS 기본값, PRM 게이트웨이, 물성(Propcon)을 지원한다.
- **② 진입점**:
  - 기동: `des.exe -module=81 -modulename=Paragon`, `cata.exe`(81, `module == 27` 분기), `spc.exe`(Specon 17)
  - UIC `Paragon.uic`(탭 3), `AVEVA.catalogue.applications.uic`(탭 9)
  - 키: `AVEVA.Catalogue.CommandCreateCatalogue`·`CommandCreatePipeSpec`·`CommandModifyPipeSpec`·`CommandCreateNozzleSpec`·`CommandCreateProfileSpec`·`CommandConvertSpec`·`CommandCreateBoltTable`·`CommandCreateCocoTable`·`CommandJointSpecImport`·`CommandDefineProperties` 등
  - PMLUI `cat`(파일 295, 폼 62): `cat/specs/init`, `cat/gen`(`eprims`, GMSS `egmelem`), `cat/pipe`, `cat/stl`, `cat/text`
  - PML2 `STCHOOSEDATA.getSelTabs`, `APPCATACCO.modifyForm`, `APPCATELEC.modifyForm`
  - Propcon은 `des.exe -module=27`로 기동한다. `PMLUI/des/data/mloadprop`이 Properties DB에 밀도 표를 적재한다.
- **③ Tier**: 2(module 81·27 디스패치 + 카탈로그 PML).
- **④ 근거**: 기능 레코드 800.

## D11 · Monitor · Admin · Lexicon

- **① 기능**: 프로젝트·MDB 선택, DB 목록, 모듈 전환, 표준 DB 설치(ADMIN 전환), 엔지니어링 DB 관리, 사용자 기본값, Lexicon UDA·UDET 정의를 다룬다.
- **② 진입점**:
  - `mon.exe`(0)는 런처의 기본·대체 모듈이다.
  - PML1 `PMLUI/mon`은 파일 28개, 폼 9개다. `admin/start`가 `!!MonitorStart()`를 호출한다. `monit/fmdbs`는 MDB 선택, `monit/minstall`은 독립 `ADMIN` 명령이다.
  - PML2: `!!adminForms`, `ADMENGINEERINGDATABASES.getBaseName`, `MONUSERDFLTS.monUserDflts`
  - 키: `AVEVA.DesignGeneral.CommandCheckAdmin`(→ `chkAdmin` 폼)
  - Admin(1)의 `adm.exe`와 Lexicon(68)의 `lex.exe`는 설치본에 없다. 런처는 검색이 실패하면 `mon.exe`로 대체한다.
  - Lexicon 근거 데이터: `PMLUI/DRA/data/dictionary.dat`(`UWRL`·`UGRO`·`UDA`), `data/MDS-CPL-UDA.pmlmac`(NEW UDA)
- **③ Tier**: 2/X. Admin·Lexicon 독립 호스트는 [미확인]이다. 모듈 전환은 무인 세션의 프로세스 모델과 충돌하므로 자동화 대상이 아니다.
- **④ 근거**: 기능 레코드 330.

## D12 · SMM · Integrator · Diagrams · ConnMap · SVGCompare · InstrumentationImport

- **① 기능**: 계통도 모델 관리, 계통도와 3D의 통합(Integrator), 연결 맵, SVG 도면 비교, 계장 데이터 가져오기, Excel 인터페이스, 다이어그램 뷰어(PDF 저장), Visio 도구를 지원한다.
- **② 진입점**:
  - `smm.exe`(97)에서 `PMLUI/smm/admin/macload` → `!!appsmmmain`으로 진입한다. Diagrams(98)의 `diagrams.exe`는 설치본에 없다.
  - SMM Addin은 16개, UIC는 13개다(`CoreSchematicMenu.uic`, `Smm{File,Edit,View,Tools,Window,Help}Menu.uic`, `ConnMap.uic`, `SMMSVGCompare.uic` 등).
  - DLL: `Aveva.Pdms.SchematicModelManager.{Addin,Command,Common,Pml,UI,Xml}.dll`
  - Integrator: `IntegratorAddin.dll`, `Integrator.uic`(Instance 119). `integratorInit`은 미해석이다.
  - InstrumentationImport는 Design·Paragon·SMM에 등록돼 있다.
- **③ Tier**: 2/4. PML2 후보는 0이다.
- **④ 근거**: 기능 레코드 713.

## D13 · 레이저 · 점군

- **① 기능**: 포인트 클라우드 관리·뷰어(LFM), 레이저 모델 인터페이스, 버블·하이퍼버블·밀도·표시 옵션, 회전 중심, 맞춤, 점군 기반 파이프 생성·측정, 레이저 볼륨, 점군 클래시 하이라이트를 지원한다.
- **② 진입점**:
  - `laser/LFM.exe`는 **x64** GUI(Point Cloud Manager)이며 별도 프로세스로 실행된다.
  - Addin `AVEVA.LaserCommand`, `AVEVA.LaserVolumeAddin`은 Design·Draw에 등록돼 있다. UIC는 `AVEVA.laser.Buttons.uic`, `AVEVA.laser.Controls.uic`다.
  - 키: `AVEVA.Laser.BubbleCommand`·`FitCommand`·`PipeCommand`·`PipeMeasure`·`PointDensity` 등
  - lfmpmllib: `ZFlaserModelExec.ZFLaserModelExec`, `ZFScanSite.initZFScanSite`
  - 환경은 `evarslfm.bat`(`zfpath`, `PMLLIB`·`PDMSUI`에 LFM 경로 추가)이 설정한다.
- **③ Tier**: LFM은 3/4, Addin은 4다. 무인 계약은 [미확인]이다.
- **④ 근거**: 기능 레코드 224.

## D14 · 상호운용 · 내보내기 · 변환기

| 기능군 | 진입점 | Tier |
|---|---|---|
| IFC | `Aveva.IFC.Mapper.dll` `IFCMapper.EditMapping`, `Aveva.IFC.ExplorerAddin.dll`. PML `IFCEXPORTEROBJ.getTolerance`, `ifcExportForm`·`ifcImportForm`. `AVEVA.IFC.ReaderUI`는 선언만 있고 정의가 0건이다 | 2 |
| SDNF | `pdms2sdnf.exe`/`sdnf2pdms.exe`(CUI, 매개변수 파일 1개), `SDNF_env.bat`. 키 `AVEVA.Interface.CommandSDNFExport`/`Import` | 3 |
| Bocad | `Aveva2Bocad.exe`/`Bocad2Aveva.exe`(CUI, 매개변수 파일 1개. 출력에 `NEW FRMW`·`SBFR`·`GENSEC` 명령). 출력 확장자 [미확인] | 3 |
| DGN·DWG | `dgn8core.dll`, `AVEVA.NET.DWGReaderVNET.dll`, `common\Teigha.NET_4.0.1`. 키 `AVEVA.Equipment.CommandExportDGN`·`ExportDXF`·`ExportMEI` | 2 |
| ImPLANT | `ImPLANT-I.exe`(`-f`/`-c <macro>`), `ImPLANT-I2.exe`(`-i -o -m -summary -unicode -h`), `ImPLANT-STL.exe`(`<stl> [-b] [-o] [-r] [-unicode] [-batch]`) | 3 (UI는 4) |
| Review·RVM | `Core3DExport.dll` `ExportInterface`(직접 UI 참조), `PMLUI/intf/review`(`eexpmain`, `mexprep`), `PMLLIB/reviewinterface` | 2 |
| AVEVA NET | `AvevaNetExportConfigAddin`, 키 `AVEVA.DesignGeneral.AVEVANetGateway` → `vnetExport`, `PMLLIB/vnet`, Spooler `appVNETSPL` | 2/3 |
| Gateways | E3D gateway DLL 12개, `AVEVA.GatewayFrameWork.dll`, `AVEVA.NET.DrawGateway.dll`. 키 `AVEVA.Pipework.CommandPRMGateway` | 2/4 |
| CompareUpdate·DabaconImport | `DatabaseUpdater.UpdateDatabse`(원문 철자), `DabaconIntegration` | 2 |
| ERM·Datasheets·DesignInContext | 외부 서비스 의존. `PMLEXCHANGE`, `PMLDatasheet` | 4/X |
| PSI 응력 | `asso_products/psi`의 `psi2cii`/`cii2psi`. 출처 미확정 | 3 (제외 권장) |
| AVMap | `AVMapConverter.exe`(WinForms, `ProcessArgs list[0..5]`) | 3/4 |
| 기타 내보내기 | `AVEVA.DesignGeneral.CommandDesignExport`(`CALLXR`) | 2 |

Connect SDK의 자격 증명·데몬 구성요소는 인증 경계이므로 다루지 않는다(Tier X). 기능 레코드는 967건이다.

## D15 · 독립 · 배치 유틸리티

| 도구 | 역할 · 계약 | Tier |
|---|---|---|
| `pmlscan.exe` | `<directory>` → `pml.index` | 3 |
| `Transc.exe` | `enc-in file-in enc-out file-out [options]`, `enc-in file-in enc-out -s`(제자리), `-?/-h/-l` | 3 |
| `dop.exe` (+`dop.bat`) | DICE(DB 무결성), 모듈 37. 배치가 `message.dat`를 검사한 뒤 pause한다 | 3 (조건부) |
| `plotcadc.bat` | `plotfile format printer [modifiers]` → hpgl/ps | 3 |
| `cmwizard.bat` / `mmscmd.bat` | Clash Manager 마법사 / 배치 예제(→ log) | 4 / 3 |
| `bpm.bat` | Background Process Manager 런처 | 3 |
| `evars.bat`, `set_aveva_design.bat`, `set_project_evars.bat`, `aveva_design_findexe.bat` | 환경 초기화, 프로젝트 env BAT 생성, 모듈 EXE 탐색 | 3 |
| `PDMSConsole.exe` / `PDMSWait.exe` / `Launcher.exe` | 콘솔·로그 제어, 대기, 프로세스 기동 도우미(`PDMS_CONSOLE_*`, `PDMS_LAUNCHER_*`) | [미확인] |
| `Core3DVars.exe` | 프로세스 환경 → 임시 `Core3DVars.bin` | [미확인] |
| `DimensionControlDesigner.exe`, `ResourceEditor.exe` | GUI 도구 | 4 |

기능 레코드는 49건이다. 대화형 pause가 있는 BAT(`launch.bat`, `catalogue.bat`, `dop.bat`, `set_project_evars.bat`)는 무인 실행에서 직접 호출하지 않는다. 대신 BAT가 조립하는 인자를 재현한다([자동화 Tier](automation-tiers.md#tier-3-실행-파일과-배치)).
