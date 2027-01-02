// Opens the quick look at a person (lib/who-card.ts): a card always at the same edge of the window, or beside what was pressed, a
// sheet from the bottom on a phone. Escape, × and a press elsewhere close it; the focus returns where it came from.
export interface Panel { el: HTMLElement; open(html: string, from: Element | null, how?: { beside?: boolean; left?: boolean; keyboard?: boolean; preview?: string }): void; close(focus?: boolean): void; readonly shown: boolean }

export function whoPanel(label: string, onClose: () => void): Panel {
  const el = document.createElement('aside');
  el.className = 'who-card'; el.hidden = true; el.setAttribute('aria-label', label);
  document.body.append(el);
  let opener: HTMLElement | null = null, fresh = false;
  const close = (focus = false) => {
    if (el.hidden) return;
    el.hidden = true; onClose();
    if (focus) opener?.focus({ preventScroll: true });
  };
  document.addEventListener('keydown', (ev) => { if (ev.code === 'Escape' && !document.querySelector('dialog[open]')) close(true); });
  document.addEventListener('click', (ev) => {
    const at = ev.target as Element;
    if (el.contains(at) && at.closest('.wc-x')) close(true);
    else if (!fresh && !el.hidden && at.isConnected && !at.closest('.who-card, dialog')) close();
  });
  return {
    el, close, get shown() { return !el.hidden; },
    open(html, from, { beside, left: toLeft, keyboard, preview } = {}) {
      el.innerHTML = html; opener = from as HTMLElement | null;
      if (preview) el.dataset.preview = preview; else delete el.dataset.preview;
      el.hidden = false; el.style.cssText = ''; el.scrollTop = 0;
      if (innerWidth >= 768) {
        const r = from?.getBoundingClientRect(), w = el.offsetWidth, h = el.offsetHeight;
        const under = document.querySelector('.tr-head')?.getBoundingClientRect().bottom ?? 64;   // Strom: below its title and switch
        let left = toLeft ? 24 : innerWidth - w - 24, top = Math.max(72, under + 8);
        if (r && beside) {
          left = r.right + 14; top = r.top - 20;
          if (left + w > innerWidth - 16) left = r.left - w - 14;
          if (left < 16) { left = Math.min(Math.max(16, r.left), innerWidth - w - 16); top = r.bottom + 12; }
        }
        if (r && beside) top = Math.max(12, Math.min(top, innerHeight - h - 12));
        else el.style.maxHeight = `${Math.max(240, innerHeight - top - 16)}px`;   // under the title and the switch, scrolling inside
        el.style.left = `${left}px`; el.style.top = `${top}px`;
      }
      fresh = true; setTimeout(() => { fresh = false; });   // the press that opened it is still on its way up
      if (keyboard) el.querySelector<HTMLElement>('.wc-acts a, .wc-x')?.focus({ preventScroll: true });
    },
  };
}
