import { TierSort, useTierSort, isEquipment } from "@/components/TierSort";
import { TierBadge } from "@/components/TierBadge";
import { useState } from "react";
import { Link } from "react-router-dom";
import { X } from "lucide-react";
import { cat, entityPath } from "@/lib/categories";
import { best, useCompare, useFavorites, useProgress, useScores } from "@/lib/store";
import { markedCount } from "@/lib/progress";
import { usePage } from "@/lib/page";
import { Empty, Img } from "@/components/kit";
import { PageHead, Stat } from "@/components/Page";

export default function Favorites({ route }) {
  usePage(route.title, route.theme);
  const { favs, toggle, clear } = useFavorites();
  const { scores } = useScores();
  const { done } = useProgress();
  const { list: compare } = useCompare();
  const [confirm, setConfirm] = useState(false);
  const vehicleSort = useTierSort("vehicles");
  const weaponSort = useTierSort("weapons");
  const items = Object.values(favs).sort((a, b) => b.at - a.at);
  const groups = {};
  items.forEach((f) => { (groups[f.category] = groups[f.category] || []).push(f); });
  const quiz = scores.quiz || [];

  return (
    <div className="wrap page-head" data-testid="favorites-page">
      <PageHead route={route} count={items.length || undefined} />
      <div className="stat-row mt-[calc(var(--u)*10)]" data-testid="favorites-summary">
        <Stat id="favorites-summary-quiz" to="/play/quiz" label="Best quiz score" value={quiz.length ? `${Math.round(best(quiz) * 100)}%` : "—"} sub={`${quiz.length} rounds played`} />
        <Stat id="favorites-summary-track" to="/track" label="Checklist items done" value={markedCount(done).toLocaleString()} sub="Missions, trophies, challenges, pins" />
        <Stat id="favorites-summary-compare" to={compare[0]?.category === "weapons" ? "/garage/compare/weapons" : "/garage/compare"} label="In compare" value={String(compare.length)} sub="Up to three at a time" />
      </div>

      <div className="mt-[calc(var(--u)*12)]">
        {items.length === 0 ? (
          <Empty title="No favorites yet" action={<Link to="/garage/vehicles" className="btn mt-2" data-testid="favorites-browse-link">Browse vehicles</Link>}>
            Tap the heart on any card or page to keep it here.
          </Empty>
        ) : (
          <>
            <div className="flex flex-wrap justify-end gap-2 mb-[calc(var(--u)*4)]">
              <Link to="/account/collections" className="chip" data-testid="favorites-collections-link">Sort into collections</Link>
              {confirm ? (
                <span className="flex gap-2">
                  <button type="button" className="chip chip--on" onClick={() => { clear(); setConfirm(false); }} data-testid="favorites-clear-confirm">Remove all {items.length}</button>
                  <button type="button" className="chip" onClick={() => setConfirm(false)} data-testid="favorites-clear-cancel">Keep them</button>
                </span>
              ) : <button type="button" className="chip" onClick={() => setConfirm(true)} data-testid="favorites-clear">Clear all</button>}
            </div>
            <div className="grid gap-[calc(var(--u)*10)]">
              {Object.entries(groups).map(([key, list]) => {
                const c = cat(key);
                const Icon = c.icon;
                const order = key === "vehicles" ? vehicleSort : weaponSort;
                return (
                  <section key={key} data-testid={`favorites-group-${key}`}>
                    <h2 className="h2 flex items-center gap-3 mb-[calc(var(--u)*4)]">{c.label}<span className="count">{list.length}</span></h2>
                    {isEquipment(key) && <div className="mb-3"><TierSort value={order.sort} onChange={order.setSort} id={`favorites-tier-sort-${key}`} /></div>}
                    <div className="grid-auto" style={{ "--min": "19rem" }}>
                      {(isEquipment(key) ? order.items(list) : list).map((f) => (
                        <article key={f.slug} className="card card--hover !flex-row items-center gap-[calc(var(--u)*4)] p-[calc(var(--u)*3)]" data-testid={`favorite-${key}-${f.slug}`}>
                          <span className="relative w-[calc(var(--u)*18)] h-[calc(var(--u)*18)] flex-none rounded-[calc(var(--radius)*.7)] overflow-hidden">
                            {f.image ? <Img src={f.image} w={240} alt="" className="w-full h-full object-cover" /> : <span className="tile"><Icon /></span>}
                          </span>
                          <span className="min-w-0 flex-1">
                            <span className="h3 !text-white block truncate">{f.name}</span>
                            {f.subtitle && <span className="xs mute block truncate mt-1">{f.subtitle}</span>}
                          </span>
                          <Link to={entityPath(f)} className="card__link" aria-label={f.name} data-testid={`favorite-link-${key}-${f.slug}`} />
                          <TierBadge entity={f} /><button type="button" className="icon-btn icon-btn--sm relative z-[2]" onClick={() => toggle(f)} aria-label={`Remove ${f.name} from favorites`} data-testid={`favorite-remove-${key}-${f.slug}`}><X /></button>
                        </article>
                      ))}
                    </div>
                  </section>
                );
              })}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
