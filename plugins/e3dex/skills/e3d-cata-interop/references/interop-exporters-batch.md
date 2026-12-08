# Interop · Exporter · 로컬 변환 유틸리티 (D14 · D15)

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다. 변환기 실행은 E3D 세션 0회 상태의 정적 계약이다. 처음 실행할 때는 작은 입력으로 계약을 확인한다.

> **Admin·설치 폴더 비간섭**: DB 무결성 도구(DICE), 공유 `PMLLIB` 인덱스 갱신, E3D 설치 디렉터리 파일 변경은 Admin 영역이므로 이 스킬에서 실행하지 않는다.

## 1. 공통 실행 계약 (Tier 3)

- 실행: 셸을 거치지 않고 EXE를 직접 실행한다. **stdin은 비우고(NUL)**, stdout·stderr를 캡처하며, 창을 만들지 않는다. 하위 프로세스 트리를 함께 정리한다.
- 환경: 기본 E3D 환경 변수에 작업별 프로필(SDNF, Bocad, LFM)을 더한다.
- **pause 회피 규칙**: `catalogue.bat`, `launch.bat`, `execute_plant_lfm.bat`, `set_project_evars.bat`은 대화형 pause 경로가 있다. **이 BAT는 직접 실행하지 않는다.** 필요한 환경 변수와 인자만 재현해 EXE를 직접 호출한다.
- 성공 판정: 종료 코드의 의미는 [미확인]이다. (a) 종료 코드, (b) 지정 출력 파일의 존재·크기·수정 시각, (c) 로그의 오류 패턴을 **모두** 검사한다.
- 시간 제한: 기한을 넘기면 프로세스 트리를 종료하고 시간 초과로 보고한다.
- GUI 서브시스템 EXE(`ImPLANT-I2`, `AVMapConverter`)는 창이 생길 수 있다. 창이 남으면 무인 실패로 보고하고 사용자 조작이 필요하다고 명시한다.

## 2. 정적 명령행 계약이 확인된 설계자용 교환·변환 EXE

| EXE (PE/Subsystem) | 계약 [관측] | 입력 → 출력 | 판정 |
|---|---|---|---|
| `pdms2sdnf.exe` (x86 CUI) | 매개변수 파일 1개. 인자 수가 틀리면 `Wrong number of arguments (1 expected)` | 매개변수 파일·PDMS 구조 데이터 → SDNF·로그 | static CLI. 환경 `SDNF_env.bat` |
| `sdnf2pdms.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·SDNF → PDMS 데이터·로그 | static CLI. 환경 `SDNF_env.bat` |
| `Aveva2Bocad.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·PDMS 입력 → Bocad 교환 데이터·로그 | static CLI. **출력 확장자 [미확인]** |
| `Bocad2Aveva.exe` (x86 CUI) | 매개변수 파일 1개 | 매개변수 파일·구조 교환 파일 → E3D 생성 명령(`NEW FRMW`·`SBFR`·`GENSEC`)·로그 | static CLI. 생성 명령은 승인 후 적용 |
| `ImPLANT-I.exe` (x86 CUI) | `-f <macro filename>`, `-c <macro filename>` ("Import-DGN (Basic) Command Line") | 명령 매크로·DGN → PDMS/REVIEW 출력 | static CLI |
| `ImPLANT-I2.exe` (x86 **GUI**) | `-i [path] -o [path] -m [path] -summary -unicode -h` | DGN → E3D 매크로·메시지 로그 | static CLI. GUI 서브시스템이므로 창 관측 필요 |
| `ImPLANT-STL.exe` (x86 CUI) | `<stl_filename> [-b] [-o <output_filename>] [-r <report_filename>] [-unicode] [-batch] [-?]` | ASCII·바이너리 STL → Design 매크로·보고서 | static CLI. 무인 실행은 `-batch` |
| `Transc.exe` (x86 CUI) | `enc-in file-in enc-out file-out [options]` / `-?`·`-h`·`-l` | 사용자 로컬 텍스트 파일 인코딩 변환 | static CLI. 사용자 작업 폴더 파일에만 사용(공유 설치 폴더 금지) |
| `AVMapConverter.exe` (x86 GUI) | `ProcessArgs list[0..5]` → `SrcPathName`, `TgtPathName`, `SrcApplication`, `TgtApplication`, `TgtDataPathName`, `DebugFilter`. `Main`이 `Application.Run` 호출 | 구조 단면 매핑 파일 → 대상 매핑·결과 파일 | **experimental**. 창 생성 여부 [미확인] |
| `IFilterAPI.exe` / `IfilterLibrary.exe` (CUI) | 인자 [미확인] | 문서 → 텍스트(AVEVA NET Document Indexing Gateway) | unknown |

| BAT | 계약 | 처리 |
|---|---|---|
| `plotcadc.bat` | `plotfile format printer [modifiers]`, `PLOTCADC`. 예시 형식 hpgl/ps | 직접 호출 가능(pause 없음). 프린터 드라이버 필요 |
| `SDNF_env.bat` | `SDNFWORK`, `SDNFUSER`, `SDNFEXE`, `SDNFMAIN`, `SDNFDATA`, `SDNFBLOCKMAPS` 설정 | SDNF 실행 전 환경 캡처용 |
| `evarslfm.bat` | `zfpath`, `PMLLIB`·`PDMSUI` 확장 | LFM 환경 캡처용 |
| `mmscmd.bat` / `cmwizard.bat` | Clash Manager 배치 예제(→ 로그) / 마법사 | experimental / Tier 4 |

## 3. 기능군별 진입점

| 기능군 | 진입점 | Tier |
|---|---|---|
| **IFC** | PML2 `IFCEXPORTEROBJ`·`IFCIMPORTEROBJ`(`PMLLIB/IFC/objects`, `getTolerance()` L892/L1048). .NET `Aveva.IFC.Mapper.dll` `IFCMapper.EditMapping`, `IFCMapperValidator`. `Aveva.IFC.ExplorerAddin.dll`. 키 `Aveva.ShowIfcPMLExportFormCommand`/`ImportFormCommand` → `ifcExportForm`·`ifcImportForm`(`IFCREFDATUMMGR`) | 2(+1). `AVEVA.IFC.ReaderUI`는 선언만 있고 정의가 없어 import 경로 일부가 [미확인] |
| **SDNF** | `pdms2sdnf`/`sdnf2pdms`. 키 `AVEVA.Interface.CommandSDNFExport`/`Import` → `sdnfImpExp`, `!!sdnfConvertRele`. 매개변수 파일 스키마는 `PMLLIB/sdnf`에서 확인 | 3 |
| **Bocad** | `Aveva2Bocad`/`Bocad2Aveva`, `BocadAccessor.dll`(export 242). 키 `AVEVA.Bocad.Export`/`Import` → `bocShowExportCmd`/`bocShowImportCmd`, `!!bocConvertRele`. `PMLLIB/bocad` 함수 `bocdoexport`·`bocdoimport`(published PML이라 본문 일부 복원 불가). `BOCDATA` | 3(+2) |
| **DGN / DWG** | 가져오기는 ImPLANT. 내보내기는 `dgn8core.dll`(export 176), `AVEVA.NET.DWGReaderVNET.dll`, Teigha.NET 4.0.1 probing. 키 `AVEVA.Equipment.CommandExportDGN`·`ExportDXF`·`ExportMEI`, `CommandEquipmentDGNImplant`/`STLImplant` | 2 / 3 |
| **STL** | `ImPLANT-STL.exe ... -batch` → 생성 매크로를 승인된 `SITE`에서 적용 | 3 → 2 |
| **Review / RVM** | `PMLUI/intf/review/mexprep`(Review export, 폼 11), `PMLLIB/reviewinterface`. `Core3DExport.dll` `ExportInterface`는 직접 UI 참조가 있어 무인 경로에서 제외 | 2 |
| **AVEVA NET** | `PMLLIB/vnet`, 키 `AVEVA.DesignGeneral.AVEVANetGateway` → `vnetExport`. `AvevaNetExportConfigAddin`, `AVEVA.NET.DrawGateway.dll`(`DrawGateway`, `FrameWorkGateway`). Spooler `appVNETSPL` | 2/3 |
| **AVMap** | `AVMapConverter.exe` | 3/4, experimental |
| **Gateways** | E3D gateway DLL 12개, `AVEVA.GatewayFrameWork.dll`. `[PMLNetCallable]` 게이트웨이 17개 | 2/4 |
| **ERM / Datasheets** | `AVEVA.ERMIntegration.DataExchange.dll`, `AVEVA.Datasheets.Addin.dll` | 4/X (외부 서비스 [미확인]) |
| **DabaconImport / CompareUpdate** | `Aveva.coreext.DabaconImport.dll`, `Aveva.CoreExt.CompareUpdateDatabaseUpdater` | 관리자 승인 영역(일반 설계 작업에서 직접 DB 대량 갱신 금지) |
| 기타 내보내기 | `AVEVA.DesignGeneral.CommandDesignExport`(`CALLXR`, `cdxattdump`, `CDXDRVSEL`) | 2 |
| 제외 | `Aveva.Connect.Sdk.*` 실행 파일, DesignInContext·DAConnector(외부 서비스), PSI 응력 인터페이스(출처 미확정), Admin DB 관리 유틸리티 | X |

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
3. 사용자 승인 후 승인된 Design `SITE`에 매크로를 적용하고, 생성된 요소를 다시 읽어 확인한다.

**로컬 파일 인코딩 변환**: `Transc.exe -l`로 지원 인코딩을 확인한 뒤, 사용자 작업 폴더의 파일에 한해 별도 출력 파일로 변환한다.

## 5. 주요 데이터·교환 형식 요약

| 분류 | 접미사 | 생산·소비 주체 |
|---|---|---|
| 구조 교환 | `.sdnf` `.std` | `pdms2sdnf` / `sdnf2pdms`, `PMLLIB/sdnf` |
| Bocad | 확장자 [미확인], `.xml` | `Aveva2Bocad` / `Bocad2Aveva`, `PMLLIB/bocad` |
| CAD 2D | `.dwg` `.dxf` `.shp` `.shx` `.lsp` | AutoDraft DXF 전달·DWG, Teigha.NET |
| CAD 3D | `.dgn` `.stl` `.stp` `.igs` `.rvm` `.rvt` `.ifc` | ImPLANT, RVM 쓰기, `Aveva.IFC.Mapper` |
| 도면 출력 | `.svg` `.tif` `.tiff` `.hpgl` `.pdf` `.plt` | `DrawingExporterAPI`, DiagramViewer PDF |
| 아이소 | `.idf` `.plt` `.isl` | Isodraft |
| DB 교환 (XML) | `.xml` `.xsd` | `DbDocument.GenerateXsdForMdb`, `DbView` |
| 리포트 | `.csv` `.txt` `.rep` `.xls` `.xlsx` `.html` `.mto` `.log` `.err` | Reporting, ExcelInterface |
| 레이저 | `.lfd` `.xyz` | LFM |
| PML 소스/데이터 | `.pmlfnc` `.pmlobj` `.pmlfrm` `.pmlcmd` `.pmlmac` `.mac`, `.pmldat` `.datal` | PMLLIB / PMLUI / MDS / ABA |

## 6. 기타 유틸리티 참고 (직접 실행 제외)

| 도구 | 역할 | 처리 |
|---|---|---|
| `PDMSConsole.exe` / `PDMSWait.exe` / `Launcher.exe` | 내부 세션·콘솔 도우미 | 내부용(직접 호출 제외) |
| `Core3DVars.exe` | 환경 변수 진단 | 진단용 |
| `DimensionControlDesigner.exe`, `ResourceEditor.exe` | GUI 편집 도구 | Tier 4 |
| `isba.exe` | AVEVA Bocad-3D 소속 유틸리티(Isodraft 무관) | 기능·인자 [미확인] |
| `unins000.exe` | 설치 제거 | 사용 금지 |
