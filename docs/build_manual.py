"""Build the offline guide from Sphinx without importing Qt or using a device."""
from pathlib import Path
from xml.sax.saxutils import escape
from importlib.util import find_spec
import re
import sys
import subprocess

from bs4 import BeautifulSoup
from pygments import lex
from pygments.lexers import BashLexer, PythonLexer
from pygments.token import Comment, Keyword, Name, Number, String, Text
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Image, Flowable,
                                KeepTogether, PageBreak, Spacer)
from aunis import __version__

root = Path(__file__).resolve().parent
folder = root / "_build" / "print"
target = root.parent / "src/aunis/resources/manual.pdf"
ink = "#162940"
teal = "#006b69"


code_bg = "#eff5f8"


def mono_font():
    # Prefer DejaVu Sans Mono without requiring Matplotlib for a docs build.
    paths = [Path("/usr/share/fonts/truetype/dejavu"), Path("C:/Windows/Fonts"),
             Path("/Library/Fonts"), Path.home() / ".local/share/fonts"]
    mpl = find_spec("matplotlib")
    if mpl and mpl.origin:
        paths.append(Path(mpl.origin).parent / "mpl-data/fonts/ttf")
    for folder in paths:
        path = folder / "DejaVuSansMono.ttf"
        if path.is_file():
            pdfmetrics.registerFont(TTFont("DejaVuMono", str(path)))
            return "DejaVuMono"
    return "Courier"


mono = mono_font()


def tokens(node):
    source = node.get_text().expandtabs(4).rstrip()
    classes = node.parent.parent.get("class", [])
    if "highlight-bash" in classes:
        lexer = BashLexer
    elif "highlight-python" in classes or "{" in source:
        # The registry examples are Python fragments marked as plain text.
        lexer = PythonLexer
    else:
        for line in source.splitlines():
            for word in re.findall(r"#.*|\s+|[^\s,\[\]#]+|.", line):
                kind = Text
                if word.startswith("#"):
                    kind = Comment
                elif word in ("list", "for", "in", "loop", "end"):
                    kind = Keyword
                elif word.startswith("$"):
                    kind = Name.Variable
                elif word == "wait" or re.match(r"\w+\.\w+", word) and word[0].isalpha():
                    kind = Name.Function
                elif re.match(r"[+.-]?\d", word):
                    kind = Number
                yield kind, word
            yield Text, "\n"
        return
    yield from lex(source, lexer(stripnl=False, ensurenl=False))


class CodeBlock(Flowable):
    """Keep the original whitespace and paint the panel behind selectable text."""
    spaceBefore = 4
    spaceAfter = 8
    palette = [(Comment, "#516678"), (Keyword, "#60459b"), (Number, "#98451d"),
               (String, "#226848"), (Name.Function, teal), (Name.Variable, "#60459b"),
               (Name.Builtin, teal), (Name.Namespace, teal)]

    def __init__(self, node):
        super().__init__()
        self.lines = [[]]
        for kind, token in tokens(node):
            color = next((c for group, c in self.palette if kind in group), ink)
            for i, part in enumerate(token.split("\n")):
                if i:
                    self.lines.append([])
                if part:
                    self.lines[-1].append((color, part))
        if not self.lines[-1]:
            self.lines.pop()

    def wrap(self, width, height):
        longest = max(sum(pdfmetrics.stringWidth(t, mono, 1) for _, t in line)
                      for line in self.lines)
        self.size = min(9, (width - 26) / max(1, longest))
        self.width = width
        self.height = 16 + len(self.lines) * self.size * 1.4
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.setFillColor(code_bg)
        canvas.rect(0, 0, self.width, self.height, stroke=0, fill=1)
        canvas.setFillColor(teal)
        canvas.rect(0, 0, 2.4, self.height, stroke=0, fill=1)
        text = canvas.beginText(14, self.height - 8 - self.size)
        text.setFont(mono, self.size, self.size * 1.4)
        for line in self.lines:
            for color, part in line:
                text.setFillColor(color)
                text.textOut(part)
            text.textLine()
        canvas.drawText(text)


def style(size=10.5, font="Helvetica", **options):
    return ParagraphStyle("guide", fontName=font, fontSize=size, leading=size*1.35,
                          textColor=ink, spaceAfter=4, **options)


class Guide(SimpleDocTemplate):
    def afterFlowable(self, item):
        if not hasattr(item, "outline"):
            return
        level, number, title = item.outline
        key = f"section-{len(self.chapters)}"
        self.canv.bookmarkHorizontalAbsolute(key, self.frame._y + item.height + 14)
        label = f"{number}  {title}" if number else title
        self.canv.addOutlineEntry(label, key, level=level, closed=level >= 1)
        self.chapters[key] = (level, number, title, self.page)


def contents_page(canvas, entries):
    canvas.saveState()
    canvas.setFillColor(ink)
    canvas.setFont("Helvetica-Bold", 26)
    canvas.drawString(55, 764, "Contents")
    y = 735
    for key, (level, number, title, page) in entries.items():
        if level > 1:
            continue
        if not level:
            y -= 18
            canvas.setFillColorRGB(.93, .96, .97)
            canvas.roundRect(49, y-7, 497, 28, 4, fill=1, stroke=0)
        x = 81 if level else 60
        canvas.setFont("Helvetica-Bold" if not level else "Helvetica", 14 if not level else 11)
        canvas.setFillColor(teal)
        canvas.drawString(x, y, number)
        canvas.setFillColor(ink)
        canvas.drawString(x+32, y, title)
        canvas.drawRightString(532, y, str(page))
        canvas.linkRect("", key, (x-4, y-5, 538, y+14), thickness=0)
        y -= 26 if not level else 22
    canvas.restoreState()


def footer(canvas, doc):
    if doc.page == 2:
        canvas.bookmarkPage("contents")
        canvas.addOutlineEntry("Contents", "contents")
        if doc.contents:
            contents_page(canvas, doc.contents)
    canvas.saveState()
    canvas.setFillColor(ink)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(55, 31, f"Aunis   /   {__version__}       •       Esat Lab")
    if doc.page != 2:
        canvas.setFillColor(teal)
        canvas.drawCentredString(298, 31, "Contents")
        canvas.linkRect("", "contents", (268, 25, 328, 43), thickness=0)
    canvas.setFillColor(ink)
    canvas.drawRightString(540, 31, str(doc.page))
    canvas.restoreState()


def clean(node):
    return escape(" ".join(node.get_text().split()).replace("→", "–").replace("−", "-"))


def inline(node, size=9):
    if node.name is None:
        return escape(str(node))
    if node.name == "code":
        return (f'<font name="{mono}" size="{size}" backColor="{code_bg}">'
                f'{clean(node)}</font>')
    body = "".join(inline(child, size) for child in node.children)
    if node.name == "a" and node.get("href", "").startswith("https"):
        return f'<a color="{teal}" href="{escape(node["href"])}"><u>{body}</u></a>'
    return body


def render(contents=None):
    soup = BeautifulSoup((folder/"index.html").read_text(encoding="utf-8"), "html.parser")
    for item in soup.select(".headerlink, .welcome"):
        item.decompose()
    flow = [Spacer(1, 50), Image(str(root/"_static/gui1.png"), 95, 80),
            Paragraph("Aunis", style(35, "Helvetica-Bold", alignment=1)),
            Paragraph(f"User manual   /   {__version__}   /   Taner Esat", style(12, alignment=1)),
            Spacer(1, 40)]
    chapter = subsection = 0
    for node in soup.main.select("h2,h3,h4,h5,h6,p,pre,img,li"):
        tag = node.name
        name = clean(node)
        if tag in ("h2", "h3", "h4", "h5"):
            if tag == "h3" and chapter == 0:
                flow.extend([PageBreak(), Spacer(1, 1)])
            if tag == "h3" or (tag == "h4" and name in ("Tip position", "Combining commands")) or (tag == "h5" and name == "Examples") or name in ("Tip Manipulation", "Atom pick-up", "Settings", "Command reference", "Adding Scripting Commands"):
                flow.append(PageBreak())
            number = ""
            if tag == "h3":
                chapter += 1
                subsection = 0
                number = str(chapter)
            elif tag == "h4":
                subsection += 1
                number = f"{chapter}.{subsection}"
            title = {"Tip Manipulation": "Tip manipulation",
                     "Adding Scripting Commands": "Adding scripting commands",
                     "Command Namespaces": "Command namespaces"}.get(name, name)
            size = {"h2":17, "h3":22, "h4":15, "h5":12}[tag]
            prefix = f'<font color="{teal}">{number}</font>&nbsp;&nbsp;' if number else ""
            flow.append(Paragraph(prefix + title, style(size, "Helvetica-Bold", spaceBefore=9,
                                                        keepWithNext=True)))
            if tag != "h2":
                flow[-1].outline = (int(tag[1])-3, number, title)
        elif tag == "h6":
            items = [Paragraph(f'<font color="{teal}">{name}</font>',
                               style(11,"Courier-Bold",spaceBefore=6))]
            items[0].outline = (3, "", name)
            for p in node.parent.find_all("p",recursive=False):
                items.append(Paragraph(inline(p, 8.6), style(9.4, spaceBefore=0)))
            flow.append(KeepTogether(items))
        elif tag == "pre":
            flow.append(CodeBlock(node))
        elif tag == "img":
            width = 300 if "gui2" in node["src"] else 400
            flow.append(Image(str(folder/node["src"]), width,width*797/859))
        elif tag == "li":
            flow.append(Paragraph(inline(node), style(10,leftIndent=13),bulletText="•"))
        elif not node.find_parent("li") and not node.parent.find("h6",recursive=False):
            flow.append(Paragraph(inline(node), style()))
    output = folder / "manual.pdf"
    guide = Guide(str(output), pagesize=A4, title="Aunis user manual",author="Taner Esat",
                      leftMargin=49,rightMargin=49,topMargin=42,bottomMargin=50)
    guide.chapters = {}
    guide.contents = contents
    guide.build(
                          flow,onFirstPage=footer,onLaterPages=footer)
    if not contents:
        return render(guide.chapters)
    target.write_bytes(output.read_bytes())


if __name__ == "__main__":
    subprocess.run([sys.executable,"-m","sphinx","-q","-E","-W","-t","manual",
                    "-b","singlehtml",str(root),str(folder)],check=True)
    render()
