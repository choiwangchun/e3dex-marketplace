# Clasher · 기하 · CSG · 단위 API

D05 설계 코어 중 간섭 검사, 기하 계산, CSG 형상, 단위 변환, 표시 텍스트 규칙을 정리했다. 클래시와 기하는 Tier 1(직접 .NET API)이다. 시그니처는 설치본에서 확인했다 [관측]. 헤드리스 동작과 결과 객체의 세부 필드는 [미확인]이다.

## 어셈블리 지도

| 어셈블리 | 공개 타입 수 | 대표 타입 |
|---|---:|---|
| `Aveva.Core3D.Clasher.dll` | 10 | `Clasher`, `ClashSet`, `ClashOptions`, `ObstructionList`, `SpatialMap` |
| `Aveva.Core.Geometry.dll` | 21 | `Position`, `Line`, `Plane` |
| `Aveva.Core.Maths` | — | `D3Transform` |
| `Aveva.Core3D.CSG.dll` | 23 | `CSGTreeBuilder`, `CSGTree`, `CSGItem` |
| `Aveva.Core.Database.dll` | 168 | `DbDouble`, `DbDoubleUnits`, `DbDoubleDimension` |
| `UnitSets.dll` | 47 | `CompoundUnitsOverride`, `IUnitSetsDatabaseProvider` |
| `Aveva.CoreExt.DisplayTextRuleEngine.dll` | 8 | `IRuleExecute` |

## Clasher

### API [관측]

| 단계 | API |
|---|---|
| 옵션 | `ClashOptions.Create` |
| 장애물 목록 | `ObstructionList.Create`, `ObstructionList.AddObstructions(DbElement[])` |
| 결과 집합 | `ClashSet.Create` |
| 대상 검사 | `Clasher.Check(DbElement[], ClashOptions, ObstructionList, ClashSet)` |
| 전체 검사 | `Clasher.CheckAll(ClashOptions, ObstructionList, ClashSet)` |
| 박스 검사 | `Clasher.BoxCheck(...)` |
| 공간 맵 | `SpatialMap.BuildSpatialMap`, `SpatialMap.CheckSpatialMap`. 사전 조건 [미확인] |
| 결과 읽기 | `ClashSet.Clashes`, `ClashSet.Touches`, `ClashSet.Clearances` |

### 표준 절차

```
ClashOptions.Create  → (터치·클리어런스 포함 여부, 이격 거리 설정)
ObstructionList.Create → AddObstructions(장애물 요소 배열)
ClashSet.Create
Clasher.Check(대상 요소 배열, 옵션, 장애물, 결과)   ← 기본
  또는 Clasher.CheckAll(옵션, 장애물, 결과)         ← 사용자가 전체 검사를 요청할 때만
ClashSet.Clashes / Touches / Clearances 를 읽어 보고
```

1. **범위**: 대상은 변경했거나 사용자가 지정한 요소(PIPE·BRAN·EQUI 등)다. 장애물은 주변 분야 요소다. 장애물 범위는 [공간 쿼리](dabacon-search-spatial.md#공간-쿼리)로 좁힐 수 있다.
2. **실행**: 대형 모델의 `CheckAll`은 오래 걸린다. 제한 시간을 둔다.
3. **분류**:
   - Clashes는 관통 간섭이다.
   - Touches는 접촉이다. 일치하는 플랜지 면, 의도된 받침·서포트 접촉, 같은 브랜치 안의 연결부는 상대 요소를 읽어 "설계상 접촉"으로 설명한다.
   - Clearances는 이격 부족이다. 적용한 이격 거리(mm)를 함께 적는다.
4. **보고**: 요소 쌍(이름·refno), 유형, 위치, 판정(실제 간섭 / 설계상 접촉 / 확인 필요)을 표로 남긴다. 결과 객체의 직렬화 필드는 런타임에서 확인한다 [추론].
5. **재검사**: 수정한 뒤에는 같은 범위로 다시 검사하고 이전 결과를 갱신한다.

### UI와 PML 진입점 (참고)

| 구분 | 진입점 | Tier |
|---|---|---|
| UI 명령 키 | `AVEVA.DesignUtilities.CommandClashCheck`, `AVEVA.DesignGeneral.CommandAutoClasher`(→ `runSynonymWithArgs`, `CALLCL`) | 4 |
| PML2 | `AVACLASHER.end`(`PMLLIB/design/objects/avaclasher.pmlobj` L172). `avaclasherui.pmlfrm` L120의 initCall 대상 | 2 (등급 A) |
| PML1 | `PMLUI/des/clasher` 36개 파일 | 2 |
| Clash Manager | `cmwizard.bat`(마법사, Tier 4), `mmscmd.bat`(배치 예제 → log, `APSDFLTS`·`connection` 변수) | 4 / 3 (실험적) |
| 저장 형식 후보 | `.expsav`, `.impsav`, `.hit`, `.disp` | 의미 [미확인] |

간섭 하이라이트와 뷰포트 표시는 Tier 4다. 화면 조작 대신 위 결과 표로 보고한다.

## 기하 API

| 작업 | API [관측] | 비고 |
|---|---|---|
| 거리 | `Position.Distance`(3) | |
| 각도 | `Position.Angle` | |
| 중점 | `Position.MidPoint` | |
| 선 교차 | `Line.Intersection`(2) | 뷰포트 스냅 대신 쓴다 |
| 평면 교차 | `Plane.Intersection`(4) | |
| 좌표 변환 | `D3Transform.Transform`, `D3Transform.Inverse` | 기준 요소 좌표계와 World 사이 변환 |
| 요소 위치 | `DbElement.GetPosition`(4) | wrt 기준을 명시한다 |
| 한계 박스 | `Spatial.LimitsBox` | |

규칙은 다음과 같다.

- 두 위치는 같은 기준 좌표계로 읽은 뒤 계산한다. 기준이 다르면 `D3Transform`으로 맞춘다.
- 위치 문자열은 E3D 표기(`E x N y U z`)로 주고받는다. 방향은 `E`, `N`, `U` 등 축 표기를 쓴다.
- 결과에는 값과 단위를 함께 적는다.

PML 쪽 기하 보조는 `PMLUI/des/geom`, `PMLUI/clib/geocal`, `GPHPLANE.orientation`/`.filled`, `!!pfRotatePosition(!pos is POSITION, !angle is REAL, !origin is POSITION, !dir is DIRECTION)`에 있다.

## CSG 형상

| 작업 | API [관측] |
|---|---|
| 빌더 옵션 | `CSGTreeBuilder.CreateCSGTreeBuilderOptions` |
| 요소 형상 트리 | `CSGTreeBuilder.GetGeometry(DbElement, CSGTreeBuilderOptions)` |
| 원시 형상 | `CSGTreeBuilder.CreateBox(double, double, double)` |
| 조합 | `CSGTreeBuilder.CreateCombination(CSGOperation)` |
| 트리 항목 | `CSGTree.Items`, `CSGItem.Limits` |

- `GetGeometry`의 XML 설명은 비어 있다. 출력 트리의 의미(항목 유형, 좌표계)는 런타임에서 검증한 뒤 보고한다 [미확인].
- CSG 결과는 형상 요약(항목 수·유형·한계)으로 쓴다. 대화형 스케치·CIE 편집을 대체하는 선언형 입력으로도 쓸 수 있다.

## 질량·체적·기타 설계 코어 기능

| 기능 | 진입점 | Tier |
|---|---|---|
| 질량·무게중심·체적 | `AVEVA.DesignUtilities.CommandMassProperties`, `AVEVA.DesignGeneral.CommandDesignVolumeModelCreate`·`SubVolumeModelCreate`, HVAC `CommandHvacCentreofGravity`·`CommandHvacSurfaceAreaWeight` | 1/2. UI 의존 워크플로가 섞여 있어 PML 후보를 조사해야 한다 |
| 정합성 검사 | `AVEVA.DesignUtilities.CommandConsistencyCheck`, `PMLUI/des/query`(`ibranq`, `icompq`), `PipeCheckAddin.dll` | 2. 애드인 로딩 여부 [미확인] |
| 홀·관통부 | `AVEVA.DesignUtilities.CommandHoleManager`·`ManagedHoleReport`, PML `HMHOLETYPEMANAGER.isSelected`, `HMHOLEFINDER.clear()` | 2 |
| 템플릿 | `AVEVA.DesignTemplates.CommandTemplateSearch`, `PMLUI/des/dtmp` | 2 |
| DesignChecker | `PMLLIB/designchecker`(`CHKRUNPIPEOVERSTANOBJECT`) | 2 |
| 설계 일반 | `AVEVA.DesignGeneral.CommandCreateSite`·`CreateZone`·`DesignCopyElement`, `PMLUI/des/gen/mwrt` | 2 |

## 단위와 표시 텍스트

### 단위 [관측]

| 작업 | API |
|---|---|
| 값 변환 | `DbDouble.Convert`, `DbDouble.ConvertUnits` |
| 차원의 기본 단위 | `DbDoubleDimension.DefaultUnits` |
| 단위 목록·조회 | `DbDoubleUnits.AllUnits`, `DbDoubleUnits.GetUnits`(5) |
| 단위 집합 재정의 | `UnitSets.CompoundUnitsOverride`, `IUnitSetsDatabaseProvider` |

- 구성요소는 `UnitSets.dll`, `UnitSetsAddin.dll`, `UnitSets.xsd`다. Tier는 1/2다.
- 보고할 때는 원래 값과 단위, 변환한 값과 단위를 함께 적는다. 확인 예: 1 in → 25.4 mm.
- 길이·보어처럼 차원이 있는 속성은 프로젝트 단위 설정을 먼저 확인한다. 같은 숫자가 단위 설정에 따라 다르게 표시될 수 있다.

### 표시 텍스트 규칙

`Aveva.CoreExt.DisplayTextRuleEngine.dll`(`IRuleExecute`, 공개 타입 8), `.Model.dll`, `DisplayTextRuleEditor.dll`이 있다. 요소 표시 문자열을 규칙으로 만든다. Tier는 1/2 [추론]이다. 규칙 공급원과 적용 시점은 [미확인]이다. 규칙 편집기는 GUI 도구(Tier 4)다.

## 그래픽 API의 경계

`Aveva.Core3D.Graphics`(공개 타입 39)의 `View3D`·`DrawList` 계열은 그래픽 장치가 필요할 수 있다. 이 스킬의 자동화 범위에 넣지 않는다. 뷰포트 확인이 필요한 결과는 요소 쌍·좌표·한계 박스 같은 수치로 보고하고, 화면 확인은 사용자에게 맡긴다.
