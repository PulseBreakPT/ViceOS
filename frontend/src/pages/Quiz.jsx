import { http } from "@/lib/api";
import { useStored } from "@/lib/store";
import { Rounds } from "@/components/Rounds";

const EMPTY = {};

export default function Quiz({ route }) {
  const [topics, setTopics] = useStored("vi.topics", EMPTY);
  const known=Object.entries(topics||{}).filter(([,t])=>Number.isSafeInteger(t?.n)&&Number.isSafeInteger(t?.ok)&&t.n>0&&t.ok>=0&&t.ok<=t.n);
  const weak=known.filter(([,t])=>t.n>=3&&(t.ok+1)/(t.n+2)<0.6).sort((a,b)=>(a[1].ok+1)/(a[1].n+2)-(b[1].ok+1)/(b[1].n+2)).map(([k])=>k);
  const load = () => http.get(`/quiz?n=10${weak.length ? `&focus=${encodeURIComponent(weak.join(","))}` : ""}`).then((r) => r.data.questions);
  const onDone = (log) => setTopics((t) => {
    const next = { ...t };
    log.forEach(({ topic, ok }) => {
      if(typeof topic!=="string"||!topic)return;
      const cur=next[topic]&&Number.isSafeInteger(next[topic].n)&&Number.isSafeInteger(next[topic].ok)?next[topic]:{n:0,ok:0};
      next[topic] = { n: cur.n + 1, ok: cur.ok + (ok ? 1 : 0) };
    });
    return next;
  });
  return (
    <Rounds route={route} id="quiz" load={load} onDone={onDone} intro="Ten questions on characters, places, radio, music, vehicles and weapons. Topics you miss come up more often.">
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*8)]" data-testid="quiz-topics">
        {Object.keys(topics).length === 0 && <span className="chip">The quiz adapts after your first round</span>}
        {known.map(([k, t]) => (
          <span key={k} className={`chip ${weak.includes(k) ? "chip--on" : ""}`} data-testid={`quiz-topic-${k.toLowerCase()}`}>{k} {Math.round((t.ok / t.n) * 100)}%{weak.includes(k) ? " · in focus" : ""}</span>
        ))}
      </div>
    </Rounds>
  );
}
