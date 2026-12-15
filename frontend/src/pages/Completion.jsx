import { mapLayerHref } from "@/lib/mapLayers.mjs";
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import GameGoals, { ProgressViewNavigation } from "./GameGoals";
import MapPinChangeLog from "@/components/MapPinChangeLog";
import { Check, ChevronDown, Eye, EyeOff, Lock, MapPin, RotateCcw } from "lucide-react";
import { useAll } from "@/lib/api";
import { useCompletion } from "@/lib/progress";
import { usePrefs, useProgress } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Notice, SectionHead } from "@/components/kit";
import { Gauge, Meter, PageHead } from "@/components/Page";

const SECTIONS = [["missions", "Missions"], ["trophies", "Trophies"], ["challenges", "Challenges"]];
const ELSEWHERE = ["vehicles", "outfits"];

export default function Completion({ route }) {
  const [params] = useSearchParams();
  return params.get("view") === "game" ? <GameGoals route={route} /> : <CatalogueCompletion route={route} />;
}

function CatalogueCompletion({ route }) {
  usePage(route.title, route.theme);
  const [prefs, setPrefs] = usePrefs();
  const { done, toggle, reset } = useProgress();
  const comp = useCompletion();
  const lists = { missions: useAll("missions", prefs.spoilers), trophies: useAll("trophies", prefs.spoilers), challenges: useAll("challenges", prefs.spoilers) };
  const [open, setOpen] = useState("missions");
  const [confirm, setConfirm] = useState(false);
  const row = (key) => comp?.rows.find((r) => r.key === key) || { n: 0, total: 0 };
  const pins = row("pins");
  const sets = comp?.sets || [];

  return (
    <div className="wrap page-head" data-testid="completion-page">
      <div className="grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] items-end">
        <PageHead route={route} />
        <div className="card !flex-row items-center gap-[calc(var(--u)*6)] p-[calc(var(--u)*6)]" data-testid="completion-overall">
          <Gauge pct={comp?.pct || 0} />
          <div>
            <p className="h3 !text-white m-0" data-testid="completion-tally">{comp?`${comp.got.toLocaleString()} of ${comp.total.toLocaleString()}`:"Loading progress…"}</p>
            <p className="xs mute mt-1 mb-3">Stored on this device only.</p>
            {confirm ? (
              <span className="flex flex-wrap gap-2">
                <button type="button" className="chip chip--on" onClick={() => { reset(); setConfirm(false); }} data-testid="completion-reset-confirm">Erase progress</button>
                <button type="button" className="chip" onClick={() => setConfirm(false)} data-testid="completion-reset-cancel">Keep it</button>
              </span>
            ) : (
              <button type="button" className="chip" disabled={!Object.keys(done).length} onClick={() => setConfirm(true)} data-testid="completion-reset"><RotateCcw aria-hidden="true" /> Reset</button>
            )}
          </div>
        </div>
      </div>

      <ProgressViewNavigation />
      <Notice status="unknown" className="mt-[calc(var(--u)*8)]">
        This checklist tracks the companion catalogue. Open Game objectives to record the separate in-game checklist.
      </Notice>

      <section className="mt-[calc(var(--u)*14)]">
        <SectionHead title="Checklists">
          <button type="button" className="btn btn--ghost btn--sm" aria-pressed={prefs.spoilers} onClick={() => setPrefs({ spoilers: !prefs.spoilers })} data-testid="completion-spoilers-toggle">
            {prefs.spoilers ? <Eye aria-hidden="true" /> : <EyeOff aria-hidden="true" />} {prefs.spoilers ? "Spoilers shown" : "Spoilers hidden"}
          </button>
        </SectionHead>
        <div className="grid gap-[calc(var(--u)*3)]">
          {SECTIONS.map(([key, label]) => {
            const s = row(key);
            const items = lists[key];
            return (
              <div key={key} className="card" data-testid={`completion-section-${key}`}>
                <button type="button" className="flex items-center gap-[calc(var(--u)*5)] w-full p-[calc(var(--u)*5)] bg-transparent border-0 text-left cursor-pointer" aria-expanded={open === key}
                  onClick={() => setOpen(open === key ? null : key)} data-testid={`completion-toggle-${key}`}>
                  <span className="d3 flex-none min-w-[7ch]">{label}</span>
                  <span className="bar flex-1"><span style={{ transform: `scaleX(${s.total ? s.n / s.total : 0})`, transition: "transform .8s var(--ease)" }} /></span>
                  <span className="sm soft tabular-nums flex-none" data-testid={`completion-count-${key}`}>{s.n} / {s.total}</span>
                  <ChevronDown className="w-5 h-5 flex-none" style={{ transform: open === key ? "rotate(180deg)" : "none", transition: "transform .5s var(--ease)" }} aria-hidden="true" />
                </button>
                {open === key && (
                  <ul className="list-none m-0 px-[calc(var(--u)*5)] pb-[calc(var(--u)*5)] grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
                    {!items && <li className="skeleton h-14" />}
                    {items?.map((e) => {
                      const id = `${key}/${e.slug}`;
                      return (
                        <li key={e.slug}>
                          <button type="button" role="checkbox" aria-checked={Boolean(done[id])} className="check" onClick={() => toggle(id)} data-testid={`progress-${key}-${e.slug}`}>
                            <span className="check__box">{done[id] && <Check />}</span>
                            <span className="min-w-0 flex-1">
                              <span className="check__name block truncate">{e.name}</span>
                              <span className="xs mute block truncate">{e.subtitle}</span>
                            </span>
                            {e.masked && <Lock className="w-4 h-4 flex-none text-[var(--t-400)]" aria-label="Spoiler hidden" />}
                          </button>
                        </li>
                      );
                    })}
                  </ul>
                )}
              </div>
            );
          })}
        </div>
      </section>

      {comp && (
        <section className="section" data-testid="completion-elsewhere">
          <SectionHead title="Also counted" count={ELSEWHERE.length} />
          <div className="grid-auto" style={{ "--min": "19rem" }}>
            {comp.rows.filter((r) => ELSEWHERE.includes(r.key)).map((r) => <Meter key={r.key} id={`completion-row-${r.key}`} label={r.label} n={r.n} total={r.total} to={r.to} />)}
          </div>
        </section>
      )}

      <section className="section">
        <SectionHead title="Found on the map" count={`${pins.n.toLocaleString()} / ${pins.total.toLocaleString()}`} to="/map" id="completion-map" />
        <p className="sm soft max-w-[60ch] -mt-2 mb-[calc(var(--u)*5)]">Open a layer, select a pin and choose “Mark as found”. Tallies update here.</p>
        <div className="grid-auto" style={{ "--min": "17rem" }} data-testid="completion-sets">
          {sets.map((k) => (
            <Link key={k.key} to={mapLayerHref(k.key)} className="card card--hover p-[calc(var(--u)*5)] gap-3 no-underline" data-testid={`completion-set-${k.key}`}>
              <span className="flex items-center justify-between gap-3">
                <span className="flex items-center gap-2 min-w-0"><i className="dot" style={{ background: k.colour }} /><span className="font-medium truncate">{k.label}</span></span>
                <span className="xs mute tabular-nums flex-none">{k.n} / {k.total}</span>
              </span>
              <span className="bar"><span style={{ transform: `scaleX(${k.total ? k.n / k.total : 0})` }} /></span>
              <span className="xs mute flex items-center gap-1"><MapPin className="w-3.5 h-3.5" aria-hidden="true" /> {k.group}</span>
            </Link>
          ))}
        </div>
      </section>
      <MapPinChangeLog done={done} />
    </div>
  );
}
