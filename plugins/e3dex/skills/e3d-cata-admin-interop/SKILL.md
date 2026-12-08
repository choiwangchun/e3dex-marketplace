---
name: e3d-cata-admin-interop
description: AVEVA E3D 2.10에서 Paragon 카탈로그·스펙·Propcon, Monitor·Admin·Lexicon DB 조회, Schematic Model Manager·Integrator, 레이저 점군(LFM), IFC·SDNF·Bocad·DGN·STL·RVM·AVEVA NET 상호운용, pmlscan·Transc·DICE 같은 독립 배치 유틸리티를 다루거나, 그 경로가 무인 실행 가능한지 판단할 때 사용한다.
---

# CATALOGUE · ADMIN · INTEROP

카탈로그·스펙과 관리 DB는 모든 설계 모듈이 참조하는 기준 데이터다. 변환기 출력은 다른 시스템으로 나가는 납품물이다. 바꾸거나 내보낸 항목마다 어느 DB·요소·매개변수 파일에서 왔는지, 어떤 모듈·EXE를 거쳤는지, 결과 파일과 로그를 어떻게 검증했는지 추적할 수 있어야 한다. 조회 요청은 읽기 전용으로 처리한다. 쓰기는 사용자가 대상과 범위를 명시했을 때만 한다.

## 작업 분담

| 요청 | 따를 문서 |
|---|---|
| 카탈로그·카테고리·PartWorld·PartFamily·DataSet, Pipe/Nozzle/Profile Spec, Bolt·COCO 표, Detail/Material 텍스트, 표면 처리, GMSS, Propcon 물성 | [Paragon·카탈로그·스펙](references/paragon-catalogue-specs.md) |
| 로그인·MDB·모듈 기동(Monitor), DB 목록·UDA 조회(Admin/Lexicon), 계통도(SMM)·Integrator·SVG 비교·Searches, 점군(LFM)·레이저 볼륨 | [Monitor·Admin·SMM·Laser](references/monitor-admin-smm-laser.md) |
| IFC·SDNF·Bocad·DGN·STL·Review RVM·AVEVA NET·AVMap·ERM·Datasheets·DabaconImport, `pmlscan`·`Transc`·`dop` DICE·`plotcadc` | [Interop·Exporter·Batch](references/interop-exporters-batch.md) |
| 도면·아이소·스풀 산출물 | [DRAW · ISO · SPOOL](../e3d-draw-iso-spool/SKILL.md) |

## 작업 전 확인

1. 실제 프로젝트·MDB 세션 연결, 작업 대상 선택, 매크로 실행은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)를 따른다. 이 스킬은 해당 절차 위에서 쓸 모듈·변환기 지식만 제공한다.
2. 모듈 또는 EXE를 먼저 정한다.

| 영역 | 모듈 | 호스트 |
|---|---|---|
| Paragon 카탈로그 | 81 | `des.exe -module=81 -modulename=Paragon`, `cata.exe` |
| Propcon 물성 | 27 | `des.exe -module=27`(`cata.exe`의 27 분기) |
| Specon 스펙 | 17 | `spc.exe` |
| Monitor | 0 | `mon.exe` |
| Admin / Lexicon | 1 / 68 | 2.10 설치본에 `adm.exe`·`lex.exe` **없음** → PML·.NET API로 조회 |
| Schematic Model Manager | 97 | `smm.exe` |
| 점군 관리자 | — | `laser/LFM.exe`(**x64**, 별도 프로세스) |
| 변환기·유틸리티 | — | x86 CUI EXE(§Interop 참조) |

3. 대상 DB와 쓰기 영향을 확인한다. 카탈로그·스펙·UDA 변경은 이를 참조하는 모든 설계 요소에 영향을 준다. 변경 전에 영향받는 SPEC·SCOM·UDA 범위를 조회해 보고한다.
4. 변환기는 입력·매개변수 파일, 출력 위치, 로그 위치를 먼저 정한다. 출력 위치에 기존 결과가 있으면 덮어쓸지 확인한다.

## 요청별 작업

| 작업 | 적용 방법 |
|---|---|
| 카탈로그·스펙 조회 | `TypeFilter`·`DbElement.Members`로 SCOM·SPEC 계층을 읽는다. 선택 표는 `STCHOOSEDATA.getSelTabs() is ARRAY`로 읽는다. |
| 카탈로그·스펙 작성·수정 | `AVEVA.Catalogue.Command*` 키가 가리키는 `PMLUI/cat` 매크로를 쓴다. 키 예: `CreatePipeSpec`·`CreateBoltTable`·`CreateCocoTable`·`DefineSurfaceTreatment`·`GenericTypes`. 프리미티브는 `PMLUI/cat/gen/eprims`(`CALLIB`)로 다룬다. |
| DB 목록·UDA 조회 | `MDB.GetDBArray`, `ADMENGINEERINGDATABASES.getBaseName`, `DbAttribute.GetAllAttributes`·`GetAllowedUDAValuesAndDescriptions`를 쓴다. 조회만 한다. |
| 계통도·통합 | SMM Searches는 `SearchGroup.Load`로 실행한다. Integrator·SVGCompare·ConnMap은 Addin UI(Tier 4)다. |
| 점군 | `ZFlaserModelExec`(LFM 환경 `zfpath` 필요)와 `AVEVA.LaserVolumeAddin` 요소를 쓴다. `LFM.exe`는 x64 별도 프로세스로만 다룬다. |
| 구조·CAD 교환 | SDNF·Bocad는 매개변수 파일 1개, ImPLANT는 문서화된 명령행, IFC는 `IFCEXPORTEROBJ`·`IFCMapper`, RVM은 `PMLUI/intf/review/mexprep`로 처리한다. |
| PML 인덱스·인코딩·DB 무결성 | `pmlscan.exe <directory>` → `pml.index`, `Transc.exe`, `dop.exe`(DICE, 모듈 37)를 쓴다. |

## 자동화 경계

- **Tier 1·2(세션 내)**: DB 조회 API, 카탈로그 PML, `MONUSERDFLTS.monUserDflts`, IFC PML 객체, Review export 매크로, Laser model exec.
- **Tier 3(외부 프로세스)**: 정적 명령행 계약이 확인된 EXE만 무인 실행한다. 대상은 `pdms2sdnf`·`sdnf2pdms`·`Aveva2Bocad`·`Bocad2Aveva`·`ImPLANT-I`·`ImPLANT-I2`·`ImPLANT-STL`·`pmlscan`·`Transc`다. `dop.exe`는 조건부이고 `AVMapConverter.exe`는 experimental이다.
- **pause 회피**: `catalogue.bat`·`launch.bat`·`execute_plant_lfm.bat`·`dop.bat`·`set_project_evars.bat`에는 대화형 pause 경로가 있다. 직접 실행하지 않고 BAT가 조립하는 인자로 EXE를 호출한다. stdin은 비우고 작업 시간 제한을 둔다.
- **Tier 4 / 제외**: Integrator·SVGCompare·ConnMap UI, `LFM.exe` 조작, `ImPLANT_I_ui.exe`·`IMPLANT_STL_ui.exe`, 모듈 전환(`moduleswitch`), Datasheets·DesignInContext·ERM·DAConnector의 외부 서비스, `Aveva.Connect.Sdk.*` 실행 파일.
- 폼을 띄워 사람이 조작하게 하는 경로는 무인 작업으로 보고하지 않는다. 같은 기능의 API·매크로·EXE가 없으면 사용자 조작이 필요하다고 명시한다.

## 대표 흐름

**구조 모델 교환(SDNF·Bocad)**

1. 대상 구조 영역과 사용된 프로파일 스펙을 조회한다. 상대 시스템의 단면 매핑이 필요하면 `AVMapConverter.exe` 대상인지 확인한다.
2. `SDNF_env.bat`이 설정하는 변수로 환경을 구성하고, 매개변수 파일을 만든다.
3. `pdms2sdnf.exe` 또는 `Aveva2Bocad.exe`를 매개변수 파일 1개로 실행한다.
4. 출력·로그를 검증하고, 내보낸 부재 수와 매핑되지 않은 단면을 보고한다.
5. 가져오기(`sdnf2pdms`·`Bocad2Aveva`)는 생성될 요소를 먼저 보고한다. 적용은 승인을 받은 뒤 한다.

**카탈로그 변경 영향 확인**

1. 변경 대상 SCOM·SPEC과 이를 참조하는 설계 요소 수를 조회한다.
2. 관련 Bolt·COCO 표, Detail/Material 텍스트, UDA를 함께 확인한다.
3. 변경 후 대표 요소 하나로 설계 재선택·아이소·MTO 표시를 점검한다.

## 멈추고 확인할 때

- 카탈로그·스펙·UDA·표준 DB 설치처럼 프로젝트 전체에 영향을 주는 쓰기가 필요하다.
- 변환기 입력이나 매개변수 파일 스키마를 정적 근거로 확정할 수 없다.
- 필요한 기능이 Tier 4 경로나 외부 서비스(ERM·Datasheets·DesignInContext)에만 있다.
- 출력 위치에 기존 납품물이 있어 덮어쓰게 된다.

## 검수와 보고

1. 외부 EXE 결과는 종료 코드만으로 판정하지 않는다. 종료 코드의 의미는 [미확인]이다. (a) 종료 코드, (b) 지정 출력 파일의 존재·크기·수정 시각, (c) 로그의 오류 패턴을 모두 확인한다.
2. 변환 결과는 대상 시스템에서 다시 읽을 수 있는지 확인한다. 가져오기로 생성된 매크로(ImPLANT·Bocad2Aveva)는 적용 전에 생성될 요소 수와 종류를 보고하고, 사용자가 승인하면 적용한다.
3. 카탈로그·스펙·UDA 변경은 변경 전후 값과 영향 범위를 함께 보고한다.
4. 근거 등급을 함께 적는다. [관측]은 설치본 정적 근거, [추론]은 정적 근거로부터의 해석, [미확인]은 실행 검증이 없는 항목이다. Bocad 출력 확장자, `IFilterAPI.exe` 인자, `LFM.exe` 무인 계약, Admin·Lexicon 독립 호스트는 [미확인]으로 남긴다.
