# Час Быка

Run these commands in the directory containing `chb.tex`.

| Command | Result |
| --- | --- |
| `make` | Builds the 8-inch `chb.pdf` |
| `make tablet` | Builds `Chas-Byka-2026-10in.pdf` in two XeLaTeX passes with separate auxiliary files |
| `make ebooks` | Builds `Chas-Byka-2026.fb2`, `.fb2.zip` and `.epub` |
| `make fb2` | Builds the plain and zipped FictionBook files |
| `make epub` | Builds the EPUB using the plain FB2 as the intermediate file |
| `make check` | Checks the archive, FB2 schema, text, images, notes, reading order and EPUBCheck results |
| `make check-koreader` | Opens all three files in desktop KOReader, checks the contents and note links, and opens the first popup |

Edit the LaTeX under `tex/` and rebuild. The files under `fb2/` are source material from the earlier edition. The build leaves them alone. The plain FB2 remains a local intermediate. The release offers FB2.ZIP, EPUB and both PDFs. The release filename for `chb.pdf` is `Chas-Byka-2026-8in.pdf`.

## How the conversion works

`tex2fb2.py` follows the includes in `chb.tex`. The parser expects one source line per paragraph or verse line. It uses the first-edition illustrations, ignores the optional pictures and device layout tags, and adapts the print colophon. The cover comes from the first page of `tex/title.tex`. Chapter images follow the Roman numeral naming in `chb.sty`.

`fb2epub.py` reads the generated FB2. It adds the stylesheet, chapter navigation, links back from notes and a subset of Noto Serif CJK TC for the Chinese epigraph. Readers choose the body font. The FB2 uses the device's own Chinese fonts.

The 13 numbered chapters use [chapters.css](chapters.css) in both formats. In FB2 the first paragraph of the title contains the picture, followed by the chapter number and name in two text paragraphs. In EPUB the picture precedes the heading. The converters keep it out of the navigation labels. The image fits within half the text width and 40% of the viewport height (26% in landscape). Readers that ignore the embedded stylesheet choose their own image size. The amount of opening text that fits depends on font and screen settings.

`check.py` compares word sequences from the preface, cast list, epigraph, novel and notes with the LaTeX, inserting each note at its reference. It checks section headings separately between formats. The word comparison excludes the adapted title page and colophon. It does not proofread punctuation or check the historical editions.

## Dependencies

- The project's XeLaTeX setup and fonts, Poppler's `pdftoppm`, Python 3, Pillow and lxml.
- EPUB also uses fontTools and the Noto Serif CJK Regular collection. Set `CJK_FONT` if the collection is installed elsewhere. The font licence is in `OFL.txt`.
- The FictionBook schemas in `schema/` come from [Dmitry Gribov's FB2 repository](https://github.com/gribuser/FB2).
- For validation, use `epubcheck` on PATH or pass `EPUBCHECK_JAR=/path/to/epubcheck.jar` to make. The Makefile also looks for a local copy under `tools/` or the adjacent ubsite checkout.
- The optional KOReader check uses the Linux desktop launcher, SDL's dummy driver and temporary profiles with copies of the books. It was tested on v2026.03. Changes to KOReader's Lua interfaces may require updating `check-koreader.lua`.
