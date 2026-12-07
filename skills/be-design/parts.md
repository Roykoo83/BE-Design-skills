# 부품 목록

레시피의 `slides`에 넣는 부품이다. `part`에 이름을, 나머지 칸에 내용을 넣는다. 묶음은 JSON 배열로 쓴다(예: `["09:30", "도착", "설명"]`).
상한을 넘기면 `build.py`가 오류를 낸다. 그때는 글자를 줄이지 말고 슬라이드를 나눈다.

## 두 계열

부품은 두 계열이 있고, 칸이 같은 짝은 이름만 바꿔 쓸 수 있다. 한 문서에서는 한 계열만 쓴다.

| esc 계열 (선·여백·큰 글자) | 기본 계열 (색면·띠·아이콘) |
|---|---|
| `esc_cover` | `cover` |
| `esc_section` | `section` |
| `esc_statement` | `statement` |
| `esc_stat_band` | `stat_band` |
| `esc_list` | `numbered_list` |
| `esc_timeline` | `timeline` |
| `esc_process` | `process` |
| `esc_compare` | `compare` |
| `esc_checklist` | `checklist` |
| `esc_table` | `table` |
| `esc_closing` | `closing` |
| `esc_onepage` | `onepage` |
| `schedule_esc` | `schedule_mobile` |

esc 계열 머리의 키캡 표식 글자는 테마의 `mark`가 정한다(`""`면 표식 없음). `DESIGN.md` 참고.

## esc 계열

| 부품 | 쓰는 때 | 판형 |
|---|---|---|
| `schedule_esc` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |
| `esc_cover` | 표지 | 16:9 |
| `esc_section` | 간지 | 16:9 |
| `esc_statement` | 한 문장 (70자 이내) | 16:9 |
| `esc_stat_band` | 숫자 3~5개와 한 문장 | 16:9 |
| `esc_list` | 순서가 있는 구성 3~5개 | 16:9 |
| `esc_timeline` | 시간 순서 3~5개 | 16:9 |
| `esc_process` | 단계 3~5개 | 16:9 |
| `esc_compare` | 전후·좌우 비교 (글) | 16:9 |
| `esc_before_after` | 전후 비교 (그림 두 장, 자르지 않음) | 16:9 |
| `esc_checklist` | 확인 목록 2~3묶음 | 16:9 |
| `esc_table` | 표 (머리 1줄 + 최대 8줄, 최대 6열) | 16:9 |
| `esc_closing` | 마지막 장, 연락처 | 16:9 |
| `esc_onepage` | A4 한 장 제안서·리플릿 | a4 |
| `esc_guide` | 따라 하기 안내문. 단계 2~4개와 붙여 넣을 문장 | a4 |
| `esc_prompt` | 요청문 한 건과 그 결과 그림을 한 쪽에 | a4 |

## 기본 계열과 그 밖의 부품

| 부품 | 쓰는 때 | 판형 |
|---|---|---|
| `cover` | 표지 | 16:9 |
| `section` | 간지 | 16:9 |
| `statement` | 한 문장 (70자 이내) | 16:9 |
| `stat_band` | 숫자 3~5개와 한 문장 | 16:9 |
| `numbered_list` | 순서가 있는 구성 3~5개 | 16:9 |
| `reason_strip` | 이유·특징 3~5개 (아이콘) | 16:9 |
| `timeline` | 시간 순서 3~5개 | 16:9 |
| `process` | 단계 3~5개 | 16:9 |
| `compare` | 전후·좌우 비교 (글) | 16:9 |
| `matrix` | 2×2 네 칸 | 16:9 |
| `org` | 조직·구조 | 16:9 |
| `checklist` | 확인 목록 2~3묶음 | 16:9 |
| `people` | 사람 소개 2~4명 | 16:9 |
| `photo_grid` | 사진 2~6장 | 16:9 |
| `table` | 표 (머리 1줄 + 최대 8줄, 최대 6열) | 16:9 |
| `closing` | 마지막 장, 연락처 | 16:9 |
| `onepage` | A4 한 장 제안서·리플릿 | a4 |
| `schedule_mobile` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |
| `schedule_editorial` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |
| `schedule_pass` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |
| `schedule_line` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |
| `schedule_block` | 휴대폰 하루 일정 + 꼭 챙길 것 | mobile |

## 칸

### `cover`

Brand-colour cover: huge title, big circle motif, small outline circle.

- 꼭 넣는 칸: `title`
- 넣어도 되는 칸: `subtitle`, `meta`, `brand_label`, `kicker`

### `section`

Divider slide: big number on brand colour.

- 꼭 넣는 칸: `number`, `title`
- 넣어도 되는 칸: `note`

### `statement`

One sentence, nothing else. text may contain one '\n'.

- 꼭 넣는 칸: `eyebrow`, `text`
- 넣어도 되는 칸: `by`, `footer`

### `stat_band`

Top brand band with one statement; stat cards straddle the edge. stats: [(value, label)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `statement`, `stats`
- 넣어도 되는 칸: `note`, `footer`

### `numbered_list`

Numbered rows joined by a dashed spine. items: [(name, headline, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `items`
- 넣어도 되는 칸: `footer`

### `reason_strip`

Circles joined by a dashed line, title and note under each. items: [(icon_or_None, title, note)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `items`
- 넣어도 되는 칸: `footer`

### `timeline`

Horizontal timeline with time labels. steps: [(time, name, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `steps`
- 넣어도 되는 칸: `footer`

### `process`

Chevron flow. steps: [(name, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `steps`
- 넣어도 되는 칸: `footer`

### `compare`

Two columns; the right one is emphasised. left/right: (label, [points]) with 2~5 points.

- 꼭 넣는 칸: `eyebrow`, `title`, `left`, `right`
- 넣어도 되는 칸: `footer`

### `matrix`

2x2. cells: 4 x (title, note) in order top-left, top-right, bottom-left, bottom-right.

- 꼭 넣는 칸: `eyebrow`, `title`, `cells`
- 넣어도 되는 칸: `x_label`, `y_label`, `highlight`, `footer`

### `org`

Structure chart. root: (name, role). children: [(name, role, [members])] 2~4, up to 4 members each.

- 꼭 넣는 칸: `eyebrow`, `title`, `root`, `children`
- 넣어도 되는 칸: `footer`

### `checklist`

Check items in 2~3 columns. groups: [(heading, [items])] with up to 6 items each.

- 꼭 넣는 칸: `eyebrow`, `title`, `groups`
- 넣어도 되는 칸: `footer`

### `people`

Profile cards. persons: [(name, role, [lines], photo_path_or_None)] 2~4.

- 꼭 넣는 칸: `eyebrow`, `title`, `persons`
- 넣어도 되는 칸: `footer`

### `photo_grid`

Photos with captions. photos: [(path, caption)] 2~6. First photo is large when there are 3 or 5.

- 꼭 넣는 칸: `eyebrow`, `title`, `photos`
- 넣어도 되는 칸: `footer`

### `table`

Header row + up to 8 body rows, up to 6 columns.

- 꼭 넣는 칸: `eyebrow`, `title`, `rows`
- 넣어도 되는 칸: `note`, `col_widths`, `footer`

### `closing`

Brand-colour closing slide. lines: [(label, value)] up to 4.

- 꼭 넣는 칸: `title`, `lines`
- 넣어도 되는 칸: `note`, `brand_label`

### `onepage`

One-page proposal / leaflet.
stats: [(value, label)] 3~5 · program: [(name, headline, detail)] 3~5
profile: [str] 2~5 · reasons: [(icon, title, note)] 3~5 · contact: [str] 1~3

- 꼭 넣는 칸: `title`, `subtitle`, `stats`, `program`, `profile`, `reasons`, `contact`
- 넣어도 되는 칸: `kicker`, `brand_label`, `program_title`, `profile_title`, `reasons_title`, `photo`

### `schedule_mobile`

One-day schedule for a phone screen.
items: [(time, name, detail, icon)] 3~6. time like "08:10" or "09:00~13:00". detail up to 34 chars.
actions: [(icon, text)] 1~4, each up to 26 chars — what the reader must DO.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `schedule_editorial`

Editorial: no cards, no icons. Hairlines, big numerals, one accent colour.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `schedule_pass`

Boarding pass: dark ground, one paper ticket with a tear line, fields in small caps.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `schedule_line`

Transit map: one thick line, stations, interchange rings; actions as platform signs.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `schedule_block`

Poster: hard-edged colour fields, very large numerals, no rounded corners.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `schedule_esc`

Brand style 'esc': keycap mark, mono labels, heavy grotesque numerals.
The rule under each row doubles as a duration bar (length = how long it lasts).
칸의 모양은 `schedule_mobile`와 같다: items: [(time, name, detail, icon)] 3~6. time like "08:10" or "09:00~13:00". detail up to 34 chars.
actions: [(icon, text)] 1~4, each up to 26 chars — what the reader must DO.

- 꼭 넣는 칸: `date`, `title`, `items`, `actions`
- 넣어도 되는 칸: `kicker`, `brand_label`, `actions_title`, `note`

### `esc_cover`

`cover`와 칸이 같다.
칸의 모양은 `cover`와 같다: Brand-colour cover: huge title, big circle motif, small outline circle.

- 꼭 넣는 칸: `title`
- 넣어도 되는 칸: `subtitle`, `meta`, `brand_label`, `kicker`

### `esc_section`

`section`와 칸이 같다.
칸의 모양은 `section`와 같다: Divider slide: big number on brand colour.

- 꼭 넣는 칸: `number`, `title`
- 넣어도 되는 칸: `note`

### `esc_statement`

`statement`와 칸이 같다.
칸의 모양은 `statement`와 같다: One sentence, nothing else. text may contain one '\n'.

- 꼭 넣는 칸: `eyebrow`, `text`
- 넣어도 되는 칸: `by`, `footer`

### `esc_stat_band`

`stat_band`와 칸이 같다.
칸의 모양은 `stat_band`와 같다: Top brand band with one statement; stat cards straddle the edge. stats: [(value, label)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `statement`, `stats`
- 넣어도 되는 칸: `note`, `footer`

### `esc_list`

`numbered_list`와 칸이 같다.
칸의 모양은 `numbered_list`와 같다: Numbered rows joined by a dashed spine. items: [(name, headline, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `items`
- 넣어도 되는 칸: `footer`

### `esc_timeline`

`timeline`와 칸이 같다.
칸의 모양은 `timeline`와 같다: Horizontal timeline with time labels. steps: [(time, name, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `steps`
- 넣어도 되는 칸: `footer`

### `esc_process`

`process`와 칸이 같다.
칸의 모양은 `process`와 같다: Chevron flow. steps: [(name, detail)] 3~5.

- 꼭 넣는 칸: `eyebrow`, `title`, `steps`
- 넣어도 되는 칸: `footer`

### `esc_compare`

As-is / to-be in words. Left is plain, right sits on a full colour field.
칸의 모양은 `compare`와 같다: Two columns; the right one is emphasised. left/right: (label, [points]) with 2~5 points.

- 꼭 넣는 칸: `eyebrow`, `title`, `left`, `right`
- 넣어도 되는 칸: `footer`

### `esc_before_after`

As-is / to-be in pictures. before/after: (label, image_path, caption). Pictures are never cropped.

- 꼭 넣는 칸: `eyebrow`, `title`, `before`, `after`
- 넣어도 되는 칸: `footer`

### `esc_checklist`

`checklist`와 칸이 같다.
칸의 모양은 `checklist`와 같다: Check items in 2~3 columns. groups: [(heading, [items])] with up to 6 items each.

- 꼭 넣는 칸: `eyebrow`, `title`, `groups`
- 넣어도 되는 칸: `footer`

### `esc_table`

`table`와 칸이 같다.
칸의 모양은 `table`와 같다: Header row + up to 8 body rows, up to 6 columns.

- 꼭 넣는 칸: `eyebrow`, `title`, `rows`
- 넣어도 되는 칸: `note`, `col_widths`, `footer`

### `esc_closing`

`closing`와 칸이 같다.
칸의 모양은 `closing`와 같다: Brand-colour closing slide. lines: [(label, value)] up to 4.

- 꼭 넣는 칸: `title`, `lines`
- 넣어도 되는 칸: `note`, `brand_label`

### `esc_onepage`

A4 one-pager in the 'esc' style. Same arguments as onepage().
칸의 모양은 `onepage`와 같다: stats: [(value, label)] 3~5 · program: [(name, headline, detail)] 3~5
profile: [str] 2~5 · reasons: [(icon, title, note)] 3~5 · contact: [str] 1~3

- 꼭 넣는 칸: `title`, `subtitle`, `stats`, `program`, `profile`, `reasons`, `contact`
- 넣어도 되는 칸: `kicker`, `brand_label`, `program_title`, `profile_title`, `reasons_title`, `photo`

### `esc_guide`

A4 안내문 한 쪽. steps: [(제목, 설명, 붙여 넣을 문장)] 2~4개. 문장이 없으면 "".

- 꼭 넣는 칸: `number`, `title`, `lead`, `steps`
- 넣어도 되는 칸: `footer`, `kicker`, `brand_label`

### `esc_prompt`

A4 한 쪽. rows: [(칸 이름, 내용)] 3~10개, 내용에 줄바꿈 가능. result: 결과 그림 경로(없어도 됨, 자르지 않음).

- 꼭 넣는 칸: `number`, `title`, `lead`, `rows`
- 넣어도 되는 칸: `result`, `result_caption`, `footer`, `kicker`, `brand_label`, `rows_title`

## 색 이름

`brand` 강조색, `ink` 글자색, `ink2`, `ink3`, `paper` 바탕, `panel`, `line`, `on_brand` 강조색 위 글자.

## 아이콘

esc 스타일은 아이콘을 쓰지 않는다. 다른 스타일에서는 `icons/index.json`에서 한국어 검색어로 찾아 파일 이름(확장자 없이)을 쓴다.
