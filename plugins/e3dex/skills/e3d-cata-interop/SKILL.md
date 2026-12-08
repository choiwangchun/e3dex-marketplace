---
name: e3d-cata-interop
description: AVEVA E3D 2.10에서 카탈로그·스펙·UDA의 읽기 전용 조회, 계통도(SMM) 검색, 레이저 점군(LFM) 참조, IFC·SDNF·Bocad·DGN·STL·RVM·AVEVA NET 모델 교환과 로컬 파일 변환을 다룰 때 사용한다. Admin·Monitor·Lexicon·Global·MDB/DB 구성 변경이나 카탈로그·스펙 쓰기에는 간섭하지 않는다.
---

# CATALOGUE (READ-ONLY) · SMM · LASER · INTEROP

카탈로그·스펙·UDA와 프로젝트 관리 DB는 모든 설계 모듈이 공유하는 기준 데이터다. 이 스킬은 **설계자 관점의 읽기 전용 기준 데이터 조회와 모델/도면 교환(Interop)** 만 다룬다.

## 절대 경계 — Admin 영역 간섭 금지

- **Admin 영역(D11) 완전 제외**: 프로젝트·MDB·DB 생성/설치/변경, 사용자·팀·권한, Monitor/Admin 모듈 전환, Lexicon UDA 정의 생성/변경, Global 멀티사이트, DB 무결성 도구, 공유 E3D 설치 폴더 및 공용 `PMLLIB` 수정에는 **절대 간섭·실행하지 않는다**.
- **카탈로그·스펙(D10)은 읽기 전용**: 스펙·SCOM·볼트/COCO 표·UDA 허용값의 **조회만** 수행한다. 카탈로그·스펙·물성 DB의 생성·수정·변환은 전담 관리자 영역이므로 실행하지 않고 변경 요청서로만 정리해 안내한다.
- **세션 범위 준수**: 현재 열린 Design/Draw 세션의 읽기 전용 조회로만 기준 데이터를 확인한다. Admin·Monitor 모듈을 따로 열거나 전환하지 않는다.

## 작업 분담

| 요청 | 따를 문서 |
|---|---|
| 현재 프로젝트 스펙·SCOM·구경·볼트/COCO 표·선택 표·UDA 값 **읽기 전용 조회** | [카탈로그·스펙 읽기 전용 조회](references/paragon-catalogue-specs.md) |
| 계통도(SMM) Searches 조회, Integrator/SVGCompare UI 경계, 점군(LFM)·레이저 볼륨 참조 | [SMM · Laser 점군 참조](references/smm-laser-readonly.md) |
| IFC·SDNF·Bocad·DGN·STL·Review RVM·AVEVA NET·AVMap 모델 교환 및 로컬 텍스트/플롯 변환 | [Interop · Exporter · 로컬 변환](references/interop-exporters-batch.md) |
| 도면·아이소·스풀 산출물 | [DRAW · ISO · SPOOL](../e3d-draw-iso-spool/SKILL.md) |

## 작업 전 확인

1. 실제 프로젝트·MDB 세션 연결, 작업 대상 선택, 매크로 실행은 [이 플러그인의 E3D 작업 절차](../e3dex/SKILL.md)를 따른다.
2. 대상 영역과 읽기/쓰기 성격을 먼저 구분한다.
   - 카탈로그·스펙·UDA·SMM 요소 조회 → **읽기 전용**
   - SDNF·Bocad·IFC·RVM 내보내기 → 출력 위치·로그 위치 지정(기존 파일 덮어쓰기 여부 확인)
   - DGN·STL·SDNF·Bocad 가져오기 → 먼저 매크로/결과를 요약 보고하고, 승인된 Design 쓰기 대상 `SITE`에만 적용
3. 어드민 영역 작업(DB 설치/변경, MDB 변경, UDA 정의 추가, 카탈로그/스펙 수정, 공유 `PMLLIB` 수정) 요청이 들어오면 즉시 중단하고 전담 관리자에게 요청해야 함을 알린다.

## 요청별 작업

| 작업 | 적용 방법 |
|---|---|
| 카탈로그·스펙 조회 (읽기 전용) | 현재 세션에서 `TypeFilter`·`DbElement.Members`로 SPEC·SCOM·CATE 계층을 읽는다. 스펙 선택 표는 `STCHOOSEDATA.getSelTabs() is ARRAY`로 조회한다. |
| 속성·UDA 허용값 조회 (읽기 전용) | 현재 세션에서 `DbAttribute.GetAllAttributes`·`GetAllowedUDAValuesAndDescriptions`로 읽기 전용 조회만 수행한다. |
| 계통도(SMM) 조회 | SMM Searches는 `SearchGroup.Load`로 조회한다. Integrator·SVGCompare·ConnMap은 UI 전용(Tier 4)이다. |
| 점군(Laser) 참조 | `ZFlaserModelExec`(LFM 환경 `zfpath` 필요) 및 `AVEVA.LaserVolumeAddin` DB 요소를 참조한다. `LFM.exe`는 x64 별도 GUI 프로세스다. |
| 구조·CAD 교환 | SDNF·Bocad는 매개변수 파일 1개, ImPLANT는 문서화된 명령행, IFC는 `IFCEXPORTEROBJ`, RVM은 `PMLUI/intf/review/mexprep`로 처리한다. |
| 로컬 파일 인코딩·플롯 | 사용자 소유 로컬 파일에 한해 `Transc.exe`·`plotcadc.bat`를 사용한다(공유 E3D 설치 폴더 대상 금지). |

## 자동화 경계

- **허용 (Tier 1·2 세션 내 읽기/교환)**: 스펙·SCOM·UDA 읽기 전용 조회, SMM Searches, IFC export PML 객체, Review RVM export, Laser 볼륨 조회.
- **허용 (Tier 3 로컬 변환 EXE)**: 정적 명령행 계약이 확인된 교환기만 무인 실행한다(`pdms2sdnf`, `sdnf2pdms`, `Aveva2Bocad`, `Bocad2Aveva`, `ImPLANT-I`, `ImPLANT-I2`, `ImPLANT-STL`, 로컬 파일용 `Transc`). `AVMapConverter.exe`는 experimental이다.
- **pause 회피**: `catalogue.bat`·`launch.bat`·`execute_plant_lfm.bat`·`set_project_evars.bat`에는 대화형 pause 경로가 있으므로 직접 실행하지 않고 필요한 환경 변수만 캡처해 EXE를 직접 호출한다.
- **차단 / 제외 (Tier 4 · Admin X)**: 모든 Admin/Monitor/Lexicon/Global 변경 작업, 카탈로그/스펙 쓰기, 공유 `PMLLIB` 수정, Integrator·SVGCompare·ConnMap UI, `LFM.exe` 내부 조작, 외부 서비스(ERM·Datasheets·DesignInContext·Connect SDK).

## 검수와 보고

1. 외부 변환 EXE 결과는 종료 코드만으로 판정하지 않는다(종료 코드 의미 [미확인]). (a) 종료 코드, (b) 지정 출력 파일의 존재·크기·수정 시각, (c) 로그 오류 패턴을 모두 확인한다.
2. 가져오기(ImPLANT·Bocad2Aveva·sdnf2pdms)로 생성된 매크로는 적용 전에 요소 수·종류·좌표 범위를 먼저 보고하고, 승인된 대상 `SITE`에만 반영한다.
3. 근거 등급([관측]·[추론]·[미확인])을 유지한다. Bocad 출력 확장자, `IFilterAPI.exe` 인자, `LFM.exe` 무인 계약은 [미확인]으로 남긴다.
