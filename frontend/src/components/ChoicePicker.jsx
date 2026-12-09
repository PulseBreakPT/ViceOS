import { useId } from "react";
import * as Select from "@radix-ui/react-select";
import { Check, ChevronDown, ChevronUp } from "lucide-react";

const keyFor = (value) => `choice:${value}`;

// Keep the ViceOS pill and colour tokens, but render the choices in the site.
export function ChoicePicker({ label, value, options, onChange, testId, placeholder, showLabel = false, disabled = false }) {
  const id = useId();
  return (
    <div className="choice-picker">
      <label id={`${id}-label`} htmlFor={id} className={showLabel ? "label" : "sr-only"}>{label}</label>
      <Select.Root value={options.some(([key]) => key === value) ? keyFor(value) : ""}
        disabled={disabled || !options.length} onValueChange={(key) => onChange(key.slice("choice:".length))}>
        <Select.Trigger className="select choice-picker__trigger" id={id} aria-labelledby={`${id}-label`} data-testid={testId}>
          <Select.Value placeholder={placeholder ?? label} />
          <Select.Icon asChild><ChevronDown aria-hidden="true" size={16} /></Select.Icon>
        </Select.Trigger>
        <Select.Portal>
          <Select.Content className="choice-picker__menu" position="popper" align="start" sideOffset={6} collisionPadding={12}>
            <Select.ScrollUpButton className="choice-picker__scroll"><ChevronUp size={16} /></Select.ScrollUpButton>
            <Select.Viewport className="choice-picker__items">
              {options.map(([key, name]) => (
                <Select.Item key={key} value={keyFor(key)} className="choice-picker__item">
                  <Select.ItemText>{name}</Select.ItemText>
                  <Select.ItemIndicator><Check size={16} aria-hidden="true" /></Select.ItemIndicator>
                </Select.Item>
              ))}
            </Select.Viewport>
            <Select.ScrollDownButton className="choice-picker__scroll"><ChevronDown size={16} /></Select.ScrollDownButton>
          </Select.Content>
        </Select.Portal>
      </Select.Root>
    </div>
  );
}
