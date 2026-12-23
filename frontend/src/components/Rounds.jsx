import { cleanQuestions } from "@/lib/pageIntelligence.mjs";
import { useRef, useState } from "react";
import { ArrowRight, Check, RotateCcw, X } from "lucide-react";
import { best, useScores } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Credit, Empty, Img } from "@/components/kit";
import { PageHead } from "@/components/Page";

const verdict = (r) => (r === 1 ? "Leonida legend." : r >= 0.8 ? "You know your way around." : r >= 0.5 ? "A solid local." : "Fresh off the bus.");

export const PastRounds = ({ id }) => {
  const { scores, clear } = useScores();
  const history = scores[id] || [];
  if (!history.length) return null;
  return (
    <section className="section max-w-[60rem]" data-testid="rounds-history">
      <div className="flex items-center justify-between gap-3 mb-[calc(var(--u)*4)]">
        <h2 className="h2 flex items-center gap-3">Past rounds <span className="count">{history.length}</span></h2>
        <button type="button" className="chip" onClick={() => clear(id)} data-testid="rounds-history-clear">Clear history</button>
      </div>
      <ol className="list-none m-0 p-0 grid gap-2">
        {history.map((h) => (
          <li key={h.at} className="field sm">
            <span className="soft">{new Date(h.at).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" })}</span>
            <span className="font-semibold tabular-nums">{h.score} / {h.total}</span>
          </li>
        ))}
      </ol>
    </section>
  );
};

export const Rounds = ({ route, id, intro, load, onDone, children, cta = "Start a round" }) => {
  usePage(route.title, route.theme);
  const { scores, add } = useScores();
  const history = scores[id] || [];
  const [state, setState] = useState("intro");
  const [qs, setQs] = useState([]);
  const [i, setI] = useState(0);
  const [picked, setPicked] = useState(null);
  const [log, setLog] = useState([]);
  const answered=useRef(false),finished=useRef(false),loading=useRef(false);
  const score = log.filter((x) => x.ok).length;
  const q = qs[i];

  const start = async () => {
    if(loading.current)return;
    loading.current=true;
    setState("loading");
    try {
      const list = cleanQuestions(await load());
      if (!list?.length) throw new Error("empty");
      setQs(list);
      setI(0);
      setPicked(null);
      setLog([]);
      answered.current=false;finished.current=false;
      setState("play");
    } catch {
      setState("error");
    }finally{loading.current=false;}
  };
  const answer = (idx) => {
    if (answered.current||picked!=null||!q||idx<0||idx>=q.options.length)return;
    answered.current=true;
    setPicked(idx);
    setLog((l) => [...l, { topic: q.topic, ok: idx === q.answer }]);
  };
  const next = () => {
    if(!answered.current||finished.current||picked==null)return;
    answered.current=false;
    if (i + 1 >= qs.length) {
      finished.current=true;
      add(id, score, qs.length);
      onDone?.(log);
      setState("done");
    } else {
      setI(i + 1);
      setPicked(null);
    }
  };

  return (
    <div className="wrap page-head" data-testid={`${id}-page`}>
      <PageHead route={route} lead={state === "intro" ? intro : false} />
      {state === "intro" && (
        <div className="rounds-stage" data-testid="rounds-intro">
          {children}
          <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
            <button type="button" className="btn" onClick={start} data-testid="rounds-start">{cta} <ArrowRight className="nudge" aria-hidden="true" /></button>
            {history.length > 0 && <span className="chip" data-testid="rounds-best">Best: {Math.round(best(history) * 100)}%</span>}
          </div>
          <p className="xs mute mt-4">Questions avoid entries flagged as spoilers. Results are saved on this device only.</p>
        </div>
      )}
      {state === "loading" && <div className="skeleton h-72 mt-[calc(var(--u)*8)] max-w-[60rem]" data-testid="rounds-loading" />}
      {state === "error" && (
        <div className="mt-[calc(var(--u)*8)] max-w-[60rem]">
          <Empty title="This round could not load" action={<button type="button" className="btn mt-2" onClick={start} data-testid="rounds-retry">Try again</button>}>Check your connection and try again.</Empty>
        </div>
      )}

      {state === "play" && q && (
        <div className="mt-[calc(var(--u)*8)] max-w-[60rem]" data-testid="rounds-question">
          <div className="flex items-center gap-4">
            {q.topic && <span className="chip chip--on" data-testid="rounds-topic">{q.topic}</span>}
            <span className="sm soft tabular-nums" data-testid="rounds-progress">Question {i + 1} of {qs.length}</span>
            <span className="bar flex-1"><span style={{ transform: `scaleX(${(i + (picked != null ? 1 : 0)) / qs.length})`, transition: "transform .6s var(--ease)" }} /></span>
            <span className="sm soft tabular-nums" data-testid="rounds-score">{score} correct</span>
          </div>
          {q.image && (
            <div className="card mt-[calc(var(--u)*6)]"><div className="card__media aspect-[16/9]"><Img key={q.image} src={q.image} w={1280} alt="Official Rockstar Games image for this question" className="absolute inset-0" eager /></div></div>
          )}
          <h2 className="lead mt-[calc(var(--u)*7)]" data-testid="rounds-prompt">{q.prompt}</h2>
          {q.source && <Credit source={q.source} className="mt-2 inline-block" />}
          <div className={`grid gap-[calc(var(--u)*3)] mt-[calc(var(--u)*7)] ${q.options.length === 2 ? "sm:grid-cols-2" : ""}`} role="group" aria-label="Answers">
            {q.options.map((o, idx) => {
              const shown = picked != null;
              const right = shown && idx === q.answer;
              const wrong = shown && idx === picked && idx !== q.answer;
              return (
                <button key={o} type="button" disabled={shown} onClick={() => answer(idx)} data-testid={`rounds-option-${idx}`}
                  className={`opt ${right ? "opt--right" : ""} ${wrong ? "opt--wrong" : ""} ${shown && !right && !wrong ? "opt--dim" : ""}`}>
                  <span>{o}</span>
                  {right && <Check className="w-5 h-5 flex-none" aria-label="Correct answer" />}
                  {wrong && <X className="w-5 h-5 flex-none" aria-label="Your answer, incorrect" />}
                </button>
              );
            })}
          </div>
          {picked != null && (
            <div className="mt-[calc(var(--u)*6)]" aria-live="polite" data-testid="rounds-feedback">
              <p className="h3 !text-white m-0">{picked === q.answer ? "Correct." : `Not quite — it's ${q.options[q.answer]}.`}</p>
              {q.explain && <p className="sm soft mt-2 max-w-[62ch]">{q.explain}</p>}
              <button type="button" className="btn mt-[calc(var(--u)*5)]" onClick={next} data-testid="rounds-next">
                {i + 1 >= qs.length ? "See your result" : "Next question"} <ArrowRight className="nudge" aria-hidden="true" />
              </button>
            </div>
          )}
        </div>
      )}

      {state === "done" && (
        <div className="mt-[calc(var(--u)*8)]" data-testid="rounds-result">
          <p className="d1 grad-text" data-testid="rounds-final-score">{score} / {qs.length}</p>
          <p className="lead mt-[calc(var(--u)*4)]">{verdict(score / qs.length)}</p>
          <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*7)]">
            <button type="button" className="btn" onClick={start} data-testid="rounds-restart"><RotateCcw aria-hidden="true" /> Play again</button>
            <button type="button" className="btn btn--ghost" onClick={() => setState("intro")} data-testid="rounds-back">Back to start</button>
          </div>
        </div>
      )}
      {state !== "play" && <PastRounds id={id} />}
    </div>
  );
};
