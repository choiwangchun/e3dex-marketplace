# Isodraft · 배치 아이소

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 호스트 구분

| EXE | 모듈 | 성격 | 사용 |
|---|---|---|---|
| `iss.exe` | 33 Isodraft | x86 managed GUI, launch.bat 기동 대상 | 아이소 생성 세션 |
| `Isd.exe` | 35 Isodraw | x86 native GUI, export 379개, "Isometric Return File" 문자열, `PDMS_CONSOLE_LOGF`/`PDMS_CONSOLE_STDOUT`/`PDMS_NOCONSOLE` 참조 | 직접 호출하지 않는다. Isodraft 경유로만 다룬다 |
| `isba.exe` | — | **Isodraft가 아니다.** 제품명은 AVEVA Bocad(-3D)이고 커널 모듈 등록표에 없다. 기능·인자는 [미확인] | 아이소 작업에 쓰지 않는다 |

## 2. PML1 표면 — 폼 53개

- `PMLUI/iso`: 매크로 330개, 가젯 1,709개, **폼 53개**. 정적 후보는 PML1 55/329다.
- UIC: `Isodraft.uic`는 빈 골격이다. `IsodraftCustomization.xml`이 `$1.uic`, `MessageAddinMenu.uic`를 추가한다. Isodraft Addin은 10개다.

| 경로 | 역할 |
|---|---|
| `gen/fsysiso` | System/Trim Isometric. `CALLIG FSYSISO` → `_CDISYSISO` |
| `gen/xbatchiso` | 배치 아이소. L87·110에서 `.plt` 존재를 확인하고 `DETAIL` 명령에 `PIPE`를 넘긴다. 옵션 매크로를 동적으로 호출한다 |
| `caps/batiso` | Du Pont 표준 배치 |
| `opt/` | 매크로 197개(폼 33, CALL* 945). 옵션 스위트는 아래 표 |

**옵션 스위트** (`PMLUI/iso/opt`)

| 매크로 | 영역 |
|---|---|
| `fadmin` | 관리 옵션(출력 위치·파일 구성) [추론] |
| `fanno` | 주석 옵션 |
| `fdime` | 치수 옵션(Dimensioning Options) |
| `ucomt` | 옵션 조회·표시 진입점(CLI 설계의 `options list/show` 매핑) |

**호출 별칭**

| 별칭 | 횟수 | 정의 |
|---|---:|---|
| `CALLIO` | 913 | `$M "$:OPT$:/$S1"` (`PMLUI/iso/admin/vars` L28) |
| `CALLIG` | 127 | `$M "$:GEN$:/$S1"` (`PMLUI/iso/admin/vars` L27) |
| `CALLCAPS` | 140 | `caps` 영역(Du Pont 배치 포함) [추론] |
| `CALLIA` / `CALLISO` / `CALLID` | 33 / 5 / 4 | 용도 미분류 |

## 3. PML2 표면

| 진입점 | 근거 |
|---|---|
| `!!vprmOptions` | `admin/macload`가 조건부로 로드한다(VPRM 선택 옵션) |
| `isoInitialise` | Isodraft 초기화 |
| `ISODATA.clear` | 아이소 데이터 객체 초기화 (`PMLLIB/isometricadp`) |
| `ISOBRCO.addBrco` | Isometric ADP의 BRCO 항목 추가 [추론] (`PMLLIB/isometricadp`) |
| `isodetaillst.pmlfrm` L117 | `!!dbeWorldGet(!type is STRING) is DBREF`(`dbeworldget.pmlfnc` L33) 호출. 상세 목록용 월드 참조 |

## 4. Draw 연계 — Isometric ADP와 심볼 라이브러리

- Draw Addin `ISOADP / Isometric ADP`, Library Manager `LIBMISO`가 있다. `PMLLIB/isometricadp/userfunctions/isoapskeyplan.pmlfnc`는 아이소 ADP의 키플랜 사용자 함수다.
- 심볼 라이브러리 키: `AVEVA.Draw.CommandCreateIsoDraftSymbLib`, `ExportIsodraftSymbLib`, `ImportIsodraftSymbLib`, `ModifIsoDraftSymbLib`, `NewIsoSymb`, `IsoAdpVisibility`.
- 설계·MDS 키: `AVEVA.Pipework.CommandShowIsometric`, `AVEVA.MDS.CommandIsometricSettings`. Draw 키 `CommandIsoDirection`·`CommandIsoRevision`·`CommandIsoSearch`.
- 데이터: `iso_symbols/mds-skeys`는 불투명 바이너리다. 내용을 해석·수정하지 않는다.

## 5. 배치 아이소 절차

1. 대상 PIPE 또는 BRAN 목록을 확정한다. 대상이 바뀐 이전 결과는 덮어쓸지 먼저 정한다.
2. 옵션 스위트를 정한다. 프로젝트 표준 옵션이 있으면 그대로 쓰고, 새로 정하면 `fadmin`·`fanno`·`fdime` 값을 보고한다.
3. 모듈 33 세션 또는 Design 세션에서 `xbatchiso` 경로로 실행한다. `DETAIL`이 PIPE를 받아 `.plt`를 만든다. `isoInitialise`가 미리 필요한지는 [미확인]이다.
4. 상세 목록이 필요하면 `isodetaillst`의 대상 함수(`!!dbeWorldGet`)를 직접 쓴다. 폼 토글은 호출하지 않는다.
5. IDF가 필요하면 Isodraft `rmess`의 조건부 복사 결과를 확인한다.

| 출력 | 형식 | 확인 |
|---|---|---|
| 아이소 도면 | `.plt` | PIPE별 파일 존재·크기·수정 시각 |
| 중간 데이터 | `.idf` | 조건부 생성. 요청했는데 없으면 조건을 보고한다 |
| 기타 | `.isl` | 아이소 형식 그룹으로 분류됨. 용도는 [미확인] |
| PDF·DXF 변환 | — | 필요하면 `plotcadc.bat` 또는 Draw 출력 경로를 따로 쓴다([Draw·ADP·ABA](draw-adp-aba.md)) |

## 6. 경계와 미확인

- Isodraft 산출은 Tier 2(+3 가능성)이다. **완전 무인 배치 워크플로는 [미확인]**이므로, 처음 실행할 때는 소수 PIPE로 시험하고 메시지·폼이 남는지 확인한다.
- System/Trim 폼(`_CDISYSISO`)을 띄우는 경로는 GUI다. 무인 작업은 그 폼이 호출하는 하위 매크로로 대체한다.
- 스풀 번호가 아이소에 표시돼야 하면 [Spooler 명령과 MTO](spooler-commands-mto.md)의 번호 갱신·검사를 먼저 끝낸다.
