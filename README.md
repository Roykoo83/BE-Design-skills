# BE-Design-skills

**한국어** · [English](README.en.md)

![be-design이 동작하는 모습](docs/img/hero.gif)

Claude에게 "PPT 만들어 줘"라고 하면 매번 다른 디자인이 나옵니다. `be-design`은 **디자인을 먼저 인터뷰로 정하고**, 정한 디자인으로 PowerPoint 파일을 반복해서 만드는 Claude 스킬입니다.

- **양식이 있으면** 그 파일에서 배경, 로고, 색, 글꼴을 가져옵니다.
- **양식이 없으면** 원하는 느낌을 묻고, 검색해서, 견본 세 가지를 보여 드립니다.
- 결과는 그림이 아니라 **PowerPoint에서 고칠 수 있는 도형과 글자**입니다.
- 같은 덱을 **Claude 슬라이드**로 열어 화면에서 바로 고칠 수도 있습니다.

## 이렇게 동작합니다

![흐름](docs/img/flow.ko.png)

양식(어떻게 보일지)과 내용(무엇을 말할지)을 따로 받습니다. 양식의 슬라이드에 적혀 있던 글과 사진은 가져오지 않습니다. 다만 양식 파일 자체를 바탕으로 쓰는 방식을 고르면 슬라이드 마스터에 적힌 내용은 남으므로, 밖으로 보내기 전에 한 번 확인해 주세요.

![폴더](docs/img/folders.ko.png)

## 준비

| 필요한 것 | 설명 |
|---|---|
| **Claude** | Claude 데스크톱 앱(Code 탭) 또는 Claude Code. macOS와 Windows에서 동작합니다 |
| **Python 3.9 이상** | **Windows는 꼭 먼저 설치해야 합니다.** [python.org/downloads](https://www.python.org/downloads/)에서 받고, 설치 첫 화면에서 **"Add python.exe to PATH"를 체크**합니다. macOS는 대개 이미 있습니다 |
| **PowerPoint** | 결과를 열어 확인하고 마무리합니다 (Keynote로도 열립니다) |
| 글꼴 (권장) | 아래 [글꼴](#글꼴) 항목. 없어도 만들어지지만 다른 글꼴로 보입니다 |

Python이 있는지 모르겠다면 Claude에게 "파이썬이 설치돼 있는지 확인해 줘"라고 하면 됩니다.

## 설치 (3단계)

**1. 받기**

이 페이지 위쪽의 초록색 **Code** 버튼 → **Download ZIP** → 압축을 풉니다. (git을 쓰신다면 `git clone https://github.com/Roykoo83/BE-Design-skills.git`)

**2. 폴더 열고 설치 문장 붙여 넣기**

Claude 데스크톱 앱의 Code 탭(또는 Claude Code)에서 압축을 푼 폴더를 엽니다. 아래 문장을 그대로 붙여 넣습니다.

```
이 폴더의 install.py 를 실행해서 be-design 스킬을 내 컴퓨터에 설치해 줘.
파이썬과 python-pptx 가 없으면 알려 주고, python-pptx 는 설치해 줘.
끝나면 어디에 설치됐는지 알려 줘.
```

**3. 새 대화에서 시작**

새 대화를 열고 입력합니다. 질문이 하나씩 나오면 준비가 끝난 것입니다.

```
/be-design
```

<details>
<summary>플러그인으로 설치하기 (Claude Code)</summary>

```
/plugin marketplace add Roykoo83/BE-Design-skills
/plugin install be-design@be-design-skills
```

플러그인으로 설치하면 명령 이름이 `/be-design:be-design`이 됩니다. Python과 python-pptx는 따로 있어야 합니다(`python -m pip install python-pptx`).
</details>

자세한 순서와 붙여 넣을 문장은 **[설치 · 요청문 가이드 (PDF)](docs/GUIDE.pdf)** 에 있습니다.

## 써 보기

`prompts/` 폴더에 붙여 넣을 요청문이 있습니다. 빈칸만 바꿔 쓰면 됩니다.

| 하고 싶은 것 | 요청문 | 미리 만든 예시 |
|---|---|---|
| 일단 한 번 만들어 보기 | [`1_quick_try.txt`](prompts/1_quick_try.txt) | [`01_example_design_deck.pptx`](examples/01_example_design_deck.pptx) |
| **내 양식**의 디자인으로 만들기 | [`2_from_my_template.txt`](prompts/2_from_my_template.txt) | [`04_from_template.pptx`](examples/04_from_template.pptx) |
| **양식 없이** 디자인부터 정하기 | [`3_new_design.txt`](prompts/3_new_design.txt) | [`05_three_directions.pptx`](examples/05_three_directions.pptx) (견본 세 방향) |
| Claude 슬라이드로 열어 화면에서 고치기 | [`4_open_as_slides.txt`](prompts/4_open_as_slides.txt) | |
| 이미 있는 웹 페이지에 같은 디자인 입히기 | [`5_web_page.txt`](prompts/5_web_page.txt) | |
| 고치기, 세트로 저장하기 | [`6_fix_and_save.txt`](prompts/6_fix_and_save.txt) | |

연습용 자료가 들어 있습니다. 모두 가상의 내용입니다. 요청문은 **내려받은 이 폴더를 연 상태**를 기준으로 썼습니다. 다른 폴더에서 쓸 때는 `data/template`, `data/content` 대신 내 파일의 위치를 말해 주면 됩니다.

- `data/template/sample_template.pptx` 가상의 회사 양식
- `data/content/sample_baking_class.md` 가상의 베이킹 클래스 소개 자료

### 만들 수 있는 문서

| 문서 | 판형 |
|---|---|
| 소개 · 제안 · 설명회 PPT | 16:9, 4:3 |
| 1쪽 제안서, 리플릿, 공지, 안내문 | A4 |
| 포스터 | A4로 만들어 A3로 인쇄 |
| 휴대폰으로 보내는 하루 일정표 | 세로 9:16 ([예시](examples/03_phone_schedule.pptx)) |

## 양식과 내용을 나눠서 주세요

| | 양식 | 내용 |
|---|---|---|
| 무엇인가요 | 회사 템플릿, 전에 쓰던 발표 자료 | 이번 문서에 넣을 글, 표, 숫자 |
| 어디에 넣나요 | `data/template/` | `data/content/` |
| 무엇을 가져가나요 | 배경, 로고, 색, 글꼴 | 글과 숫자 (자료에 없는 것은 지어내지 않습니다) |

양식이 없을 때는 이렇게 진행합니다.

1. 하는 일, 받는 사람, 원하는 느낌, 정해진 색, 좋아하는 브랜드를 묻습니다.
2. 업종 · 느낌 · 참고 브랜드 · 색 조합으로 범위를 나눠 검색합니다.
3. 방향 세 가지를 내 내용으로 만든 견본 한 파일로 보여 드립니다.
4. 고른 방향이 "내 디자인"으로 저장됩니다. 다음부터는 이름만 말하면 됩니다.

검색에서 가져오는 것은 색의 관계, 글꼴의 성격, 여백 같은 **방향**뿐입니다. 남의 로고나 그림은 쓰지 않습니다.

## Claude 슬라이드로 열기

만든 덱을 Claude 슬라이드로도 열 수 있습니다. 화면에서 글자를 눌러 고치고, Claude에게 말로 고쳐 달라고 하고, 다 되면 PowerPoint나 PDF로 내려받습니다.

```
방금 만든 덱을 Claude 슬라이드로도 열어 줘.
```

- 링크 하나로 열립니다. **터미널(Claude Code)에서 만들고, 그 링크를 Claude 데스크톱 앱이나 웹에서 열어 이어서 고칠 수 있습니다.**
- 16:9와 4:3 덱만 됩니다. 사용하는 Claude에 슬라이드 기능이 있어야 합니다.
- 글꼴이 웹 글꼴로 바뀌어 PowerPoint 파일과 줄바꿈이 조금 다를 수 있습니다.

## 글꼴

글꼴 파일은 이 저장소에 들어 있지 않습니다. 쓰려는 디자인의 글꼴을 직접 설치해 주세요. 설치하지 않아도 파일은 만들어지고, PowerPoint가 다른 글꼴로 바꿔 보여 줍니다.

![추천 글꼴](docs/img/fonts.png)

| 글꼴 | 받는 곳 | 라이선스 |
|---|---|---|
| **Pretendard** (가장 먼저 설치) | [github.com/orioncactus/pretendard](https://github.com/orioncactus/pretendard/releases) | SIL OFL |
| **JetBrains Mono** | [jetbrains.com/lp/mono](https://www.jetbrains.com/lp/mono/) | SIL OFL |
| SUIT | [sun.fo/suit](https://sun.fo/suit/) | SIL OFL |
| Bricolage Grotesque · Hahmlet · Instrument Serif · Gasoek One | [fonts.google.com](https://fonts.google.com/) 에서 이름으로 검색 | SIL OFL |
| 마루 부리 (MaruBuri) | [hangeul.naver.com](https://hangeul.naver.com/font) | SIL OFL |

**설치 방법**

- **Windows**: 내려받은 압축을 풀고, `.ttf` 또는 `.otf` 파일을 모두 선택 → 마우스 오른쪽 버튼 → **설치**. 설치한 뒤 PowerPoint를 껐다 켭니다.
- **macOS**: 글꼴 파일을 더블클릭 → **서체 설치**. 여러 개면 서체 관리자(Font Book)에 끌어다 놓습니다.

어떤 글꼴이 없는지는 Claude가 만들 때 알려 줍니다. "내 컴퓨터에 어떤 글꼴이 없는지 확인해 줘"라고 물어도 됩니다. 라이선스는 받는 곳에서 직접 확인해 주세요.

## 내 자료는 어디에 남나요

| 위치 | 들어 있는 것 |
|---|---|
| `~/.be-design/themes/` | 내 디자인 (양식에서 가져온 배경 · 로고 포함) |
| `~/.be-design/sets/` | 내 세트 (확정한 문서 구성) |
| `~/.be-design/notes/` | 오답노트 (고쳐 달라고 한 것의 기록) |

모두 내 컴퓨터에만 있습니다. 스킬을 다시 설치해도 지워지지 않습니다. 이 저장소를 내려받은 폴더의 `data/`, `work/`, `out/`에 넣은 파일은 `.gitignore`로 제외해 두었습니다(들어 있던 연습용 파일 두 개와 안내 파일은 예외). 이 저장소를 고쳐 다시 올릴 때는 올라가는 파일 목록을 직접 확인해 주세요.

## 막혔을 때

| 증상 | 해결 |
|---|---|
| `python`을 찾을 수 없다고 나옵니다 | Python을 설치합니다. Windows는 설치할 때 "Add python.exe to PATH"를 체크해야 합니다. 설치 뒤 Claude 앱을 껐다 켭니다 |
| `No module named pptx` | Claude에게 "python-pptx를 설치해 줘"라고 합니다 |
| `/be-design`이 목록에 없습니다 | 설치 뒤 **새 대화**를 열어야 보입니다. 그래도 없으면 설치 문장을 다시 붙여 넣습니다 |
| 글자 모양이 예시와 다릅니다 | 글꼴이 설치되지 않은 것입니다. [글꼴](#글꼴) 항목을 봅니다 |
| 양식의 로고나 배경이 이상하게 들어갑니다 | "로고 위치가 달라. 양식과 같게 맞춰 줘"처럼 말합니다. 견본을 고친 뒤 전체를 만듭니다 |

질문과 사용 후기는 디스코드에서 받습니다: **https://discord.gg/4UNGXPQgD**

## 들어 있는 것

```
skills/be-design/   스킬 본체 (SKILL.md, 디자인 문서, pptx 엔진, 예시 테마, 아이콘)
prompts/            붙여 넣을 요청문
examples/           미리 만든 예시 .pptx
data/               연습용 양식과 내용. 내 파일도 여기에 넣습니다
docs/               가이드 PDF, 그림
install.py          설치 스크립트
```

## 라이선스

[MIT](LICENSE). 아이콘은 [Phosphor Icons](https://phosphoricons.com/) (MIT)입니다. 글꼴은 포함하지 않습니다.

만든 곳: B:Essential
