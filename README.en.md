# BE-Design-skills

[한국어](README.md) · **English**

![be-design in action](docs/img/hero.gif)

Ask Claude for "a deck" and you get a different design every time. `be-design` is a Claude skill that **settles the design first, by interview**, then builds PowerPoint files with that design again and again.

- **You have a template:** it takes the backgrounds, logo, colours and fonts from that file.
- **You have none:** it asks what you want, searches, and shows you three sample directions.
- The result is not a picture. It is **real PowerPoint shapes and text** you can edit.
- The same deck can open as **Claude Slides**, where you edit right on screen.

The skill speaks Korean by default (its instructions and sample content are Korean). It follows the language you write in.

## How it works

![Flow](docs/img/flow.en.png)

It takes the template (how it looks) and the content (what it says) separately. Text and photos on the template's slides are not carried over. If you choose to build on the template file itself, anything written on its slide masters stays, so check once before sending the result out.

![Folders](docs/img/folders.en.png)

## Requirements

| You need | Notes |
|---|---|
| **Claude** | Claude desktop app (Code tab) or Claude Code. Works on macOS and Windows |
| **Python 3.9+** | **On Windows you must install it first.** Get it from [python.org/downloads](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"** on the first screen. macOS usually has it |
| **PowerPoint** | To open and finish the result (Keynote opens it too) |
| Fonts (recommended) | See [Fonts](#fonts). Without them the file is still made, shown in a substitute font |

Not sure about Python? Ask Claude: "Check whether Python is installed."

## Install (3 steps)

**1. Get it**

Green **Code** button at the top of this page → **Download ZIP** → unzip. (Or `git clone https://github.com/Roykoo83/BE-Design-skills.git`)

**2. Open the folder and paste this**

Open the unzipped folder in the Claude desktop app (Code tab) or Claude Code, then paste:

```
Run install.py in this folder to install the be-design skill on my computer.
Tell me if Python or python-pptx is missing, and install python-pptx.
When done, tell me where it was installed.
```

**3. Start in a new conversation**

```
/be-design
```

If questions come one at a time, you are ready.

<details>
<summary>Install as a plugin (Claude Code)</summary>

```
/plugin marketplace add Roykoo83/BE-Design-skills
/plugin install be-design@be-design-skills
```

As a plugin the command is `/be-design:be-design`. Python and python-pptx are still required (`python -m pip install python-pptx`).
</details>

Step-by-step instructions with every prompt to paste: **[Install and prompt guide (PDF, Korean)](docs/GUIDE.pdf)**.

## Try it

Ready-made prompts live in `prompts/` (Korean; fill in the blanks).

| You want to | Prompt | Pre-built example |
|---|---|---|
| Make one deck right now | [`1_quick_try.txt`](prompts/1_quick_try.txt) | [`01_example_design_deck.pptx`](examples/01_example_design_deck.pptx) |
| Use the design of **your own template** | [`2_from_my_template.txt`](prompts/2_from_my_template.txt) | [`04_from_template.pptx`](examples/04_from_template.pptx) |
| Decide a design **from scratch** | [`3_new_design.txt`](prompts/3_new_design.txt) | [`05_three_directions.pptx`](examples/05_three_directions.pptx) (three directions) |
| Open as Claude Slides and edit on screen | [`4_open_as_slides.txt`](prompts/4_open_as_slides.txt) | |
| Put the same design on an existing web page | [`5_web_page.txt`](prompts/5_web_page.txt) | |
| Fix things, save a set | [`6_fix_and_save.txt`](prompts/6_fix_and_save.txt) | |

Practice material is included. All of it is fictional. The prompts assume **this downloaded folder is open**. In another folder, just tell Claude where your own files are instead of `data/template` and `data/content`.

- `data/template/sample_template.pptx` a made-up company template
- `data/content/sample_baking_class.md` a made-up baking class

### What it makes

| Document | Format |
|---|---|
| Intro, proposal and briefing decks | 16:9, 4:3 |
| One-page proposal, leaflet, notice | A4 |
| Poster | Built as A4, printed as A3 |
| Daily schedule for phones | Portrait 9:16 ([example](examples/03_phone_schedule.pptx)) |

## Give the template and the content separately

| | Template | Content |
|---|---|---|
| What it is | A company template, an old deck | The text, tables and numbers for this document |
| Where it goes | `data/template/` | `data/content/` |
| What is taken | Backgrounds, logo, colours, fonts | Words and numbers (nothing is invented) |

Without a template:

1. It asks what you do, who reads it, the feeling you want, fixed colours, brands you like.
2. It searches in four narrowed lanes: your industry, the feeling, the brands you named, the colour family.
3. It shows three directions in one sample file, made with your own content.
4. The one you pick is saved as "My design". Next time you only say its name.

From a search it keeps only **direction**: colour relationships, the character of the type, spacing. It never takes someone else's logo or artwork.

## Open as Claude Slides

```
Open the deck you just made as Claude Slides too.
```

- It opens from one link. **Build in the terminal (Claude Code), then open that link in the Claude desktop app or on the web and keep editing there.**
- 16:9 and 4:3 decks only. Your Claude needs the Slides feature.
- Fonts become web fonts, so line breaks can differ slightly from the PowerPoint file.

## Fonts

No font files are in this repository. Install the fonts of the design you use. Without them the file is still made and PowerPoint substitutes another font.

![Recommended fonts](docs/img/fonts.png)

| Font | Get it from | Licence |
|---|---|---|
| **Pretendard** (install this first) | [github.com/orioncactus/pretendard](https://github.com/orioncactus/pretendard/releases) | SIL OFL |
| **JetBrains Mono** | [jetbrains.com/lp/mono](https://www.jetbrains.com/lp/mono/) | SIL OFL |
| SUIT | [sun.fo/suit](https://sun.fo/suit/) | SIL OFL |
| Bricolage Grotesque · Hahmlet · Instrument Serif · Gasoek One | Search by name on [fonts.google.com](https://fonts.google.com/) | SIL OFL |
| MaruBuri | [hangeul.naver.com](https://hangeul.naver.com/font) | SIL OFL |

**How to install**

- **Windows**: unzip, select all `.ttf` / `.otf` files → right-click → **Install**. Restart PowerPoint.
- **macOS**: double-click a font file → **Install Font**, or drag the files into Font Book.

Claude tells you which fonts are missing when it builds. Please check each licence at its source.

## Where your material stays

| Place | What |
|---|---|
| `~/.be-design/themes/` | My designs (with backgrounds and logo taken from your template) |
| `~/.be-design/sets/` | My sets (document structures you confirmed) |
| `~/.be-design/notes/` | Correction notes |

All of it stays on your computer and survives reinstalling the skill. Files you put in `data/`, `work/` and `out/` of this folder are excluded by `.gitignore` (except the two bundled practice files and the README notes). If you fork and push, check the file list yourself.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `python` not found | Install Python. On Windows tick "Add python.exe to PATH". Restart the Claude app |
| `No module named pptx` | Ask Claude: "Install python-pptx" |
| `/be-design` is not listed | Open a **new conversation** after installing. Still missing: paste the install prompt again |
| Type looks different from the examples | The fonts are not installed. See [Fonts](#fonts) |
| Logo or background from the template looks wrong | Say so ("the logo is in the wrong place, match the template"). It fixes the sample before building everything |

Questions and feedback (Korean community): **https://discord.gg/4UNGXPQgD**

## What is inside

```
skills/be-design/   the skill (SKILL.md, design docs, pptx engine, example themes, icons)
prompts/            prompts to paste
examples/           pre-built example .pptx files
data/               practice template and content; put your own files here
docs/               guide PDF, images
install.py          installer
```

## Licence

[MIT](LICENSE). Icons are [Phosphor Icons](https://phosphoricons.com/) (MIT). No fonts are included.

Made by B:Essential
