# Paragon · 카탈로그 · 스펙 · Propcon

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 모듈과 호스트

| 모듈 | 번호 | 기동 | 비고 |
|---|---:|---|---|
| Paragon | 81 | `des.exe -module=81 -modulename=Paragon`(launch.bat), `cata.exe`(CIL 81) | 카탈로그·스펙 작성 |
| Propcon | 27 | `des.exe -module=27`, `cata.exe`의 `module == 27` 분기 | 물성(Properties DB) |
| Specon | 17 | `spc.exe` | 스펙. 모듈 17 Standalone 기동은 [미확인] |

- `cata.exe`·`spc.exe`는 x86 GUI 모듈 호스트다. 독립 배치 계약은 [미확인]이다. `catalogue.bat`에는 pause 경로가 있으므로 직접 실행하지 않는다.
- UIC: `Paragon.uic`(Button 83 / State 14 / Menu 15, 탭 3), `AVEVA.catalogue.applications.uic`(Button 119 / Menu 17, 탭 9). Paragon 모듈의 도구는 307개, 탭 선언은 14개다. 그 외 `DeveloperParagonTools.uic`, `InstrumentationImportAddin.uic`가 있다.
- .NET Addin: `ParagonAddins.xml` 13개(`ERMIntegration.DataExchange`, `InstrumentationImportAddin` 포함).

## 2. 카탈로그 계층과 명령 키

모든 키는 `AVEVA.Catalogue.` 접두어다.

| 영역 | 명령 키 |
|---|---|
| 카탈로그 구조 | `CommandCreateCatalogue`, `CommandCreateCategory`, `CommandCreatePartWorld`, `CommandCreatePartElement`, `CommandModifyPartFamily`, `CommandCreateDataSet` |
| 스펙 | `CommandCreatePipeSpec`, `CommandModifyPipeSpec`, `CommandCreateNozzleSpec`, `CommandCreateProfileSpec`, `CommandCreateSpecification`, `CommandCreateSpecificationWorld`, `CommandConvertSpec`, `CommandSpecificationPreferred`, `CommandSpecificationList` |
| 볼트·연결 | `CommandCreateBoltTable`, `CommandCreateBoltDetails`, `CommandCreateCocoTable`, `CommandJointSpecImport` |
| 구조 단면 | `CommandCreateSection`, `CommandCreateSteelCategory`, `CommandStructuralTranslate` |
| 심볼·텍스트 | `CommandCreateSymbolSet`, `CommandCreateDetailText`, `CommandCreateMaterialText` |
| 표면 처리 | `CommandDefineSurfaceTreatment`, `CommandReportSurfaceTreatment` |
| 일반·규칙 | `CommandGenericTypes`(GMSS), `CommandRepresentationRules`, `CommandModelParameters`, `CommandDefineProperties` |
| MDS·저장 | `CommandMdsDefaults`, `CommandMdsMduDatabase`, `CommandStorage`, `CommandImportData` |
| 배관 보조 | `CommandPipeSlopeEditor`, `CommandPipeSymbolKeyReport`, `CommandPRMGateway`, `CommandSLHTasks` |

계층은 Catalogue → Category → 구성요소(SCOM 등)이며, Part World → Part Family로 파트를 묶고 DataSet으로 매개변수를 정의한다 [추론]. 명령 키는 GUI 진입점이다. 무인 작업에서는 키가 호출하는 `PMLUI/cat` 매크로를 쓴다.

## 3. PML 표면

**PML1 `PMLUI/cat`** — 파일 295개, 폼 62개, 메뉴 항목 413개. 정적 후보 17/223.

| 경로 | 내용 |
|---|---|
| `cat/specs/init` | 스펙 월드·생성·빌드, 프로파일·노즐 스펙 폼 |
| `cat/gen` | GMSS(`egmelem`), 프리미티브 진입점 `cat/gen/eprims` |
| `cat/pipe` | 볼트 참조 배열 |
| `cat/stl` | 프로파일 카테고리 |
| `cat/text` | Detail·Material 텍스트 |

| 별칭 | 횟수 | 정의 |
|---|---:|---|
| `CALLIB` | 1,919 | `$M "%PMLUI%/CLIB/FILES/$S1"` (`PMLUI/cat/admin/vars` L55) |
| `CALLG` | 1,128 | `$M "%PMLUI%/DES/GEN/$s1"` (`PMLUI/cat/admin/vars` L43) |
| `CALLCG` | 420 | Paragon GEN Addin |
| `CALLCP` / `CALLCS` / `CALLCSP` | — | PIPE / STL / Spec Generator Addin |

PML1 Addin 구성: `ACCO`(Room Design), `ELEC`, `EQUI`, `GEN`, `HVAC`, `SUPP`/`mdseditdefs`, `PIPE`, `STL`, Spec Generator.

**PML2 `PMLLIB/paragon`** — 후보 103개.

| 진입점 | 용도 |
|---|---|
| `STCHOOSEDATA.getSelTabs() is ARRAY` (L652) | 스펙 선택 표 읽기. Design의 케이블 폼(`cblCable.pmlfrm` L114 `specPick`)도 이 메서드를 쓴다 |
| `APPCATACCO.modifyForm`, `APPCATELEC.modifyForm` | 분야별 카탈로그 응용 폼 수정(UI) |

## 4. Propcon (물성)

- `PMLUI/des/data/mloadprop`(L31)이 Properties DB에 밀도 표를 적재하고 재질 월드 생성을 안내한다.
- 근거가 약한 영역이다. 물성 변경은 조회 결과와 함께 사용자 확인을 받은 뒤 진행한다.

## 5. 참고 데이터

- `asso_products/psi-r2/paragon_psi_r2_catalog.mac`(`/PSI-ROHR2_CATA`), `psi/data/PSIBENDCATA.MAC`(NEW CATA). PSI 응력 인터페이스는 출처가 확정되지 않아 CLI 재구성 대상에서 제외됐다. 참조용으로만 본다.

## 6. 작업 원칙

1. **조회 먼저**: `TypeFilter`·`DbElement.Members`로 대상 SPEC·SCOM·CATE를 나열하고, 변경이 영향을 줄 설계 요소 범위를 보고한다.
2. **스펙 선택**: SPEC의 선택 표는 `STCHOOSEDATA.getSelTabs`로 읽는다. 선택 결과를 바꾸는 작업(`CommandSpecificationPreferred`·`CommandConvertSpec`)은 기존 설계 요소의 재선택을 일으킬 수 있으므로 별도로 승인받는다.
3. **새 구성요소**: Category → 구성요소 → DataSet → 지오메트리·포인트 셋 순으로 만든다. 프리미티브는 `eprims` 경로로 확인한다.
4. **볼트·COCO**: 플랜지 연결을 바꾸면 Bolt Table·COCO Table을 함께 확인한다. 불일치는 배관 연결 오류로 이어진다.
5. **텍스트**: Detail/Material 텍스트는 아이소·MTO 출력에 그대로 나간다. 변경 후 대표 부품 하나로 아이소·MTO 표시를 확인한다(`../../e3d-draw-iso-spool/SKILL.md`).
6. **표면 처리**: `DefineSurfaceTreatment`로 정의한 뒤 `ReportSurfaceTreatment`로 결과를 확인한다.
7. 변경 보고에는 요소 이름·변경 전후 값·영향 범위·저장 여부를 적는다.
