import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { useApi } from "@/lib/api";
import { usePage } from "@/lib/page";
import { Img, Reveal, SectionHead, Status } from "@/components/kit";

const OPEN = [
  ["unknown", "An online mode for Grand Theft Auto VI", "The Rockstar pages this companion tracks do not describe an online mode for Grand Theft Auto VI. Nothing about it is listed here as confirmed."],
  ["unknown", "Launch timing, platforms and pricing for online play", "No official information in the tracked sources."],
  ["speculative", "A new shared world set in Leonida", "Widely expected by fans because earlier entries in the series shipped with online modes. It is not confirmed by any official source tracked here."],
  ["speculative", "Carrying characters or progress over from the current GTA Online", "A common community question with no official answer in the tracked sources."],
];

export default function Online({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  return (
    <div className="wrap page-head" data-testid="online-page">
      <p className="d4">Guides</p>
      <h1 className="d1 mt-3">GTA Online</h1>
      <p className="lead mt-[calc(var(--u)*5)] max-w-[30ch]">What is confirmed for the online side of Grand Theft Auto VI, and what is not.</p>

      <section className="section" data-testid="online-confirmed">
        <SectionHead title="Confirmed" />
        {off ? (
          <>
            <div className="card p-[calc(var(--u)*6)] gap-3 max-w-[64rem]">
              <Status value="official" testid="online-status-official" />
              <h3 className="d3">GTA+ member benefits in GTA VI</h3>
              <p className="body soft m-0 max-w-[60ch]">{off.gtaplus.intro}</p>
              <a className="credit w-fit" href={off.gtaplus.source} target="_blank" rel="noopener noreferrer">Source: Rockstar Games — GTA+</a>
            </div>
            <div className="grid-auto mt-[calc(var(--u)*4)]" style={{ "--min": "17rem" }}>
              {off.gtaplus.benefits.map((b, i) => (
                <Reveal key={b.name} delay={i * 0.05} className="card">
                  <div className="card__media aspect-[16/10]"><Img src={b.image} w={720} alt="" className="absolute inset-0" /></div>
                  <div className="card__body"><h3 className="h3 !text-white">{b.name}</h3><p className="sm soft m-0">{b.text}</p></div>
                </Reveal>
              ))}
            </div>
            <Link to="/editions" className="btn btn--ghost w-fit mt-[calc(var(--u)*6)]" data-testid="online-editions-link">Editions and add-ons <ArrowRight className="nudge" aria-hidden="true" /></Link>
          </>
        ) : <div className="skeleton h-48" />}
      </section>

      <section className="section" data-testid="online-open-questions">
        <SectionHead title="Not confirmed" count={OPEN.length} />
        <div className="grid gap-[calc(var(--u)*3)] md:grid-cols-2">
          {OPEN.map(([status, title, text]) => (
            <article key={title} className="card p-[calc(var(--u)*6)] gap-3" data-testid={`online-item-${status}`}>
              <Status value={status} />
              <h3 className="h3 !text-white">{title}</h3>
              <p className="sm soft m-0">{text}</p>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
