# Spooler · 네이티브 명령 · MTO

AVEVA E3D 2.10 설치본 정적 분석 근거다. [관측]=정적 근거, [추론]=정적 근거로부터의 해석, [미확인]=실행 검증 없음. 실제 세션 실행은 [이 플러그인의 E3D 작업 절차](../../e3dex/SKILL.md)를 따른다.

## 1. 기동과 UI 껍데기

- 기동: `des.exe -module=83 -modulename=Spooler`. launch.bat이 83을 넘긴다. launch.bat에는 pause 경로가 있으므로 무인 실행에서는 BAT를 직접 부르지 않고 같은 인자로 EXE를 호출한다.
- 메인 폼: `PMLUI/spl/gen/fsystem`(L33·36·71·98)이 MAIN 폼 `!!spooler`를 정의하고 callback으로 `!!splMainBarInit`을 지정한다. 메뉴는 Spooler·Display·Query·Settings·Utilities이다. **`!!splMainBarInit`과 메인 바 함수(`splmainbarconstr`·`splmainbarcntrl`·`splmainbartrack`)는 UI 전용이므로 무인 실행에서 호출하지 않는다.**
- PML1: `admin/binload`, `admin/edefaults`, `gen/rebuilddbar`. 별칭은 `CALLSPLG` → `%PMLUI%/SPL/GEN/$S1`이다.
- Addin: `SpoolerAddins.xml` 12개(`PipeFabricationAddin`, `DrawListAddin` 포함). PMLUI addin `GEN`, `MMS`, `APPSPLVNET`(`appVNETSPL`, AVEVA NET 스풀 내보내기).
- 연계 키: `AVEVA.Draw.CommandPipeSpoolAdmin`(PML 정의), `AVEVA.HVACDesigner.CommandHvacSpool`, `AVEVA.MDS.CommandSpooling`.
- PML2: `PMLLIB/spooler` 80개 파일(폼 33). 대표 진입점은 `!!splCreateAction`, `!!splNavigate`, `SPLBENDN.ce`다.

## 2. 네이티브 명령 `SPOOLING` · `PARTNO` · `PBENDNUMBER`

**원문까지 관측된 문장** [관측]

| 문장 | 위치 |
|---|---|
| `SPOOLING ADD CE $!element` | 파이프 제작 병합 함수 `pfspoolingmege` L72 |
| `SPOOLING REMOVE $!spoolRef` | `pfspoolingmege` L81 |
| `SPOOLING REMOVE $!element` | `spldelete.pmlfnc` `splDelete` L84 |
| `SPOOLING REMOVESPLTMPS $!<element.owner>` | `splDelete` L86 |
| `SPOOLING REMOVE $!element MEMBERS` | `splDelete` L89 |

`splDelete`는 ISOD 데이터베이스의 요소만 삭제하도록 제한된 Spooler 전용 삭제 함수다.

**명령 키워드와 호출 메서드만 관측된 경우** — 메서드 이름에서 하위 키워드를 [추론]했다. 정확한 철자와 인자 순서는 [미확인]이므로, 실행 전에 해당 메서드 원문을 세션에서 확인하거나 메서드 자체를 호출한다.

| 의도 | 호출 메서드 (명령 위치) | 추정 문법 |
|---|---|---|
| 스풀링 네트워크 옵션 | `SPLGENOPT.coreSettings` L240–244. 같은 객체에 `constraint`·`priority`·`multiway`·`numberingOrder` 메서드 | `SPOOLING OPTIONS CONSTRAINT / PRIORITY / MULTIWAY / NUMBERING ORDER` |
| Field 포함 | `SPLFUNCTIONS.includeFields` L380 | `SPOOLING OPTIONS INCLUDEFIELDS` |
| 스풀 도면 멤버 추가·제거 | `SPLFUNCTIONS.splDrgAdd` L795, `splDrgRemove` L831 | `SPOOLING ADD` / `SPOOLING REMOVE` |
| 멤버 재정렬 | `SPLREORDER.reOrder` L127 | `SPOOLING REORDER` |
| 번호 정렬·갱신 | `SPLSPOOLN`·`SPLWELDN`·`SPLJOINTN`·`SPLFIELDN`의 `align`·`alignReqd`·`alignBoth`·`alignBothReqd`, `SPLCOMMONN.alignTidy` L158 | `SPOOLING UPDATE [FORCED｜NOFORCE]`, `SPOOLING CHECK` |
| 용접 생성 | `splcreatweld.pmlfrm` `atPpoint` L344·355, `inTubePos` L626·633 | `SPOOLING CREATE WELDS [JOINTS]` |
| 파트 번호 | `SPLPARTN.erase` L133, `check` L165, `renumber` L247, `update` L282, `updateReqd` L307 | `PARTNO ERASE / CHECK / CREATE / UPDATE` |
| 풀드 벤드 번호 | `SPLBENDN.update` L257 | `PBENDNUMBER …` |

`PARTNO` 관련 확정 설명 [관측] (`splpbendcheck.pmlfnc`): `PARTNO CREATE <gid> PBEND` 후에는 연속 구간에 있는 풀드 벤드 튜브가 모두 같은 파트 번호를 받는다. `PARTNO CHECK <gid>`는 PBEND 옵션을 쓴 경우 중복 번호의 정확성을 아직 검사하지 않는다. 그래서 PBEND를 쓴 스풀은 `splpbendcheck` 결과로 파트 번호 갱신이 필요한지 따로 판단한다.

## 3. 옵션 객체

| 객체 | 설명 | 주요 메서드 |
|---|---|---|
| `SPLGENOPT` | 스풀러 일반 옵션 저장 | `default`, `globalInstance`, `localCopy`, `copyToGlobal`, `coreSettings`, `load`, `save`, `edit`, `constraint`, `priority`, `multiway`, `numberingOrder` |
| `SPLNUMOPT` | 스풀러 번호 옵션 저장 | `default`, `globalInstance`, `localCopy`, `copyToGlobal`, `coreSettings`, `load`, `save`, `edit`, `spools`, `fields`, `welds`, `joints`, `parts`, `bends`, `pulledBends`, `splPrefix`, `perSpool`, `interactive` |

옵션은 `localCopy`에서 바꾸고 `copyToGlobal` → `coreSettings`로 반영하는 구조다 [추론]. `SPLNUMOPT.interactive`가 켜져 있으면 무인 실행에서 끈 상태인지 확인한다. `edit`은 폼을 여는 경로일 수 있으므로 무인 실행에서 쓰지 않는다 [추론].

## 4. 번호 객체 (스풀·필드·용접·조인트·파트·벤드)

공통 기반은 `SPLCOMMONN`(번호 기능의 의사 가상 기반 클래스)이다. 구체 객체는 `SPLSPOOLN`(스풀), `SPLFIELDN`(Field), `SPLWELDN`(용접), `SPLJOINTN`(조인트), `SPLPARTN`(파트), `SPLBENDN`(벤드)이다.

`SPLPARTN`·`SPLBENDN`에서 관측된 메서드: `ce`, `erase`, `check`, `renumber`, `update`, `updateReqd`, `updatingText`, `alignTidy`, `start`, `getAttributes`, `listMembers`, `validate`, `setAttribute`. 이 중 `highlight`·`unhighlight`·`trackSelect`는 그래픽·선택 기반이므로 무인 작업에서 제외한다.

번호 작업은 **검사 → 필요 여부 판단 → 갱신 → 재검사** 순서로 한다.

1. `check`로 누락·중복을 찾는다.
2. `updateReqd`·`alignReqd`로 갱신이 필요한지 판단한다.
3. `update`·`align`(또는 `renumber`)으로 반영한다. 기존 번호를 전부 다시 매기는 `renumber`·`erase`는 사용자가 요청했을 때만 쓴다.
4. 다시 `check`한다.

관련 폼은 무인 대체 대상이다: `splupdate`(스풀 도면의 spool/weld/part/joint 번호 갱신), `splrenumber`, `splcheck`, `splnumedit`(번호 옵션), `splasbuilt`·`splmodify`(As-Built 번호 데이터 수정).

## 5. Shop/Field Break — `SPLSFBREAK`

- `PMLLIB/spooler/objects/splsfbreak.pmlobj`: "ppoint에서 spool/field break를 생성·삭제". 보조 함수 `splsfbreak.pmlfnc`는 "spool break 추가·제거"다.
- 관측된 메서드: `globalInstance`, `add`, `remove`, `start(!mode is STRING)`, `firstPick(!mode, !element is DBREF, !type)`, `secondPick(...)`, `rollbackEdg`, `removeEdg`, `rollbackTwoEdg`, `removeTwoEdg`, `addPA`, `addPL`, `addPO`, `removePA`, `removePL`, `removePO`.
- 멤버는 `edgPacket`·`edgTwoPacket`(`EDGPACKET`)과 first/second 요소·튜브·브랜치 플래그다. 즉 **3D 픽 기반**이며, `add`·`remove`·`start`·`firstPick`은 UI 결합(Tier 4)으로 판정됐다.
- `addPA`·`addPL`·`addPO` 계열은 PA/PL/PO 접미사로 위치를 구분한다. 접미사의 정확한 의미는 [미확인]이다. 무인 작업에서는 대상 ppoint 요소를 명시하고, 픽 상태 없이 동작하는지 소수 요소로 먼저 확인한다.
- 부품 단위 Shop 플래그는 `splshopflag`(piping component shop flag 수정) 경로다.

## 6. MTO · BOM · 중량

| 객체 | 설명 | 주요 메서드 |
|---|---|---|
| `SPLMTO` | 스풀 MTO 본체 | `buildMto`, `buildSingleMto`, `collectGroups`, `collectComps`, `resolveTubes`, `getBolts`, `getMtorefs`, `addAllow`, `orderForBom`, `listBom`, `totalWeights`, `listMembers`, `print` |
| `SPLMTOOPTIONS` | 배관 MTO 옵션 | `longItemcodes`, `itemDelimiter`, `clientCodeUda`, `fittAllow`, `oldPtnos`, `oldSplns`, `mitresAsTube`, `addOletSkey`/`removeOletSkey`, `addFlareSkey`/`removeFlareSkey`, `addBendGripRule`, `origin`, `sortBySpool`, `trace` |
| `SPLMTOCOMP` | 단일 배관 부품 MTO 데이터 | — |
| `SPLMTOTUBE` | 튜브 절단 조각 MTO 데이터 | — |
| `SPLMTOBOLT` | 볼트 MTO 데이터 | — |
| `SPLMTOMTOR` | 추가 MTO 항목 | — |

절차:

1. `SPLMTOOPTIONS`에서 품목 코드 형식(`longItemcodes`·`itemDelimiter`·`clientCodeUda`), 피팅 여유(`fittAllow`), 마이터 처리(`mitresAsTube`), 올렛·플레어 SKEY, 벤드 그립 규칙(`addBendGripRule`), 정렬(`sortBySpool`)을 확인한다.
2. `SPLMTO.buildMto`(또는 단일 스풀은 `buildSingleMto`)로 수집한다.
3. `orderForBom` → `listBom`으로 BOM, `totalWeights`로 중량 합계를 얻는다.
4. MTO 상태 속성은 `splmtostatus`(MTO status 속성 설정) 경로로 관리한다.
5. 결과의 품목 수·튜브 총길이·볼트 세트·중량을 보고하고, 옵션이 기본값과 다르면 그 값을 함께 적는다.

벤드 그립 규칙의 인자 형식과 기본 규칙 내용은 [미확인]이다.

## 7. Shipping Volume · As-Built · 기타

- Shipping Volume: `splshipvol.pmlfrm`이 스풀 선적 체적을 표시하고 메인 폼과 연결된다. 체적 값은 폼 표시 경로이므로, 무인 보고에는 폼이 쓰는 계산 함수를 찾아 쓰거나 [미확인]으로 남긴다.
- As-Built: `splasbuilt.pmlfrm`(모든 번호의 as-built 데이터 수정), `splmodify.pmlfrm`(as-built 데이터를 포함한 splDrg 수정).
- 스풀 도면 Drawlist: `spldrawlist.pmlfrm`, `spldrawlistadd.pmlfnc`. 상세 플롯: `spldetailplt.pmlfrm`.
- 속성: `splmodify.pmlfnc`(스풀러 요소 속성 수정), `splattweld`(설계 용접 속성), `splnwelds`(nwelds 속성), 객체 `SPLATTRIBUTES`.
- 용접 데이터: `splwelddata`(IWELD/RWELD/AWELD 데이터), `splwelds`(splDrg 용접 목록), `splbends`(splDrg 풀드 벤드 목록), `spljoints`.

## 8. 검수

1. 대상 PIPE의 모든 구성 요소가 정확히 한 스풀에 속하는지 확인한다(`listMembers`).
2. 번호 `check` 결과 누락·중복이 0인지 확인한다. PBEND를 쓴 경우 §2의 `PARTNO CHECK` 한계를 반영한다.
3. MTO 합계(품목 수·튜브 길이·중량)가 스풀 멤버와 일치하는지 대조한다.
4. 아이소에 번호를 실을 경우 번호 확정 후 아이소를 다시 생성한다([Isodraft 배치](isodraft-batch.md)).
5. DB 변경(SPLDRG·번호·용접 요소)과 파일 출력(MTO·플롯)을 구분해 보고한다.
