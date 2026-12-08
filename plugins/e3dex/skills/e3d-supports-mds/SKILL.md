---
name: e3d-supports-mds
description: AVEVA E3D에서 배관·HVAC·케이블웨이 서포트를 MDS(Multi Discipline Supports)로 생성·정렬·복사·그룹·변환·검증하거나, MDS 데이터베이스가 없는 MDB에서 회사 표준 파라메트릭 서포트를 구조 부재·프리미티브로 배치할 때 사용한다. MDS 진입 실패 진단, 프레임워크·앤실러리·행거·트러니언·패드 선택, 36개 규칙 Health Check, 외부 행거 XML 연동과 하중 UDA, MDS ABA 도면·MTO까지 요청 범위를 수행한다.
---

# E3D 서포트 설계 (MDS와 사내 표준 서포트)

서포트 작업은 먼저 **MDS를 쓸 수 있는 MDB인지** 판정하고 시작한다. 쓸 수 있으면 MDS 표준 품목과 명령으로 만든다. MDS 마스터 스펙이나 템플릿 DB가 없으면 사내 표준 치수로 구조 부재와 프리미티브를 직접 배치한다. 어느 경로든 **어떤 배관을 어디서 받치는지, 하중이 어느 철골·바닥으로 가는지, 서포트가 배관 정비를 막지 않는지**를 모델에서 확인한다. 실모델 조회·변경은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)에 따라 수행한다.

명령 키·PML 객체·.NET 타입은 E3D 2.10 설치본의 정적 분석 근거다. 프로젝트 사용자화로 바뀔 수 있으므로 세션에서 존재를 확인한 뒤 호출한다.

## 범위와 위임

| 요청 | 담당 |
|---|---|
| 서포트 위치 결정, 생성·수정·검증, 행거 XML, 서포트 도면·MTO | 이 스킬 |
| 배관 루팅·스펙 변경, 스풀 인출과 잔류 배관 지지 검토 | [e3d-pipe-design](../e3d-pipe-design/SKILL.md) |
| 서포트가 얹힐 철골·플랫폼 신설, HVAC·케이블웨이 본체 모델 | [e3d-model-disciplines](../e3d-model-disciplines/SKILL.md) |

## 경로 판정: MDS인가, 사내 표준인가

MDS Addin(`MDS / SUPPORTS`, `APPDESMDS`, `CALLMDS`)에 진입하면 초기화 매크로 `PMLUI/des/mds/XSUPPAPP`가 아래 6가지를 차례로 검사한다. 하나라도 없으면 진입이 실패하고 `!!mdsStartupError`에 원인 문장이 남는다.

| # | 필요 항목 | 검사 방식 |
|---|---|---|
| 1 | 마스터 스펙 `/MDS-Ancillaries` | 이름으로 참조 |
| 2 | 마스터 스펙 `/MDF` | 이름으로 참조 |
| 3 | 프레임 템플릿 `APPLDW`(`PURP` = `MDST`) | 해당 `APPLDW` 수집 결과 1개 이상 |
| 4 | 특수 템플릿 `APPLDW`(`PURP` = `MDSS`) | 위와 같음 |
| 5 | 행거 템플릿 `APPLDW`(`PURP` = `MDSH`) | 위와 같음 |
| 6 | 응용 기본값 사이트 `/MDS/ATTA/DEFAULTS` | 이름으로 참조 |

- **6가지가 모두 있으면** → MDS 경로. [MDS 생성과 검증](references/mds-creation-validation.md)을 따른다.
- **일부가 없으면** → 진단 결과를 사용자에게 보고한다. 관리자가 DB를 MDB에 포함하거나 구형 사이트를 변환할 수 있는지 묻는다. 누락 항목별 조치는 [시작 전제와 문제 해결](references/mds-creation-validation.md#1-시작-전제와-문제-해결)에 있다.
- **MDS를 쓰지 않기로 했거나 MDS 데이터가 없는 프로젝트이면** → [사내 표준 파라메트릭 서포트](references/local-parametric-supports.md)로 진행한다. 이 경로는 MDS 표준 품목·Health Check·ABA를 쓰지 못한다는 점을 결과에 명시한다.

## 요청에 따른 시작점

| 사용자가 원하는 일 | 먼저 할 일 | 마무리 기준 |
|---|---|---|
| “MDS가 안 열려” | 위 6가지 항목을 조회하고 `!!mdsStartupError`를 읽는다. | 누락 항목과 조치 주체(사용자·관리자)를 구분해 보고한다. |
| “이 라인에 레스트·가이드 달아줘” | 배관 위치·구경·보온, 받칠 철골을 확인한다. 호환 표준은 `MdsAncillaryCompatibility`로 고른다. | 생성된 앤실러리와 프레임, Health Check 결과를 다시 읽는다. |
| “서포트 정렬·복사·그룹으로 정리해줘” | 대상 서포트와 기준 서포트를 특정한다. | 이동량, 새 그룹 구성원, 변하지 않은 서포트를 함께 제시한다. |
| “행거 계산 프로그램으로 보내줘” | `HangerInterfaceConfiguration.xml`의 인터페이스와 하중 UDA를 확인한다. | 출력 폴더 구조와 내보낸 서포트 목록을 보고한다. |
| “서포트 도면·자재표 뽑아줘” | MDS ABA(`APPDRAMDSABA`) 설정과 대상 영역·뷰를 확인한다. | 부품·철골 MTO 행 수와 누락 서포트를 대조한다. |
| “MDS 없이 사내 표준 서포트 만들어줘” | [사내 표준 파라메트릭 서포트](references/local-parametric-supports.md)의 입력 표를 채운다. | 다리 길이, 접촉면, 쓰기 권한, ISO 표시 여부를 확인한다. |

## MDS 경로의 핵심 진입점

| 작업 | 진입점 | 상세 |
|---|---|---|
| 앤실러리·프레임 생성 | `AVEVA.MDS.CommandCreateAncillary`, `CommandCreateMultiDisciplineFrame`(프레임워크 FT03–FT70·FT100) | [MDS 생성과 검증](references/mds-creation-validation.md#2-프레임워크-frameworks) |
| 행거·트러니언·패드·스나이프 | `CommandCreateFixedHanger`·`CommandCreateVariableHanger`, `CommandCreateTrunnion`, `CommandPad`, `CommandSnipeOnAngleSctn` | [MDS 생성과 검증](references/mds-creation-validation.md#4-행거트러니언패드스나이프) |
| 정렬·복사·변환·그룹 | `CommandAlignSupports`, `CommandCopySupport`, `AVEVA.Supports.CommandConvertSupports`, `CommandCreateSupportGroup` | [MDS 생성과 검증](references/mds-creation-validation.md#5-정렬복사변환그룹삭제) |
| Health Check | `CommandSupportHealthCheck`, 규칙 `MDSVALIDATESTANDALONEANCI`(36개), 결과 `MDSHEALTHCHECKRESULT` | [MDS 생성과 검증](references/mds-creation-validation.md#6-health-check-36개-규칙) |
| 선택·호환 .NET | `MdsAncillaryCompatibility`, `MdsAncillarySelection`, `MdsHangerSelection` | [MDS 생성과 검증](references/mds-creation-validation.md#7-net-pmlnetcallable-선택호환-api) |
| 외부 행거 XML | `HangerInterfaceIo`(WitchHanger 4·Licad 9/10·PS Designer 1) | [행거 XML·ABA·MTO](references/hanger-xml-aba-mto.md#1-외부-행거-xml-인터페이스) |
| ABA 도면·MTO | `APPDRAMDSABA`, `MDSABAMTOCOMP`, `MDSABAMTOSTEEL`, `MDSPIPEREPORT` | [행거 XML·ABA·MTO](references/hanger-xml-aba-mto.md#2-mds-aba-도면과-mto) |
| 기본값·표준 | `AVEVA.Catalogue.CommandMdsDefaults`, `MDSSTANDARDS` | [행거 XML·ABA·MTO](references/hanger-xml-aba-mto.md#3-paragonmdu-기본값과-표준) |

대부분의 MDS 생성 명령은 `mdsLoadForms`로 폼을 로드한다. 자동화할 때는 폼 값을 파라미터로 정리하고, 화면 픽 대신 BRAN·구성품·철골 참조를 명시한다. 일괄 삭제(`CommandDeleteAllBran`, `CommandDeleteAllPipe`)는 대상 목록을 먼저 보여 주고 확인을 받은 뒤에만 실행한다.

## 한 서포트를 처음부터 만들 때

1. **대상을 잡는다.** 프로젝트·MDB·쓰기 가능한 DB를 확인한다. 서포트할 PIPE·BRAN(또는 HVAC·케이블웨이)과 지지 위치, 서포트 저장 영역(`AVEVA.MDS.CommandSelectStorageArea`)을 정한다. 이미 있는 서포트는 이름과 소유자를 다시 읽어 재사용한다.
2. **조건을 읽는다.** 지지점의 배관 위치·방향·구경·외경·보온, 근처 철골·바닥 상단 높이를 읽는다. 지지 기능(레스트·가이드·스톱·앵커·행거)과 응력 해석 하중이 있으면 함께 받는다.
3. **표준을 고른다.** MDS 경로에서는 호환 표준과 프레임 템플릿을, 사내 표준 경로에서는 회사 표준 도면의 유형과 치수표를 고른다. 해당 구경·하중에 맞는 표준이 없으면 임의로 만들지 않고 보고한다.
4. **만들고 붙인다.** 앤실러리와 프레임(또는 부재·프리미티브)을 생성한다. 다리 길이를 철골 상단까지 맞추고 배관과의 접촉면을 확인한다.
5. **검증하고 돌려준다.** MDS 경로는 Health Check와 간섭 검사를 하고, 사내 표준 경로는 접촉·길이·간섭 검사를 한다. 결과에는 생성·수정한 서포트, 사용한 표준, 검사 범위, 남은 경고, 저장 여부를 짧게 적는다.

## 검증 기준

| 검사 | MDS 경로 | 사내 표준 경로 |
|---|---|---|
| 표준 적합성 | Health Check 결과(`MDSHEALTHCHECKRESULT`)와 `MdsAncillarySelection.Validate*` 오류 원문 | 구경·보온·다리 길이가 회사 표준 치수표 범위 안인지 |
| 접촉·하중 경로 | 앤실러리–배관, 프레임–철골 접속 | 상부 부재 상단 = 접촉 높이, 다리 하단 = 철골 상단 |
| 간섭 | 의도한 접촉을 뺀 간섭 없음 | 같음 |
| 정비 | 플랜지 볼트 인출, 밸브 조작, 스풀 반출을 막지 않음 | 같음 |
| 산출물 | ABA MTO 행 수와 도면 대상 서포트 수 일치 | 구조 MTO 집계 여부, ISO용 `ATTA` 삽입 여부 |

## 도중에 조건이 바뀌면

배관이 옮겨지면 영향받은 서포트의 지지점·다리 길이·가이드 정렬부터 다시 맞춘다(`AVEVA.MDS.CommandAlignSupports`, `CommandAlignGuideToSupport`). 철골이 바뀌면 프레임 접속과 하중 경로부터 다시 본다. 세션이 끊기거나 일부만 생성됐으면 현재 모델에서 이미 반영된 서포트를 찾아 남은 작업만 이어간다.

스킬 호출만으로 MDS 데이터베이스 추가, 기본값 사이트 생성, 구형 템플릿 변환, claim·저장 권한이 생기지는 않는다. 이런 작업은 관리자 승인 범위로 보고한다. 외부 행거 계산 프로그램의 실행과 결과 반영도 사용자가 지정한 범위에서만 수행한다.
