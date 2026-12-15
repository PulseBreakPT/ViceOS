import React from "react";
import { ReferenceLink } from "@/components/PublisherSources";
import { storyDecisionsForChapter } from "@/lib/storyDecisionWindows.mjs";

export function StoryDecisionPanel({ chapter, spoilers }) {
  const cases = storyDecisionsForChapter(chapter, spoilers);
  return (
    <section className="mt-[calc(var(--u)*6)] max-w-[64rem]" aria-labelledby="story-decision-heading" data-testid="story-decision-panel">
      <h3 id="story-decision-heading" className="h3">Before you move on</h3>
      <p className="sm soft mt-2">Keep a separate manual save before advancing if you want to return to an optional task. This panel covers selected cases, not every choice.</p>
      {spoilers !== true ? (
        <p className="sm mute mt-2">Mission names and consequences are hidden. Use the existing spoilers setting above to see the documented choices for this chapter.</p>
      ) : cases.length === 0 ? (
        <p className="sm mute mt-2">No decision cards are documented here for this chapter yet. That does not mean there are no missable tasks.</p>
      ) : (
        <ul className="grid gap-2 list-none m-0 p-0 mt-3">
          {cases.map(({ id, type, title, next, cutoff, consequence, sources }) => (
            <li key={id}>
              <details className="card qa" data-testid={id}>
                <summary><span className="h3">{title}</span><span className="chip">{type}</span></summary>
                <div className="grid gap-3 px-[calc(var(--u)*5)] pb-[calc(var(--u)*5)]">
                  <p className="sm soft m-0"><strong>What to do:</strong> {next}</p>
                  <p className="sm soft m-0"><strong>When:</strong> {cutoff}</p>
                  <p className="sm soft m-0"><strong>What changes:</strong> {consequence}</p>
                  <div className="flex flex-wrap gap-3">
                    {sources.map(([label, url]) => <ReferenceLink key={url} className="credit" href={url} target="_blank" rel="noopener noreferrer">{label}</ReferenceLink>)}
                  </div>
                </div>
              </details>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
