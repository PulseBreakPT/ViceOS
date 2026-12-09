import { useId, useRef, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Check, ChevronDown, X } from "lucide-react";
import "./ChoicePicker.css";

// A controlled single choice. An empty-string option is valid (e.g. "All types"),
// while a separate placeholder supports action pickers that reset after a choice.
export function ChoicePicker({
  label, value, options, onChange, testId, placeholder, showLabel = false, disabled = false,
}) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const items = useRef([]);
  const selected = options.findIndex(([key]) => key === value);
  const caption = options[selected]?.[1] ?? placeholder ?? label;
  const choose = (key) => {
    setOpen(false);
    if (key !== value) onChange(key);
  };
  const focusItem = (index) => items.current[index]?.focus();
  const onOptionKeyDown = (event, index) => {
    const next = {
      ArrowDown: index + 1,
      ArrowUp: index - 1,
      Home: 0,
      End: options.length - 1,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    focusItem((next + options.length) % options.length);
  };

  return (
    <div className="choice-picker">
      <span className={showLabel ? "label" : "sr-only"} id={`${id}-label`}>{label}</span>
      <Dialog.Root open={open} onOpenChange={setOpen}>
        <Dialog.Trigger className="choice-picker__trigger" type="button" disabled={disabled || !options.length}
          aria-labelledby={`${id}-label ${id}-value`} data-testid={testId}>
          <span id={`${id}-value`}>{caption}</span>
          <ChevronDown aria-hidden="true" />
        </Dialog.Trigger>
        <Dialog.Portal>
          <Dialog.Overlay className="scrim" />
          <Dialog.Content className="choice-picker__panel" aria-describedby={undefined}
            data-testid={`${testId}-dialog`}
            onOpenAutoFocus={(event) => {
              if (!items.current.length) return;
              event.preventDefault();
              focusItem(Math.max(0, selected));
            }}>
            <header className="choice-picker__header">
              <Dialog.Title className="h3">{label}</Dialog.Title>
              <Dialog.Close className="icon-btn" type="button" aria-label="Close choices"><X aria-hidden="true" /></Dialog.Close>
            </header>
            <ul className="choice-picker__items" aria-label={`${label} choices`}>
              {options.map(([key, name], index) => (
                <li key={key}>
                  <button className="choice-picker__option" type="button" aria-current={index === selected ? "true" : undefined}
                    ref={(el) => { items.current[index] = el; }}
                    onKeyDown={(event) => onOptionKeyDown(event, index)}
                    onClick={() => choose(key)}>
                    <span>{name}</span>
                    {index === selected && <Check aria-hidden="true" />}
                  </button>
                </li>
              ))}
            </ul>
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </div>
  );
}
