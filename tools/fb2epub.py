"""Package the generated FictionBook as a reflowable EPUB 3."""
import base64
import sys
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

from lxml import etree as ET

from tex2fb2 import HREF, sub

XHTML = 'http://www.w3.org/1999/xhtml'
EPUB = 'http://www.idpf.org/2007/ops'
DC = 'http://purl.org/dc/elements/1.1/'
TYPE = '{%s}type' % EPUB
LANG = '{http://www.w3.org/XML/1998/namespace}lang'
STRIPS = {'Filmy-Tormansa.jpg', 'Morskoy-Pozhar.jpg', 'Nad-Tormansom.jpg'}
CONTAINER = b'''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>'''


def xml(node):
    return ET.tostring(node, encoding='utf-8', xml_declaration=True)


def styled(parent, tag, style, text=None, **attrs):
    return sub(parent, tag, text, **{'class': style}, **attrs)


def document(title):
    html = ET.Element('html', {LANG: 'ru', 'lang': 'ru'}, nsmap={None: XHTML, 'epub': EPUB})
    head = sub(html, 'head')
    sub(head, 'title', title)
    sub(head, 'link', rel='stylesheet', type='text/css', href='style.css')
    return html, sub(html, 'body')


def figure(parent, node, style):
    name = node.get(HREF)[1:]
    fig = styled(parent, 'figure', 'strip' if name in STRIPS else style)
    sub(fig, 'img', src='images/' + name, alt=node.get('alt', ''))


def inline(parent, src):
    parent.text = src.text
    for c in src:
        if c.tag == 'a':
            key = c.get(HREF)[1:]
            tag = sub(parent, 'a', c.text, href='notes.xhtml#' + key, id='ref-' + key,
                      role='doc-noteref', **{TYPE: 'noteref'})
        else:
            tag = sub(parent, {'emphasis': 'em', 'strong': 'strong'}[c.tag])
            inline(tag, c)
        tag.tail = c.tail


def block(parent, node):
    if node.tag == 'image':
        figure(parent, node, 'plate')
    elif node.tag == 'epigraph':
        quote = styled(parent, 'blockquote', 'epigraph')
        for child in node:
            block(quote, child)
    elif node.tag == 'poem':
        div = styled(parent, 'div', 'poem')
        for verse in node.iter('v'):
            p = sub(div, 'p')
            inline(p, verse)
            if p.text and '\u4e00' <= p.text[0] <= '\u9fff':
                p.set(LANG, 'zh-Hant')
                p.set('class', 'chinese')
    elif node.tag == 'empty-line':
        styled(parent, 'hr', 'scene')
    elif node.tag == 'subtitle':
        sub(parent, 'h2', node.text)
    elif node.tag == 'text-author':
        styled(parent, 'p', 'source', node.text)
    elif node.tag == 'p':
        p = sub(parent, 'p')
        if node.text is None and node.find('emphasis') is not None:
            p.set('class', 'closing')
        inline(p, node)
    else:
        raise ValueError(node.tag)


def heading_lines(section):
    return [p.text for p in section.find('title') if p.text]


def render(section, label):
    key = section.get('id')
    html, body = document(label)
    container = styled(body, 'section', 'chapter' if key.startswith('ch') else key)
    heading = section.find('title')
    opener = None
    if key.startswith('ch'):
        figure(container, heading.find('p/image'), 'opener')
    elif key in ('prolog', 'author', 'epilog'):
        opener = section.find('image')
        figure(container, opener, 'opener')
    h = sub(container, 'h1')
    for i, line in enumerate(heading_lines(section)):
        styled(h, 'span', 'line' + str(i), line)
    if key == 'title':
        opener = section.find('image')
        figure(container, opener, 'logo')
    for node in section:
        if node is heading or node is opener:
            continue
        block(container, node)
    return html


def package(fb, archive):
    # The FB2 is generated in this build. Use local names for FB2 elements.
    for element in fb.iter():
        element.tag = ET.QName(element).localname
    info = fb.find('description/title-info')
    title = info.findtext('book-title')
    author = ' '.join(field.text for field in info.find('author'))
    uid = 'urn:uuid:' + fb.findtext('description/document-info/id')
    opf = ET.Element('package', {'version': '3.0', 'unique-identifier': 'uid'},
                     nsmap={None: 'http://www.idpf.org/2007/opf', 'dc': DC})
    meta = sub(opf, 'metadata')
    sub(meta, '{%s}identifier' % DC, uid, id='uid')
    for field, value in [('title', title), ('creator', author), ('language', 'ru'),
                         ('description', info.findtext('annotation/p'))]:
        sub(meta, '{%s}%s' % (DC, field), value)
    sub(meta, 'meta', datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        property='dcterms:modified')
    sub(meta, 'meta', 'Великое Кольцо', property='belongs-to-collection', id='series')
    sub(meta, 'meta', 'series', property='collection-type', refines='#series')
    sub(meta, 'meta', '3', property='group-position', refines='#series')
    sub(meta, 'meta', name='cover', content='cover-image')
    manifest = sub(opf, 'manifest')
    spine = sub(opf, 'spine', toc='ncx')

    def resource(key, path, mime, data, **attrs):
        sub(manifest, 'item', id=key, href=path, **{'media-type': mime}, **attrs)
        archive.writestr('EPUB/' + path, data)

    def page(key, html, **attrs):
        resource(key, key + '.xhtml', 'application/xhtml+xml', xml(html), **attrs)
        sub(spine, 'itemref', idref=key)

    archive.writestr('mimetype', 'application/epub+zip', compress_type=ZIP_STORED)
    archive.writestr('META-INF/container.xml', CONTAINER)
    archive.write('tools/OFL.txt', 'META-INF/OFL.txt')
    css = Path('tools/style.css').read_text() + fb.findtext('stylesheet')
    resource('css', 'style.css', 'text/css', css.encode())
    resource('cjk', 'epigraph.otf', 'font/otf', Path('build/epigraph.otf').read_bytes())
    for node in fb.findall('binary'):
        name = node.get('id')
        cover = name == 'cover.jpg'
        resource('cover-image' if cover else name, 'images/' + name, 'image/jpeg',
                 base64.b64decode(node.text), **({'properties': 'cover-image'} if cover else {}))

    html, body = document(title)
    body.set('class', 'cover')
    body.set(TYPE, 'cover')
    sub(body, 'img', src='images/cover.jpg', alt=author + '. ' + title)
    page('cover', html)

    sections = fb.find('body').findall('section')
    contents = {s.get('id'): ' '.join(heading_lines(s)) for s in sections}
    contents['title'] = 'Титульный лист'
    contents['notes'] = fb.findtext('body[@name="notes"]/title/p')
    page('title', render(sections[0], contents['title']))
    nav, body = document('Оглавление')
    toc = sub(body, 'nav', **{TYPE: 'toc'})
    sub(toc, 'h1', 'Оглавление')
    listing = sub(toc, 'ol')
    ncx = ET.Element('ncx', version='2005-1', nsmap={None: 'http://www.daisy.org/z3986/2005/ncx/'})
    sub(sub(ncx, 'head'), 'meta', name='dtb:uid', content=uid)
    sub(sub(ncx, 'docTitle'), 'text', title)
    navmap = sub(ncx, 'navMap')
    for i, (key, label) in enumerate(contents.items(), 1):
        href = key + '.xhtml'
        sub(sub(listing, 'li'), 'a', label, href=href)
        point = sub(navmap, 'navPoint', id='nav-' + key, playOrder=str(i))
        sub(sub(point, 'navLabel'), 'text', label)
        sub(point, 'content', src=href)
    page('nav', nav, properties='nav')
    resource('ncx', 'toc.ncx', 'application/x-dtbncx+xml', xml(ncx))

    targets = {}
    for section in sections[1:]:
        key = section.get('id')
        page(key, render(section, contents[key]))
        for ref in section.iter('a'):
            targets[ref.get(HREF)[1:]] = key
    notes, body = document(contents['notes'])
    sub(body, 'h1', contents['notes'])
    for note in fb.findall('body[@name="notes"]/section'):
        key = note.get('id')
        aside = sub(body, 'aside', id=key, role='doc-footnote', **{TYPE: 'footnote'})
        sub(aside, 'a', note.findtext('title/p') + ' ↩', href=targets[key]+'.xhtml#ref-'+key,
            role='doc-backlink')
        block(aside, note.find('p'))
    page('notes', notes)
    archive.writestr('EPUB/package.opf', xml(opf))


if __name__ == '__main__':
    with ZipFile(sys.argv[2], 'w', compression=ZIP_DEFLATED) as output:
        package(ET.parse(sys.argv[1]).getroot(), output)
