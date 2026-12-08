---
name: e3d-core-db-clash
description: AVEVA E3D의 Dabacon DB 요소를 조회·생성·수정하거나 요소 타입·속성·UDA 스키마를 확인할 때 사용한다. 타입 필터·검색·박스 공간 쿼리, Clasher 간섭·터치·클리어런스 검사, 위치·거리·교차·좌표 변환·CSG 형상·단위 변환, 리비전·AcceptReject도 다룬다. PML1/PML2 매크로·함수를 안전하게 실행해 결과 변수를 읽을 때, PML.NET `[PMLNetCallable]` 연동, `CommandLine.Command` 브리지, x86 `Standalone` 호스트를 설계·검토할 때도 사용한다.
---

# E3D 코어: DB·검색·클래시·기하·PML 브리지

D00–D05(네이티브 커널, Dabacon DB, PML 엔진, 프레임워크, 공유 서비스, 설계 코어) 범위를 다룬다. **어떤 요소를 어떤 API나 PML로 읽고 바꿀지, 결과를 어떻게 다시 확인할지**를 정한다. API 이름·시그니처·호출 순서는 E3D 2.10 설치본의 메타데이터와 IL에서 확인했다 [관측]. 창 없이 기동되는지, 각 API가 헤드리스에서 동작하는지는 런타임으로 검증하지 않았다 [미확인].

실모델 조회·변경과 PML 실행은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)에 따라 사용자가 선택한 세션에서 수행한다. 이 문서의 .NET API는 그 절차 안에서 무엇을 호출할지 판단하는 기준이다. 별도 호스트를 설계할 때는 계약으로 쓴다.

## 요청에 따른 시작점

| 사용자가 원하는 일 | 먼저 할 일 | 참고 |
|---|---|---|
| "이 요소 속성 보여줘 / 바꿔줘" | 이름이나 refno로 요소를 특정하고 타입·소유자를 읽는다. 바꿀 속성이 그 타입에 유효한지 먼저 확인한다. | [요소 CRUD](references/dabacon-search-spatial.md#요소-crud) |
| "이 존 아래 PIPE 다 찾아줘" | 범위 요소를 정하고 타입 필터로 하위를 스캔한다. 개수와 이름 목록을 돌려준다. | [검색과 필터](references/dabacon-search-spatial.md#검색과-필터) |
| "이 장비 주변·이 박스 안에 뭐가 있어" | 기준 요소의 한계 박스를 구하거나 좌표 박스를 받아 공간 쿼리를 한다. | [공간 쿼리](references/dabacon-search-spatial.md#공간-쿼리) |
| "UDA 허용값 / 요소 타입 계층 알려줘" | 속성·타입 스키마를 조회한다. | [스키마와 UDA](references/dabacon-search-spatial.md#스키마와-uda) |
| "간섭 검사해줘" | 대상 목록과 장애물 범위를 정하고 Clasher를 실행한다. 클래시·터치·클리어런스를 나눠 보고한다. | [Clasher](references/clasher-geometry-csg.md#clasher) |
| "두 점 거리 / 교차점 / 좌표 변환" | 위치를 같은 기준 좌표계로 읽은 뒤 계산한다. | [기하 API](references/clasher-geometry-csg.md#기하-api) |
| "인치를 mm로 / 이 값의 단위" | 차원과 단위를 확인하고 변환한다. | [단위](references/clasher-geometry-csg.md#단위와-표시-텍스트) |
| "리비전 이력 / 승인된 변경 반영" | 통제 대상 요소와 리비전 상태를 먼저 읽는다. 반영은 쓰기 작업으로 다룬다. | [리비전](references/dabacon-search-spatial.md#리비전과-acceptreject) |
| "이 PML 실행해서 결과 받아줘" | 허용 패턴인지 검사한 뒤, 결과를 전역 변수로 받는 래퍼로 실행한다. | [PML 실행 규약](references/pml-bridge-standalone.md#pml-실행-규약) |
| "외부 .NET 프로그램에서 E3D 열기" | x86·.NET Framework 4.x 호스트와 Start → Open → Finish 순서를 설계한다. | [Standalone 호스트](references/pml-bridge-standalone.md#standalone-호스트) |

## 작업 순서

1. **범위를 잡는다.** 프로젝트, MDB, 모듈(기본 Design 78), 대상 요소와 소유 위치를 확인한다. 읽기 전용인지 쓰기인지도 확인한다. 이미 지정된 대상은 재사용한다.
2. **읽고 나서 바꾼다.** 요소 타입, 소유자, 현재 속성값을 먼저 읽는다. 속성 유효성(`DbElementType.IsAttributeValid`)과 생성 가능한 위치(`OwnerTypes`/`MemberTypes`)를 확인한다.
3. **요청한 범위만 쓴다.** 사용자가 변경을 요청한 경우에만 claim → 수정 → 재조회 순서로 진행한다. 저장(`MDB.SaveWork`)은 저장 권한이 확인된 경우에만 한다. claim이 충돌하면 강제하지 않고 보고한다. 삭제용 공개 Tier 1 API는 없다. 삭제는 E3D 명령을 PML 브리지로 실행한다 [추론].
4. **결과를 다시 확인한다.** 바뀐 요소를 다시 읽는다. 형상이 바뀌었으면 그 범위의 간섭 검사를 다시 돌리고, 이전 검사 결과를 갱신한다.
5. **결과를 돌려준다.** 대상 요소, 변경 전후 값, 검사 범위, 남은 간섭, 저장 여부, 근거 수준([관측]/[추론]/[미확인])을 짧게 적는다.

## 간섭 판정

- `ClashSet.Clashes`(관통), `Touches`(접촉), `Clearances`(이격 부족)를 구분해 보고한다.
- 일치하는 플랜지 면이나 의도된 받침 접촉 같은 설계상 접촉은 상대 요소를 읽어 설명한다. 실제 간섭과 섞지 않는다.
- 먼저 대상 목록과 장애물 목록으로 `Clasher.Check`를 쓴다. 전체 검사(`Clasher.CheckAll`)는 대형 모델에서 오래 걸린다. 사용자가 요청할 때만 제한 시간을 두고 실행한다.
- 결과에는 요소 쌍, 유형, 위치를 남긴다. 결과 객체의 필드 구성은 런타임에서 확인한다 [추론].

## PML 실행 규칙

- 결과는 예약 전역 변수(`!!E3DCLI_RC`, `!!E3DCLI_OUT`, `!!E3DCLI_ERR`)로 받는 래퍼를 쓴다. 오류는 `OutputAndClearError()`로 수집한다.
- 무인 실행에서는 다음을 쓰지 않는다.
  - `show !!폼`, `PML RELOAD FORM`, `loadForm`/`loginForms`
  - `!this.` 가젯 접근
  - `ALPHA`·`GRAPHICS` 창 명령
  - `GraphicsUpdate`, `FormRefresh` 호출
- PML1의 `CALL*` 별칭은 모듈 `admin/vars`가 실행돼야 정의된다. 가능하면 `$M "%PMLUI%/..."` 경로로 정적으로 펼쳐 호출한다.
- 결과가 크면 PML이 임시 파일(JSON/CSV)에 쓰고 변수로는 경로만 돌려준다.

## GUI 셸 기능을 코어 API로 바꾸기

| GUI에서 하던 일 | 대신 쓰는 것 |
|---|---|
| Explorer 트리 펼치기 | `DbElement.FirstMember`/`Members`, `ElementTreeNavigator.MembersInScan` |
| Find·검색 창 | `TypeFilter`, `Search.Run`, 저장된 `SearchGroup` |
| 속성 창(Attributes) | `DbAttribute.GetAllAttributes`, `DbElement.GetAsString` |
| 마법사의 선택 목록 | `DbView.FilteredDataTable`, `TypeFilter.Match` |
| 뷰포트에서 요소 선택 | 이름·refno를 받아 `DbElement.GetElement` |
| 커서 스냅·교차점 | 좌표(`E x N y U z`)와 `Line.Intersection`/`Plane.Intersection` |
| 간섭 하이라이트 | `ClashSet` 결과의 요소 쌍·유형·위치 표 |

## 도중에 조건이 바뀌면

- 대상 범위가 바뀌면 검색·공간 쿼리부터 다시 돌린다. 이전 결과 목록을 재사용하지 않는다.
- 세션이 끊기거나 일부만 반영됐으면 현재 모델에서 이미 바뀐 요소를 먼저 읽고 이어 간다. 같은 생성을 반복하지 않는다.
- claim이 충돌하면 강제하지 않는다. 충돌한 요소와 상대를 보고하고 사용자 결정을 기다린다.

## 근거 수준과 경계

- 다음은 시그니처와 호출 체인이 [관측]이다: `Standalone.Start/Open/Finish`, `CommandLine.Command.CreateCommand/Run/GetPMLVariable*`, Dabacon·Search·Spatial·Clasher·Geometry API.
- 다음은 [미확인]이다: 무창 기동, `Run()`의 반환형, 78이 아닌 모듈 번호로의 기동.
- 3D 뷰포트 선택·하이라이트·카메라는 Tier 4다. 마우스·키보드 조작이나 화면 캡처로 대신하지 않는다. 요소 참조와 좌표를 명시적으로 받아 Tier 1 API로 계산한다.
- 라이선스·인증은 분석·우회 대상이 아니다. 기동이나 열기에 실패하면 E3D 메시지 원문만 전달하고 재시도하지 않는다.
- 순정이 아닌 로컬·서드파티 애드온의 명령과 DLL은 호출하지 않는다. 스킬을 호출했다고 변경·저장·대외 전송 권한이 생기지는 않는다.

## 참고 문서

- [Dabacon DB·검색·공간 쿼리](references/dabacon-search-spatial.md): Project/MDB/Claim/SaveWork, 요소 CRUD, 스키마·UDA, Search·TypeFilter·DbView, Spatial, DB XML, Revision·AcceptReject
- [Clasher·기하·CSG·단위](references/clasher-geometry-csg.md): `Clasher.Check/CheckAll/BoxCheck`, `SpatialMap`, Position·Line·Plane·D3Transform, `CSGTreeBuilder`, UnitSets, DisplayTextRuleEngine
- [PML 브리지·PML.NET·Standalone](references/pml-bridge-standalone.md): x86 호스트, `Start/Open/Finish`, `CommandLine.Command`, PML 결과 반환 관례, `[PMLNetCallable]`, 정적·런타임 검증 경계

배관·장비·구조·도면 등 분야별 작업은 [e3d-feature-map](../e3d-feature-map/SKILL.md)에서 해당 하위 스킬로 넘긴다.
