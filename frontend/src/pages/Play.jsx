import { rankRound } from "@/lib/pageIntelligence.mjs";
import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, RotateCcw } from "lucide-react";
import { http, useApi } from "@/lib/api";
import { entityPath, slugify } from "@/lib/categories";
import { best, useScores } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Credit, Empty, Notice } from "@/components/kit";
import { PageHead } from "@/components/Page";
import { MiniMap } from "@/components/MiniMap";
import { PastRounds, Rounds } from "@/components/Rounds";

export const GAMES = [["quiz", "Quiz", "/play/quiz"], ["trivia", "Trivia", "/play/trivia"], ["daily", "Daily Challenges", "/play/daily"], ["true-false", "True or False", "/play/true-or-false"],
  ["who", "Who Knows Whom", "/play/who-knows-whom"], ["photo", "Photo Place Match", "/play/photo-place-match"], ["rank", "Rank It", "/play/rank-it"], ["where", "Where in Leonida", "/play/where-in-leonida"]];
const TOPICS = ["Characters", "Locations", "Radio", "Music", "Vehicles", "Weapons"];
const shuffle = (list) => {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const mcq = (correct, pool, rest) => {
  const options = shuffle([correct, ...shuffle([...new Set(pool)].filter((x) => x !== correct)).slice(0, 3)]);
  return { ...rest, options, answer: options.indexOf(correct) };
};
const today = () => new Date().toLocaleDateString("en-CA");

export function Trivia({ route }) {
  const [topic, setTopic] = useState(TOPICS[0]);
  return (
    <Rounds route={route} id="trivia" intro={route.blurb} cta={`Play ${topic}`} load={() => http.get(`/quiz?n=8&topic=${encodeURIComponent(topic)}`).then((r) => r.data.questions)}>
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*8)]" role="group" aria-label="Topic" data-testid="trivia-topics">
        {TOPICS.map((t) => <button key={t} type="button" className="chip" aria-pressed={topic === t} onClick={() => setTopic(t)} data-testid={`trivia-topic-${slugify(t)}`}>{t}</button>)}
      </div>
    </Rounds>
  );
}

export function Daily({ route }) {
  const { scores } = useScores();
  const date = today();
  const played = (scores.daily || []).find((h) => new Date(h.at).toLocaleDateString("en-CA") === date);
  return (
    <Rounds route={route} id="daily" intro={route.blurb} cta={played ? "Play today's set again" : "Play today's challenge"} load={() => http.get(`/quiz?n=5&seed=${date}`).then((r) => r.data.questions)}>
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*8)]" data-testid="daily-status">
        <span className="chip chip--on">{new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}</span>
        <span className="chip" data-testid="daily-played">{played ? `Played today: ${played.score} / ${played.total}` : "Not played yet today"}</span>
      </div>
    </Rounds>
  );
}

export function TrueFalse({ route }) {
  const load = () => http.get("/play/true-false?n=10").then((r) => r.data.statements.map((s) => ({ topic: s.topic, prompt: s.statement, options: ["True", "False"], answer: s.answer ? 0 : 1, explain: s.explain, source: s.source })));
  return <Rounds route={route} id="true-false" intro={route.blurb} load={load} />;
}

export function WhoKnows({ route }) {
  const { data: off } = useApi("/official");
  const load = () => shuffle(off.characters).map((c) => mcq(c.name, off.characters.map((x) => x.name), { topic: "Characters", image: c.images[0].src, prompt: "Who is this?", explain: c.tagline }));
  return <Rounds route={route} id="who" intro={route.blurb} load={off ? load : () => []} />;
}

export function PhotoMatch({ route }) {
  const { data: off } = useApi("/official");
  const load = () => {
    const names = off.regions.map((r) => r.name);
    const shots = off.regions.flatMap((r) => r.images.slice(1).map((img) => ({ r, img })));
    return shuffle(shots).slice(0, 8).map(({ r, img }) => mcq(r.name, names, { topic: "Locations", image: img.src, prompt: "Which part of Leonida is this?", explain: r.tagline }));
  };
  return <Rounds route={route} id="photo" intro={route.blurb} load={off ? load : () => []} />;
}

const RANK_ROUNDS = 5;
export function RankIt({ route }) {
  usePage(route.title, route.theme);
  const { scores, add } = useScores();
  const [state, setState] = useState("intro");
  const [round, setRound] = useState(1);
  const [data, setData] = useState(null);
  const [order, setOrder] = useState([]);
  const [checked, setChecked] = useState(false);
  const [score, setScore] = useState(0);
  const result=rankRound(data?.items,order);
  const correct=result?.correct||[];
  const fetchRound = async () => {
    setData(null);
    setOrder([]);
    setChecked(false);
    try {const response=(await http.get("/play/rank")).data;if(!rankRound(response?.items,[]))throw Error("Incomplete round");setData(response);} catch { setState("error"); }
  };
  const start = () => { setRound(1); setScore(0); setState("play"); fetchRound(); };
  const pick = (slug) => { if (!checked) setOrder((o) => (o.includes(slug) ? o.filter((x) => x !== slug) : [...o, slug])); };
  const check = () => { if(checked||!result||order.length!==4)return;setChecked(true);setScore((s)=>s+result.score); };
  const next = () => {
    if (round >= RANK_ROUNDS) { add("rank", score, RANK_ROUNDS * 4); setState("done"); } else { setRound(round + 1); fetchRound(); }
  };
  return (
    <div className="wrap page-head" data-testid="rank-page">
      <PageHead route={route} lead={state === "intro" ? route.blurb : false} />
      {state === "intro" && (
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
          <button type="button" className="btn" onClick={start} data-testid="rank-start">Start {RANK_ROUNDS} rounds <ArrowRight className="nudge" aria-hidden="true" /></button>
          {scores.rank?.length > 0 && <span className="chip" data-testid="rank-best">Best: {Math.round(best(scores.rank) * 100)}%</span>}
        </div>
      )}
      {state === "error" && <div className="mt-[calc(var(--u)*8)] max-w-[60rem]"><Empty title="This round could not load" action={<button type="button" className="btn mt-2" onClick={start} data-testid="rank-retry">Try again</button>}>Check your connection and try again.</Empty></div>}
      {state === "play" && (
        <div className="mt-[calc(var(--u)*8)] max-w-[64rem]" data-testid="rank-round">
          <div className="flex items-center gap-4"><span className="chip chip--on">Round {round} of {RANK_ROUNDS}</span><span className="sm soft tabular-nums" data-testid="rank-score">{score} points</span></div>
          {!data ? <div className="skeleton h-64 mt-[calc(var(--u)*6)]" /> : (
            <>
              <h2 className="lead mt-[calc(var(--u)*6)]" data-testid="rank-prompt">Tap the vehicles from highest to lowest {data.label.toLowerCase()}.</h2>
              <div className="grid gap-[calc(var(--u)*3)] sm:grid-cols-2 mt-[calc(var(--u)*6)]">
                {data.items.map((e) => {
                  const at = order.indexOf(e.slug);
                  const right = checked && at>=0 && data.items.find(x=>x.slug===correct[at])?.value===e.value;
                  return (
                    <div key={e.slug} className="grid gap-2">
                      <button type="button" disabled={checked} onClick={() => pick(e.slug)} className={`opt ${checked ? (right ? "opt--right" : "opt--wrong") : ""}`} aria-pressed={at >= 0} data-testid={`rank-item-${e.slug}`}>
                        <span className="min-w-0"><span className="block truncate">{e.name}</span><span className="xs block opacity-70 truncate">{e.subtitle} · {e.facets.class}</span></span>
                        <span className="count count--lg flex-none">{at >= 0 ? at + 1 : "–"}</span>
                      </button>
                      {e.source && <div className="px-2"><Credit source={e.source} /></div>}
                      {checked && (
                        <p className="xs soft m-0 flex flex-wrap items-center gap-x-3 gap-y-1 px-2" data-testid={`rank-answer-${e.slug}`}>
                          <span>{data.label} {Number(e.value).toFixed(1)} · correct place {correct.indexOf(e.slug) + 1}</span>
                          <Link to={entityPath(e)} className="credit">Open entry</Link>
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
              <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
                {!checked ? (
                  <>
                    <button type="button" className="btn" disabled={order.length < data.items.length} onClick={check} data-testid="rank-check">Check order</button>
                    <button type="button" className="btn btn--ghost" disabled={!order.length} onClick={() => setOrder([])} data-testid="rank-reset">Start over</button>
                  </>
                ) : <button type="button" className="btn" onClick={next} data-testid="rank-next">{round >= RANK_ROUNDS ? "See your result" : "Next round"} <ArrowRight className="nudge" aria-hidden="true" /></button>}
              </div>
            </>
          )}
        </div>
      )}
      {state === "done" && (
        <div className="mt-[calc(var(--u)*8)]" data-testid="rank-result">
          <p className="d1 grad-text" data-testid="rank-final-score">{score} / {RANK_ROUNDS * 4}</p>
          <p className="lead mt-[calc(var(--u)*4)]">One point for every vehicle in the right place.</p>
          <button type="button" className="btn mt-[calc(var(--u)*7)]" onClick={start} data-testid="rank-restart"><RotateCcw aria-hidden="true" /> Play again</button>
        </div>
      )}
      {state !== "play" && <PastRounds id="rank" />}
    </div>
  );
}

const WHERE_ROUNDS = 5;
export function WhereIn({ route }) {
  usePage(route.title, route.theme);
  const { data: geo } = useApi("/map/geometry");
  const { scores, add } = useScores();
  const [state, setState] = useState("intro");
  const [targets, setTargets] = useState([]);
  const [i, setI] = useState(0);
  const [guess, setGuess] = useState(null);
  const [score, setScore] = useState(0);
  const target = targets[i];
  const start = () => { setTargets(shuffle(geo.districts).slice(0, WHERE_ROUNDS)); setI(0); setGuess(null); setScore(0); setState("play"); };
  const onPick = ([x, y]) => {
    if (guess) return;
    const dist = Math.hypot(x - target.x, y - target.y);
    const pts = Math.max(0, Math.round(100 - dist * 0.9));
    setGuess({ x, y, pts });
    setScore((s) => s + pts);
  };
  const next = () => {
    if (i + 1 >= targets.length) { add("where", score, targets.length * 100); setState("done"); } else { setI(i + 1); setGuess(null); }
  };
  const points = useMemo(() => (guess && target ? [{ x: target.x, y: target.y, r: 7, colour: "#e6ffa3", ring: true }, { x: guess.x, y: guess.y, r: 5, colour: "#ffb2c6", ring: true }] : null), [guess, target]);
  const line = useMemo(() => (guess && target ? [[guess.x, guess.y], [target.x, target.y]] : null), [guess, target]);
  return (
    <div className="wrap page-head" data-testid="where-page">
      <PageHead route={route} lead={state === "intro" ? route.blurb : false} />
      {state === "intro" && (
        <>
          <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
            <button type="button" className="btn" disabled={!geo} onClick={start} data-testid="where-start">Start {WHERE_ROUNDS} rounds <ArrowRight className="nudge" aria-hidden="true" /></button>
            {scores.where?.length > 0 && <span className="chip" data-testid="where-best">Best: {Math.round(best(scores.where) * 100)}%</span>}
          </div>
          <Notice status="community" className="mt-[calc(var(--u)*6)] max-w-[60rem]">This game is played by pointing at a map, so it needs a mouse or a touch screen. District positions come from Open GTA 6 Map, CC BY 4.0.</Notice>
        </>
      )}
      {state === "play" && target && (
        <div className="grid gap-[calc(var(--u)*8)] lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] mt-[calc(var(--u)*8)] items-start" data-testid="where-round">
          <div>
            <div className="flex items-center gap-4"><span className="chip chip--on">Round {i + 1} of {targets.length}</span><span className="sm soft tabular-nums" data-testid="where-score">{score} points</span></div>
            <p className="d4 mt-[calc(var(--u)*7)]">Find</p>
            <h2 className="d2 mt-2" data-testid="where-target">{target.name}</h2>
            {!guess ? <p className="body soft mt-[calc(var(--u)*5)]">Tap the map where you think the middle of this district is.</p> : (
              <div className="mt-[calc(var(--u)*5)]" aria-live="polite" data-testid="where-feedback">
                <p className="h3 !text-white m-0">{guess.pts >= 85 ? "Right on it." : guess.pts >= 50 ? "Close." : guess.pts > 0 ? "Some way off." : "Wrong side of the state."} +{guess.pts} points</p>
                <p className="sm soft mt-2">The green marker is {target.name}; the pink one is your guess.</p>
                <button type="button" className="btn mt-[calc(var(--u)*5)]" onClick={next} data-testid="where-next">{i + 1 >= targets.length ? "See your result" : "Next district"} <ArrowRight className="nudge" aria-hidden="true" /></button>
              </div>
            )}
          </div>
          <MiniMap onPick={onPick} points={points} line={line} label={`Map of Leonida. Tap where ${target.name} is.`} />
        </div>
      )}
      {state === "done" && (
        <div className="mt-[calc(var(--u)*8)]" data-testid="where-result">
          <p className="d1 grad-text" data-testid="where-final-score">{score} / {targets.length * 100}</p>
          <p className="lead mt-[calc(var(--u)*4)]">{score >= 400 ? "You could drive it blind." : score >= 250 ? "You know the main roads." : "Time to open the map."}</p>
          <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*7)]">
            <button type="button" className="btn" onClick={start} data-testid="where-restart"><RotateCcw aria-hidden="true" /> Play again</button>
            <Link to="/map" className="btn btn--ghost" data-testid="where-map-link">Open the map</Link>
          </div>
        </div>
      )}
      {state !== "play" && <PastRounds id="where" />}
    </div>
  );
}

export function Leaderboards({ route }) {
  usePage(route.title, route.theme);
  const { scores } = useScores();
  const rows = GAMES.map(([id, label, to]) => ({ id, label, to, list: scores[id] || [] })).sort((a, b) => best(b.list) - best(a.list));
  const played = rows.filter((r) => r.list.length).length;
  return (
    <div className="wrap page-head" data-testid="leaderboards-page">
      <PageHead route={route} />
      <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[70rem]">Personal scores from this device only. No global leaderboard.</Notice>
      <div className="grid gap-[calc(var(--u)*3)] mt-[calc(var(--u)*8)] max-w-[72rem]" data-testid="leaderboards-list">
        {rows.map((r, i) => (
          <article key={r.id} className="card !flex-row flex-wrap items-center gap-[calc(var(--u)*5)] p-[calc(var(--u)*5)]" data-testid={`leaderboard-${r.id}`}>
            <span className={`tier ${i === 0 && r.list.length ? "tier--S" : ""}`}>{r.list.length ? i + 1 : "–"}</span>
            <div className="min-w-[10rem] flex-1">
              <h2 className="h3 !text-white">{r.label}</h2>
              <p className="xs mute m-0 mt-1">{r.list.length ? `${r.list.length} ${r.list.length === 1 ? "round" : "rounds"} · last played ${new Date(r.list[0].at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}` : "Not played yet"}</p>
            </div>
            <span className="d3 tabular-nums" data-testid={`leaderboard-best-${r.id}`}>{r.list.length ? `${Math.round(best(r.list) * 100)}%` : "—"}</span>
            <Link to={r.to} className="btn btn--ghost btn--sm" data-testid={`leaderboard-play-${r.id}`}>Play</Link>
          </article>
        ))}
      </div>
      <p className="sm soft mt-[calc(var(--u)*6)]" data-testid="leaderboards-summary">{played} of {GAMES.length} games played.</p>
    </div>
  );
}
