import { useState } from "react";
import { COMPLETION_DIAGNOSTICS, completionDiagnostic } from "@/lib/completionDiagnostics.mjs";

export default function CompletionDiagnostics() {
  const [selected, setSelected] = useState("");
  const item = completionDiagnostic(selected);
  return (
    <details className="section" data-testid="completion-diagnostics">
      <summary className="font-medium cursor-pointer">Why didn’t it count?</summary>
      <p className="sm soft">Check GTA VI’s own counter first. These checks do not change your game save or browser checklist.</p>
      <label htmlFor="completion-diagnostic-choice"><span className="label">What did you try?</span></label>
      <select id="completion-diagnostic-choice" className="input !w-full sm:!w-auto" value={selected} onChange={(e) => setSelected(e.target.value)}>
        <option value="">Choose something to check</option>
        {COMPLETION_DIAGNOSTICS.map(({ id, label }) => <option key={id} value={id}>{label}</option>)}
      </select>
      <div aria-live="polite">
        {item && <div className="mt-4"><p>{item.rule}</p><p>{item.check}</p>
          <a className="textlink" href={item.url} target="_blank" rel="noopener noreferrer">Source: PowerPyx’s in-game guide</a>
        </div>}
      </div>
    </details>
  );
}
