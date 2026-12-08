import { http } from "@/lib/api";
import { useStored } from "@/lib/store";
import { Rounds } from "@/components/Rounds";

const EMPTY = {};

export default function Quiz({ route }) {
  const [topics, setTopics] = useStored("vi.topics", EMPTY);
  const weak = Object.entries(topics).filter(([, t]) => t.n >= 3 && t.ok / t.n < 0.6).map(([k]) => k);
  const load = () => http.get(`/quiz?n=10${weak.length ? `&focus=${encodeURIComponent(weak.join(","))}` : ""}`).then((r) => r.data.questions);
  const onDone = (log) => setTopics((t) => {
    const next = { ...t };
    log.forEach(({ topic, ok }) => {
      const cur = next[topic] || { n: 0, ok: 0 };
      next[topic] = { n: cur.n + 1, ok: cur.ok + (ok ? 1 : 0) };
    });
    return next;
  });
  return (
    <Rounds route={route} id="quiz" load={load} onDone={onDone} intro="Ten questions on characters, places, radio, music, vehicles and weapons. Topics you miss come up more often.">
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*8)]" data-testid="quiz-topics">
        {Object.keys(topics).length === 0 && <span className="chip">The quiz adapts after your first round</span>}
        {Object.entries(topics).map(([k, t]) => (
          <span key={k} className={`chip ${weak.includes(k) ? "chip--on" : ""}`} data-testid={`quiz-topic-${k.toLowerCase()}`}>{k} {Math.round((t.ok / t.n) * 100)}%{weak.includes(k) ? " · in focus" : ""}</span>
        ))}
      </div>
    </Rounds>
  );
}
