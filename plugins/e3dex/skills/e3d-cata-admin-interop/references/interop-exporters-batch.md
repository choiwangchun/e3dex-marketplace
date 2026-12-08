# Interop · Exporter · 독립 배치 유틸리티

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다. 변환기 실행은 E3D 세션 0회 상태의 정적 계약이다. 처음 실행할 때는 작은 입력으로 계약을 확인한다.

## 1. 공통 실행 계약 (Tier 3)

- 실행: 셸을 거치지 않고 EXE를 직접 실행한다. **stdin은 비우고(NUL)**, stdout·stderr를 캡처하며, 창을 만들지 않는다. 하위 프로세스 트리를 함께 정리한다.
- 환경: 기본 E3D 환경 변수에 작업별 프로필(SDNF, Bocad, LFM)을 더한다.
- **pause 회피 규칙**: `catalogue.bat`, `launch.bat`, `execute_plant_lfm.bat`, `dop.bat`, `set_project_evars.bat`은 "적어도 한 경로에 대화형 pause"가 있다고 판정됐다. **이 BAT는 직접 실행하지 않는다.** BAT가 조립하는 인자를 재현해 EXE를 직접 호출한다.
- 성공 판정: 종료 코드의 의미는 [미확인]이다. (a) 종료 코드, (b) 지정 출력 파일의 존재·크기·수정 시각, (c) 로그의 오류 패턴을 **모두** 검사한다.
- 시간 제한: 기한을 넘기면 프로세스 트리를 종료하고 시간 초과로 보고한다.
- GUI 서브시스템 EXE(`ImPLANT-I2`, `dop`, `AVMapConverter`)는 창이 생길 수 있다. 창이 남으면 무인 실패로 보고하고 사용자 조작이 필요하다고 명시한다.

## 2. 정적 명령행 계약이 확인된 EXE

| EXE (PE/Subsystem) | 계약 [관측] | 입력 → 출력 | 판정 |
|---|---|---|---|
| `pdms2sdnf.exe` (x86 CUI) | 매개변수 파일 1개. 인자 수가 틀리면 `Wrong number of arguments (1 expected)` | 매개변수 파일·PDMS 구조 데이터 → SDNF·로그 | static CLI. 환경 `SDNF_env.bat` |
| `sdnf2pdms.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·SDNF → PDMS 데이터·로그 | static CLI. 환경 `SDNF_env.bat` |
| `Aveva2Bocad.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·PDMS 입력 → Bocad 교환 데이터·로그 | static CLI. **출력 확장자 [미확인]** |
| `Bocad2Aveva.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·구조 교환 파일 → E3D 생성 명령(`NEW FRMW`·`SBFR`·`GENSEC`)·로그 | static CLI. 생성 명령은 승인 후 적용 |
| `ImPLANT-I.exe` (x86 CUI) | `-f <macro filename>`, `-c <macro filename>` ("Import-DGN (Basic) Command Line") | 명령 매크로·DGN → PDMS/REVIEW 출력 | static CLI |
| `ImPLANT-I2.exe` (x86 **GUI**) | `-i [path] -o [path] -m [path] -summary -unicode -h` | DGN → E3D 매크로·메시지 로그 | static CLI. GUI 서브시스템이므로 창 관측 필요 |
| `ImPLANT-STL.exe` (x86 CUI) | `<stl_filename> [-b] [-o <output_filename>] [-r <report_filename>] [-unicode] [-batch] [-?]` | ASCII·바이너리 STL → Design 매크로·보고서 | static CLI. 무인 실행은 `-batch` |
| `pmlscan.exe` (x86 CUI) | `<directory>`. 인자가 없으면 `PMLSCAN: Requires a <directory> argument` | PML 디렉터리 → `pml.index` | static CLI |
| `Transc.exe` (x86 CUI) | `enc-in file-in enc-out file-out [options]` / `enc-in file-in enc-out -s`(제자리) / `-?`·`-h`·`-l` | 텍스트 파일 인코딩·코드페이지 변환. BOM 정책 포함 | static CLI. 제자리 변환 전 원본 백업 |
| `dop.exe` (x86 GUI) | `DopOptions`. `dop.bat`은 `message.dat`을 검사한 뒤 인자 없이 실행하고 pause한다 | DICE(DB 무결성) Outside PDMS, 모듈 37. `Main` → `StartCoreModule` | **conditional**. BAT 대신 EXE 직접 실행, `message.dat` 사전 조건 확인 |
| `AVMapConverter.exe` (x86 GUI) | `ProcessArgs list[0..5]` → `SrcPathName`, `TgtPathName`, `SrcApplication`, `TgtApplication`, `TgtDataPathName`, `DebugFilter`. `Main`이 `Application.Run` 호출 | 구조 단면 매핑 파일 → 대상 매핑·결과 파일 | **experimental**. 창 생성 여부 [미확인] |
| `IFilterAPI.exe` / `IfilterLibrary.exe` (CUI) | 인자 [미확인] | 문서 → 텍스트(AVEVA NET Document Indexing Gateway) | unknown |

| BAT | 계약 | 처리 |
|---|---|---|
| `plotcadc.bat` | `plotfile format printer [modifiers]`, `PLOTCADC`. 예시 형식 hpgl/ps | 직접 호출 가능(pause 없음). 프린터 드라이버 필요 |
| `SDNF_env.bat` | `SDNFWORK`, `SDNFUSER`, `SDNFEXE`, `SDNFMAIN`, `SDNFDATA`, `SDNFBLOCKMAPS` 설정 | SDNF 실행 전 환경 캡처용 |
| `evarslfm.bat` | `zfpath`, `PMLLIB`·`PDMSUI` 확장 | LFM 환경 캡처용 |
| `mmscmd.bat` / `cmwizard.bat` | Clash Manager 배치 예제(→ 로그) / 마법사 | experimental / Tier 4 |
| `bpm.bat` | Background Process Manager 런처 | 조사 대상 |

## 3. 기능군별 진입점

| 기능군 | 진입점 | Tier |
|---|---|---|
| **IFC** | PML2 `IFCEXPORTEROBJ`·`IFCIMPORTEROBJ`(`PMLLIB/IFC/objects`, `getTolerance()` L892/L1048). .NET `Aveva.IFC.Mapper.dll` `IFCMapper.EditMapping`, `IFCMapperValidator`. `Aveva.IFC.ExplorerAddin.dll`. 키 `Aveva.ShowIfcPMLExportFormCommand`/`ImportFormCommand` → `ifcExportForm`·`ifcImportForm`(`IFCREFDATUMMGR`) | 2(+1). `AVEVA.IFC.ReaderUI`는 선언만 있고 정의가 없어 import 경로 일부가 [미확인] |
| **SDNF** | `pdms2sdnf`/`sdnf2pdms`. 키 `AVEVA.Interface.CommandSDNFExport`/`Import` → `sdnfImpExp`, `!!sdnfConvertRele`. 매개변수 파일 스키마는 `PMLLIB/sdnf`에서 확인 | 3 |
| **Bocad** | `Aveva2Bocad`/`Bocad2Aveva`, `BocadAccessor.dll`(export 242). 키 `AVEVA.Bocad.Export`/`Import` → `bocShowExportCmd`/`bocShowImportCmd`, `!!bocConvertRele`. `PMLLIB/bocad` 함수 `bocdoexport`·`bocdoimport`(published PML이라 본문 일부 복원 불가). `BOCDATA` | 3(+2) |
| **DGN / DWG** | 가져오기는 ImPLANT. 내보내기는 `dgn8core.dll`(export 176), `AVEVA.NET.DWGReaderVNET.dll`, Teigha.NET 4.0.1 probing. 키 `AVEVA.Equipment.CommandExportDGN`·`ExportDXF`·`ExportMEI`, `CommandEquipmentDGNImplant`/`STLImplant` | 2 / 3 |
| **STL** | `ImPLANT-STL.exe ... -batch` → 생성 매크로를 세션에서 적용 | 3 → 2 |
| **Review / RVM** | `PMLUI/intf/review/mexprep`(Review export, 폼 11), `PMLLIB/reviewinterface`. `Core3DExport.dll` `ExportInterface`는 직접 UI 참조가 있어 무인 경로에서 제외 | 2 |
| **AVEVA NET** | `PMLLIB/vnet`, 키 `AVEVA.DesignGeneral.AVEVANetGateway` → `vnetExport`. `AvevaNetExportConfigAddin`(Monitor 제외 6개 모듈), `AVEVA.NET.DrawGateway.dll`(`DrawGateway`, `FrameWorkGateway`). Spooler `appVNETSPL`. 문서 색인 `IFilterAPI.exe` | 2/3 |
| **AVMap** | `AVMapConverter.exe` | 3/4, experimental |
| **Gateways** | E3D gateway DLL 12개, `AVEVA.GatewayFrameWork.dll`. 키 `AVEVA.Pipework.CommandPRMGateway`, `AVEVA.Catalogue.CommandPRMGateway`. `[PMLNetCallable]` 게이트웨이 17개 | 2/4 |
| **ERM** | `AVEVA.ERMIntegration.DataExchange.dll` **`PMLEXCHANGE`**(공개 타입 30), `CommonUtility.ReadSettings`, `PMLLIB/ermintegration`. Design·Paragon Addin | 4/X. 외부 ERM 서비스 [미확인] |
| **Datasheets** | `AVEVA.Datasheets.Addin.dll` `PMLDatasheet`(57), `DatasheetInstanceProvider.SaveDatasheetInstance` | 4/X |
| **DabaconImport / CompareUpdate** | `Aveva.coreext.DabaconImport.dll`(`DabaconIntegration`, `DabaconIntegrationData`), `Aveva.CoreExt.CompareUpdateDatabaseUpdater` `DatabaseUpdater.UpdateDatabse`, `CompareUpdateConfiguration.xml` | 2. DB 쓰기이므로 승인 필요 |
| 기타 내보내기 | `AVEVA.DesignGeneral.CommandDesignExport`(`CALLXR`, `cdxattdump`, `CDXDRVSEL`) | 2 |
| 제외 | `Aveva.Connect.Sdk.*` 실행 파일, DesignInContext·DAConnector(외부 서비스), PSI 응력 인터페이스(출처 미확정) | X |

## 4. 작업 절차 예

**SDNF 내보내기**
1. 대상 구조 영역과 출력 위치를 정한다.
2. `SDNF_env.bat`이 설정하는 변수를 캡처해 환경을 구성한다. BAT를 대화형으로 띄우지 않는다.
3. 매개변수 파일을 만든다. 스키마는 `PMLLIB/sdnf`의 생성 로직을 따르고, 임의 키를 만들지 않는다.
4. `pdms2sdnf.exe <param-file>`을 실행한다.
5. §1의 세 가지 판정을 모두 확인하고 출력 SDNF와 로그 경로를 보고한다.

**DGN/STL 가져오기**
1. `ImPLANT-I2.exe -i <dgn> -o <out> -m <macro> -summary` 또는 `ImPLANT-STL.exe <stl> -o <macro> -r <report> -batch`를 실행한다.
2. 생성 매크로의 요소 수·종류·위치 범위를 요약해 보고한다.
3. 사용자 승인 후 세션에서 매크로를 적용하고, 생성된 요소를 다시 읽어 확인한다.

**PML 인덱스 재생성**: `pmlscan.exe <directory>` → 해당 디렉터리의 `pml.index` 갱신 시각과 크기를 확인한다.

**인코딩 변환**: `Transc.exe -l`로 지원 인코딩을 확인한다. 별도 출력 파일로 변환한 뒤 내용을 비교하고, 제자리 변환(`-s`)은 사용자가 요청했을 때만 쓴다.

**DICE**: `message.dat` 사전 조건을 확인한 뒤 `dop.exe`를 직접 실행한다. GUI 서브시스템이므로 창이 남으면 무인 실패로 보고한다.

## 5. 110개 데이터·교환 형식 요약

설치본에서 관측된 접미사 그룹은 무확장을 포함해 110개다. CLI 입출력 관점의 분류는 다음과 같다.

| 분류 | 접미사 | 생산·소비 주체 |
|---|---|---|
| PML 소스 | `.pmlfnc` `.pmlobj` `.pmlfrm` `.pmlcmd` `.pmlmac` `.mac`, 무확장 PML1 | PMLLIB / PMLUI |
| PML 데이터·색인 | `.pmldat` `.datal` `.index` `.dat` | MDS SECTION, ABA 태그 규칙, `pmlscan` |
| 구성 | `.uic` `.xml` `.xsd` `.xsl` `.config` `.cfg` `.ini` `.init` `.json` `.manifest` | Addin·Customization, DB XML 스키마, 게이트웨이 설정 |
| DB 교환 | `.xml` `.xsd` | `DbDocument.GenerateXsdForMdb`, `ImportToDbs`, `XmlDbViewDataSet` |
| 구조 교환 | `.sdnf` `.std` | `pdms2sdnf` / `sdnf2pdms`, `PMLLIB/sdnf` |
| Bocad | 확장자 [미확인], `.xml` | `Aveva2Bocad` / `Bocad2Aveva`, `PMLLIB/bocad` |
| CAD 2D | `.dwg` `.dxf` `.shp` `.shx` `.lsp` | AutoDraft DXF 전달·DWG, Teigha.NET |
| CAD 3D | `.dgn` `.stl` `.stp` `.igs` `.rvm` `.rvt` `.ifc` | ImPLANT, RVM 쓰기, `Aveva.IFC.Mapper` |
| 도면 출력 | `.svg` `.tif` `.tiff` `.hpgl` `.pdf` `.plt` | `DrawingExporterAPI`, DiagramViewer PDF |
| 아이소 | `.idf` `.plt` `.isl` | Isodraft |
| 지지대 | `.port` `.sbm` `.sbx` `.sbd` | MDS/Supports 데이터. 의미 [미확인] |
| 응력 | `.cii` `.out` `.psi` `.pso` 등 | PSI 인터페이스. 출처 미확정으로 **제외**, 인벤토리만 |
| 리포트 | `.csv` `.txt` `.rep` `.xls` `.xlsx` `.html` `.mto` `.log` `.err` | Reporting, ExcelInterface |
| 레이저 | `.lfd` `.xyz` | LFM |
| 카탈로그 | `.spec` `.catchange` `.ben` `.comb` | Paragon / Specon |
| Clash 저장 | `.expsav` `.impsav` `.hit` `.disp` | 저장·표시 상태 [미확인] |
| 바이너리·런타임 | `.bin` `.dll` `.exe` `.bat` `.resources` `.glsl` `.asm` 등 | 배포 자산. 입출력 대상 아님 |

## 6. 기타 독립 유틸리티 (계약 미확인)

| 도구 | 역할 | 처리 |
|---|---|---|
| `PDMSConsole.exe` | 콘솔 입출력·창·로그 제어 도우미(`PDMS_CONSOLE_*`, `PDMS_GRAPHICS`/`PDMS_NOGRAPHICS`) | 독립 배치 호스트 여부 [미확인] |
| `PDMSWait.exe` | `PDMS_CONSOLE_IDENTIFIER` 공유 대기 도우미 | 내부용 |
| `Launcher.exe` | `PDMS_LAUNCHER_COMMAND`/`FILE`/`STDOUT` 프로세스 기동 도우미 | 내부용 |
| `Core3DVars.exe` | 프로세스 환경 변수를 임시 폴더의 `Core3DVars.bin`으로 직렬화 | 진단용 |
| `DimensionControlDesigner.exe`, `ResourceEditor.exe` | GUI 도구 | Tier 4 |
| `isba.exe` | AVEVA Bocad-3D 소속 유틸리티 | 기능·인자 [미확인]. Isodraft와 무관 |
| `unins000.exe` | 설치 제거 | 사용하지 않음 |
