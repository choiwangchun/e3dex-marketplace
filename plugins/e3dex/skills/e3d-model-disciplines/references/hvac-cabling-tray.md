# HVAC · 케이블 트레이 · 케이블링 시스템

명령 키와 PML 이름은 E3D 2.10 설치본 정적 근거다. 세션에서 존재를 확인한 뒤 호출하고, 실모델 작업은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## HVAC

### 진입점

Addin은 `HVACADV / HVAC`(`APPHVACADV`, `CALLHV` → `%PMLUI%/des/HVACADV/$S1`)이고 UIC는 `AVEVA.Design.hvac.uic`다. `des/hvacadv`에는 매크로 754개(폼 301개)가 있지만 PML2 후보는 4개뿐이다. 자동화는 대부분 PML1 매크로를 거친다.

| 작업 | `AVEVA.HVACDesigner.*` 키 | PML |
|---|---|---|
| 생성·수정 | `CommandcreateHvac`, `CommandmodifyHvac` | 컴포넌트 검증 PML1 `PMLUI/des/hvacadv/mvalidcompcr` |
| 분할·나눔 | `CommandsplitHvac`, `CommandHvacDivide` | `HVACSPLITMANAGER.setPlane`. 폼 `hvacsplitting.pmlfrm`의 평면 방향은 `GPHPLANE.orientation`으로 정한다. |
| 브랜치 병합 | `CommandmergeBranches` | — |
| 기본값·그리드·간격 표시 | `CommandHvacDuctworkDefaults`, `CommandHvacGrid`, `CommandShowGaps` | 헤드 폭 속성 검사 `HVACCONTROL.testHeadWidthAttributes` |
| 어셈블리·스펙 | `CommandHvacassemblymgr`, `CommandHvacSpecificationGenerator` | 티 생성 `HVACASSEMBLY.buildtee` |
| 스풀 | `CommandHvacSpool` | — |
| 표면적·중량·무게중심 | `CommandHvacSurfaceAreaWeight`, `CommandHvacCentreofGravity` | — |
| 관통부 | `CommandHvacCreatePenetration` | [홀·관통부 관리](fab-terrain-mining-holes.md#홀관통부-관리-hole--penetration) |
| 컨텍스트 탭 | `AVEVA.Hvac.CommandContextTab` | — |

### 작업 기준

1. **스펙과 기본값**: 덕트 스펙과 덕트 기본값(형상, 크기, 단열)을 먼저 확인한다. 스펙이 없으면 `CommandHvacSpecificationGenerator` 사용 여부를 사용자에게 묻는다.
2. **브랜치 연결**: 각 브랜치의 헤드·테일 접속 대상(장비 노즐, 다른 브랜치)을 정한다. 생성 후 `CommandShowGaps`에 해당하는 간격 검사로 끊긴 곳을 찾는다.
3. **분할**: 분할 평면은 위치(예: `E 0 N 0 U 1000`)와 법선 방향(예: `U`)으로 명시한다. 화면 픽은 쓰지 않는다. 분할 후 양쪽 브랜치의 연결과 스풀 경계를 다시 읽는다.
4. **병합**: 같은 스펙·크기·방향으로 이어지는 브랜치만 병합한다. 병합 후 헤드·테일 참조를 다시 확인한다.
5. **스풀·중량**: 스풀은 운반·설치 단위로 나눈다. 행거 배치 전에 표면적·중량과 무게중심을 산출해 서포트 담당([e3d-supports-mds](../../e3d-supports-mds/SKILL.md))에 넘긴다.

## 케이블 트레이 (Cable Tray)

### 진입점

Addin은 `CABL / CABLE TRAY`(`APPCABL`, `CALLC`)이고 `des/cabl`에 매크로 68개(폼 15개, `fconnctb`)가 있다.

| 작업 | `AVEVA.CableTray.*` 키 |
|---|---|
| 트레이·브랜치 생성·수정 | `CommandCableTrayCreate`, `CommandBranchCreate`, `CommandBranchModify`, `CommandBranchConnectionModify` |
| 채움 | `CommandBranchFill` |
| 컴포넌트 | `CommandComponentsCreate`, `CommandComponentConnect`, `CommandComponentRouteModify`, `CommandComponentSwapBranch` |
| 스펙·옵션 | `CommandSpecModify`, `CommandChooseOptions` |
| 데이터 가져오기 | `CommandImportCableTrayData` |

### 자동화 한계

케이블 트레이에는 PML2 후보가 없고 PML1도 범위 내 후보가 0/68이다. 컴포넌트 선택 루틴 `cblChooseTrayComponent`도 해석되지 않았다. 따라서 다음 순서로 다룬다.

1. **조회·검증은 수행한다.** 트레이·브랜치·컴포넌트를 유형별로 수집해 스펙, 연결, 경로, 간섭을 확인한다.
2. **생성·수정은 사용자가 E3D에서 위 명령으로 수행하도록 안내한다.** 필요한 브랜치 시작·끝 위치, 폭·높이, 스펙, 경로점을 표로 정리해 넘긴다.
3. **완료 후 다시 조회한다.** 브랜치 연결과 채움(`CommandBranchFill`) 결과를 확인하고 케이블링 시스템의 채움률 검사로 넘긴다.

## 케이블링 시스템 (Cabling System)

### 진입점

Addin은 `CABLINGSYSTEM`(`APPCABLINGSYSTEM`)이고 UIC는 `AVEVA.Design.cabling.uic`다.

| 작업 | `AVEVA.CablingSystem.*` 키 | PML |
|---|---|---|
| 케이블 | `CommandCableCreate`, `CommandCableModify`, `CommandCableSegmentModify`, `CommandCopyCable` | 폼 `cblCable.pmlfrm`의 스펙 선택(`specPick`) → `STCHOOSEDATA.getSelTabs()` |
| 번들 | `CommandBundleCreate` | — |
| 케이블웨이 | `CommandCablewayCreate`, `CommandCablewayBranchCreate`, `CommandMergeBranch`, `CommandReverseBranch` | — |
| 노드 | `CommandRouteNodeCreate`, `CommandPullNodeCreate`, `CommandControlNodeCreate`, `CommandRouteAttachmentCreate` | — |
| 풀 피트 | `CommandCablingSystemPullpits` | — |
| 채움률·체적 | `CommandFillLevelCheck`, `CommandCableTrayVolumes` | 트레이 재질 적용 `CBLAPPLYTRAYMATERIAL.getNearestAngle` |
| 가져오기·내보내기·목록 | `CommandImportCables`, `CommandExportCables`, `CommandListCables` | 케이블 목록 헤더 `CABLELOADER.getHeadings`, 리포트 템플릿 `cable-report.rep` |
| 재질 | `CommandMaterialCreate` | — |
| 경고 | — | `CABLEALERT.cableAlert()` |

### 작업 기준

1. **케이블 목록**: 가져오기 전에 `CABLELOADER.getHeadings`로 목록의 열 이름을 확인한다. 열이 맞지 않으면 가져오지 않고 차이를 보고한다.
2. **케이블웨이 경로**: 시작·끝 장비와 경유 트레이 브랜치를 정한다. 경로 노드는 좌표나 트레이 요소 참조로 지정한다.
3. **번들·풀 노드**: 같은 경로를 쓰는 케이블은 번들로 묶는다. 당기기 길이와 굽힘이 큰 구간에는 풀 노드나 풀 피트를 둔다.
4. **채움률 검사**: 라우팅 후 `CommandFillLevelCheck`를 수행한다. 한계를 넘는 트레이 구간은 위치와 초과율을 표로 보고한다. 트레이 확장·추가가 필요하면 트레이 생성 절차로 돌아간다.
5. **경고 확인**: `CABLEALERT.cableAlert()`가 돌려준 메시지를 케이블별로 정리한다. 경고 항목의 의미는 메시지 원문으로 판단하고, 원문에 없는 내용을 추정해 덧붙이지 않는다.
6. **보고**: 케이블 수, 미라우팅 케이블, 채움률 초과 구간, 내보낸 파일과 용도를 적는다.
