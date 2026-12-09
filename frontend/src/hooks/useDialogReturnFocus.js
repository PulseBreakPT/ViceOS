import { useRef } from "react";

// A dialog opened from outside its Radix root has no Trigger to restore focus to.
const currentPage = () => {
  const { pathname, hash } = window.location;
  return hash.startsWith("#/") ? hash.split(/[?#]/).slice(1)[0] : pathname;
};

export function useDialogReturnFocus() {
  const opener = useRef(null);
  const openingPage = useRef(null);

  const remember = (node) => {
    openingPage.current = currentPage();
    opener.current = node instanceof HTMLElement && node !== document.body ? node : null;
  };

  const restore = (event) => {
    event.preventDefault();
    // In a menu → search handoff, let the new dialog own focus.
    if (document.querySelector('[role="dialog"][data-state="open"]')) return;
    const fallback = document.getElementById("main");
    const target = openingPage.current === currentPage() && opener.current?.isConnected ? opener.current : fallback;
    target?.focus({ preventScroll: true });
  };

  return { opener, remember, restore };
}
