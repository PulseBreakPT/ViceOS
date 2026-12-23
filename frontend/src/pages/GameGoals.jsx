import CompletionDiagnostics from "@/components/CompletionDiagnostics";
import { useState } from "react";
import { Link } from "react-router-dom";
import { usePrefs, useStored } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Notice, SectionHead } from "@/components/kit";
import { PageHead } from "@/components/Page";
import { GAME_GOALS, objectiveRows, validObjectiveValue } from "@/lib/gameGoals.mjs";

const groups = [["story", "Story & tasks"], ["exploration", "Exploration & activities"], ["discovery", "Discovery"]];
const EMPTY_GOALS = Object.freeze({});
const GAME_PROGRESS_KEY = "vi.game-goals.v1";
const format = (v, unit) => unit === "usd" ? "$" + v.toLocaleString("en-US") : unit === "percent" ? v + "%" : v.toLocaleString("en-US");

export function ProgressViewNavigation({ game = false }) {
  return <nav className="flex flex-wrap gap-2 mt-4" aria-label="Progress view">
    <Link className={game ? "btn btn--ghost btn--sm" : "btn btn--sm"} to="/track" aria-current={!game ? "page" : undefined}>Catalogue checklist</Link>
    <Link className={game ? "btn btn--sm" : "btn btn--ghost btn--sm"} to="/track?view=game" aria-current={game ? "page" : undefined}>Game objectives</Link>
  </nav>;
}

export default function GameGoals({ route }) {
  usePage("Game completion objectives", route.theme);
  const [prefs] = usePrefs();
  const [localSpoilers, setLocalSpoilers] = useState(null);
  const showNamedObjectives = localSpoilers ?? prefs.spoilers;
  const [values, setValues] = useStored(GAME_PROGRESS_KEY, EMPTY_GOALS);
  const rows = objectiveRows(GAME_GOALS, values);
  const visible = rows.filter(row => showNamedObjectives || !row.spoiler);
  const setValue = (row, input) => {
    if (input.validity.badInput) return;
    if (input.value === "") {
      setValues(previous => {
        const kept = { ...previous };
        delete kept[row.id];
        return kept;
      });
      return;
    }
    const value = input.valueAsNumber;
    if (validObjectiveValue(value, row.unit)) setValues(previous => ({ ...previous, [row.id]: value }));
  };

  return <div className="wrap page-head" data-testid="game-goals">
    <PageHead route={route} title="Game completion objectives"
      lead="Record the numbers from GTA VI’s own checklist, without changing your catalogue or map progress." />
    <ProgressViewNavigation game />
    <Notice status="community" className="mt-6">
      After finishing the story, open Progress → Stats → 100% Completion in GTA VI. Earlier progress still counts.
      This page counts completed objectives, not the game’s weighted completion percentage. Entries stay in this browser.
    </Notice>
    <CompletionDiagnostics />
    <div className="goal-board"><div className="hangar__windows" aria-hidden="true">{visible.map(row => <i key={row.id} data-lit={row.met || undefined} />)}</div>
      <p className="sm soft m-0" aria-live="polite" data-testid="game-goal-tally">
        <span className="goal-tally">{visible.filter(row => row.met).length}</span> of {visible.length} visible objectives met
      </p>
      <button type="button" className="btn btn--ghost btn--sm" aria-pressed={showNamedObjectives} aria-describedby="game-goals-spoiler-scope"
        onClick={() => setLocalSpoilers(!showNamedObjectives)} data-testid="game-goals-spoilers">
        {showNamedObjectives ? "Hide named story objectives" : "Show named story objectives (2)"}
      </button>
    </div>
    <p id="game-goals-spoiler-scope" className="xs soft mt-2">This only changes what you see in this checklist.</p>
    {groups.map(([group, name]) =>
      <section className="section" key={group}>
        <SectionHead title={name} />
        <ul className="list-none m-0 p-0 goals">
          {visible.filter(row => row.group === group).map(row =>
            <li className="goal" data-met={row.met || undefined} style={{ "--p": row.value === null ? 0 : Math.min(1, row.value / row.target) }} key={row.id} data-testid={`game-goal-row-${row.id}`}>
              <label htmlFor={`goal-${row.id}`} className="goal__name">{row.label}</label>
              <div className="goal__entry">
                <input type="number" id={`goal-${row.id}`} className="input goal__input"
                  min={0} max={row.unit === "percent" ? 100 : undefined}
                  step={row.unit === "percent" ? "any" : 1}
                  inputMode={row.unit === "percent" ? "decimal" : "numeric"}
                  value={row.value ?? ""} placeholder="—"
                  onChange={event => setValue(row, event.currentTarget)}
                  aria-describedby={`target-${row.id}`} data-testid={`game-goal-input-${row.id}`} />
                <span id={`target-${row.id}`} className="goal__target">
                  <span className="sr-only">Target: </span><span aria-hidden="true">of </span>{format(row.target, row.unit)}{row.met ? " · Met" : row.value === null ? <span className="sr-only"> · Not recorded</span> : ""}
                </span>
              </div>
              <span className="goal__bar" aria-hidden="true"><i /></span>
            </li>
          )}
        </ul>
      </section>
    )}
    <p className="sm soft">Reference: <a className="textlink" href="https://www.powerpyx.com/gta-6-100-completion-checklist-guide/" target="_blank" rel="noopener noreferrer">PowerPyx’s in-game checklist research</a>. The numbers in your game take priority if a later update changes an objective.</p>
  </div>;
}
