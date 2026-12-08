# MDS 생성과 검증

명령 키·PML 객체·.NET 타입은 E3D 2.10 설치본 정적 근거다. 세션에서 존재를 확인한 뒤 호출하고, 실모델 작업은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 시작 전제와 문제 해결

MDS 진입 시 `PMLUI/des/mds/XSUPPAPP`는 먼저 `!!mdsStartupError`를 지운다. 그다음 아래 순서로 검사한다. 이름 참조가 실패하면 PML 오류 `(2,109)`가 나고, 매크로는 `!!mdsStartupError`에 원인을 남긴 채 `return error 1`로 끝난다. **진입이 실패하면 이 전역 변수부터 읽는다.**

| # | 검사 | 실패 시 메시지 요지 | 조치 |
|---|---|---|---|
| 1 | `'/MDS-Ancillaries'.dbref()` | Master specification `/MDS-Ancillaries` does not exist | MDS 앤실러리 스펙이 든 카탈로그 DB를 MDB에 포함한다(관리자). |
| 2 | `'/MDF'.dbref()` | Master specification `/MDF` does not exist | MDS 프레임 스펙 DB를 MDB에 포함한다(관리자). |
| 3 | `coll all APPLDW with purp eq ('MDST')` | 프레임 템플릿용 application data world 없음 | 템플릿 DB를 MDB에 포함한다. 구형 `/MDS/TEMPLATES` 사이트가 있으면 메시지가 달라지며, 리본 ADMIN 탭의 변환 도구로 APPLDW 영역으로 옮겨야 한다. |
| 4 | `coll all APPLDW with purp eq ('MDSS')` | 특수 템플릿용 application data world 없음 | 위와 같다. 구형 사이트는 `/MDS/SPECIALS`다. |
| 5 | `coll all APPLDW with purp eq ('MDSH')` | 행거 템플릿용 application data world 없음 | 위와 같다. 구형 사이트는 `/MDS/HANGERS`다. |
| 6 | `'/MDS/ATTA/DEFAULTS'.dbref()` | Application Defaults site `/MDS/ATTA/DEFAULTS` does not exist | 응용 기본값 사이트를 만들거나 포함한다(관리자). 기본값 섹션 예: `/MDS/ATTA/DEFAULTS/AC10` |

검사를 통과한 뒤의 초기화 순서는 다음과 같다. 여기서 실패하면 해당 단계를 보고한다.

1. `!!mdsoptiondefs = object MDSOPTIONDEFS()`: 옵션 정의를 로드한다.
2. `import 'Aveva.Supports.Implementation.Compatibility'` 후 `!!mdsMduDb = object MDSMDUDB()`: MDU 데이터베이스 상태를 연결한다.
3. `!!mdsAncillaryObj`가 정의되지 않았으면 `!!buildMDSForms()`를 호출한다.
4. `!!MdsDflts.init('')`: 기본값을 초기화한다.

진단은 조회로만 수행한다. 누락 DB 포함, 사이트 생성, 구형 템플릿 변환은 프로젝트 관리 작업이므로 사용자에게 보고하고 관리자 승인을 받는다. MDU DB 선택은 `AVEVA.MDS.CommandMdsMduDatabase`(`setMduDb`)를 쓰고, Paragon 쪽 기본값은 `AVEVA.Catalogue.CommandMdsDefaults`·`CommandMdsMduDatabase`를 쓴다.

## 2. 프레임워크 (Frameworks)

| 구분 | 근거 |
|---|---|
| 데이터 | `asso_products/MDS/data/structure/FT*.pmldat`. FT03–FT70 범위의 일부 번호와 FT100이 있다. FT34(A–C), FT48·FT54·FT55(A–D)는 변형별 파일로 나뉜다. |
| 데이터 구조 | `SECTION` → `CATEGORY` → `DTSET` → `DATA`. 각 요소에 `DESC`, `PURP`, `GTYP`, `FUNC`, `DKEY`, `PPRO`, `DTIT`가 있다. |
| 생성 | UIC 갤러리 `AVEVA.MDS.PopupFrameworks` → `AVEVA.MDS.CommandCreateMultiDisciplineFrame` |
| 표준 목록 | `MDSSTANDARDS.getAvailableStds(!type is STRING, !varToSet is ARRAY)`. 유형별 setter `setft`, `setrt`, `setct`, `setdt`, `setfb`, `setfh`, `setHvac`, `setmh`, `setpr`, `settt`, `setvh`, `setvt` |
| 업그레이드 | `data/MDF-FT23-UPGRADE-MACRO.pmlmac`. 내부에 `CLAIM`·`SAVEWORK`가 있어 모델을 변경·저장하므로 사용자 승인 없이 실행하지 않는다. |

프레임 유형은 지지 대상과 철골 배치에 맞춰 고른다. 대상은 단일·다중 배관, HVAC, 케이블웨이 중 하나다. 가능한 표준 목록은 `getAvailableStds`로 먼저 읽고, 목록에 없는 유형은 쓰지 않는다.

## 3. 앤실러리 (Ancillaries)

앤실러리 데이터는 `asso_products/MDS`의 `.pmldat`(atta 2,682개)이다. Health Check 규칙에 쓰이는 유형 코드는 `RT`, `GT`, `CA`, `HVAC`, `AN`, `AT`, `LT`, `SU`, `ST`, `AC`다. 코드의 의미와 사용 가능 범위는 프로젝트 MDS 카탈로그에서 확인한다.

| 작업 | 진입점 |
|---|---|
| 생성 | `AVEVA.MDS.CommandCreateAncillary` → `mdsCreateSupport` |
| 구경 수집 | `MDSACTIVECONTROLDATA.collectBores(!currentAncil is DBREF)` |
| 호환 표준 | `MdsAncillaryCompatibility.GetCompatibleStandards(class)`, `AvailableSupportClasses()`, `RestrictedStandards()` |
| 적합성 검증 | `MdsAncillarySelection.ValidatePipe(...)`, `ValidateTrunnion(...)`, `ValidateHangerAncill(...)`, `IsBoreValidForStype(stype, bore)`, `GetErrorListForStandard(std)` |

## 4. 행거·트러니언·패드·스나이프

| 대상 | 명령 키 | 대상 함수·객체 |
|---|---|---|
| 고정·가변 행거 | `AVEVA.MDS.CommandCreateFixedHanger`, `CommandCreateVariableHanger` | `mdsCreateHanger` |
| 행거 유형 | `CommandCreateHangerType` | `mdsSoftTypeList`, `mdsCheckInterface` |
| 행거 선택 | `CommandModifySupport` | `MdsHangerSelection.BuildActiveHangerList`, `FilterHangerSelection(double, string)`, `FixedFilteredHangerTypes()`, `VariableFilteredHangerTypes()` |
| 스프링 | `CommandCreateSprings` | `mdssitecheck` |
| 트러니언 | `CommandCreateTrunnion` | `checkForDataElements` → `mdsCreateSupport` |
| 패드 | `CommandPad`, `CommandAssociatePad` | `MDSPAD.add`·`del`·`mod`, `mdspadshoeref`, `mdspadstopref` |
| 앵커·가이드·스톱 | `CommandCreateAnchors`, `CommandCreateGuidesAndStops`, `CommandCreateGeneralSupport` | `mdssitecheck` |
| 특수 서포트 | `AVEVA.MDS.Command.SpecialSupport.Pipe`·`HVAC`·`Lighting`·`Rack`·`FromExist`, `CommandCreatePreliminarySupport` | `mdsCreateSupport` |
| 스나이프·트림 | `CommandSnipeOnAngleSctn`(`MDSSNIPE`), `CommandTrimSection`(`mdsTrimSectionEnd`), `CommandTrimmer`, `CommandModifySection` | — |

## 5. 정렬·복사·변환·그룹·삭제

| 작업 | 명령 키 → 대상 |
|---|---|
| 정렬 | `CommandAlignSupports`(`alignSupports`), `CommandAlignGuideToSupport`(`mdsalignguide`), `CommandReorderBranchAttas` |
| 복사·반복 | `CommandCopySupport`(`MDSSELECTIONCRITERIA`, `MDSCOPYSUPPUTIL.copySupport`), `CommandRepeatAncillarySupport`(`MDSCOPYANCUTIL.copyAncillary`), `CommandRepeatFrameworkSupport`(`repeatFrame`) |
| 기본값 복사 | `.NET` `MdsCopyDefaults.Process(...)`, `CopyPasteHierarchy.Copy`·`Paste` |
| 변환 | `CommandConvertSupport`(`MDSFINDSUPPORTS`, `mdsConvToSpec`), `CommandConvertToSpecial`, `AVEVA.Supports.CommandConvertSupports`(UDA 사전 검사 `mdsConversionUDAcheck`), `AVEVA.Supports.CommandConvertSupportsTemplates` |
| 그룹 | `CommandCreateSupportGroup`(`MDSCREATEGROUP.create`), `CommandAddToSupportGroup`(`MDSADDTOGROUP.add`), `CommandRemoveFromSupportGroup`(`MDSREMOVEFROMGROUP.remove`) |
| 삭제 | `CommandDeleteSupport`, `CommandDeleteAllBran`, `CommandDeleteAllPipe`(`mdsDeleteAllSupport`) |
| 기타 | `CommandMakeSupportControlled`, `CommandAutonaming`, `CommandSctnAssociation`, `CommandNavigateToMasterMember`, `CommandDatum`, `CommandWeldSettings`, `CommandMaterial`, `CommandSupportData`, `CommandSpooling`, `CommandIsometricSettings` |

`CommandDeleteAllBran`·`CommandDeleteAllPipe`는 브랜치·파이프 단위로 서포트를 일괄 삭제한다. 대상 목록을 먼저 보여 주고 사용자가 확인한 뒤에만 실행한다. 대부분의 생성 명령은 `mdsLoadForms`로 폼을 로드한다. 자동화할 때는 폼 값을 파라미터로 정리하고, 화면 픽 대신 BRAN·구성품·철골 참조를 명시한다.

## 6. Health Check (36개 규칙)

사용자 진입점은 `AVEVA.MDS.CommandSupportHealthCheck` → `!!mdsShowHealthChecker`다. 앤실러리 검증 규칙은 `PMLLIB/supports/design/objects/mdsValidateStandaloneAnci.pmlobj`의 `MDSVALIDATESTANDALONEANCI`에 36개 메서드로 정의돼 있고, 모두 `is BOOLEAN`을 반환한다. Health Checker가 어떤 규칙을 어떤 순서로 부르는지는 정적 근거로 확인되지 않았으므로 세션 결과로 판단한다.

| 계열 | 규칙 메서드 |
|---|---|
| RT · CA · HVAC | `checkRT01`, `checkRT02`, `checkCA01`, `checkHVAC` |
| GT | `checkGT01`, `checkGT02`, `checkGT03`, `checkGT12`, `checkGT16`, `checkGT26`, `checkGT39` |
| AN | `checkAN500`, `checkAN640` |
| AT | `checkAT23`, `checkAT29`, `checkAT62`, `checkAT144`, `checkAT500` |
| LT | `checkLT04`, `checkLT05`, `checkLT31`, `checkLT32` |
| SU | `checkSU01`, `checkSU02` |
| ST | `checkST01`, `checkST02`, `checkST03`, `checkST04`, `checkST05`, `checkST08`, `checkST24`, `checkST43` |
| AC | `checkAC17`, `checkAC35`, `checkAC36`, `checkAC55` |

결과는 `MDSHEALTHCHECKRESULT`(`PMLLIB/supports/design/objects/mdshealthcheckresult.pmlobj`)에 담긴다.

- `.mdsHealthCheckResult(!supportRef is DBREF, !messageType is STRING)`: 서포트 단독 결과
- `.mdsHealthCheckResult(!supportRef is DBREF, !refElementRef is DBREF, !messageType is STRING)`: 상대 요소(배관·철골)가 있는 결과
- `.title(!message)`, `.details(!message is STRING)`, `.details(!messages is ARRAY)`

**보고 방식**: 서포트별로 `messageType`, 제목, 상세, 상대 요소를 표로 정리한다. 수정한 서포트는 Health Check를 다시 실행해 이전 결과를 갱신한다. 규칙 판정을 직접 고치거나 결과를 숨기지 않는다.

## 7. `.NET` `[PMLNetCallable]` 선택·호환 API

아래 타입은 `[PMLNetCallable]` 타입 목록에 있다. PML에서 `import`와 `using namespace` 후 객체로 만든다.

| 어셈블리 · 타입 | 주요 멤버 |
|---|---|
| `Aveva.Supports.Implementation.Compatibility` · `MduDbProxyStatus` | `Code()`, `IsDefault()`, `SCata()`, `SSpec()`, `SAttaDef()`, `DCata()`, `DSpec()`, `DAttaDef()` |
| 같은 어셈블리 · `MdsAncillaryCompatibility` | `.ctor(MduDbProxyStatus)`, `GetCompatibleStandards(string[, Hashtable])`, `GetAllStandardsForClass`, `AvailableSupportClasses`, `CompatibleSupportClasses`, `AllCompatibleStandards`, `RestrictedStandards` |
| `Aveva.Supports.Implementation.Ancilliaries` · `MdsAncillarySelection` | `.ctor(MduDbProxyStatus)`, `Init`, `ValidatePipe`, `ValidateTrunnion`, `ValidateHangerAncill`, `IsBoreValidForStype`, `ValidSupportStrings`, `InvalidSupportStrings`, `GetErrorListForStandard`, `ClearLists` |
| `Aveva.Supports.Implementation.Hangers` · `MdsHangerSelection` | `BuildActiveHangerList`, `FilterHangerSelection`, `getTemplateHardType`, `AllActiveSupports`, `FixedFilteredHangerTypes`, `VariableFilteredHangerTypes` |
| `Aveva.Supports.Implementation.CopyDefaults` · `MdsCopyDefaults`, `CopyPasteHierarchy` | `Process`, `Copy`, `Paste` |
| `Aveva.Supports.Presentation.Browser` · `PipeCollection`, `HvacCollection`, `CwayCollection`, `LightingCollection`, `SupportCollection`, `ZoneCollection` | `PipeCollection.CollectDbElements(string, string)` 등 대상 수집 |

호환 표준을 고르는 순서는 다음과 같다. `MduDbProxyStatus`로 현재 MDU 스펙·카탈로그·기본값을 읽는다. `MdsAncillaryCompatibility`로 후보를 좁힌다. 마지막으로 `MdsAncillarySelection.Validate*`로 대상 배관에 대해 검증한다. 검증 오류는 `GetErrorListForStandard`의 원문을 그대로 보고한다.
