# 배관 가공 · 홀 관리 · 지형 · 마이닝 · 거주구 · 모델 코어 검사

명령 키와 PML 이름은 E3D 2.10 설치본 정적 근거다. 세션에서 존재를 확인한 뒤 호출하고, 실모델 작업은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 배관 가공 (Pipe Fabrication)

| 구분 | 진입점 |
|---|---|
| Addin | `PipeFabricationAddin.dll`(Design·Spooler 모두 등록, PML IMPORT 10회) |
| .NET 모델 | `Aveva.Fabrication.Modelling.dll`(네이티브 혼합형), `FabModelling.dll`, `FabAccessor.dll` |
| 명령 키 | `AVEVA.Pipework.CommandFabMachineMgr`(가공 기계 관리), `AVEVA.Pipework.CommandFabMachineNCs`(굽힘 기계 NC 데이터) |
| PML | `!!pfRotatePosition(...)`, `!!pfPipeSpoolDwgInsertError`, `!!fabMachineCheckParams`, 자동 명명 `PMLLIB/pipefabrication/common/functions/comAutoName.pmlfnc` |

### 작업 기준

1. **입력 확정**: 가공 대상 PIPE·BRAN의 루팅과 스펙이 확정됐는지 확인한다. 미확정이면 [e3d-pipe-design](../../e3d-pipe-design/SKILL.md)으로 먼저 정리한다. 현장·공장 용접 구분은 e3d-pipe-design의 `SHOP` 기준을 따른다.
2. **가공 기계**: `CommandFabMachineMgr`로 프로젝트에 등록된 가공 기계를 확인한다. 대상 배관과 기계 매개변수가 맞는지는 `!!fabMachineCheckParams`로 검사한다. 검사 항목은 프로젝트의 기계 정의에서 읽고 임의로 가정하지 않는다.
3. **회전 위치와 NC**: 회전 위치는 `!!pfRotatePosition`으로 구한다. NC 데이터(`CommandFabMachineNCs`)로 내보내기 전에 대상 스풀별 결과를 다시 읽는다.
4. **스풀 도면과 명명**: 스풀 도면 삽입 중 오류가 나면 `!!pfPipeSpoolDwgInsertError`의 메시지를 그대로 보고한다. 자동 명명은 `comAutoName.pmlfnc`를 쓰고, 스풀 경계는 스풀러(Spooler) 결과와 대조한다.

## 홀·관통부 관리 (Hole / Penetration)

| 구분 | 진입점 |
|---|---|
| 홀 관리 | `AVEVA.DesignUtilities.CommandHoleManager`, `CommandGeneralManagedHole`, `CommandManagedHoleReport`, `CommandManagedHoleUtility`, `CommandModifyHole` |
| 분야별 관통부 | `AVEVA.Pipework.CommandCreatePenetration`, `AVEVA.Equipment.CommandPenetration`, `AVEVA.HVACDesigner.CommandHvacCreatePenetration`, `AVEVA.Steelwork.CommandCreatePenetration` |
| 구조 홀·피팅 홀 | `AVEVA.Steelwork.CommandCreateHole`, `CommandCreateFittingHole` |
| PML | `HMHOLETYPEMANAGER.isSelected`, `HMHOLEFINDER.clear()`, Addin `HMAPPLICATION / Holes` |

### 작업 기준

1. **관통 대상 확인**: 관통하는 요소(배관·덕트·트레이)와 관통되는 요소(벽·바닥·판·철골)를 특정한다. 보온·단열을 포함한 외곽 크기를 읽는다.
2. **홀 유형**: `HMHOLETYPEMANAGER`에서 프로젝트 홀 유형을 고른다. 유형이 없으면 임의 크기로 만들지 않고 보고한다.
3. **관리형 홀 생성**: 관통하는 쪽 분야의 관통부 명령으로 만든다. 그래야 소유와 참조가 남는다. 순수 구조 개구는 `CommandCreateHole`로 만든다.
4. **보고**: `CommandManagedHoleReport`로 홀 목록과 상태를 확인한다. 배관이나 덕트를 옮긴 뒤에는 기존 홀이 남거나 어긋나지 않았는지 다시 본다.

## 지형 (Terrain)

| 구분 | 진입점 |
|---|---|
| 명령 키(17종) | `AVEVA.Terrain.CommandTerrainWorldCreate`, `CommandDefinitionCreate`, `CommandModelCreate`, `CommandSurfaceCreate`, `CommandSurfaceUpdate`, `CommandContoursUpdate`, `CommandContourAnnotations`, `CommandAllContours`, `CommandMajorContoursOnly`, `CommandNoContours`, `CommandExplorer` 등 |
| UIC · Addin | `AVEVA.Design.terrain.uic`, Addin `TERRAIN`(`!!TERRAINCONTROL.moduleStartup()`) |
| PML | `TERRAINDEFINITION.createTerrainDefinition() is BOOLEAN` |
| .NET | `Aveva.Model.Implementation.Terrain.dll` |

작업 순서는 다음과 같다. **지형 월드 → 정의 → 모델 → 서피스**. `createTerrainDefinition()`의 반환값이 `FALSE`이면 다음 단계로 가지 않는다. 측량점이나 입력 데이터의 좌표계·단위를 프로젝트 기준과 대조한다. 서피스를 갱신한 뒤에는 등고선(전체·주곡선만·없음)과 주석을 다시 갱신한다. 지형과 기초·배관 매설 깊이가 맞는지도 확인한다.

## 마이닝 (Mining)

| 구분 | 진입점 |
|---|---|
| 명령 키 | `AVEVA.Mining.CommandConveyorCreate`, `CommandConveyorLoad`, `CommandConveyorSave`, `CommandPulleySupportCreate`, `CommandFrameStructureCreate`, `CommandAccessoryCreate`, `CommandClearAllDimensions` |
| UIC · Addin | `AVEVA.Design.mining.uic`, Addin `MININGMETALS`(`!!MININGMETALSCONTROL.applicationStartup()`) |
| PML | `MMMCONVEYOR.imperialUnitsDefaults()`(PML2 후보 63개 중 대표) |
| .NET · 플롯 | `Aveva.Mining.Presentation.DimensionControl.dll`, `plots/mining` 66개 |

컨베이어는 **정의 로드·저장 → 본체 생성 → 풀리 지지대 → 프레임 구조 → 커버·액세서리** 순서로 만든다. 단위계가 야드파운드이면 `MMMCONVEYOR.imperialUnitsDefaults()`로 기본값을 맞춘다. 프레임 구조가 기존 철골과 만나는 곳은 [장비·구조](equipment-structures.md#구조-structures) 기준으로 접합을 확인한다.

## 거주구·어셈블리 (Accommodation / Assembly)

| 구분 | 진입점 |
|---|---|
| 천장 지지대 | `PMLLIB/accommodation/forms/accceilingsupports.pmlfrm`의 `searchProfile` 콜백 → `PROFILESELECTION.profileData` |
| 어셈블리 | `PMLLIB/assembly`(굽힘 길이 `assyBendLength`) |
| 카탈로그 | Paragon `ACCO / Room Design`(`APPCATACCO`), `AVEVA.rooms.CommandCatalogueTab` |
| 도면 | Draw `AssemblyADP / Assembly Deliverables` |

천장 지지대 프로파일은 폼 대신 `PROFILESELECTION.profileData`에 검색어를 넘겨 고른다. 고른 프로파일이 프로젝트 구조 스펙에 있는지 확인한다. Marine 계열(HullDesign·MarineDrafting)은 실행 파일이 확인되지 않아 다루지 않는다.

## 모델 코어 검사 (Model Core Checks)

| 검사 | 진입점 | 판정과 보고 |
|---|---|---|
| 간섭 | `Aveva.Core3D.Clasher` `Clasher.Check`·`CheckAll`·`ClashSet.Clashes`, `AVEVA.DesignUtilities.CommandClashCheck`, `AVEVA.DesignGeneral.CommandAutoClasher`(`CALLCL`), PML `AVACLASHER` | 새로 만들거나 옮긴 요소 범위로 검사한다. 의도된 접촉은 상대 요소와 함께 설명한다. |
| 질량·무게중심 | `AVEVA.DesignUtilities.CommandMassProperties`, HVAC `CommandHvacCentreofGravity`·`CommandHvacSurfaceAreaWeight` | 질량, 무게중심 좌표, 산정에서 뺀 요소(밀도 미지정 등)를 함께 적는다. |
| 체적 모델 | `AVEVA.DesignGeneral.CommandDesignVolumeModelCreate`·`CommandSubVolumeModelCreate` | 공간 예약·반입 경로 검토용 |
| 정합성 | `AVEVA.DesignUtilities.CommandConsistencyCheck`, PML1 `PMLUI/des/query`(`ibranq`, `icompq`), `PipeCheckAddin.dll` | 끊긴 연결, 잘못된 참조, 미지정 속성을 요소별로 나열한다. |
| 설계 체커 | `PMLLIB/designchecker`(`CHKRUNPIPEOVERSTANOBJECT`) | 프로젝트에 체커 규칙이 설정된 경우에만 실행한다. |
| 기하 | `Aveva.Core3D.CSG` `CSGTreeBuilder.GetGeometry`, `Aveva.Core.Geometry` `Position.Distance`·`Line.Intersection` | 거리·교차 계산. `GetGeometry` 출력 의미는 세션에서 검증한 뒤 사용한다. |

검사는 변경한 범위부터 수행하고, 범위를 넓힐 때는 사용자에게 알린다. 이전 검사 결과는 변경 후 결과로 갱신한다. 해결하지 못한 항목은 요소 이름, 위치, 원인 후보로 구분해 보고한다.
