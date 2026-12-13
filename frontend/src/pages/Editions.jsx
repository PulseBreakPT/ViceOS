import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { ReferenceLink } from "@/components/PublisherSources";
import { useState } from "react";
import { Link } from "react-router-dom";
import { useApi } from "@/lib/api";
import { entityPath } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { Img, Reveal, SectionHead, Status } from "@/components/kit";
import { Lightbox } from "@/components/Lightbox";
import { PageHead } from "@/components/Page";

const Item = ({ item, id }) => {
  const [index, setIndex] = useState(null);
  const imageFocus = useDialogReturnFocus();
  const images = (item.images || (item.image ? [item.image] : [])).map((src) => ({ src, alt: item.name }));
  return (
    <article className="card h-full" data-testid={`edition-item-${id}`}>
      {images[0] && (
        <button type="button" className="card__media aspect-[16/10] block w-full p-0 border-0 cursor-zoom-in" onClick={(event) => { imageFocus.remember(event.currentTarget); setIndex(0); }} aria-haspopup="dialog"
          aria-label={`View ${images.length} ${images.length === 1 ? "image" : "images"} of ${item.name}`} data-testid={`edition-item-open-${id}`}>
          <Img src={images[0].src} w={960} alt="" className="absolute inset-0" />
          {images.length > 1 && <span className="chip absolute bottom-3 right-3">{images.length} images</span>}
        </button>
      )}
      <div className="card__body flex-1">
        {item.kind && <p className="d4">{item.kind}</p>}
        <h3 className="d3">{item.name}</h3>
        <p className="sm soft m-0 mt-1">{item.text}</p>
        {item.related?.length > 0 && (
          <div className="flex flex-wrap gap-3 mt-2">
            {item.related.map(ref => <Link key={`${ref.category}/${ref.slug}`} className="textlink" to={entityPath(ref)}>{ref.label}</Link>)}
          </div>
        )}
      </div>
      <Lightbox images={images} index={index} onIndex={setIndex} onCloseAutoFocus={imageFocus.restore} />
    </article>
  );
};

const Pack = ({ ed, id, eyebrow }) => (
  <section className="section" data-testid={`edition-${id}`}>
    <div className="wrap">
      <Reveal className="card justify-end min-h-[70vh]">
        <Img src={ed.hero} w={1920} alt="" className="absolute inset-0 w-full h-full object-cover" />
        <div className="absolute inset-0 media-veil" />
        <div className="relative p-[calc(var(--u)*7)] lg:p-[calc(var(--u)*14)] max-w-[60rem]">
          <p className="d4">{ed.eyebrow || eyebrow}</p>
          <h2 className="d2 mt-3">{ed.name}</h2>
          <p className="h3 !text-white mt-[calc(var(--u)*5)]">{ed.summary}</p>
          {ed.note && <p className="sm soft mt-[calc(var(--u)*4)] mb-0 max-w-[60ch]">{ed.note}</p>}
        </div>
      </Reveal>
      <div className="mt-[calc(var(--u)*10)]">
        <SectionHead title="What's included" count={ed.items.length} />
        {ed.source && <ReferenceLink className="credit inline-block mb-4" href={ed.source} sourceLabel={`Rockstar Games — ${ed.name}`} target="_blank" rel="noopener noreferrer">Check the add-on on Rockstar</ReferenceLink>}
        <div className="grid-auto" style={{ "--min": "20rem" }}>
          {ed.items.map((it, i) => <Reveal key={it.name} delay={(i % 3) * 0.05}><Item item={it} id={`${id}-${i}`} /></Reveal>)}
        </div>
      </div>
    </div>
  </section>
);

const BuyerGuide = ({ guide }) => guide?.items?.length ? (
  <section className="section wrap" aria-label="Edition and upgrade guide" data-testid="edition-buyer-guide">
    <SectionHead title="Choose the right edition" />
    <div className="grid-auto" style={{ "--min": "17rem" }}>
      {guide.items.map((item) => (
        <article className="card h-full p-[calc(var(--u)*6)]" key={item.title}>
          <h3 className="h3">{item.title}</h3>
          <p className="sm soft m-0 mt-2">{item.text}</p>
        </article>
      ))}
    </div>
    {guide.links?.length > 0 && <div className="flex flex-wrap gap-2 mt-4" aria-label="Official edition references">
      {guide.links.map(link => <ReferenceLink key={link.url} className="chip no-underline" href={link.url} target="_blank" rel="noopener noreferrer">{link.label}</ReferenceLink>)}
    </div>}
    <ReferenceLink className="credit inline-block mt-[calc(var(--u)*5)]" href={guide.source} target="_blank" rel="noopener noreferrer">Edition and redemption details: Rockstar Support</ReferenceLink>
  </section>
) : null;

export default function Editions({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  if (!off) return <div className="wrap page-head pb-24" data-testid="editions-loading"><div className="skeleton h-[60vh]" /></div>;
  const { editions, gtaplus } = off;
  return (
    <div data-testid="editions-page">
      <div className="wrap page-head">
        <PageHead route={route}>
          <div className="flex flex-wrap items-center gap-4 mt-[calc(var(--u)*6)]">
            <Status value="official" testid="editions-status" />
            <ReferenceLink className="credit" href={editions.source} target="_blank" rel="noopener noreferrer">Edition details and imagery: Rockstar Games</ReferenceLink>
          </div>
        </PageHead>
      </div>
      <BuyerGuide guide={editions.buyerGuide} />
      <Pack ed={editions.ultimate} id="ultimate" eyebrow="Premium edition" />
      <Pack ed={editions.vintage} id="vintage" eyebrow="Digital add-on" />
      <section className="section wrap" data-testid="edition-gtaplus">
        <SectionHead title="GTA+ benefits in GTA VI" count={gtaplus.benefits.length} />
        <p className="body soft max-w-[60ch] -mt-2 mb-[calc(var(--u)*6)]">{gtaplus.intro}</p>
        <div className="grid-auto" style={{ "--min": "17rem" }}>
          {gtaplus.benefits.map((b, i) => <Reveal key={b.name} delay={i * 0.05}><Item item={b} id={`gtaplus-${i}`} /></Reveal>)}
        </div>
        {gtaplus.conditions && <p className="sm soft mt-4" data-testid="edition-gtaplus-conditions">{gtaplus.conditions}{" "}<ReferenceLink className="credit" href={gtaplus.terms} target="_blank" rel="noopener noreferrer">GTA+ terms</ReferenceLink></p>}
        {gtaplus.claimHelp && <p className="sm soft mt-4" data-testid="edition-gtaplus-claim-help">
          {gtaplus.claimHelp.text}{gtaplus.claimHelp.links.map(([label, url]) => <span key={url}>{" "}<ReferenceLink className="credit" href={url} target="_blank" rel="noopener noreferrer">{label}</ReferenceLink></span>)}
        </p>}
        <ReferenceLink className="credit inline-block mt-[calc(var(--u)*5)]" href={gtaplus.source} target="_blank" rel="noopener noreferrer">Source: Rockstar Games — GTA+</ReferenceLink>
      </section>
    </div>
  );
}
