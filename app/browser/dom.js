() => {
  const MAX_TEXT_LENGTH = 4000;
  const MAX_ELEMENTS = 60;
  const REF_ATTR = "data-agent-ref";

  const isVisible = (el) => {
    if (!el) return false;
    const style = window.getComputedStyle(el);
    const rect = el.getBoundingClientRect();

    if (style.visibility === "hidden" || style.display === "none") return false;
    if (rect.width < 4 || rect.height < 4) return false;
    if (rect.bottom < 0 || rect.right < 0) return false;

    return true;
  };

  const getText = (el) => {
    const parts = [
      el.innerText || "",
      el.textContent || "",
      el.getAttribute("aria-label") || "",
      el.getAttribute("placeholder") || "",
      el.getAttribute("title") || "",
      el.getAttribute("value") || ""
    ];

    return parts
      .join(" ")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 300);
  };

  const getRole = (el) => el.getAttribute("role");
  const getType = (el) => el.getAttribute("type");
  const getHref = (el) => el.getAttribute("href");
  const getAriaLabel = (el) => el.getAttribute("aria-label");
  const getPlaceholder = (el) => el.getAttribute("placeholder");
  const getValue = (el) => el.value || el.getAttribute("value") || "";

  const interactiveSelector = [
    "a[href]",
    "button",
    "input",
    "textarea",
    "select",
    "[role='button']",
    "[role='link']",
    "[role='textbox']",
    "[role='searchbox']",
    "[role='option']",
    "[role='menuitem']",
    "[tabindex]"
  ].join(",");

  document.querySelectorAll(`[${REF_ATTR}]`).forEach((el) => {
    el.removeAttribute(REF_ATTR);
  });

  const candidates = Array.from(document.querySelectorAll(interactiveSelector))
    .filter((el) => {
      if (!isVisible(el)) return false;

      const tabindex = el.getAttribute("tabindex");
      if (tabindex === "-1") return false;

      return true;
    });

  const elements = [];
  const seen = new Set();

  for (const el of candidates) {
    if (elements.length >= MAX_ELEMENTS) break;

    const rect = el.getBoundingClientRect();
    const tag = (el.tagName || "").toLowerCase();
    const role = getRole(el);
    const type = getType(el);
    const text = getText(el);
    const ariaLabel = getAriaLabel(el);
    const placeholder = getPlaceholder(el);
    const href = getHref(el);
    const value = getValue(el);
    const enabled = !el.disabled;
    const visible = true;

    const key = [
      tag,
      role || "",
      type || "",
      text || "",
      ariaLabel || "",
      placeholder || "",
      href || "",
      Math.round(rect.x),
      Math.round(rect.y)
    ].join("|");

    if (seen.has(key)) continue;
    seen.add(key);

    const ref = `e${elements.length + 1}`;
    el.setAttribute(REF_ATTR, ref);

    elements.push({
      ref,
      tag,
      role,
      type,
      text,
      aria_label: ariaLabel,
      placeholder,
      href,
      value,
      enabled,
      visible
    });
  }

  const bodyText = (document.body?.innerText || "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, MAX_TEXT_LENGTH);

  return {
    url: window.location.href,
    title: document.title || "",
    visible_text: bodyText,
    elements
  };
}