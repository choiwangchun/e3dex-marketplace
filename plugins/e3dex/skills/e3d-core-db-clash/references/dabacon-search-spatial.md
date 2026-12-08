# Dabacon DB · 검색 · 공간 쿼리 API

E3D 2.10 설치본의 공개 .NET API 중 D01(Dabacon DB·Project·MDB·Revision)과 검색·공간 쿼리에 해당하는 것을 정리했다. 시그니처와 오버로드 수는 메타데이터와 XML 문서 ID에서 확인했다 [관측]. 헤드리스 동작과 반환값의 세부 의미는 런타임에서 확인해야 한다 [미확인]. 실모델에서 실행할 때는 플러그인의 E3D 작업 절차를 따른다.

## 어셈블리 지도

| 어셈블리 | 공개 타입 수 | 대표 타입 |
|---|---:|---|
| `Aveva.Core.Database.dll` | 168 | `Project`, `MDB`, `DbElement`, `DbElementType`, `DbAttribute`, `DbDouble`, `Spatial` |
| `Aveva.Core.Database.Filters.dll` | 71 | `TypeFilter` |
| `Aveva.Core.Search.dll` | 15 | `Search`, `SearchGroup` |
| `Aveva.Core.Database.Xml.dll` | 40 | `DbDocument`, `XmlIONet`(PML.NET) |
| `Aveva.Core.Database.View.dll` | 82 | `DbView`, `XmlDbViewDataSet`, `DbViewIONet`(PML.NET) |
| `Aveva.Core.RevisionControl.dll` | 27 | `RevisionControlManager`, `Revision` |
| `Aveva.Core.AcceptReject.dll` | 12 | `ARXmlDataSet` |

바인딩 규칙은 다음과 같다.

- 오버로드는 XML 문서 ID 문자열로 고른다.
- 런타임 `MethodInfo`의 메타데이터 토큰이 기대값과 다르면 설치본이 다르다고 보고 호출하지 않는다.
- 선언 타입만 일치하는 항목(`match = declaring-type-only`)은 실험적으로 다룬다.
- 직접 UI 참조가 있는 항목(`uiCoupled`)은 직접 호출하지 않는다.

## 프로젝트와 MDB

| 작업 | API [관측] | 비고 |
|---|---|---|
| 프로젝트 열기·상태 | `Project.Open`, `Project.OpenMDB`, `Project.IsOpen`, `Project.Close` | 세션을 열 때는 `Standalone.Open`이 내부에서 `DatabaseService.OpenProject → MDBSetup.CreateMDBSetup → Project.OpenMDB`를 호출한다 |
| MDB 구성 | `MDB.GetFirstWorld`, `MDB.GetDBArray` | DB 목록(이름·타입·번호)과 첫 World |
| 요소 찾기 | `MDB.FindElement`, `MDB.FindElements`(4) | 이름·타입 기반 조회 |
| 쓰기 권한 | `MDB.Claim`, `MDB.Release` | 멀티유저 프로젝트에서 충돌하면 보고만 하고 강제하지 않는다 |
| 작업 저장·갱신 | `MDB.SaveWork`(2), `MDB.GetWork`(2) | `SaveWork`는 저장 권한이 확인된 경우에만 호출한다 |

`Standalone.MDB`와 `Standalone.Project` 속성은 `[Obsolete]`다. 열린 프로젝트 핸들은 `Aveva.Core.Database`의 `MDB`·`Project` 공개 API로 얻는다. 현재 MDB를 돌려주는 정적 진입점은 런타임에서 확정한다 [미확인].

## 요소 CRUD

| 작업 | API [관측] | Tier | 절차와 주의 |
|---|---|---|---|
| 요소 얻기 | `DbElement.GetElement`(9) | 1 | 이름(`/NAME`)이나 refno로 특정한다. 같은 이름이 여러 개면 소유자까지 대조한다 |
| 속성 읽기 | `DbElement.GetAsString`(6), `DbAttribute.GetDbAttribute`(3) | 1 | 단위가 있는 값은 [단위](clasher-geometry-csg.md#단위와-표시-텍스트)로 변환해 보고한다 |
| 소유자·하위 | `DbElement.Owner`, `DbElement.Members`(2), `DbElement.FirstMember` | 1 | Explorer 트리 탐색을 대체한다 |
| 위치 | `DbElement.GetPosition`(4) | 1 | 기준 요소(wrt)를 명시해 좌표계를 고정한다 |
| 속성 쓰기 | `MDB.Claim` → `DbElement.SetAttribute`(33) → 재조회 → (권한 시) `MDB.SaveWork` | 1 | `DbElementType.IsAttributeValid`로 먼저 확인한다. 변경 전 값을 기록한다 |
| 생성 | `DbElementType.GetElementType` → `OwnerTypes`/`MemberTypes` 확인 → `DbElement.Create` | 1 | 생성 규칙(허용 소유자·이름 중복)은 호출 전에 검사한다 |
| 삭제 | 공개 Tier 1 API 없음 | 2 | E3D 명령 구문을 `CommandLine.Command`로 실행한다 [추론]. 구문은 런타임에서 검증한다 |

쓰기 순서는 다음과 같다.

```
읽기(타입·소유자·현재값) → 유효성 확인 → Claim → SetAttribute/Create
  → 재조회로 반영 확인 → (저장 권한이 있을 때만) SaveWork → 필요 시 Release
```

## 스키마와 UDA

| 작업 | API [관측] |
|---|---|
| 전체 요소 타입 | `DbElementType.GetAllElementTypes` |
| 타입 얻기 | `DbElementType.GetElementType`(3) |
| 허용 하위·소유 타입 | `DbElementType.MemberTypes`, `DbElementType.OwnerTypes` |
| 속성 유효성 | `DbElementType.IsAttributeValid` |
| 속성 메타데이터 | `DbAttribute.GetDbAttribute`(3), `DbAttribute.GetAllAttributes`, `DbAttribute.Name` |
| UDA 허용값 | `DbAttribute.GetAllowedUDAValuesAndDescriptions`(2) |

UDA 정의(Lexicon 68)의 독립 EXE `lex.exe`는 설치본에 없다. 따라서 UDA는 이 API로 조회만 한다. 설치본의 UDA 정의 근거 데이터는 `PMLUI/DRA/data/dictionary.dat`(`UWRL`·`UGRO`·`UDA`)와 `data/MDS-CPL-UDA.pmlmac`(NEW UDA)에 있다.

## 검색과 필터

| 작업 | API [관측] | 비고 |
|---|---|---|
| 타입 일치 | `TypeFilter.Match` | |
| 하위 스캔 | `TypeFilter.ScanBelow`, `ElementTreeNavigator.MembersInScan` | 범위 요소 아래를 타입으로 스캔한다 |
| 검색 실행 | `Search.Run` | |
| 저장된 검색 그룹 | `SearchGroup.Load`, `SearchGroup.Save` | SMM의 `Searches/*`는 .NET 직렬화 스트림이다 |
| 컬렉션 | `DbCollection.CreateCollection(int[])` | refno 배열로 집합을 만든다 |

절차는 다음과 같다.

1. 범위 요소(SITE·ZONE 등)를 먼저 특정한다. 전체 MDB 스캔은 꼭 필요할 때만 한다.
2. 타입 필터로 대상을 모은 뒤 속성 조건(이름 패턴, 스펙, 보어 등)으로 좁힌다. 조건식은 필터 트리로 번역한다 [추론].
3. 개수와 대표 이름을 먼저 보고한다. 결과가 많으면 제한값을 두고, 전체 목록은 파일로 남긴다.

## 공간 쿼리

| 작업 | API [관측] |
|---|---|
| 박스 안의 요소 | `Spatial.ElementsInBox`(2), `Spatial.ElementInBox` |
| 요소 형상 안의 요소(정밀) | `Spatial.ElementsInElementExact`(2) |
| 요소의 한계 박스 | `Spatial.LimitsBox` |

- "이 장비 주변"은 `LimitsBox`로 기준 박스를 구하고 여유 거리를 더해 `ElementsInBox`를 실행한다. 여유 거리는 사용자 요청이나 프로젝트 기준에서 정한다.
- 박스 결과는 한계 박스 기준 후보다. 실제 접촉·간섭은 [Clasher](clasher-geometry-csg.md#clasher)로 다시 판정한다.
- 좌표 박스를 직접 받을 때는 좌표계(World 또는 기준 요소)를 명시한다.

## DB XML과 Database View

| 작업 | API [관측] |
|---|---|
| XML 문서 생성 | `DbDocument.CreateEmptyDocument`, `DbDocument.AddElementToDocument` |
| XML 가져오기 | `DbDocument.ImportToDbs`, `XmlDbViewDataSet.ImportToDbs`(2), `XmlDbViewDataSet.MatchToDbs` |
| 스키마 생성 | `DbDocument.GenerateXsdForMdb`, `DbDataSet.GenerateSchemaSetForMdb`, `XmlDbViewDataSet.GenerateXsd`(2) |
| 뷰 데이터 | `DbView.DataTableFor`(4), `DbView.FilteredDataTable`(4) |

XML 가져오기는 DB를 바꾸는 쓰기 작업이다. claim과 저장 권한 규칙을 똑같이 적용한다. `DbView.FilteredDataTable`은 마법사·속성 대화상자의 선택 목록을 미리 계산하는 데 쓴다.

## 리비전과 AcceptReject

| 작업 | API [관측] | 판정 |
|---|---|---|
| 리비전 목록 | `RevisionControlManager.GetRevisions` | Tier 1 |
| 통제 대상 요소 | `RevisionControlManager.GetControlledElement` | Tier 1 |
| 리비전 구성 | `RevisionControlManager.GetRevisionConfigurationsList` | Tier 1 |
| 리비전 상태 | `Revision.GetRevisionStatuses` | Tier 1 |
| 승인 변경 반영 | `ARXmlDataSet.ReplaceContentWithAcceptedChanges` | 시그니처 정확 일치. 쓰기 작업 |
| 승인 변경 추가·채우기 | `ARXmlDataSet.AddAcceptedChanges`, `ARXmlDataSet.PopulateFromDbDocument` | 선언 타입만 일치 → 실험적 |
| AR 데이터셋 변환 | `XmlIOPlugin.ConvertToARDataset` | UI 결합 → 직접 호출하지 않음 |

Claim·Revision·Status·AcceptReject는 Tier 1→2로 판정됐다. 상태 관리 `Aveva.Core.DataManagement.PML.StatusManagement`는 PML.NET으로 노출돼 있다. 그래서 PML 세션에서도 쓸 수 있다.

## PML.NET에 노출된 DB 타입

`[PMLNetCallable]`이 직접 붙은 D01 타입은 `StatusManagement`, `XmlIONet`, `DbViewIONet`이다. PML 매크로 안에서 상태 관리, XML 입출력, DB View를 써야 할 때 이 타입을 먼저 검토한다. 연동 방법은 [PML 브리지](pml-bridge-standalone.md#pmlnet-연동)를 본다.

## Global (멀티사이트)

`GlobalCommands.dll`, `Aveva.Core.Global(.Implementation).dll`, `AVEVA.Global.AddIn.*`(`SystemDBHandler.GetExtractDatabases`)이 있다. UI 키 `AVEVA.Global.CommandGlobal`은 PML `designGlobalFunctions.execute`로 이어진다. Tier는 2/4다. 서비스 전제조건이 [미확인]이므로 사용자가 Global 환경을 명시하지 않으면 다루지 않는다.

## 근거 범위

- 오버로드 수와 이름은 설치본 공개 시그니처 기준이다.
- 각 API가 창 없이 동작하는지, 하위 호출에서 UI를 쓰는지는 [미확인]이다. 실패하면 같은 작업을 PML 경로(Tier 2)로 강등한다.
- DB 바이너리(`databases/9100`, `9101` 등)의 내부 스키마는 분석하지 않았다. DB는 공개 API로만 다룬다.
