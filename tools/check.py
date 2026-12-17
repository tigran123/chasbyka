"""Compare both ebooks with the source, including every inline footnote."""
import re
import sys
from itertools import zip_longest
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as ET

from tex2fb2 import HREF


def words(text):
    return re.findall(r'[\w\u0301]+', text)


def source_words():
    # Independently strip layout instructions, keeping the text inside groups.
    src = '\n'.join(Path('tex', name+'.tex').read_text()
                    for name in ('otavtora', 'litsa', 'text'))
    src = re.sub(r'\\tunemarkup\{pictures\}\{.*?\\end\{figure\}\}', '', src)
    src = re.sub(r'\\(?:fancyhead|bib@raise@anchor|addcontentsline).*', '', src)
    src = re.sub(r'\\includegraphics(?:\[[^]]*\])?\{[^}]+\}', '', src)
    src = src.replace("ГЛАВНЫЕ ДЕЙСТВУЮЩИЕ ЛИЦА", "")
    src = re.sub(r'\\chapter\*?\{[^}]+\}', '', src)
    src = re.sub(r'\\(?:begin|end)\{[^}]+\}(?:\[[^]]+\])?(?:\{[^}]+\})*', '', src)
    src = re.sub(r'\\tunemarkup\{\w+\}\{[^}]*\}|\\thispagestyle\{\w+\}', '', src)
    src = re.sub(r'\\\\(?:\[2ex\])?', ' ', src)
    src = re.sub(r"\\'(\w)", r'\1' + '\u0301', src)
    src = src.replace('$^3$', '³').replace('$^{25}$', '²⁵').replace('$^{-3}$', '⁻³')
    src = re.sub(r'\\[A-Za-z@]+\*?', ' ', src)
    return words(src)


def compare(label, expected, actual):
    for i, (a, b) in enumerate(zip_longest(expected, actual)):
        if a != b:
            raise ValueError(f'{label} at word {i+1}: {expected[i:i+6]} != {actual[i:i+6]}')
    print(f'{label}: {len(actual):,} words match, including notes')


def check(base):
    name = base + '.fb2'
    data = Path(name).read_bytes()
    assert b'\n  <body>\n    <section ' in data, 'FB2 blocks should be indented'
    with ZipFile(name + '.zip') as archive:
        assert archive.namelist() == [name] and archive.read(name) == data
    fb = ET.fromstring(data)
    ET.XMLSchema(ET.parse('tools/schema/FictionBook.xsd')).assertValid(fb)
    for e in fb.iter():
        e.tag = ET.QName(e).localname
    sections = fb.find('body').findall('section')
    notes = {n.get('id'): ''.join(n.find('p').itertext())
             for n in fb.findall('body[@name="notes"]/section')}
    ids = {b.get('id') for b in fb.findall('binary')}
    assert {im.get(HREF)[1:] for im in fb.iter('image')} == ids
    assert len(sections) == 18 and len(ids) == 28
    assert len(notes) == Path('tex/text.tex').read_text().count(r'\footnote{') + 1
    assert [r.get(HREF)[1:] for r in fb.iter('a')] == list(notes)
    expected = source_words()
    fb_words, epub_words = [], []
    with ZipFile(base + '.epub') as epub:
        def page(key):
            root = ET.fromstring(epub.read('EPUB/' + key + '.xhtml'))
            for node in root.iter():
                node.tag = ET.QName(node).localname
            return root.find('body')

        ep_notes = page('notes')
        assert {n.get('id'): ''.join(n.find('p').itertext())
                for n in ep_notes.iter('aside')} == notes
        back = {n.get('id'): n.find('a').get('href') for n in ep_notes.iter('aside')}
        manifest = ET.fromstring(epub.read('EPUB/package.opf'))
        order = [n.get('idref') for n in manifest.iter('{*}itemref')]
        assert order == ['cover', 'title', 'nav'] + [s.get('id') for s in sections[1:]] + ['notes']
        assert {p[12:] for p in epub.namelist() if p.startswith('EPUB/images/')} == ids
        for s in sections:
            key = s.get('id')
            body = page(key)
            assert [i.get('src') for i in body.iter('img')] == [
                'images/' + i.get(HREF)[1:] for i in s.iter('image')]
            assert [p.text for p in s.find('title') if p.text] == list(body.find('.//h1').itertext())
            if key.startswith('ch'):
                assert s.find('title/p[1]/image') is not None
                assert [e.tag for e in body.find('section')[:2]] == ['figure', 'h1']
            for a in s.iter('a'):
                a.text = notes[a.get(HREF)[1:]]
            for a in body.iter('a'):
                note = a.get('href').split('#')[1]
                assert back[note] == key + '.xhtml#' + a.get('id')
                a.text = notes[note]
            if key == 'title':
                assert fb.findtext('description/document-info/author/email') in Path('tex/title.tex').read_text()
                continue
            ET.strip_elements(s, 'title')
            ET.strip_elements(body, 'h1')
            fb_words.extend(words(' '.join(s.itertext())))
            epub_words.extend(words(' '.join(body.itertext())))
    compare('FB2', expected, fb_words)
    compare('EPUB', expected, epub_words)
    print(f'{len(sections)} sections, {len(notes)} linked notes, {len(ids)} images')


if __name__ == '__main__':
    check(sys.argv[1])
