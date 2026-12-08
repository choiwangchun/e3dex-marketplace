---
name: e3d-draw-iso-spool
description: AVEVA E3D 2.10에서 DRAW/DRAFT 도면(ADP·ABA 일괄 도면, DXF·DGN·SVG·플롯 출력), Isodraft 아이소메트릭, Spooler 스풀·용접·파트 번호와 MTO 산출물을 만들거나 갱신하고, 어떤 경로를 무인 자동화할 수 있는지 판단할 때 사용한다. 배관 평면도의 간격 치수·BOP 지시선·DWG/PDF 검수는 piping-plan을 따른다.
---

# DRAW · ISO · SPOOL 산출물

도면·아이소·스풀은 모델에서 파생된 산출물이다. 결과마다 어느 모델 요소에서 생성됐는지, 어떤 모듈·옵션·라이브러리를 거쳤는지, 출력 파일이 실제로 생성됐는지 추적할 수 있어야 한다. 기존 산출물을 고치는 요청이면 기존 시트·옵션·번호 체계를 유지하고 바뀐 부분만 갱신한다.

## 작업 분담

| 요청 | 따를 문서 |
|---|---|
| 배관·랙 **PIPING PLAN** 시트, 배관 간격 치수, 라인번호·BOP 지시선, 최종 DWG·인쇄용 PDF 검수 | [PIPING PLAN](../piping-plan/SKILL.md) |
| Draw/Draft 시트·뷰 생성, ADP·ABA 일괄 도면, Library Manager, DXF/DGN/SVG/TIFF/HPGL·플롯 출력 | [Draw·ADP·ABA](references/draw-adp-aba.md) |
| System/Trim 아이소, 배치 아이소, 옵션 스위트, DETAIL·IDF 출력, 아이소 심볼 | [Isodraft 배치](references/isodraft-batch.md) |
| 스풀 생성·정렬, Shop/Field Break, 스풀·용접·조인트·파트·벤드 번호, MTO·BOM·중량, Shipping Volume, As-Built | [Spooler 명령과 MTO](references/spooler-commands-mto.md) |

PIPING PLAN 시트를 ABA나 ADP로 대량 생성한 뒤에도 치수·지시선·DWG 검수는 piping-plan 기준으로 따로 확인한다.

## 작업 전 확인

1. 실제 프로젝트·MDB 세션 연결, 작업 대상 선택, 매크로 실행은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)를 따른다. 이 스킬은 해당 절차 위에서 쓸 산출물 지식만 제공한다.
2. 모듈을 먼저 정한다.

| 산출물 | 모듈 | 호스트 |
|---|---|---|
| 도면(Draft) | 79 | `dra.exe` |
| 도면(Draw, CIE 상호작용 계층) | 40 | `draw.exe` |
| 아이소메트릭 | 33 Isodraft / 35 Isodraw | `iss.exe` / `Isd.exe` |
| 스풀 | 83 Spooler | `des.exe -module=83 -modulename=Spooler` |

`isba.exe`는 Isodraft가 아니다. AVEVA Bocad 소속 유틸리티로 기록돼 있으므로 아이소 작업에 쓰지 않는다.
3. 대상 요소를 식별한다. 도면은 DEPT/REGI/DRWG/SHEE/VIEW, 아이소는 PIPE/BRAN, 스풀은 스풀 도면 요소와 그 멤버가 대상이다. 기존 결과가 있으면 옵션·템플릿·번호 접두어를 먼저 읽는다.
4. 출력 위치와 형식을 정한다. 형식은 `.plt`·`.idf`·`.pdf`·`.svg`·`.tif`·`.hpgl`·`.dxf`·`.dgn`·`.dwg`·`.mto`·`.csv`이며, 요청에 맞춘다.

## 요청별 작업

| 작업 | 적용 방법 |
|---|---|
| 도면 생성·갱신 | 시트·뷰는 ADP 매크로(`CALLADPG`, `CALLADPC`) 또는 Draw 명령으로 만든다. 갱신 후 `DRAVIEWLIMITS.getViewLimitsArray`로 뷰 한계를 다시 읽는다. |
| 구역 단위 일괄 도면 | ABA(Area Based ADP)는 Area → 템플릿 도면·시트 → Process list → Task 순으로 진행한다. Task 예는 `abaarrange`·`abareport`·`abapdf`·`abaplot`, UserTask 예는 `apsgrids`·`apskeyplan`·`abaautonumber`이다. 작업 파라미터는 `ABATASK.getparam`/`deleteparam`으로 다룬다. |
| CAD·이미지 출력 | DXF·DGN은 PML2 설정 객체 `DXFOUT`·`DGNOUT`의 매핑을 확인한 뒤 내보낸다. SVG·TIFF·HPGL은 `DrawingExporterAPI`, 플롯은 `plotcadc.bat`, AutoCAD DWG는 `AutoDraftACAD`를 쓰며 외부 AutoCAD가 필요하다. |
| 아이소 생성 | 옵션 스위트(`fadmin`·`fanno`·`fdime`·`ucomt`)를 정한 뒤 `xbatchiso`의 `DETAIL` 경로로 PIPE를 넘긴다. 결과는 `.plt`와 조건부 `.idf`이다. |
| 스풀·번호 | `SPLGENOPT`(constraint·priority·multiway·numberingOrder)와 `SPLNUMOPT`를 확인한 뒤 `SPOOLING`·`PARTNO`·`PBENDNUMBER` 명령을 쓰는 객체 메서드로 생성·갱신·검사한다. |
| MTO | `SPLMTO.buildMto` → `listBom`·`totalWeights`로 산출하고, 옵션은 `SPLMTOOPTIONS`(fittAllow·sortBySpool·addBendGripRule 등)에서 정한다. |

## 자동화 경계

- **Tier 2(무인 후보)**: ADP 하위 매크로, ABA Task 객체, `DXFOUT`/`DGNOUT` 객체, Isodraft 옵션·`xbatchiso`, Spooler 번호·MTO 객체 메서드.
- **Tier 3(외부 프로세스)**: `plotcadc.bat`, `AutoDraftACAD/adraftde.bat`. BAT 경로 중 pause가 있는 `launch.bat`·`catalogue.bat`은 직접 실행하지 않고, BAT가 조립하는 인자를 재현해 EXE를 호출한다.
- **Tier 4(GUI 결합, 무인 대상 아님)**: CIE 2D 상호작용 편집, Whitespace 배치, `AVEVA.Draw.CommandPrint_Plot`, Spooler 메인 폼 콜백 `!!splMainBarInit`, 픽 기반 `SPLSFBREAK.firstPick`/`secondPick`, `XGDPDRWG`의 SHOW 분기.
- 폼을 띄워 사람이 조작하게 하는 경로는 무인 작업으로 보고하지 않는다. 같은 기능의 객체 메서드나 매크로를 찾고, 없으면 사용자 조작이 필요하다고 명시한다.

## 대표 흐름

**배관 한 계통의 제작 산출물** — 순서가 바뀌면 번호가 빠진 아이소나 합계가 맞지 않는 MTO가 나온다.

1. 스풀 옵션(`SPLGENOPT`)과 번호 옵션(`SPLNUMOPT`)을 읽고, 프로젝트 표준과 다르면 보고한다.
2. 스풀을 생성하거나 갱신한다. Shop/Field Break가 바뀌었으면 해당 PIPE의 스풀을 다시 정렬한다.
3. 스풀·용접·조인트·파트·벤드 번호를 검사 → 갱신 → 재검사한다.
4. MTO를 만들고 BOM과 중량 합계를 스풀 멤버와 대조한다.
5. 번호가 확정된 뒤 아이소를 생성한다.

**구역 단위 일괄 도면**

1. Area(IDLI)와 템플릿 도면·시트·뷰를 확인한다. 새 템플릿이 필요하면 먼저 사용자 승인을 받는다.
2. Process list와 Task 순서를 정한다. 예: 라벨 정렬 `abaarrange` → 리포트 `abareport` → 출력 `abapdf`/`abaplot`.
3. 소수 Area로 시험 실행한다. 로그(`ABALOGGING`)에 남은 오류·프롬프트를 확인한 뒤 전체를 실행한다.
4. 도면별 시트 수, 출력 파일, 실패 도면 목록을 보고한다.

## 멈추고 확인할 때

- 기존 번호를 전부 다시 매기는 작업(`renumber`, `erase`)이나 라이브러리·템플릿 수정이 필요하다.
- 요청 형식이 외부 AutoCAD(`AutoDraftACAD`)나 프린터 드라이버(`plotcadc.bat`)에 의존하는데 해당 환경이 확인되지 않았다.
- 필요한 기능이 Tier 4 경로에만 있다.
- 프로젝트 표준 옵션(아이소 옵션 스위트, DXF·DGN 구성, MTO 옵션)을 찾을 수 없다.

## 검수와 보고

1. 산출물을 다시 읽어 확인한다. 도면은 시트·뷰 수와 뷰 한계, 아이소는 PIPE별 `.plt`·`.idf` 존재, 스풀은 번호 중복과 누락(`check`)·MTO 합계를 본다.
2. 외부 EXE·BAT 결과는 종료 코드만으로 판정하지 않는다. 출력 파일의 존재·크기·수정 시각과 로그의 오류 패턴을 함께 본다.
3. 모델 DB 변경(스풀·번호 요소 생성)과 파일 출력(PLT·PDF·DXF)을 구분해 보고한다. 저장 여부와 출력 경로를 적는다.
4. 근거 등급을 함께 적는다. [관측]은 설치본 정적 근거, [추론]은 정적 근거로부터의 해석, [미확인]은 실행 검증이 없는 항목이다. 무인 아이소 워크플로, `DrawingExporterAPI`의 무장치 동작, `SPOOLING` 하위 키워드의 정확한 철자는 [미확인]으로 남긴다.
