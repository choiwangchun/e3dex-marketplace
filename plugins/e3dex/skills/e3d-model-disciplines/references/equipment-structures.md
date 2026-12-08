# 장비와 구조 모델링

명령 키와 PML 이름은 E3D 2.10 설치본 정적 근거다. 세션에서 존재를 확인한 뒤 호출하고, 실모델 작업은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 장비 (Equipment)

### 진입점

| 기능 | UIC 명령 키 | PML / 기타 |
|---|---|---|
| 표준·라이브러리 장비 생성 | `AVEVA.Equipment.CommandCreateStandard`, `CommandCopyFromLibrary` | 템플릿: `AVEVA.DesignTemplates.CommandTemplateSearch`·`CommandQueryTemplateProperties`, Addin `DTMP / DESIGN TEMPLATES`(`CALLTMP`), `PMLUI/des/dtmp` |
| 요소·서브 요소 | `CommandElementCreate`, `CommandSubElementCreate` | — |
| 노즐 생성·수정 | `CommandNozzleCreate`, `CommandNozzleModify` | 표준 노즐 PML1 `PMLUI/des/equi/inozstd` |
| 원점 수정 | `CommandModifyOrigin` | — |
| 어셈블리 정의 | — | `EQUASSBUILDER`, `EQUASSDEFINITION.clear()`, `EQUASSMEMBER.setReferencePlane(!refPlaneIndex is REAL)` |
| 전기 컴포넌트·연관 | `CommandElectricalComponentCreate`, `CommandAssociation` | — |
| 관통부 | `AVEVA.Equipment.CommandPenetration` | [홀·관통부 관리](fab-terrain-mining-holes.md#홀관통부-관리-hole--penetration) |
| 외부 형상 가져오기 | `CommandEquipmentDGNImplant`, `CommandEquipmentSTLImplant` | `ImPLANT-STL.exe <stl> [-b] [-o <out>] [-r <report>] [-batch]`(STL → Design 매크로), `ImPLANT-I2.exe -i -o -m`(DGN → E3D 매크로) |
| 내보내기·리포트 | `CommandExportDGN`, `CommandExportDXF`, `CommandExportMEI`, `CommandMechanicalInterface`, `CommandEquipmentReport` | — |

Addin은 `EQUI / EQUIPMENT`(`APPEQUI`, `CALLE`)이고 `PMLUI/des/equi` 아래 매크로 243개(폼 75개)가 있다. PML2 후보는 25개라서 대부분의 장비 편집은 PML1 매크로나 명령 키를 거친다.

### 작업 기준

1. **계층**: `EQUI` 아래에 `SUBE`(필요 시)와 프리미티브(`BOX`, `CYLI`, `CONE`, `DISH`, `SNOU`, `PYRA`, `EXTR` 등), 노즐(`NOZZ`)을 둔다. 템플릿·라이브러리 장비가 있으면 그것을 우선 쓰고 새로 그리지 않는다.
2. **원점과 방향**: 장비 원점은 기초·앵커 기준점과 맞춘다. 원점을 옮길 때는 `CommandModifyOrigin`을 쓴다. 그래야 하위 요소의 월드 위치가 바뀌지 않는다.
3. **노즐**: 구경·등급·면 형상은 노즐 카탈로그 품목(`CATR`)으로 정한다. 접속면 위치·방향을 다시 읽어 배관 담당과 공유한다. 노즐 이동이나 규격 변경은 연결 배관에 영향을 주므로 [e3d-pipe-design](../../e3d-pipe-design/SKILL.md)의 변경 인폼 절차와 함께 진행한다.
4. **어셈블리 정의**: 반복 장비는 `EQUASSDEFINITION`으로 구성원을 정의하고 `EQUASSMEMBER.setReferencePlane`으로 기준면을 지정한다. 그다음 `EQUASSBUILDER`로 생성한다. 기준면 인덱스는 실수(`REAL`) 인자다.
5. **검증**: 간섭, 질량·무게중심(`AVEVA.DesignUtilities.CommandMassProperties`), 노즐 접속면을 다시 읽는다.

## 구조 (Structures)

### Addin과 PMLUI

| Addin | 호출 | 범위 |
|---|---|---|
| `STLWRK / STRUCTURES` | `CALLSTL` → `%PMLUI%/des/STLWRK/$S1` | 시작 시 `STLWRK`·`PANEL`·`CIVIL` INIT를 함께 로드. `des/stlwrk` 207개(폼 45개) |
| `PANEL / Plates` | `CALLPLT` | 판넬·플레이트. `des/panel` 122개 |
| `CIVIL / WALLS & FLOORS` | `CALLCIV` | 벽·바닥. `des/civil` 48개 |
| ASL Modeller | `CALLAC` | 계단·사다리·핸드레일. `des/access` 343개 |

.NET 측 진입점은 `Aveva.Interaction.Structural.dll`, UIC는 `AVEVA.Design.steelwork.uic`다.

### 명령 키

| 작업 | `AVEVA.Steelwork.*` 키 |
|---|---|
| 구조·프레임·그리드 | `CommandCreateStructure`, `CommandCreateFramework`, `CommandCreateSubFrame`, `CommandCreateGrid`, `CommandLockGridPlane` |
| 접합 | `CommandConnectSection`, `CommandDisconnectSection`, `CommandConnectPanel`, `CommandAutomaticJointSelection`, `CommandJointList` |
| 피팅·홀·관통부 | `CommandCreateCompoundFitting`, `CommandCreateFittingHole`, `CommandCreateHole`, `CommandCreatePenetration` |
| 판넬·재질·도면 기본값 | `CommandCheckBoundedPlate`, `CommandModifyMaterial`, `CommandDraftEdgeDefaults` |

### PML 진입점

| 대상 | 진입점 | 비고 |
|---|---|---|
| 계단 | `ASLOSTAIR.isModify()`, `ASLOSTAIRCONFIGS.clear()` | `PMLLIB/slh`. `ASLOSTAIRPRESENTER` 같은 presenter 객체는 UI 쪽이므로 자동화 경로에서 쓰지 않는다. |
| 사다리 | `ASLOSTEPLADDER.isModify()`, 폼 `aslfstepladder` | 높이 보조 `!!aslSctnHeight`, 중점 `!!consMidPoint` |
| 브레이싱 | `steelbracing.pmlfrm`의 `gapTypes` 콜백 → `EDGPICKTYPE.stdElement` | `PMLLIB/structural`. 화면 픽 대신 대상 부재 참조를 명시한다. |
| 클래딩 데이터 | PML1 `PMLUI/des/stlwrk/dcladat`(`CALLSTL`) | — |
| 구조 해석 연계 | `AVEVA.SAI` IMPORT(`PMLLIB/sai`) | — |
| 가공 색상 | `FABAUTOCOLOUR.fabautocolour()`(`PMLLIB/fab`) | Steel Fabricator `fab.exe`는 설치본에 없으므로 Design 세션 PML로만 실행한다. |

### 작업 기준

1. **계층과 부재 유형**: `STRU` → `FRMW` → `SBFR` 아래에 부재를 둔다. 직선·곡선 부재는 `GENSEC`(경로 `SPINE`/`POINSP`)를 쓴다. 기존 모델이 `SCTN`(`POSS`/`POSE`)을 쓰면 같은 유형을 유지한다. 판은 `PANE`, 벽·바닥은 CIVIL 요소로 만든다.
2. **프로파일**: 프로젝트 구조 스펙에 있는 단면만 쓴다. 스펙에 없는 크기는 만들지 않고 보고한다. 방향(β각)과 정렬점(justification)은 인접 부재와 같은 기준으로 맞춘다.
3. **접합**: 부재를 만든 뒤 `CommandConnectSection` 또는 `CommandAutomaticJointSelection`으로 접합한다. `CommandJointList`로 미접속 단부가 없는지 확인한다. 끝단을 옮기면 접합을 다시 확인한다.
4. **계단·사다리·핸드레일**: 층고, 발판 레벨, 진입 방향을 먼저 확정한다. 그다음 ASL 객체로 생성·수정하고 첫 단과 상부 착지부를 기존 발판·보와 대조한다.
5. **브레이싱**: 대상 부재 두 개와 간격 유형을 지정한다. 간격 유형은 `gapTypes`에서 고른다. 생성 후 기존 배관·덕트 통로와 간섭하는지 본다.
6. **상호운용**: SDNF는 `pdms2sdnf.exe`/`sdnf2pdms.exe`를 쓴다. 매개변수 파일 1개를 받고 `SDNF_env.bat` 환경이 필요하다. Bocad는 `Aveva2Bocad.exe`/`Bocad2Aveva.exe`를 쓰며 역시 매개변수 파일을 받는다. 단면 매핑의 `AVMapConverter.exe`는 GUI 도구라 무인 실행 계약이 확인되지 않았다.
7. **검증**: 간섭, 미접속 단부, 질량을 확인한다. 철골 위에 서포트·발판을 얹는 경우에는 하중 경로와 접촉면까지 확인한다. 서포트 자체는 [e3d-supports-mds](../../e3d-supports-mds/SKILL.md)로 넘긴다.
