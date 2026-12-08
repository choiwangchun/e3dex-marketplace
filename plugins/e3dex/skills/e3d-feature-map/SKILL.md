---
name: e3d-feature-map
description: AVEVA E3D 2.10의 기능이 어느 도메인(D00–D15)과 모듈에 있고 어떤 진입점(UI 명령 키·PML·.NET API·EXE)과 자동화 Tier로 다룰 수 있는지 찾거나, E3D 요청을 알맞은 하위 스킬로 넘길 때 먼저 사용한다. "이 기능 E3D 어디 있어", "이거 자동화 돼?", "어느 모듈에서 띄워", Draw와 Draft 차이, 모듈 번호와 런처 인자, x86·x64 제약, 명령 키·PML 객체·EXE 검색, 헤드리스·배치 실행 가능성 판단을 다룬다.
---

# E3D 기능 지도와 스킬 라우터

E3D 2.10 설치본 정적 분석 카탈로그를 근거로 답한다. 이 카탈로그는 파일 22,800개를 전수 분석해 기능 레코드 17,596건을 담았다. **요청한 기능이 어느 도메인·모듈에 있는지, 무엇으로 호출되는지, 어디까지 자동화할 수 있는지**를 찾는다. 분석 중 E3D 세션·프로젝트·변환기는 한 번도 실행하지 않았다. 그래서 답마다 근거 수준을 붙인다. [관측]은 설치 파일에서 직접 확인한 것이다. [추론]은 관측을 조합해 해석한 것이다. [미확인]은 런타임 검증이 필요한 것이다.

실모델 조회·변경과 실제 E3D 세션 실행은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)를 따른다. 이 스킬은 기능의 위치와 실행 경로를 판단하고, 실행은 하위 스킬과 그 절차에 넘긴다.

## 요청을 하위 스킬로 보내기

| 사용자가 원하는 일 | 도메인 | 넘길 스킬 |
|---|---|---|
| 요소·속성·UDA 조회와 수정, 검색·필터, 박스 공간 쿼리, 간섭 검사, 거리·교차·CSG, 단위 변환, 리비전, PML 실행과 변수 읽기, Standalone 호스트 | D00–D05 | [e3d-core-db-clash](../e3d-core-db-clash/SKILL.md) |
| 노즐 간 배관, 랙 헤더, 밸브 정비 공간, ET 및 ISO 경고 | D06.1 | [e3d-pipe-design](../e3d-pipe-design/SKILL.md) |
| 장비·노즐, 구조(스틸·판넬·벽/바닥·계단·사다리), HVAC, 케이블 트레이, 케이블링, 지형, 마이닝, 관통부 | D06.2–D06.6, D06.x | [e3d-model-disciplines](../e3d-model-disciplines/SKILL.md) |
| MDS 서포트·행거, 서포트 아이소 설정, 서포트 스풀링 | D06.7 | [e3d-supports-mds](../e3d-supports-mds/SKILL.md) |
| DRAW PIPING PLAN 작성, 배관 간격 치수, 라인번호·BOP 지시선, DWG·PDF 검수 | D07 (배관 평면도) | [piping-plan](../piping-plan/SKILL.md) |
| 도면·시트·뷰 일반, ADP·ABA, 라이브러리, 도면 내보내기, Isodraft 아이소, Spooler 스풀 | D07–D09 | [e3d-draw-iso-spool](../e3d-draw-iso-spool/SKILL.md) |
| 카탈로그·스펙·UDA **읽기 전용 조회**, 계통도(SMM) 검색, 레이저 점군 참조, IFC·SDNF·Bocad·DGN·STL·RVM 교환, 로컬 파일 변환 | D10(조회), D12–D15 | [e3d-cata-interop](../e3d-cata-interop/SKILL.md) |
| Monitor·Admin·Lexicon·Global·DB/MDB 구성 변경, 카탈로그·스펙·물성 쓰기, 공유 `PMLLIB` 수정 | D11, D10(쓰기) | **제외 (Admin 전담 — Tier X, 에이전트 간섭 금지)** |
| 기능 위치, 명령 키, 자동화 가능성만 묻는 경우 | 전체 | 이 스킬과 아래 카탈로그 조회 |

한 요청이 여러 도메인에 걸치면 모델 데이터를 바꾸는 작업(D05·D06)을 먼저 끝낸다. 도면·아이소·스풀·내보내기(D07–D09, D14)는 갱신된 모델에서 다시 만든다.

## 16개 도메인 요약

| ID | 도메인 | 주 모듈 | 대표 Tier |
|---|---|---|---|
| D00 | 네이티브 커널·런타임 | 공통 (`core.dll`, `Core3D.dll`) | X |
| D01 | Dabacon DB·Project·MDB·Revision | 공통 | 1 (Claim·Revision 1→2; Global·DB 관리는 Admin X) |
| D02 | PML1·PML2·PML.NET 엔진 | 공통 | 1 (브리지) |
| D03 | 응용 프레임워크·셸·UnitSets | 공통 | 4 (UnitSets 1/2) |
| D04 | 공유 서비스(Find·Reporting·StatusController 등) | Monitor를 뺀 6개 모듈 | 2 |
| D05 | 설계 코어(Clasher·CSG·질량·홀·템플릿) | Design 78 | 1 (클래시·기하), 2 |
| D06 | 설계 분야(배관·장비·구조·HVAC·트레이·케이블·서포트·인접 분야) | Design 78 | 2 (상호작용은 4) |
| D07 | Draw·Draft·ADP·ABA·CIE·Exporter | Draw 40 / Draft 79 | 2 (CIE 편집은 4) |
| D08 | Isodraft | Isodraft 33 | 2 (+3?) |
| D09 | Spooler | Spooler 83 | 2 |
| D10 | 카탈로그·스펙·물성 조회(Paragon·Propcon·Specon) | 현재 세션 조회(Paragon 81/Propcon 27/Specon 17 쓰기 금지) | 2 (읽기 전용 조회만; 변경은 Admin X) |
| D11 | Monitor·Admin·Lexicon | Monitor 0 (Admin 전담) | X (어드민 전담 — 에이전트 간섭 금지) |
| D12 | SMM·Integrator·Diagrams·ConnMap | SMM 97 | 2/4 |
| D13 | 레이저·점군(LFM) | Design + x64 `LFM.exe` | 3/4 |
| D14 | 상호운용·내보내기·변환기 | Design 중심 | 2/3 |
| D15 | 로컬·배치 유틸리티 | 독립 EXE·BAT | 3 (로컬 변환·환경; DB/공유 PMLLIB 관리 도구는 Admin X) |

도메인별 기능·진입점·근거는 [도메인 개요](references/domains-overview.md)에 있다. 모듈 번호·런처·x86 제약은 [모듈 배선](references/module-wiring.md)에, 자동화 경계와 대체 패턴은 [자동화 Tier](references/automation-tiers.md)에 있다.

## 카탈로그 조회

`scripts/query_e3d_catalog.py`는 `references/e3d-catalog-compact.json`을 읽는다. 이 압축 색인에는 도메인, 모듈, Tier 1 API, Tier 2 PML, Tier 3 EXE, UIC 명령 키, 데이터 형식이 들어 있다. 스킬 디렉터리에서 Python 3로 실행한다.

```
python scripts/query_e3d_catalog.py --summary                    # 16개 도메인과 집계
python scripts/query_e3d_catalog.py --domain D09                 # 도메인 상세
python scripts/query_e3d_catalog.py --module 83                  # 또는 --module Spooler
python scripts/query_e3d_catalog.py --search Clasher --limit 10  # 기본 25건
python scripts/query_e3d_catalog.py --tier 1                     # 1 | 2 | 3
python scripts/query_e3d_catalog.py --search ISODATA --json      # 에이전트용 JSON
```

조회 모드(`--summary`, `--domain`, `--module`, `--search`, `--tier`)는 한 번에 하나만 쓴다. 색인 경로는 스크립트 위치를 기준으로 찾으므로 작업 디렉터리와 관계없이 실행된다.

검색어는 정확한 영문 식별자를 먼저 쓴다(예: `AVEVA.Pipework.CommandPipeCreate`, `COMPONENTRECONNECT`, `pdms2sdnf.exe`). 결과가 없으면 상위 개념(`Pipework`, `reconnect`)으로 넓힌다. 압축 색인은 대표 항목만 담는다. 검색 결과가 없다는 이유로 기능이 없다고 단정하지 않는다.

## 자주 묻는 위치

| 질문 | 답의 요지 |
|---|---|
| Draw와 Draft는 같은가? | 다르다. `draw.exe`가 Draw 40(.NET 4.6.1, CIE 계층), `dra.exe`가 Draft 79(.NET 4.0)다. 둘이 `PMLUI/DRA`를 공유한다 [관측] |
| Spooler·Paragon·Propcon은 어떻게 뜨나? | 런처가 `des.exe -module=83/81/27 -modulename=<이름>`으로 띄운다 [관측] |
| Admin·Lexicon·Monitor는? | **Admin 전담 비간섭 영역(Tier X)** 이다. `adm.exe`·`lex.exe`는 설치본에 없으며, 에이전트는 Admin·Monitor 모듈을 열거나 전환하지 않는다. DB 목록·UDA 허용값은 현재 Design/Draw 세션의 읽기 전용 API로만 조회한다 [관측] |
| 외부 프로그램에서 E3D를 열 수 있나? | 공개 `Standalone.Start/Open/Finish`가 있고 호스트는 x86이어야 한다 [관측]. 창 없이 끝나는지는 [미확인] (U-08)이다 |
| 점군(LFM)도 같은 프로세스인가? | 아니다. `laser/LFM.exe`만 x64이며 별도 프로세스다 [관측] |
| 아이소·스풀을 배치로 돌릴 수 있나? | 모듈 세션의 PML 경로(Tier 2) 후보가 있다. 무인 배치 워크플로는 [미확인]이다 |

## 답변 방식

1. **위치를 특정한다.** 도메인 ID, 모듈 이름과 번호, 진입점 종류를 함께 적는다. 진입점 종류는 UI 명령 키, PML 객체·함수·매크로, .NET 타입·메서드, EXE·BAT 가운데 하나다.
2. **자동화 Tier를 판정한다.** Tier 1은 직접 .NET API, Tier 2는 모듈 세션 안의 PML, Tier 3은 명령행 EXE·BAT, Tier 4는 GUI 결합 기능, Tier X는 제외 대상이다. Tier는 정적 판정이므로 런타임 동작에 관한 주장에는 [미확인]을 붙인다.
3. **Tier 4이면 대체 경로를 제시한다.** 뷰포트 선택은 명시적 요소 참조와 좌표로, 폼 입력은 파라미터 묶음으로 바꾼다([Tier 4 대체 패턴](references/automation-tiers.md#tier-4-대체-패턴)). 대체 경로가 없으면 사용자가 E3D에서 직접 수행할 단계로 남긴다.
4. **실행이 필요하면 넘긴다.** 해당 하위 스킬과 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)로 진행한다. 이 스킬을 호출했다고 모델 변경·저장·대외 전송 권한이 생기지는 않는다.

## 경계

- **Admin·카탈로그 관리 영역(Tier X) 간섭 금지**: 프로젝트·MDB·DB 생성/설치/변경, 사용자·팀·권한, Monitor/Admin 모듈 전환, Lexicon UDA 정의, Global 멀티사이트, 카탈로그·스펙·물성 쓰기, DB 무결성 도구(DICE), 공유 `PMLLIB`·설치 디렉터리 수정은 에이전트가 실행·간섭하지 않는다. 기준 데이터는 현재 열린 세션의 읽기 전용 API로만 조회한다.
- 마우스·키보드 조작이나 화면 캡처로 E3D GUI를 대신 조작하지 않는다. GUI 전용 기능은 위 대체 패턴을 쓰거나 사용자가 수행할 단계로 남긴다.
- 라이선스·인증 경계(Tier X)는 분석·우회·조작 대상이 아니다. 기동이나 프로젝트 열기가 거부되면 E3D가 돌려준 메시지 원문만 전달하고 재시도하지 않는다.
- 순정이 아닌 로컬·서드파티 애드온과 그 명령은 이 지도와 라우팅 대상에서 제외한다.
- 설치 경로는 `%E3D_ROOT%`로 표기한다. 프로젝트별 환경 변수와 실제 설치 상태는 현재 세션에서 확인한다.
