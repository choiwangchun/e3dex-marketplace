---
name: e3d-model-disciplines
description: AVEVA E3D에서 장비·구조(Steelwork, Plates, Walls & Floors, 계단·사다리·핸드레일)·HVAC·케이블 트레이·케이블링 시스템·배관 가공·지형·마이닝·거주구와 어셈블리·홀 관리 모델을 생성·수정·검증할 때 사용한다. 분야별 UIC 명령 키, Addin 호출 별칭, PML2/PML1 진입점을 찾아 요청 범위를 모델에서 수행하고 질량·무게중심·정합성·간섭 검사로 마무리한다. 배관 루팅은 e3d-pipe-design, 서포트는 e3d-supports-mds가 맡는다.
---

# E3D 분야별 모델링 (Model Disciplines)

분야마다 소유 계층, 진입점, 자동화 가능 수준이 다르다. 작업 전에 **어느 분야 요소를 어느 소유 위치에 만들고, 어떤 진입점으로 만들며, 무엇으로 검증할지** 정한다. 실모델 조회·변경은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)에 따라 수행한다.

이 문서의 명령 키·PML 이름·호출 별칭은 E3D 2.10 설치본의 정적 분석에서 확인한 값이다. 프로젝트 사용자화로 바뀔 수 있으므로 세션에서 존재를 확인한 뒤 호출한다. 확인되지 않은 진입점은 추측해서 부르지 않고 대체 경로와 함께 보고한다.

## 범위와 위임

| 요청 | 담당 |
|---|---|
| 배관 생성·루팅, 스펙 대조, 밸브·드레인, ISO 경고 | [e3d-pipe-design](../e3d-pipe-design/SKILL.md) |
| 배관·HVAC·케이블웨이 서포트(MDS, 행거, 사내 표준 서포트) | [e3d-supports-mds](../e3d-supports-mds/SKILL.md) |
| 장비·구조·HVAC·트레이·케이블·가공·지형·마이닝·거주구·홀 | 이 스킬 |

배관 가공(NC 데이터, 스풀 도면 삽입)은 이 스킬이 맡는다. 가공 대상 배관의 루팅·스펙이 바뀌어야 하면 먼저 e3d-pipe-design으로 정리한다. 서포트가 얹힐 철골을 새로 세우는 일은 이 스킬이 맡고, 서포트 자체는 e3d-supports-mds로 넘긴다.

## 분야별 시작점

| 분야 | Addin · 호출 별칭 | 대표 명령 키 | 재사용 PML 진입점 | 자동화 | 상세 |
|---|---|---|---|---|---|
| 장비 | `EQUI`(`APPEQUI`, `CALLE`) | `AVEVA.Equipment.CommandCreateStandard`, `CommandNozzleCreate` | `EQUASSBUILDER`, `EQUASSMEMBER.setReferencePlane`, PML1 `des/equi/inozstd` | Tier 2 | [장비·구조](references/equipment-structures.md#장비-equipment) |
| 구조 | `STLWRK`(`CALLSTL`), `PANEL`(`CALLPLT`), `CIVIL`(`CALLCIV`), ASL(`CALLAC`) | `AVEVA.Steelwork.CommandCreateFramework`, `CommandConnectSection` | `ASLOSTAIR.isModify`, `steelbracing.pmlfrm`, PML1 `des/stlwrk/dcladat` | Tier 2 | [장비·구조](references/equipment-structures.md#구조-structures) |
| HVAC | `HVACADV`(`APPHVACADV`, `CALLHV`) | `AVEVA.HVACDesigner.CommandcreateHvac`, `CommandsplitHvac` | `HVACSPLITMANAGER.setPlane`, PML1 `des/hvacadv/mvalidcompcr` | Tier 2(PML1 중심) | [HVAC·케이블·트레이](references/hvac-cabling-tray.md#hvac) |
| 케이블 트레이 | `CABL`(`APPCABL`, `CALLC`) | `AVEVA.CableTray.CommandBranchCreate`, `CommandBranchFill` | PML2 후보 없음 | Tier 2/4 | [HVAC·케이블·트레이](references/hvac-cabling-tray.md#케이블-트레이-cable-tray) |
| 케이블링 시스템 | `CABLINGSYSTEM`(`APPCABLINGSYSTEM`) | `AVEVA.CablingSystem.CommandCableCreate`, `CommandFillLevelCheck` | `CABLEALERT.cableAlert`, `CABLELOADER.getHeadings` | Tier 2 | [HVAC·케이블·트레이](references/hvac-cabling-tray.md#케이블링-시스템-cabling-system) |
| 배관 가공 | `PipeFabricationAddin.dll`(Design·Spooler) | `AVEVA.Pipework.CommandFabMachineMgr`, `CommandFabMachineNCs` | `!!pfRotatePosition`, `comAutoName.pmlfnc` | Tier 2 | [가공·지형·마이닝·홀](references/fab-terrain-mining-holes.md#배관-가공-pipe-fabrication) |
| 홀·관통부 | `HMAPPLICATION / Holes` | `AVEVA.DesignUtilities.CommandHoleManager` | `HMHOLETYPEMANAGER.isSelected`, `HMHOLEFINDER.clear` | Tier 2 | [가공·지형·마이닝·홀](references/fab-terrain-mining-holes.md#홀관통부-관리-hole--penetration) |
| 지형 | `TERRAIN` | `AVEVA.Terrain.CommandTerrainWorldCreate`, `CommandSurfaceCreate` | `TERRAINDEFINITION.createTerrainDefinition` | Tier 2 | [가공·지형·마이닝·홀](references/fab-terrain-mining-holes.md#지형-terrain) |
| 마이닝 | `MININGMETALS` | `AVEVA.Mining.CommandConveyorCreate`, `CommandPulleySupportCreate` | `MMMCONVEYOR.imperialUnitsDefaults` | Tier 2 | [가공·지형·마이닝·홀](references/fab-terrain-mining-holes.md#마이닝-mining) |
| 거주구·어셈블리 | Paragon `ACCO`(`APPCATACCO`), `PMLLIB/assembly` | `AVEVA.rooms.CommandCatalogueTab` | `PROFILESELECTION.profileData`, `assyBendLength` | Tier 2 | [가공·지형·마이닝·홀](references/fab-terrain-mining-holes.md#거주구어셈블리-accommodation--assembly) |

자동화 수준은 다음 순서로 고른다. **PML2 객체 메서드 → PML1 매크로(호출 별칭 경유) → UIC 명령 키 재생** 순이다. 케이블 트레이는 PML2 후보가 없고 PML1 범위 내 후보도 0/68이다. 트레이 생성·수정은 사용자가 E3D에서 직접 수행하도록 안내하고, 자동화 범위는 조회와 검증으로 한정한다.

## 요청에 따른 시작점

| 사용자가 원하는 일 | 먼저 할 일 | 마무리 기준 |
|---|---|---|
| “장비 세우고 노즐 달아줘” | 템플릿·라이브러리 장비와 노즐 카탈로그 품목을 조회한다. | 장비 원점과 노즐 접속면의 좌표·방향·구경을 다시 읽어 배관 담당에 넘긴다. |
| “장비 받칠 철골·플랫폼 만들어줘” | 하중 위치, 기초·기존 철골 레벨, 구조 스펙 프로파일을 확인한다. | 미접속 단부, 간섭, 질량을 확인한다. |
| “계단·사다리·핸드레일 달아줘” | 층고, 착지 레벨, 진입 방향을 확정한다. | 첫 단과 상부 착지부를 기존 발판·보와 대조한다. |
| “덕트를 나누거나 합쳐줘” | 분할 평면의 위치·법선을 정하고, 병합 대상의 스펙·크기가 같은지 확인한다. | 양쪽 브랜치의 연결과 간격 검사 결과를 제시한다. |
| “트레이 채움률 넘는 곳 찾아줘” | 케이블 라우팅 상태와 경유 트레이 브랜치를 조회한다. | 초과 구간의 위치와 초과율을 표로 제시한다. |
| “벽·바닥 관통부 홀 만들어줘” | 관통하는 요소·관통되는 요소, 보온 포함 외곽, 홀 유형을 확인한다. | 홀 리포트에서 상태를 다시 읽는다. |
| “굽힘 NC 데이터 뽑아줘” | 루팅·`SHOP` 확정 여부와 등록된 가공 기계를 확인한다. | 스풀별 결과를 다시 읽고 내보낸 파일과 용도를 적는다. |
| “지형 서피스 갱신해줘” | 측량 데이터의 좌표계·단위를 프로젝트 기준과 대조한다. | 서피스, 등고선, 주석이 모두 갱신됐는지 확인한다. |

## 한 분야 요소를 처음부터 만들 때

1. **범위를 잡는다.** 프로젝트·MDB·쓰기 가능한 DB, 대상 SITE·ZONE과 소유 요소, 신규인지 수정인지 확인한다. 이미 있는 요소는 이름과 소유자를 다시 읽어 재사용한다.
2. **기준 데이터를 확인한다.** 장비 템플릿, 구조 프로파일 스펙, HVAC 스펙, 트레이 스펙, 케이블 재질 같은 카탈로그·스펙 품목이 실제로 있는지 조회한다. 없으면 임의 품목으로 대체하지 않고 누락 품목을 보고한다.
3. **입력을 명시한다.** 폼에서 읽던 값은 파라미터로 정리한다. 뷰포트 픽 입력은 요소 참조, `E/N/U` 좌표, 방향으로 바꾼다. 자동화 경로에서 `show !!form`, `PML RELOAD FORM`, `loadForm`은 실행하지 않는다.
4. **생성·수정한다.** 분야별 상세 문서의 절차와 속성 목록을 따른다. 한 번에 한 소유 단위로 만들고 매 단위마다 다시 읽는다.
5. **검증하고 돌려준다.** 아래 검증 표를 적용하고 변경 요소, 사용 진입점, 검사 범위, 남은 문제, 저장 여부를 짧게 적는다.

## 검증 기준

| 검사 | 진입점 | 적용 |
|---|---|---|
| 간섭 | `Aveva.Core3D.Clasher` `Clasher.Check`·`CheckAll`, `AVEVA.DesignUtilities.CommandClashCheck` | 새 요소와 인접 분야 요소 사이의 간섭. 의도된 접촉(받침, 접속면)은 상대 요소를 확인해 구분한다. |
| 질량·무게중심·체적 | `AVEVA.DesignUtilities.CommandMassProperties`, `AVEVA.HVACDesigner.CommandHvacCentreofGravity`·`CommandHvacSurfaceAreaWeight` | 장비 반입, HVAC 중량, 리프팅 검토 |
| 정합성 | `AVEVA.DesignUtilities.CommandConsistencyCheck`, `PipeCheckAddin.dll` | 연결·참조 누락, 끊긴 브랜치 |
| 설계 규칙 | `PMLLIB/designchecker`(`CHKRUNPIPEOVERSTANOBJECT`) | 프로젝트에 설정된 체커가 있을 때 |
| 홀 상태 | `AVEVA.DesignUtilities.CommandManagedHoleReport` | 관통부를 만들거나 옮긴 뒤 |

상세 기준은 [모델 코어 검사](references/fab-terrain-mining-holes.md#모델-코어-검사-model-core-checks)에 있다.

짧게 답할 때는 **변경한 요소와 위치 → 검사 범위와 결과 → 남은 문제와 저장 상태** 순서로 쓴다. 예: “EQUI P-101 원점 이동, 노즐 N1·N2 접속면 재확인. 주변 철골과 간섭 미검출. 연결 배관 2개는 재접속 필요, 미저장.”

## 도중에 조건이 바뀌면

장비 이동은 노즐 접속면과 연결 배관부터, 철골 변경은 그 위의 서포트·발판·관통부부터 다시 본다. 영향받은 배관은 e3d-pipe-design, 서포트는 e3d-supports-mds 기준으로 다시 검토한다. 세션이 끊기거나 일부만 생성됐으면 현재 모델에서 이미 반영된 요소를 먼저 찾아 남은 작업만 이어간다.

스킬 호출만으로 claim, 프로젝트 저장, 다른 팀 소유 요소 변경 권한이 생기지는 않는다. Steel Fabricator(커널 모듈 105)의 `fab.exe`는 설치본에 없으므로 구조 가공 기능은 Design 세션의 PML로만 다룬다. Marine 계열(HullDesign·MarineDrafting) 기능은 확인된 실행 파일이 없어 이 스킬에서 다루지 않는다.
