import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp } from "lucide-react";
import { Status } from "@/components/kit";

const ARROWS = { up: ArrowUp, down: ArrowDown, left: ArrowLeft, right: ArrowRight };
const HOLD = { "l1-lb": { ps5: "L1", xbox: "LB" }, "r1-rb": { ps5: "R1", xbox: "RB" } };

export const CheatCode = ({ extra, platform = "ps5", large = false, testid = "cheat-code" }) => {
  const inputs = extra?.inputs || [];
  const hold = (extra?.hold || []).map((h) => HOLD[h]?.[platform] || h.toUpperCase());
  if (!inputs.length) return <Status value="unknown" label="Code unknown" />;
  return (
    <div className={`code ${large ? "code--lg" : ""}`} role="img" data-testid={testid}
      aria-label={`${hold.length ? `Hold ${hold.join(" and ")}, then press ` : "Press "}${inputs.join(", ")}`}>
      {hold.map((h) => <span key={h} className="glyph glyph--hold">{h}</span>)}
      {hold.length > 0 && <span className="xs mute px-1">then</span>}
      {inputs.map((t, i) => {
        const A = ARROWS[t];
        return <span key={`${t}-${i}`} className="glyph">{A ? <A /> : t}</span>;
      })}
    </div>
  );
};
