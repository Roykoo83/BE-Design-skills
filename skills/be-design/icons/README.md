# 아이콘 팩 (Phosphor Icons · fill)

PPT 생성용 아이콘 164개. 교육·여행·행사·제안서 주제를 한 가지 굵기(fill)로 통일했다.

## 출처·라이선스

- 저장소: https://github.com/phosphor-icons/core
- 버전: `package.json` 2.1.1, main 커밋 `2b75f3ad12b420c9504ef05df8d2564a28f8500e` (2026-01-06)
  - 최신 릴리스 태그 v2.0.8에는 `person-simple-swim`·`hospital`·`building` 등이 없어 main 커밋을 썼다.
- 원본 경로: `assets/fill/<이름>-fill.svg` → 이 폴더에서는 `-fill` 접미사를 뗀 이름으로 저장
- 라이선스: MIT (`LICENSE-icons.txt`에 원문 그대로). 상업적 사용·수정·재배포 가능, 아이콘별 출처 표기 의무 없음.
  배포할 때 `LICENSE-icons.txt`를 함께 넣는 것이 유일한 조건이다.

## 폴더

| 폴더 | 내용 | 개수 |
|---|---|---|
| `svg/` | 원본 SVG (`fill="currentColor"`, 수정 없음) | 164 |
| `white/` | PNG 512×512, 투명 배경, `#FFFFFF` — 색 원 안에 넣는 용도 | 164 |
| `ink/` | PNG 512×512, 투명 배경, `#26262B` | 164 |
| `red/` | PNG 512×512, 투명 배경, `#C00000` | 164 |
| `index.json` | 아이콘 이름(확장자 제외) → 한국어 검색어 | 164 |
| `_preview.png` | 전체 미리보기 (red, 흰 배경) | 1 |

파일 이름은 네 폴더에서 같다. 예: `index.json`의 `"airplane"` → `red/airplane.png`, `svg/airplane.svg`.

## 색을 만든 방법

원본 SVG의 `currentColor`를 색상 코드로 바꾼 뒤 resvg(`@resvg/resvg-js` 2.6.2)로 512px 래스터화했다.
원본 그림이 캔버스 끝까지 닿는 아이콘이 있어(예: `graduation-cap`), PNG는 viewBox를 사방 12단위씩 넓혀(`-12 -12 280 280`) 모두 같은 비율로 여백을 뒀다(512px 기준 최소 21px). `svg/` 원본은 여백이 없다.
다른 색이 필요하면 `svg/` 파일에서 같은 방식으로 `currentColor`만 바꾸면 된다.

## 단계 번호

`number-circle-one` … `number-circle-nine` (1~9).

## 대체하거나 빠진 주제

- 여권: 전용 아이콘 없음 → `identification-card`(신분증), `identification-badge`로 대체
- 학교 건물: 전용 아이콘 없음 → `buildings`, `chalkboard-teacher`, `student`로 대체
- 호텔: 전용 아이콘 없음 → `bed`, `building`으로 대체
