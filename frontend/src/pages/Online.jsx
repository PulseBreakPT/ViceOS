import { ReferenceLink } from "@/components/PublisherSources";
import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { useApi } from "@/lib/api";
import { usePage } from "@/lib/page";
import { Img, Reveal, SectionHead, Status } from "@/components/kit";
import { PageHead } from "@/components/Page";

const OPEN = [
  ["unknown", "An online mode for Grand Theft Auto VI", "The Rockstar sources cited here do not confirm a GTA VI online mode."],
  ["unknown", "Launch timing, platforms and pricing for online play", "No official information in the tracked sources."],
  ["speculative", "A new shared world set in Leonida", "Earlier GTA games had online modes. That does not confirm one set in Leonida."],
  ["speculative", "Carrying characters or progress over from the current GTA Online", "No transfer has been confirmed in the Rockstar sources cited here."],
];

export default function Online({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  return (
    <div className="wrap page-head" data-testid="online-page">
      <PageHead route={route} />

      <section className="section" data-testid="online-confirmed">
        <SectionHead title="Confirmed" />
        {off ? (
          <>
            <div className="card p-[calc(var(--u)*6)] gap-3 brief">
              <Status value="official" testid="online-status-official" />
              <h3 className="d3">GTA+ member benefits in GTA VI</h3>
              <div className="brief__columns">
                <div>
              <p className="body soft m-0 max-w-[60ch]">{off.gtaplus.intro}</p>
              <ReferenceLink className="credit w-fit" href={off.gtaplus.source} target="_blank" rel="noopener noreferrer">Source: Rockstar Games — GTA+</ReferenceLink>
                </div>
                <div>
              <p className="body soft m-0 max-w-[60ch]" data-testid="online-which-game">
                Check which game the offer names before opening the Store. For example, Rockstar’s December 10 supercar offer pointed to The Vinewood Car Club in GTA Online, not to the Store in GTA VI. For the GTA VI car and garage, see the Chapter 3 benefit below.
              </p>
              <ReferenceLink className="credit w-fit" href="https://www.rockstargames.com/newswire/article/517818k95a4k58/gta-members-can-claim-a-supercar-and-more-in-gta-online" target="_blank" rel="noopener noreferrer">Source: Rockstar Newswire · December 10 GTA Online offer</ReferenceLink>
                </div>
                <div>
              <p className="body soft m-0 max-w-[60ch]" data-testid="online-claimed-vs-ongoing">
                When membership ends, Rockstar’s terms distinguish rewards you already claimed from ongoing perks. Your account keeps individual GTA VI rewards claimed while active. Unclaimed rewards are lost, and subscription-only discounts and services stop. Check the named item in the in-game GTA+ Store to make sure you’ve claimed it.
              </p>
              <ReferenceLink className="credit w-fit" href="https://www.rockstargames.com/gta-plus/legal" target="_blank" rel="noopener noreferrer">Source: Rockstar Games · GTA+ subscription terms</ReferenceLink>
                </div>
              </div>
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
          {OPEN.map(([status, title, text], i) => (
            <article key={title} className="card p-[calc(var(--u)*6)] gap-3" data-testid={`online-item-${status}-${i}`}>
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
