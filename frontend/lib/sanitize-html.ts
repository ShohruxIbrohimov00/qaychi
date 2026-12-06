// lib/sanitize-html.ts
// Xavfsizlik qoidalari matnini (rich-text HTML) ekranga chiqarishdan oldin tozalaydi.
// Faqat oddiy formatlash teglari qoladi, barcha atributlar (onclick, style, href...) o'chiriladi.
// Backend ham tozalaydi — bu ikkinchi himoya qatlami.

const ALLOWED_TAGS = new Set([
  "P", "BR", "STRONG", "B", "EM", "I", "U", "S", "STRIKE", "DEL",
  "UL", "OL", "LI", "H1", "H2", "H3", "H4", "H5", "H6",
  "BLOCKQUOTE", "CODE", "PRE", "HR", "SPAN", "DIV",
]);

function escapeText(text: string): string {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

export function sanitizeHtml(html: string | null | undefined): string {
  if (!html) return "";
  if (typeof window === "undefined" || typeof DOMParser === "undefined") {
    // SSR: hech qanday teg o'tkazmaymiz
    return escapeText(html);
  }

  const doc = new DOMParser().parseFromString(html, "text/html");

  const walk = (node: Node): string => {
    if (node.nodeType === Node.TEXT_NODE) return escapeText(node.textContent || "");
    if (node.nodeType !== Node.ELEMENT_NODE) return "";

    const el = node as Element;
    const inner = Array.from(el.childNodes).map(walk).join("");
    const tag = el.tagName.toUpperCase();

    if (!ALLOWED_TAGS.has(tag)) {
      // script/style va boshqa xavfli teglar mazmuni bilan tashlanadi
      if (["SCRIPT", "STYLE", "IFRAME", "OBJECT", "EMBED", "NOSCRIPT", "TEMPLATE", "SVG", "MATH"].includes(tag)) {
        return "";
      }
      return inner; // noma'lum teg: faqat ichidagi matn qoladi
    }

    const t = tag.toLowerCase();
    if (t === "br" || t === "hr") return `<${t}>`;
    return `<${t}>${inner}</${t}>`;
  };

  return Array.from(doc.body.childNodes).map(walk).join("");
}
