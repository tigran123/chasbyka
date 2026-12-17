# Час Быка

This is Tigran Aivazian’s edition of Ivan Yefremov’s Russian novel. The working checkout is `chasbyka`. Its sibling `chb` is the earlier working directory. Start with `git status --short --branch`, `git log -1`, [README.md](README.md) and [tools/README.md](tools/README.md). Check the live release with `gh release view 2026 -R tigran123/chasbyka` when doing release work.

## Text and illustrations

- Edit the XeLaTeX master. `chb.tex` includes `tex/title.tex`, `tex/otavtora.tex`, `tex/litsa.tex` and `tex/text.tex`. The older `ch1.tex` and `fb2/` are historical material.
- Keep one paragraph or verse line per source line. Preserve ё, stress marks, nonbreaking spaces, dialogue punctuation, notes and the conditional layout macros. The converters recognize this book’s specific TeX vocabulary.
- The complete text follows the later collected works. [typo_report.md](typo_report.md) starts with the reviewed decisions. Its original report describes the text **before** the corrections. Avoid reapplying it. When uncertain, compare scans and bring doubtful readings to the user.
- On the owner's machine the scans are under `/Books/Fiction/Efremov/`. Use `Sobranie-Sochinenij-v-6-tomax-1992/05-Chas-Byka.djvu`, `Sobranie-Sochinenij-v-5-tomax-1986/05-2-Chas-Byka.djvu` and `Chas-Byka-1970.djvu`. Page numbers in the files differ from printed page numbers. The first edition omits some passages.
- The current edition includes the 1970 illustrations by Галина Бойко and Игорь Шалито. The optional modern colour illustrations remain disabled. Chapter files use Roman numerals, e.g. `images/chapXIII.jpg`.

## Build and verify

- `make` produces the 8-inch `chb.pdf` using the Aura One profile. `make tablet` produces `Chas-Byka-2026-10in.pdf` using the Nexus 10 profile. The latter uses its own auxiliary files in `build/tablet/`. For a full 8-inch build after using LIST, check that `select-book.tex` is empty.
- `make ebooks` builds readable, indented FB2, FB2.ZIP and EPUB. Keep Base64 wrapped at 76 characters. `tools/tex2fb2.py` builds the FB2. `tools/fb2epub.py` uses it as the input for EPUB. Keep the body font selectable.
- Run `make check` and `make check-koreader`. The second command uses temporary desktop KOReader profiles, opens the plain and zipped FB2 and EPUB, checks the chapters and footnote targets, and exercises the first popup. The baseline is 13 numbered chapters, 30 notes and 28 images including the cover. The word comparison excludes the adapted front matter and headings. Inspect actual rendered pages after layout changes.
- The main reading app is KOReader. Check the chapter illustration, chapter number, title and first lines together. Chapter II starts with a poem and a note. Also inspect the prologue’s Chinese epigraph, cast list and a narrow illustration amid the text. Screen size, font settings and user styles affect pagination.
- Chapter styling lives in `tools/chapters.css`. FB2 embeds the CSS and puts the illustration inside the first paragraph of the chapter title. EPUB reuses this CSS alongside `tools/style.css` and places the figure before the heading. Keep the title text searchable and the image out of the table of contents.

## GitHub

- Keep `tigran123/chasbyka` private. Public redistribution rights for the novel and illustrations are unresolved. Keep generated books out of Git.
- Release `2026` has four downloads named `Chas-Byka-2026.epub`, `Chas-Byka-2026.fb2.zip`, `Chas-Byka-2026-8in.pdf` and `Chas-Byka-2026-10in.pdf`. Only the ZIP is offered for FB2. KOReader opens it directly. When updating an authorized release, verify the asset names and SHA-256 digests against the local files. Check the tag and main branch separately.
- If this environment mounts `.git` read-only, the source files can still be edited here. For authorized pushes, use a fresh temporary clone, verify its base, copy only the intended changes, review the diff, push normally and verify the remote. Keep unrelated user edits intact and tell the user if their local branch is behind.
