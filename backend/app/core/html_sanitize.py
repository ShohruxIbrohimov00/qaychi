# app/core/html_sanitize.py
"""
Rich-text (TipTap) dan kelgan HTML ni xavfsiz holatga keltirish (stored XSS himoyasi).

Faqat oddiy formatlash teglari qoldiriladi, BARCHA atributlar (onclick, style, href ...)
olib tashlanadi. <script>, <style>, <iframe> kabi teglar ichidagi matn bilan birga o'chiriladi.
Tashqi kutubxonasiz (oflayn muhit uchun) — faqat Python standart kutubxonasi.
"""
from html import escape
from html.parser import HTMLParser

ALLOWED_TAGS = {
    "p", "br", "strong", "b", "em", "i", "u", "s", "strike", "del",
    "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6",
    "blockquote", "code", "pre", "hr", "span", "div",
}
VOID_TAGS = {"br", "hr"}
# Ichidagi matn ham ko'rsatilmaydigan teglar
DROP_CONTENT_TAGS = {"script", "style", "iframe", "object", "embed", "noscript", "template", "svg", "math"}


class _Sanitizer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.open_tags: list[str] = []
        self.drop_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth += 1
            return
        if self.drop_depth or tag not in ALLOWED_TAGS:
            return
        if tag in VOID_TAGS:
            self.out.append(f"<{tag}>")
            return
        self.out.append(f"<{tag}>")
        self.open_tags.append(tag)

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        if not self.drop_depth and tag in VOID_TAGS:
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth = max(0, self.drop_depth - 1)
            return
        if self.drop_depth or tag not in self.open_tags:
            return
        # Ochiq qolgan ichki teglarni ham yopamiz (to'g'ri ichma-ichlik)
        while self.open_tags:
            t = self.open_tags.pop()
            self.out.append(f"</{t}>")
            if t == tag:
                break

    def handle_data(self, data):
        if not self.drop_depth:
            self.out.append(escape(data, quote=False))

    def result(self) -> str:
        while self.open_tags:
            self.out.append(f"</{self.open_tags.pop()}>")
        return "".join(self.out)


def sanitize_html(value: str | None) -> str | None:
    """Xavfli teg/atributlarni olib tashlaydi. None bo'lsa None qaytaradi."""
    if value is None:
        return None
    parser = _Sanitizer()
    parser.feed(value)
    parser.close()
    return parser.result()
