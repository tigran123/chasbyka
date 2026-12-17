# «Час Быка» — proofreading report

## Review outcome, 17 December 2026

The report below records the text **before** correction. Section A was applied, including the two word-boundary fixes in [conv.sed](misc/conv.sed). Section C was left unchanged.

| Section B, line | Final reading |
| --- | --- |
| 128 | при скорости света |
| 152 | Лёгкие складки её костюма с короткой юбкой облегали её тело |
| 449 | Мента Кор прикрыла его рукой. |
| 2299 | низкий уровень восприятия |
| 4487 | сумму знания, которую требует |
| 5231 | из стены торчала |

The original readings at lines 541, 809, 1517, 1831, 1967, 2519 and 3283 were retained after comparison with the 1970 edition.

## Original report

Files checked: [otavtora.tex](tex/otavtora.tex), [litsa.tex](tex/litsa.tex), [title.tex](tex/title.tex), [text.tex](tex/text.tex). All line numbers below refer to `tex/text.tex` unless another file is named.

## How this was checked

1. **Mechanical scans.** I looked for Latin letters mixed into Cyrillic words, unbalanced «», stray en-dashes, doubled words, and spacing around punctuation. I also checked `ё` consistency: every word form that appears both with and without `ё` somewhere in the book.
2. **Comparison word by word against three other texts**, ignoring е/ё differences and skipping footnotes:
   - `fb2/3-Chas-Byka.fb2`, the FB2 your text was built from. Apart from headings, it differs in only one place (L3903 «Неизвестно»). So your corrections are mostly in `ё`, punctuation and footnotes, where this comparison can't see them.
   - `Chas-Byka-ill-Smirnov.fb2`, an independent electronic edition.
   - The OCR text layer of `Chas-Byka-1995.djvu`. That edition goes back to the 1988 МПИ edition.
3. **Where these three texts are not good evidence.** They mostly follow the earlier editions, while your text follows the later Collected Works. A disagreement can therefore be a real difference between editions rather than a typo. That's why section B is a list of **places to check against your Собрание сочинений scan**, not a list of definite errors. The 1986 and 1992 Collected Works djvu files in your library have no text layer, so I couldn't compare against them automatically.

> [!WARNING]
> This was **not** a full manual read of all ~124,000 words. The five parallel proofreading agents I started hit a usage quota and stopped. So everything below comes from mechanical checks and the comparison with the three other texts. Mistakes that all of them share would not show up, and neither would missing `ё` in word forms that never appear with `ё` elsewhere in the book. There is no Russian dictionary installed here to catch those (see the plan's open questions).

---

## A. Definite errors (safe to fix)

### A1. A bug in `misc/conv.sed`: «пришелец» was changed to «пришёлец» (29 places)
The rule `s%пришел%пришёл%g` also matched the noun **пришелец** (stress пришЕлец). As a result, every lower-case form in the book now has a wrong `ё`:

| Form | Count | First line |
|---|---|---|
| пришёлец | 2 | 949 |
| пришёльцы | 9 | 633 |
| пришёльцев | 13 | 350 |
| пришёльцам | 1 | 1569 |
| пришёльцами | 2 | 1583 |
| пришёльцем | 2 | 4067 |

The capitalised «Пришельцам» at L1053 escaped the rule and is correct.

### A2. Other mistakes from the same kind of automatic `ё` replacement
| Line | Now | Should be | Why |
|---|---|---|---|
| 1205 | неёстественно | **неестественно** | The rule ` нее`→` неё` also hit the start of this word |
| 6655 | дешёвле | **дешевле** | Comparative form has no `ё`; it is «дешевле» three other times in the book |

### A3. Missing `ё`
| Line | Now | Should be |
|---|---|---|
| 2405 | «И море слез.» | «И море **слёз**.» |
| 3371 | «Подъем по раскалённому ущелью…» | «**Подъём**…» (capital letter, so the sed rule missed it) |
| otavtora.tex:35 | «нашей молодежи» | «нашей **молодёжи**» |

### A4. Typo in the main text
| Line | Now | Should be | Evidence |
|---|---|---|---|
| 6223 | «отдыхая перед **прощением** «мастерской» медико-биологического института» | «перед **посещением** «мастерской»…» | The 1995 edition has «посещением», and «прощением» makes no sense here |

### A5. Errors in your editorial footnotes
| Line | Problem | Fix |
|---|---|---|
| 4041 | «**C**ливки» starts with a **Latin C** (a hidden character problem: it breaks search and hyphenation) | Cyrillic «С» |
| 4041 | «кто **еще** не достиг» | «ещё» |
| 4303 | «**знаментый** учёный» | «знаменитый» |
| 4303 | «всё более **акутальными**» | «актуальными» |
| 6385 | «для такого **протранства**» | «пространства» |
| 6385 | «можно считать **резко преобладание**» | «резкое преобладание»; there is also a double space before «В пространстве» |
| 6351 | «Ян Чжэнь-нин, р.1922),» (unbalanced parenthesis) | «Ян Чжэньнин (р. 1922),» |
| 6351 | «Хорнер, **Себасьян** фон» | «Себастьян» |
| 6351 | «межзвёздных **перелетов**» | «перелётов» |
| 5037 | «Н.~**Гумилев**» | «Гумилёв», as at L392 |
| 3949 | «в 1867 **г и** заканчивается 1926 г.» | «в 1867 г. и заканчивается в 1926 г.» |
| 3949 | «2035**-**2046 гг.» (hyphen) | «2035--2046» |
| 2649 | «в период 2005--2010 **год**» | «годов» |
| 4277 | «принадлежит перу М. Волошина…, **написанное** в 1907 году» (doesn't agree grammatically) | «…; написано в 1907 году» |
| 95 | «Эта мысль вероятно навеяна» | «Эта мысль, вероятно, навеяна» |
| 237 | «(1876--1945) английский писатель» | «(1876--1945)~— английский писатель» |
| 237 | «То есть, на английском.» | «То есть на английском.» |
| 6387 | «2,68**х**10$^{25}$» (Cyrillic «х» used as a multiplication sign) | «2,68$\times$10$^{25}$» |
| 6387 | «(1821--1895) — австрийский» (no `~` before the dash, unlike everywhere else) | «(1821--1895)~— австрийский» |
| otavtora.tex:29 | «(1873--1928) **–** крупный» (en-dash) | «~— крупный»; also «т.17, с.16--17» → «т.~17, с.~16--17» |
| 3933 | «Каракорум~**–** горный…», «Другой вариант~**–**», «с другой~**–** радиоголоса» (en-dashes); the same line also uses `~---` | Use `~—` consistently |
| 1463 | «Брайон Олдис» | The usual Russian spelling is «Брайан Олдисс» (please check) |

---

## B. Places to check against the Собрание сочинений
In each row the 1995 edition (and, where marked **S**, also the Smirnov FB2) reads differently from your text. Your reading may be the correct Collected Works one; please check it in the scan.

| Line | Your text | Other reading | My view |
|---|---|---|---|
| 4487 | «колоссальную сумму знания, **которого** требует научное управление» | «**которую** требует» | Probably a typo. «которую» refers back to «сумму» |
| 5231 | «в толще стены… На последней ступеньке **из стен** торчала…» | «**из стены**» | Probably a typo |
| 449 | «Мента Кор **покрыла** его рукой» | «**прикрыла**» | Probably a typo. One covers a bracelet dial with a hand: «прикрыла» |
| 2299 | «Сексуальная магия действует лишь на **низший** уровень восприятия» | «**низкий**» | Either reads fine. Check |
| 809 | «**Взвывающий** напев подхватили» | «**Вызывающий**» (**S**) | «Взвывающий» is a rare word. Check |
| 1967 | «чуть выпуклыми **фанатическими** глазами» | «**фантастическими**» (**S**) | Yours makes more sense, but two texts disagree. Check |
| 2519 | «возникло **живое** видение» | «**женское** видение» (**S**) | Check |
| 3283 | «Гэн Атал **перевёл** пистолет на максимальный удар» | «**привёл**» (**S**) | Yours (switching the setting) makes more sense. Check |
| 1831 | «для **хомо** сапиенс» | «**гомо** сапиенс» (**S**) | Possibly an intentional edition difference |
| 152 | «Лёгкие складки костюма… облегали её тело» | «складки **её** костюма» (**S**) | Possibly an edition difference |
| 541 | «Однотонные **тупые** мысли» | no «тупые» (**S**) | Probably a Collected Works addition |
| 128 | «при **приближении к** скорости света» | «при скорости света» (**S**) | Yours is physically correct; probably a Collected Works fix |
| 1517 | «ещё сложнее **и** многообразнее» | «сложнее, многообразнее» (**S**) | Minor |

I checked and rejected the other ~70 disagreements with the 1995 edition (for example «пересекли», «противодействие», «модели», «длинный стол», «стороны»). They are either OCR errors in the djvu or worse readings than yours.

## C. Things that are correct as written (no action needed)
- «от одной **щеки**», «по **щекам**», «**черты**», «системе **звезды**», «бурого **стекла**», «стало **темно**», «в пище, **жилье**» are correct without `ё`.
- `<<…>>` in litsa.tex:7, text.tex:6–10 and 95 is correct LaTeX input: with `Mapping=tex-text` it prints «». The ebook converter will translate it the same way.
- [ch1.tex](ch1.tex) and [tmp/text.tex](tmp/text.tex) are older, unused copies, so I left them out of the check.
