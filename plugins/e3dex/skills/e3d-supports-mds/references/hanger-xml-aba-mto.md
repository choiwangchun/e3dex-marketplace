# 외부 행거 XML · MDS ABA 도면 · MTO · 기본값

명령 키·PML 객체·.NET 타입은 E3D 2.10 설치본 정적 근거다. 세션에서 존재를 확인한 뒤 호출하고, 실모델 작업은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 외부 행거 XML 인터페이스

### 구성 파일

설치 폴더의 `HangerInterfaceConfiguration.xml`이 외부 행거 설계 프로그램과의 연동을 정의한다. 구조는 `Interfaces` → `Interface(id)`이고, 각 인터페이스 아래에 다음 요소가 있다.

- `Description`, `ExePath`, `LegacyFormat`
- `LoadDataAttributes` → `LoadAttribute`(`LoadAttributeName`, `LoadAttributeDescription`, `LoadAttributeElementType`)
- `HangerConfiguration` → `HangerType`(`HangerTypeNumber`, `HangerTypeDescription`, `HangerTypeConnectivity`, `HangerTypeXyOffsets`, `HangerConnectionGtypes`)

| `Interface id` | `Description` | 하중 저장 속성 | 저장 요소 |
|---|---|---|---|
| `CPL` | WitchHanger 4 | `:mdsLoad`(Normal), `:mdsELoad`(Emergency), `:mdsFLoad`(Failure), `:mdsHLoad`(Hydro) | `ANCI` |
| `LISEGA` | Licad 9 | `:ustForces[1]`(Normal), `[2]`(Emergency), `[3]`(Failure), `:ustMovement[1]`(Horizontal), `[2]`(Lateral), `[3]`(Vertical) | `SUPPO` |
| `LISEGA10` | Licad 10 | `LISEGA`와 같다 | `SUPPO` |
| `PSL` | PS Designer 1 | `CPL`과 같다(`:mdsLoad`·`:mdsELoad`·`:mdsFLoad`·`:mdsHLoad`) | `ANCI` |

**인터페이스에 따라 하중을 읽고 쓸 요소가 다르다.** WitchHanger·PS Designer는 앤실러리(`ANCI`)의 `:mds*Load` UDA를 쓰고, Licad는 서포트(`SUPPO`)의 `:ustForces`/`:ustMovement` 배열을 쓴다. 내보내기 전에 선택한 인터페이스의 속성이 대상 요소에 정의돼 있고 값이 채워졌는지 조회한다. 값이 비어 있으면 0으로 채우지 말고 누락 목록으로 보고한다.

`HangerType`마다 연결 방식(`HangerTypeConnectivity`, 예: `UD`)과 접속 가능한 철골 단면 GTYPE 목록(`HangerConnectionGtypes`)이 있다. `CPL` 정의를 예로 들면, 1번 “Single Hanger To Single Beam”은 `BEAM`, `PFI`, `BOX`, `RTUB`, `PLAT` 등에, 6번 “Pedestal Support”는 `FLOOR`, `PANE`에 붙는다. 행거를 붙일 철골의 GTYPE이 목록에 있는지 먼저 확인한다.

`ExePath`는 각 사업장의 외부 프로그램 설치 위치다. 실제 실행 경로는 사용자 환경에서 확인하고, 문서나 보고서에 로컬 경로를 옮겨 적지 않는다.

### 진입점

| 구분 | 진입점 |
|---|---|
| .NET | `Aveva.Supports.Implementation.HangerInterfaceXML.HangerInterfaceIo`: `.ctor(string)`, `SetInterfaceNameAndType(string)`, `CheckOutputFolderStructure()`, `GetBuildCommands()`, `GetExeBitmapPath(string)`, `Start(PMLNetAny, bool, Hashtable, string, string, string, bool, Hashtable)` |
| 명령 키 | `AVEVA.MDS.CommandWitchHanger`(`setdb`, 폼 `mdsPrint`), `AVEVA.MDS.CommandWitchHangerPrint`, `AVEVA.MDS.CommandCreateHangerType`(`mdsCheckInterface`) |
| UDA 정의 | 행거용 UDA(`:mds*Load`, `:ustForces` 등)의 생성·변경은 Lexicon(전담 Admin 영역, Tier X) 작업이므로 에이전트가 실행하지 않는다. 조회만 수행하고 누락 시 관리자에게 요청한다. |

### 작업 순서

1. **인터페이스를 고른다.** `SetInterfaceNameAndType`에 쓸 id(`CPL`·`LISEGA`·`LISEGA10`·`PSL`)를 사용자에게 확인한다.
2. **하중을 확인한다.** 위 표의 속성으로 대상 서포트의 하중·변위를 조회해 누락을 찾는다.
3. **출력 폴더를 검사한다.** `CheckOutputFolderStructure()`가 `FALSE`이면 내보내지 않고 폴더 조건을 보고한다.
4. **내보낸다.** `Start(...)`로 실행한다. 외부 프로그램을 띄우는 동작이므로 사용자가 요청한 경우에만 수행한다.
5. **결과를 반영한다.** 외부 프로그램이 돌려준 결과를 다시 읽는다. 반영할 서포트 목록과 변경 내용을 먼저 보여 주고 승인을 받은 뒤 갱신한다.

## 2. MDS ABA 도면과 MTO

| 구분 | 진입점 |
|---|---|
| Draw Addin | `MDSABA`(`APPDRAMDSABA`, `APPDRAMDSABA.modifyForm()`), Draw 키 `AVEVA.Draw.Commandmdsdrafting` |
| 도면 목록 | `AVEVA.MDS.CommandDrawlist` → `MDSFINDSUPPORTS`, 폼 `mdsMdsAdp` |
| 부품 MTO | `MDSABAMTOCOMP`(`PMLLIB/supports/draft/objects/MdsAbaMtoComp.pmlobj`): `.mdsabamtocomp(!area is DBREF, !view is DBREF)`, `.mdsabamtocomp(!supname is DBREF)`, `.positions(!area is DBREF)`, `.setLastLine(!position is STRING)` |
| 철골 MTO | `MDSABAMTOSTEEL`(`MdsAbaMtoSteel.pmlobj`): `.mdsabamtosteel(!supname is DBREF, !view is DBREF)`, `.mdsabamtosteel(!view is DBREF)`, `.positions(!view is DBREF)`, `.setLastLine(!position is STRING)` |
| 기본값 재로드 | `!!mdsreloaddefs`(`MdsAbaSupport.pmlobj`) |
| 배관 리포트 | `MDSPIPEREPORT`(`PMLLIB/supports/design/objects/mdspipereport.pmlobj`): `.outputheader(!type is STRING)`, `.getpipedata()` |
| ISO 설정 | `AVEVA.MDS.CommandIsometricSettings`(폼 `mdsmtoc`). `AVEVA.Supports.Presentation.Browser` Addin은 Design과 Isodraft에 모두 등록돼 있다. |

### 작업 순서

1. **대상을 정한다.** ABA 영역(`!area`)·뷰(`!view`) 또는 개별 서포트(`!supname`)를 정한다. `CommandDrawlist`로 도면에 들어갈 서포트를 먼저 찾는다.
2. **MTO를 뽑는다.** 부품 MTO는 `MDSABAMTOCOMP`, 철골 MTO는 `MDSABAMTOSTEEL`로 만든다. 표 위치는 `positions`·`setLastLine`이 정한다.
3. **대조한다.** 도면 대상 서포트 수와 MTO 행의 서포트 수를 비교한다. 빠진 서포트는 Health Check 결과나 저장 영역을 확인해 원인을 적는다.
4. **배관별로 정리한다.** 배관별 서포트 목록이 필요하면 `MDSPIPEREPORT.getpipedata()`와 `.outputheader(type)`를 쓴다.

## 3. Paragon·MDU 기본값과 표준

| 구분 | 진입점 |
|---|---|
| Paragon (관리자 전용) | Paragon 쪽 MDS 기본값·MDU DB 구성은 전담 카탈로그/Admin 영역(Tier X)이므로 에이전트가 진입·수정하지 않는다. |
| Design 측 MDU 선택 | `AVEVA.MDS.CommandMdsMduDatabase`(`setMduDb`) |
| 응용 기본값 | `AVEVA.MDS.CommandApplicationDefaults`(폼 `mdsOptionsForm`, `mdsreloaddefs`), 사이트 `/MDS/ATTA/DEFAULTS` |
| 표준 목록 | `MDSSTANDARDS.getAvailableStds(!type, !varToSet)` 및 유형별 setter(`setft`, `setrt`, `setct`, `setHvac` 등) |
| 데이터 | `asso_products/MDS`(3,353개, `.pmldat` 3,109개: atta 2,682·structure 116·updates 267 등). 기본값 검사기는 `pre-condition.txt`·`superseded.txt`를 쓴다. |
| 치수 표현 | `SupportConfiguration.xml`(`Aveva.Supports.Presentation.DimensionControl`: Mapping 871·Representation 543·Image 537). `Vendor-UA` XML은 지원 품목 → `representationId` → PNG로 연결된다. |

기본값·MDU DB·Paragon 품목을 바꾸면 프로젝트 전체 서포트에 영향이 간다. 이 스킬에서는 현재 값의 조회와 차이 보고까지만 하고, 변경은 관리자에게 요청한다.
