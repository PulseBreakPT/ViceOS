import { useEffect } from "react";

const television = "(min-width: 1800px) and (min-height: 900px) and (hover: none)";
const selectable = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex="0"]';
const vectors = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };

export function useTelevisionNavigation() {
  useEffect(() => {
    const media = window.matchMedia(television);
    const onKey = event => {
      const vector = vectors[event.key];
      if (!media.matches || !vector || event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const active = document.activeElement;
      if (active?.closest('input,textarea,select,[contenteditable="true"],[role="application"],[role="listbox"],[role="combobox"],[role="slider"],[role="tablist"],[role="radiogroup"],[data-testid="search-overlay"]')) return;
      const dialogs = [...document.querySelectorAll('[role="dialog"][data-state="open"]')];
      const scope = dialogs.at(-1) || document;
      const options = [...scope.querySelectorAll(selectable)].filter(node => {
        if (node.tabIndex < 0 || node.closest('[inert],[aria-hidden="true"]')) return false;
        const rect = node.getBoundingClientRect();
        const style = getComputedStyle(node);
        return rect.width >= 8 && rect.height >= 8 && style.visibility !== "hidden" &&
          rect.bottom > 0 && rect.top < innerHeight && rect.right > 0 && rect.left < innerWidth;
      });
      if (!options.length) return;
      if (!options.includes(active)) {
        const first = options.find(node => node.matches('[data-testid="header-search-button"]')) || options[0];
        first.focus({preventScroll: true});
        event.preventDefault();
        return;
      }
      const origin = active.getBoundingClientRect();
      const cx = origin.left + origin.width / 2, cy = origin.top + origin.height / 2;
      const [dx, dy] = vector;
      let next, best = Infinity;
      for (const node of options) {
        if (node === active) continue;
        const rect = node.getBoundingClientRect();
        const x = rect.left + rect.width / 2 - cx, y = rect.top + rect.height / 2 - cy;
        const forward = x * dx + y * dy, lateral = Math.abs(x * dy - y * dx);
        if (forward <= 5) continue;
        const cost = forward + lateral * 2.5;
        if (cost < best) { best = cost; next = node; }
      }
      if (!next) return;
      event.preventDefault();
      next.focus({preventScroll: true});
      next.scrollIntoView({block: "nearest", inline: "nearest", behavior: "auto"});
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);
}
