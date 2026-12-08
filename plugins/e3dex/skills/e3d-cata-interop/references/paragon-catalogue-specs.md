# 카탈로그 · 스펙 · UDA 읽기 전용 조회 (D10)

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 0. 읽기 전용 원칙 (Admin / 카탈로그 관리 영역 비간섭)

- 카탈로그·스펙·볼트표·COCO 표·물성(Properties DB)·UDA 정의는 전사/프로젝트 공유 기준 데이터다.
- 이 스킬은 **설계자가 현재 열린 세션에서 스펙과 부품을 확인하는 읽기 전용 조회만** 다룬다.
- 카탈로그·스펙·물성의 생성·수정·변환·삭제는 전담 카탈로그/Admin 담당자 영역이므로 실행하지 않는다. 수정이 필요하면 누락 품목·구경·규격과 영향 범위를 정리한 **변경 요청 내역**만 작성해 사용자에게 전달한다.

## 1. 모듈 참고 정보 (조회 전용)

| 모듈 | 번호 | 호스트 | 비고 |
|---|---:|---|---|
| Paragon | 81 | `des.exe -module=81 -modulename=Paragon`, `cata.exe` | 카탈로그·스펙 관리 모듈(설계자 에이전트는 진입·쓰기 금지) |
| Propcon | 27 | `des.exe -module=27` | 물성 DB 관리(쓰기 금지) |
| Specon | 17 | `spc.exe` | 스펙 관리(쓰기 금지) |

- 일반 설계 작업 중 스펙·부품·볼트·UDA를 확인할 때는 Paragon/Propcon/Specon을 따로 열지 않고, **현재 열린 Design/Draw 세션의 읽기 전용 API·PML 조회**만 사용한다.

## 2. 읽기 전용 조회 API 및 PML 표면

| 조회 목적 | 읽기 전용 진입점 | 비고 |
|---|---|---|
| SPEC·SCOM·CATE 계층 탐색 | `TypeFilter.ScanBelow`, `DbElement.Members`, `DbElement.GetAsString` | Tier 1 읽기 전용 |
| 스펙 선택 표(Selection Table) 확인 | `STCHOOSEDATA.getSelTabs() is ARRAY` (`PMLLIB/paragon/objects/stchoosedata.pmlobj` L652) | Tier 2 읽기 전용. 배관·케이블 스펙 선택 검증에 공용 사용 |
| 요소 타입·유효 속성 조회 | `DbElementType.GetElementType`, `IsAttributeValid`, `MemberTypes`, `OwnerTypes` | Tier 1 읽기 전용 |
| 속성·UDA 허용값 및 설명 조회 | `DbAttribute.GetAllAttributes`, `GetAllowedUDAValuesAndDescriptions` | Tier 1 읽기 전용(UDA 정의 변경 금지) |
| 현재 세션 MDB 내 DB 목록 확인 | `e3d_work_context` (inspect) 또는 `MDB.GetDBArray` | 읽기 전용. MDB/DB 구성 변경 금지 |

## 3. 설계자가 자주 확인하는 카탈로그 항목

1. **배관·구조·케이블 스펙 존재 여부**: 프로젝트 MDB에 포함된 `SPEC` 목록과 특정 구경(`BORE`)·단부(`CONN`) 품목의 선택 가능 여부를 조회한다.
2. **볼트·COCO 정합성 점검**: 플랜지 접속 오류나 ISO 경고가 뜰 때 대상 `SPREF`의 연결 코드와 볼트 참조가 스펙에 정의되어 있는지 **읽기 전용으로 대조**한다.
3. **Detail / Material 텍스트 확인**: 아이소메트릭·MTO에 출력되는 `DTXR`/`MTXX` 등 텍스트 참조가 비어 있거나 불일치하는지 조회한다.
4. **카탈로그 변경이 필요할 때의 보고 형식**:
   - 대상 스펙 이름(`SPEC`), 누락된 `STYPE`/구경/단부 규격
   - 영향받는 설계 라인·부재 Ref 목록
   - "카탈로그/Admin 담당자에게 반영 요청 필요" 명시 (에이전트가 직접 수정하지 않음)
