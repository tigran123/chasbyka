MOD = chb
SHELL = /bin/bash
LATEX = xelatex -halt-on-error $(MOD) < /dev/null > /dev/null 2>&1
EBOOK = Chas-Byka-2026
TABLET = $(EBOOK)-10in
TABLET_LATEX = xelatex -interaction=batchmode -halt-on-error -output-directory=build/tablet -jobname=$(TABLET) '\def\chbtablet{1}\input{chb.tex}'
SOURCES = chb.tex chb.sty fncychap.sty $(wildcard tex/*.tex images/*.jpg)
CJK_FONT ?= /usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc
EPUBCHECK_JAR ?= $(firstword $(wildcard tools/epubcheck*/epubcheck.jar ../ubsite/var/epubcheck/*/epubcheck.jar))
EPUBCHECK ?= $(if $(EPUBCHECK_JAR),java -jar $(EPUBCHECK_JAR),epubcheck)

all::		$(MOD).pdf

.PHONY:		clean ebooks epub fb2 check tablet
.DELETE_ON_ERROR:

clean::		
		@rm -f tex/*.aux $(MOD)*.{aux,toc,bibtoc,fnchk,idx,ilg,ind,lof,log,out,pdf} select-book.tex missfont.log
		@rm -f $(EBOOK).{fb2,fb2.zip,epub} build/cover.{aux,log,out,pdf,jpg} build/epigraph.otf
		@rm -f $(TABLET).pdf build/tablet/$(TABLET).{aux,log,out,pdf,toc} build/tablet/tex/*.aux

tablet: $(TABLET).pdf

$(TABLET).pdf: $(SOURCES)
	mkdir -p build/tablet/tex
	$(TABLET_LATEX)
	$(TABLET_LATEX)
	mv build/tablet/$@ $@

$(MOD).pdf:	select-book.tex $(SOURCES)
		$(LATEX)
ifndef DRAFT
		@if test -f $(MOD).idx; then makeindex -q $(MOD); fi
		$(LATEX)
		@if test -f $(MOD).idx; then makeindex -q $(MOD); fi
endif

select-book.tex:	
ifdef LIST
	$(shell export LINE="\includeonly{" ; \
		for b in $(LIST) ; do \
			LINE="$${LINE}tex/$${b}," ; \
		done ; \
		echo $${LINE}} | sed "s/,}/}/" > select-book.tex \
	)
else
	@> select-book.tex
endif

ebooks: epub fb2
epub: $(EBOOK).epub
fb2: $(EBOOK).fb2.zip

build/cover.jpg: tools/cover.tex tex/title.tex chb.sty fncychap.sty images/Phoenix-Logo-Circles.jpg
	mkdir -p build
	xelatex -interaction=batchmode -halt-on-error -output-directory=build $<
	pdftoppm -singlefile -scale-to 2400 -jpeg -jpegopt quality=92 build/cover.pdf build/cover

build/epigraph.otf: $(CJK_FONT) tex/text.tex
	mkdir -p build
	python3 -m fontTools.subset "$<" --font-number=3 --text="$$(sed -n 's/^\\textchinese{\([^}]*\)}.*/\1/p' tex/text.tex)" --name-IDs='*' --output-file=$@

$(EBOOK).fb2: $(SOURCES) tools/tex2fb2.py tools/chapters.css $(wildcard tools/schema/*.xsd) build/cover.jpg
	python3 tools/tex2fb2.py $@

$(EBOOK).fb2.zip: $(EBOOK).fb2
	python3 -m zipfile -c $@ $<

$(EBOOK).epub: $(EBOOK).fb2 tools/fb2epub.py tools/style.css tools/OFL.txt build/epigraph.otf
	python3 -B tools/fb2epub.py $< $@

check: ebooks
	python3 -B tools/check.py $(EBOOK)
	$(EPUBCHECK) $(EBOOK).epub

.PHONY: check-koreader
check-koreader: ebooks
	python3 tools/check-koreader.py $(EBOOK)
