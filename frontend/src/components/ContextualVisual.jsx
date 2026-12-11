import { useLocation } from "react-router-dom";
import index from "@/lib/contextualVisuals.generated.json";

// A published visual excerpt belongs to exactly one analytical dossier. It
// does not enter the official archive, entity hero, list card or gallery.
export function ContextualVisual({ entity, wrap = false }) {
  const { pathname } = useLocation();
  const entry = Object.prototype.hasOwnProperty.call(index, pathname) ? index[pathname] : null;
  if (!entry || !entity || entity.masked || entry.record !== `${entity.category}/${entity.slug}`) return null;
  const base = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
  const figure = (
    <section className="card p-[calc(var(--u)*5)] gap-3 max-w-3xl mx-auto w-full" aria-label="Editorial image analysis" data-testid="contextual-visual">
      <h2 className="h3 !text-white m-0">{entry.title}</h2>
      <p className="sm soft m-0 max-w-[68ch]">{entry.analysis}</p>
      <figure className="m-0 grid gap-2 max-w-[45rem]">
        <img className="block rounded-xl max-w-full h-auto" src={`${base}/static/contextual-visuals/${entry.file}`}
          width={entry.width} height={entry.height} loading="lazy" decoding="async" alt={entry.alt} />
        <figcaption className="xs soft">
          {entry.caption} Cropped from{" "}
          <a className="credit" href={entry.source} target="_blank" rel="noopener noreferrer">the original published by Rockstar Games</a>. © {entry.credit}.
        </figcaption>
      </figure>
    </section>
  );
  return wrap ? <div className="wrap">{figure}</div> : figure;
}
