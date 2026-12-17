"""Build this edition of Час Быка from the XeLaTeX sources."""
import base64
import io
import re
import sys
from datetime import date
from pathlib import Path

from lxml import etree as ET
from PIL import Image

FB = 'http://www.gribuser.ru/xml/fictionbook/2.0'
XLINK = 'http://www.w3.org/1999/xlink'
HREF = '{%s}href' % XLINK
ROMAN = 'I II III IV V VI VII VIII IX X XI XII XIII'.split()
GRAPHIC = r'\\includegraphics(?:\[[^]]*\])?\{images/([^}]+)\}'
SUBSTITUTIONS = {
    r'\hyp{}': '-', r'\ldots': '…', r'\ ': ' ', r'\,': '\u202f',
    '~': '\xa0', '---': '—', '--': '–', '<<': '«', '>>': '»',
    r'\%': '%', r'$\times$': '×', '$^3$': '³', '$^{25}$': '²⁵', '$^{-3}$': '⁻³',
}


def sub(parent, tag, text=None, **attrs):
    child = ET.SubElement(parent, tag, attrs)
    child.text = text
    return child


def indent_blocks(node, depth=0):
    """Keep paragraphs and verses intact, including whitespace around inline tags."""
    if not len(node) or node.tag in ('p', 'v', 'subtitle', 'text-author'):
        return
    padding = '\n' + '  ' * depth
    node.text = padding + '  '
    for child in node:
        indent_blocks(child, depth + 1)
        child.tail = node.text
    node[-1].tail = padding


def argument(s, start):
    """Read a braced TeX argument, including nested groups."""
    if s[start:start+1] != '{':
        raise ValueError('expected argument at ' + s[start:start+40])
    depth = 1
    for i in range(start+1, len(s)):
        if s[i] == '{':
            depth += 1
        elif s[i] == '}':
            depth -= 1
            if depth == 0:
                return s[start+1:i], i+1
    raise ValueError('unclosed argument ' + s[start:start+40])


def expand(s):
    while match := re.search(r'\\tunemarkup\{(\w+)\}', s):
        tag = match[1]
        value, end = argument(s, match.end())
        if tag not in ('garamond', 'pictures', 'pgauraone', 'pgnexus10', 'pga5'):
            raise ValueError('unknown profile ' + tag)
        s = s[:match.start()] + (value if tag == 'garamond' else '') + s[end:]
    return s


def plain(s):
    for key, val in SUBSTITUTIONS.items():
        s = s.replace(key, val)
    s = re.sub(r"\\'([А-ЯЁа-яё])", r'\1' + '\u0301', s)
    if match := re.search(r'[\\{}$]', s):
        raise ValueError('unexpected markup ' + s[match.start():match.start()+60])
    return s


def jpg(name):
    if name == 'cover.jpg':
        return Path('build/cover.jpg').read_bytes()
    with Image.open(Path('images', name)) as img:
        size = 1200 if name.startswith(('chap', 'prolog', 'epilog', 'ErfRom')) else 1800
        img.thumbnail((size, size), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.convert('RGB' if name.startswith('Phoenix') else 'L').save(
            buf, 'JPEG', quality=86, optimize=True)
        return buf.getvalue()


class Book:
    def __init__(self):
        self.root = ET.Element('FictionBook', nsmap={None: FB, 'l': XLINK})
        sub(self.root, 'stylesheet', '\n' + Path('tools/chapters.css').read_text(), type='text/css')
        self.desc = sub(self.root, 'description')
        self.body = sub(self.root, 'body')
        self.notes = sub(self.root, 'body', name='notes')
        sub(sub(self.notes, 'title'), 'p', 'Примечания')
        self.images = {}
        self.chapter = 0
        self.verse = None

    def image(self, parent, name, alt):
        self.images[name] = alt
        sub(parent, 'image', alt=alt, **{HREF: '#' + name})

    def section(self, key, *titles):
        self.section_node = sub(self.body, 'section', id=key)
        if titles:
            heading = sub(self.section_node, 'title')
            for title in titles:
                sub(heading, 'p', title)
        return self.section_node

    def inline(self, node, s):
        while match := re.search(r'\\(footnote|bibemph|textbf)\b', s):
            self.append(node, plain(s[:match.start()]))
            arg, end = argument(s, match.end())
            if match[1] == 'footnote':
                number = str(len(self.notes))  # includes the notes heading
                key = 'n' + number
                sub(node, 'a', '[' + number + ']', type='note', **{HREF: '#' + key})
                note = sub(self.notes, 'section', id=key)
                sub(sub(note, 'title'), 'p', number)
                self.inline(sub(note, 'p'), arg)
            else:
                self.inline(sub(node, 'strong' if match[1] == 'textbf' else 'emphasis'), arg)
            s = s[end:]
        self.append(node, plain(s))

    @staticmethod
    def append(node, text):
        if len(node):
            node[-1].tail = text
        else:
            node.text = text

    def title(self, src):
        author, title, genre = re.findall(r'^(?:\\itshape )?([^\\{}\n]+)\\\\$', src.split(r'\titleframe')[0], re.M)
        email = re.search(r'[\w.+-]+@[\w.-]+\.[a-z]+', src)[0]
        artists = re.search(r'^Художники [^\\]+', src, re.M)[0]
        info = sub(self.desc, 'title-info')
        sub(info, 'genre', 'sf_social')
        sub(info, 'genre', 'sf')
        person = sub(info, 'author')
        sub(person, 'first-name', 'Иван')
        sub(person, 'middle-name', 'Антонович')
        sub(person, 'last-name', 'Ефремов')
        sub(info, 'book-title', 'Час Быка')
        sub(sub(info, 'annotation'), 'p', 'Научно-фантастический роман. ' + artists)
        sub(info, 'date', '1968')
        self.image(sub(info, 'coverpage'), 'cover.jpg', 'Иван Ефремов. Час Быка')
        sub(info, 'lang', 'ru')
        sub(info, 'sequence', name='Великое Кольцо', number='3')
        doc = sub(self.desc, 'document-info')
        editor = sub(doc, 'author')
        sub(editor, 'first-name', 'Тигран')
        sub(editor, 'last-name', 'Айвазян')
        sub(editor, 'email', email)
        sub(doc, 'program-used', 'tex2fb2.py')
        today = date.today()
        sub(doc, 'date', today.isoformat(), value=today.isoformat())
        sub(doc, 'id', '8590815a-373a-4c99-b57f-5771c711e759')
        sub(doc, 'version', '1.0')
        front = self.section('title', author, title, genre)
        self.image(front, re.search(GRAPHIC, src)[1], 'Феникс')
        sub(front, 'p', 'Все замечания по адресу: ' + email)
        sub(front, 'p', 'Электронная версия подготовлена из исходного текста в XeLaTeX.')
        sub(front, 'p', artists)
        sub(front, 'p', 'Дата: ' + today.strftime('%d.%m.%Y'))

    def cast(self, line):
        if line.startswith(r'\ltitle'):
            sub(self.section_node, 'subtitle', plain(argument(line, 7)[0]))
        elif line.startswith(r'\litem'):
            role, end = argument(line, 6)
            who, end = argument(line, end)
            if line[end:]:
                raise ValueError('unexpected cast entry')
            p = sub(self.section_node, 'p')
            sub(p, 'strong', plain(role)).tail = ' — ' + plain(who.replace('\\\\', ' '))
        elif match := re.search(GRAPHIC, line):
            self.image(self.section_node, match[1], 'Действующие лица')
        elif not line.startswith(('\\begin{', '\\end{', '\\LARGE')):
            self.section('cast', plain(line.removesuffix('\\\\')))

    def prose(self, line):
        if match := re.fullmatch(r'\\chapter(\*?)\{(.+)\}', line):
            title = plain(match[2])
            if match[1]:
                key = {'ОТ АВТОРА': 'author', 'ПРОЛОГ': 'prolog', 'ЭПИЛОГ': 'epilog'}[title]
                section = self.section(key, title)
                if key == 'author':
                    sub(sub(section, 'epigraph'), 'p', self.dedication)
                if key == 'prolog':
                    epigraph = sub(section, 'epigraph')
                    stanza = sub(sub(epigraph, 'poem'), 'stanza')
                    for verse in self.motto:
                        sub(stanza, 'v', verse)
                    sub(epigraph, 'text-author', ' '.join(self.citation))
                self.image(section, self.opener, title)
                self.opener = None
            else:
                number = ROMAN[self.chapter]
                self.chapter += 1
                section = self.section('ch' + str(self.chapter), 'ГЛАВА ' + number, title)
                # FB2 requires the title first. An inline image in its own title
                # paragraph travels with the chapter when navigating via the TOC.
                art = ET.Element('p')
                self.image(art, 'chap' + number + '.jpg', '')
                section.find('title').insert(0, art)
        elif match := re.search(GRAPHIC, line):
            if line.startswith(r'\begin{figure}') or line.startswith(r'\begin{wrapfigure}'):
                self.image(self.section_node, match[1], 'Иллюстрация к роману')
            else:
                self.opener = match[1]
        elif line.startswith(r'\begin{flushright}\itshape '):
            self.dedication = plain(line.split(r'\itshape ')[1].removesuffix(r'\end{flushright}'))
        elif line == r'\begin{verse}':
            self.motto, self.citation = [], []
            self.verse = self.motto
        elif line == r'\mdseries\normalsize':
            self.verse = self.citation
        elif line == r'\begin{verse}\itshape':
            self.verse = sub(sub(self.section_node, 'poem'), 'stanza')
        elif line == r'\end{verse}':
            self.verse = None
        elif line.startswith(r'\bfseries\itshape\large\vspace*'):
            return
        elif self.verse is not None:
            line = re.sub(r'\\\\(?:\[2ex\])?$', '', line)
            if isinstance(self.verse, list):
                self.verse.append(plain(re.sub(r'\\textchinese\{(.+)\}', r'\1', line)))
            else:
                self.inline(sub(self.verse, 'v'), line)
        elif line == r'\vsetoff':
            sub(self.section_node, 'empty-line')
        elif line.startswith(r'\itshape '):
            sub(sub(self.section_node, 'p'), 'emphasis', plain(line[9:]))
        elif line == '}' or line.startswith((
            r'\thispagestyle', r'\renewcommand{\DOTIS}', r'\origDOTIS', r'\vfill',
            r'\fancyhead', r'\addcontentsline', r'\mainfontsize', r'\introfontsize',
            r'\makeatletter', r'\makeatother', r'\bib@raise@anchor',
            r'\begin{minipage}', r'\end{minipage}', r'\begin{center}', r'\end{center}',
            r'\begin{flushleft}', r'\end{flushleft}')):
            return
        else:
            self.inline(sub(self.section_node, 'p'), line)

    def build(self):
        includes = re.findall(r'^\\include\{(.+?)\}', Path('chb.tex').read_text(), re.M)
        for stem in includes:
            path = Path(stem + '.tex')
            src = path.read_text()
            if path.stem == 'title':
                self.title(src)
                continue
            read = self.cast if path.stem == 'litsa' else self.prose
            for n, line in enumerate(src.splitlines(), 1):
                try:
                    line = expand(re.split(r'(?<!\\)%', line)[0].strip())
                    if line:
                        read(line)
                except (ValueError, IndexError, KeyError, AttributeError) as exc:
                    raise ValueError(f'{path}:{n}: {exc}') from exc
        if self.verse is not None or self.chapter != 13 or self.opener:
            raise ValueError('incomplete book')
        for name in self.images:
            # Match the original FB2's 76-column Base64 without indenting every row.
            payload = base64.encodebytes(jpg(name)).decode('ascii')
            sub(self.root, 'binary', '\n' + payload + '  ',
                id=name, **{'content-type': 'image/jpeg'})
        indent_blocks(self.root)
        data = ET.tostring(self.root, encoding='UTF-8', xml_declaration=True) + b'\n'
        schema = ET.XMLSchema(ET.parse('tools/schema/FictionBook.xsd'))
        schema.assertValid(ET.fromstring(data))
        return data


if __name__ == '__main__':
    Path(sys.argv[1]).write_bytes(Book().build())
