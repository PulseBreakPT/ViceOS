import { useLocation } from "react-router-dom";
import index from "@/lib/contextualVisuals.generated.json";
import originals from "@/lib/officialMedia.generated.json";

// Keep the analysis on its exact dossier. Reuse only full frames already
// present in the release; otherwise direct readers to the publisher.
export function ContextualVisual({ entity, wrap = false }) {
  const { pathname } = useLocation();
  const entry = Object.prototype.hasOwnProperty.call(index, pathname) ? index[pathname] : null;
  if (!entry || !entity || entity.masked || entry.record !== `${entity.category}/${entity.slug}`) return null;
  const base = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
  const original = entry.full && Object.prototype.hasOwnProperty.call(originals, entry.original) ? originals[entry.original] : null;
  const widths = Object.keys(original?.variants || {}).map(Number).sort((a,b)=>a-b);
  const preferred = widths.find(w=>w>=960) || widths.at(-1);
  const file = preferred && original.variants[preferred];
  const srcSet = widths.map(w=>`${base}/static/official-gtavi/${original.variants[w]} ${w}w`).join(", ");
  const figure = (
    <section className="card p-[calc(var(--u)*5)] gap-3 max-w-3xl mx-auto w-full" aria-label="Editorial image analysis" data-testid="contextual-visual">
      <h2 className="h3 !text-white m-0">{entry.title}</h2>
      <p className="sm soft m-0 max-w-[68ch]">{entry.analysis}</p>
      <figure className="m-0 grid gap-2 max-w-[45rem]">
        {file && <img className="block rounded-xl max-w-full h-auto" data-official-image="true"
          src={`${base}/static/official-gtavi/${file}`} srcSet={srcSet} sizes="(max-width: 760px) 100vw, 720px"
          width={original.width} height={original.height} loading="lazy" decoding="async" alt={entry.alt} />}
        <figcaption className="xs soft">
          <a className="credit" href={entry.source} target="_blank" rel="noopener noreferrer">{file ? "© Rockstar Games" : "View original image · © Rockstar Games"}</a>
        </figcaption>
      </figure>
    </section>
  );
  return wrap ? <div className="wrap">{figure}</div> : figure;
}
