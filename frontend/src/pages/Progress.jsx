import { mapLayerHref } from "@/lib/mapLayers.mjs";
import { quickWins, nextMissions, normalizedPace, validProgressCode, comparableProgress, planPins, isDone } from "@/lib/pageIntelligence.mjs";
import { TierSort, useTierSort, isEquipment } from "@/components/TierSort";
import { ChoicePicker } from "@/components/ChoicePicker";
import { ReferenceLink } from "@/components/PublisherSources";
import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ArrowRight, Check, Copy, Eye, EyeOff, MapPin } from "lucide-react";
import { toast } from "sonner";
import { useAll, useApi } from "@/lib/api";
import { CATS, entityPath, slugify } from "@/lib/categories";
import { foundKey, useCompletion } from "@/lib/progress";
import { usePrefs, useProfile, useProgress, useStored } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Empty, Notice, SectionHead } from "@/components/kit";
import { Gauge, Meter, PageHead, Row, Stat, Tick } from "@/components/Page";
import { MiniMap } from "@/components/MiniMap";

const Skeleton = () => <div className="skeleton h-[40vh] mt-[calc(var(--u)*10)]" data-testid="progress-loading" />;
const SpoilerToggle = () => {
  const [prefs, setPrefs] = usePrefs();
  return (
    <button type="button" className="btn btn--ghost btn--sm" aria-pressed={prefs.spoilers} onClick={() => setPrefs({ spoilers: !prefs.spoilers })} data-testid="spoilers-toggle">
      {prefs.spoilers ? <Eye aria-hidden="true" /> : <EyeOff aria-hidden="true" />} {prefs.spoilers ? "Spoilers shown" : "Spoilers hidden"}
    </button>
  );
};
export { SpoilerToggle };

const Overall = ({ comp }) => (
  <div className="card !flex-row items-center gap-[calc(var(--u)*6)] p-[calc(var(--u)*6)]" data-testid="progress-overall">
    <Gauge pct={comp.pct} />
    <div>
      <p className="h3 !text-white m-0" data-testid="progress-tally">{comp.got.toLocaleString()} of {comp.total.toLocaleString()}</p>
      <p className="xs mute mt-1 mb-0">Stored on this device only.</p>
    </div>
  </div>
);
const closest = quickWins;

export function Dashboard({ route }) {
  usePage(route.title, route.theme);
  const comp = useCompletion();
  if (!comp) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  const near = closest(comp.sets);
  return (
    <div className="wrap page-head" data-testid="dashboard-page">
      <div className="grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] items-end">
        <PageHead route={route} />
        <Overall comp={comp} />
      </div>
      <section className="section" data-testid="dashboard-rows">
        <SectionHead title="By category" count={comp.rows.length} />
        <div className="grid-auto" style={{ "--min": "19rem" }}>
          {comp.rows.map((r) => <Meter key={r.key} id={`dashboard-row-${r.key}`} label={r.label} n={r.n} total={r.total} to={r.to} />)}
        </div>
      </section>
      <section className="section" data-testid="dashboard-near">
        <SectionHead title="Closest to done" count={near.length} to="/track" id="dashboard-near" />
        {near.length === 0
          ? <p className="body soft max-w-[52ch] m-0">Nothing started yet. Open a layer on the map, select a pin and choose “Mark as found” — sets you have started show up here.</p>
          : <div className="grid-auto" style={{ "--min": "17rem" }}>{near.map((s) => <Meter key={s.key} id={`dashboard-set-${s.key}`} label={s.label} n={s.n} total={s.total} colour={s.colour} to={mapLayerHref(s.key)} />)}</div>}
      </section>
      <section className="section">
        <SectionHead title="Keep going" />
        <div className="flex flex-wrap gap-3">
          <Link to="/track" className="btn" data-testid="dashboard-checklist-link">Open the checklist <ArrowRight className="nudge" aria-hidden="true" /></Link>
          <Link to="/track/planner" className="btn btn--ghost" data-testid="dashboard-planner-link">Plan what is left</Link>
          <Link to="/collectibles/tour" className="btn btn--ghost" data-testid="dashboard-tour-link">Plan a collectible route</Link>
          <Link to="/progress/compare" className="btn btn--ghost" data-testid="dashboard-compare-link">Compare with a friend</Link>
        </div>
      </section>
    </div>
  );
}

export function Planner({ route }) {
  usePage(route.title, route.theme);
  const comp = useCompletion();
  const [prefs] = usePrefs();
  const { done } = useProgress();
  const [savedPace, setPace] = useStored("vi.pace", 15);
  const pace=normalizedPace(savedPace);
  const missions = useAll("missions", prefs.spoilers);
  if (!comp) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  const left = comp.total - comp.got;
  const next = nextMissions(missions || [],done);
  const near = closest(comp.sets);
  return (
    <div className="wrap page-head" data-testid="planner-page">
      <div className="grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] items-end">
        <PageHead route={route} />
        <Overall comp={comp} />
      </div>
      <section className="section grid gap-[calc(var(--u)*4)] lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]" data-testid="planner-pace">
        <div className="card p-[calc(var(--u)*6)] gap-4">
          <label htmlFor="pace"><span className="label">Items you tick off per session</span></label>
          <div className="flex items-center gap-4">
            <input id="pace" type="range" min="5" max="100" step="5" value={pace} onChange={(e) => setPace(Number(e.target.value))} className="flex-1 accent-[var(--accent-1)]" data-testid="planner-pace-input" />
            <span className="d3 tabular-nums w-[3ch] text-right" data-testid="planner-pace-value">{pace}</span>
          </div>
          <p className="sm soft m-0">This is your own pace, not a game statistic. It only drives the estimate on this page.</p>
        </div>
        <div className="grid-auto" style={{ "--min": "12rem" }}>
          <Stat id="planner-left" label="Items left" value={left.toLocaleString()} sub={`of ${comp.total.toLocaleString()} tracked`} />
          <Stat id="planner-sessions" label="Sessions at this pace" value={Math.ceil(left / pace).toLocaleString()} sub={`${pace} items each`} />
        </div>
      </section>
      <section className="section" data-testid="planner-next">
        <SectionHead title="Next in the story" count={next.length} to="/walkthrough" id="planner-next"><SpoilerToggle /></SectionHead>
        {!missions ? <div className="skeleton h-40" /> : next.length === 0 ? <p className="body soft m-0">Every story mission in the database is ticked.</p> : (
          <div className="grid gap-2 md:grid-cols-2">
            {next.map((e) => <Tick key={e.slug} id={`missions/${e.slug}`} name={e.name} sub={e.subtitle} to={entityPath(e)} source={e.source} masked={e.masked} />)}
          </div>
        )}
      </section>
      <section className="section" data-testid="planner-rows">
        <SectionHead title="What is left" count={comp.rows.length} />
        <div className="grid-auto" style={{ "--min": "19rem" }}>
          {comp.rows.map((r) => <Meter key={r.key} id={`planner-row-${r.key}`} label={`${r.label} · ${(r.total - r.n).toLocaleString()} left`} n={r.n} total={r.total} to={r.to} />)}
        </div>
      </section>
      {near.length > 0 && (
        <section className="section" data-testid="planner-near">
          <SectionHead title="Quick wins on the map" count={near.length} />
          <div className="grid-auto" style={{ "--min": "17rem" }}>{near.map((s) => <Meter key={s.key} id={`planner-set-${s.key}`} label={`${s.label} · ${s.total - s.n} left`} n={s.n} total={s.total} colour={s.colour} to={s.group==="Collectibles"?`/collectibles/tour?set=${encodeURIComponent(s.key)}`:mapLayerHref(s.key)} />)}</div>
        </section>
      )}
    </div>
  );
}

const encode = (obj) => btoa(unescape(encodeURIComponent(JSON.stringify(obj))));
const decode = (code) => {
  try {
    if(typeof code!=="string"||code.length>16000)return null;
    return validProgressCode(JSON.parse(decodeURIComponent(escape(atob(code.trim())))));
  } catch {
    return null;
  }
};

export function ProgressCompare({ route }) {
  usePage(route.title, route.theme);
  const comp = useCompletion();
  const [profile] = useProfile();
  const [theirs, setTheirs] = useStored("vi.friend", "");
  if (!comp) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  const code = encode({ v: 1, n: profile.name || "Player", r: comp.rows.map((r) => [r.key, r.n, r.total]) });
  const friend = theirs ? decode(theirs) : null;
  const copy = async () => {
    try { await navigator.clipboard.writeText(code); toast("Progress code copied"); } catch { toast("Select the code and copy it manually"); }
  };
  const comparable=friend?comparableProgress(comp.rows,friend.r):null;
  return (
    <div className="wrap page-head" data-testid="progress-compare-page">
      <PageHead route={route} />
      <div className="grid gap-[calc(var(--u)*4)] lg:grid-cols-2 mt-[calc(var(--u)*12)]">
        <div className="card p-[calc(var(--u)*6)] gap-4" data-testid="compare-mine">
          <h2 className="d3">Your code</h2>
          <p className="sm soft m-0">It holds your name and one tally per category — nothing else. Send it to a friend however you like.</p>
          <textarea readOnly className="textarea !min-h-[6rem] break-all" value={code} onFocus={(e) => e.target.select()} aria-label="Your progress code" data-testid="compare-my-code" />
          <button type="button" className="btn w-fit" onClick={copy} data-testid="compare-copy-code"><Copy aria-hidden="true" /> Copy code</button>
        </div>
        <div className="card p-[calc(var(--u)*6)] gap-4" data-testid="compare-theirs">
          <h2 className="d3">Their code</h2>
          <p className="sm soft m-0">Paste a friend's code. It stays in this browser.</p>
          <textarea className="textarea !min-h-[6rem] break-all" value={theirs} onChange={(e) => setTheirs(e.target.value)} placeholder="Paste a progress code" aria-label="A friend's progress code" data-testid="compare-their-code" />
          {theirs && !friend && <p className="sm m-0 text-[#f4717c]" role="alert" data-testid="compare-invalid">That does not look like a progress code.</p>}
          {theirs && <button type="button" className="chip w-fit" onClick={() => setTheirs("")} data-testid="compare-clear-code">Clear</button>}
        </div>
      </div>
      {friend && (
        <section className="section" data-testid="compare-result">
          <SectionHead title={`You and ${friend.n}`} />
          <div className="grid-auto mb-[calc(var(--u)*4)]" style={{ "--min": "14rem" }}>
            <Stat id="compare-you" label={profile.name || "You"} value={comparable.own==null?"—":`${comparable.own.toFixed(1)}%`} sub="Matching category totals" />
            <Stat id="compare-them" label={friend.n} value={comparable.theirs==null?"—":`${comparable.theirs.toFixed(1)}%`} sub="Matching category totals" />
          </div>
          <p className="xs mute mb-4">Only categories with matching totals are compared. Matching totals do not guarantee identical catalogue versions.</p>
          <div className="grid gap-[calc(var(--u)*3)]">
            {comp.rows.map((r) => {
              const f = friend.r.find((x) => x[0] === r.key);
              if(!f||f[2]!==r.total)return <div key={r.key} className="card p-[calc(var(--u)*5)]"><span className="font-medium">{r.label}</span><p className="xs mute m-0">Different catalogue totals or missing category; excluded from comparison.</p></div>;
              return (
                <div key={r.key} className="card p-[calc(var(--u)*5)] gap-3" data-testid={`compare-row-${r.key}`}>
                  <div className="flex items-center justify-between gap-3"><span className="font-medium">{r.label}</span><span className="chip">{r.n === f[1] ? "Level" : r.n > f[1] ? "You lead" : `${friend.n} leads`}</span></div>
                  {[[profile.name || "You", r.n, r.total], [friend.n, f[1], f[2]]].map(([who, n, total]) => (
                    <div key={who} className="grid grid-cols-[minmax(0,7em)_1fr_auto] items-center gap-3 xs">
                      <span className="soft truncate">{who}</span>
                      <span className="bar"><span style={{ transform: `scaleX(${total ? n / total : 0})` }} /></span>
                      <span className="tabular-nums">{n} / {total}</span>
                    </div>
                  ))}
                </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}

export function Checklist({ route }) {
  usePage(route.title, route.theme);
  const [prefs] = usePrefs();
  const { done } = useProgress();
  const c = CATS[route.entity];
  const tierSort = useTierSort(route.entity);
  const items = useAll(route.entity, prefs.spoilers);
  const n = (items || []).filter((e) => done[`${route.entity}/${e.slug}`]).length;
  const groups = {};
  tierSort.items(items || []).forEach((e) => { const g = e.facets[c.dock] || c.label; (groups[g] = groups[g] || []).push(e); });
  return (
    <div className="wrap page-head" data-testid="checklist-page">
      <PageHead route={route} />
      {c.partial && <Notice status="unknown" className="mt-[calc(var(--u)*6)] max-w-[70rem]">{c.partial}</Notice>}
      {!items ? <Skeleton /> : (
        <>
          <div className="max-w-[40rem] mt-[calc(var(--u)*8)]"><Meter id="checklist-total" label="Owned" n={n} total={items.length} /></div>
          {isEquipment(route.entity) && <div className="mt-4"><TierSort value={tierSort.sort} onChange={tierSort.setSort} id="checklist-tier-sort" /></div>}
          {Object.entries(groups).map(([g, list]) => (
            <section key={g} className="section" data-testid={`checklist-group-${slugify(g)}`}>
              <SectionHead title={g} count={list.length} />
              <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
                {list.map((e) => <Tick key={e.slug} id={`${route.entity}/${e.slug}`} name={e.name} sub={e.subtitle} to={entityPath(e)} masked={e.masked} />)}
              </div>
            </section>
          ))}
        </>
      )}
    </div>
  );
}

export function Collections({ route, slug }) {
  const { data } = useApi("/collections");
  const { done } = useProgress();
  const [prefs] = usePrefs();
  const group = slug ? data?.items.find((g) => g.slug === slug) : null;
  const tierOrder = useTierSort("vehicles");
  usePage(group ? group.name : slug ? null : route.title, route.theme);
  const list = useAll(group ? "vehicles" : null, prefs.spoilers, group ? `&f=${encodeURIComponent(`class:${group.name}`)}` : "");
  const count = (g) => g.slugs.filter((s) => done[`vehicles/${s}`]).length;
  if (!data) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  if (slug && !group) {
    return (
      <div className="wrap page-head pb-24" data-testid="collection-not-found">
        <Empty title="Collection not found" action={<Link to={route.path} className="btn mt-2" data-testid="collection-back-link">All vehicle collections</Link>}>There is no vehicle class with this address.</Empty>
      </div>
    );
  }
  if (group) {
    return (
      <div className="wrap page-head" data-testid="collection-page">
        <PageHead route={route} title={group.name} tail={group.name} lead={`${group.slugs.length} vehicles in this ${group.standout === group.slugs.length ? "standout set" : "class"}. Tick the ones you have owned.`} />
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*7)]">
          <Link to={`/garage/vehicles?f=${encodeURIComponent(`class:${group.name}`)}`} className="btn btn--ghost btn--sm" data-testid="collection-catalog-link">Browse with stats</Link>
          <SpoilerToggle />
          <TierSort value={tierOrder.sort} onChange={tierOrder.setSort} id="collection-tier-sort" />
        </div>
        <div className="max-w-[40rem] mt-[calc(var(--u)*8)]"><Meter id="collection-total" label="Collected" n={count(group)} total={group.slugs.length} /></div>
        <div className="grid gap-2 md:grid-cols-2 mt-[calc(var(--u)*8)]" data-testid="collection-list">
          {!list && <div className="skeleton h-40" />}
          {list && tierOrder.items(list).map((e) => <Tick key={e.slug} id={`vehicles/${e.slug}`} name={e.name} sub={[e.subtitle, e.facets.type].filter(Boolean).join(" · ")} to={entityPath(e)} source={e.source} masked={e.masked} />)}
        </div>
      </div>
    );
  }
  const total = data.items.reduce((a, g) => a + g.slugs.length, 0);
  const got = data.items.reduce((a, g) => a + count(g), 0);
  return (
    <div className="wrap page-head" data-testid="collections-page">
      <PageHead route={route} count={data.items.length} />
      <div className="max-w-[40rem] mt-[calc(var(--u)*8)]"><Meter id="collections-total" label="Vehicles collected" n={got} total={total} /></div>
      <div className="grid-auto mt-[calc(var(--u)*8)]" style={{ "--min": "17rem" }} data-testid="collections-grid">
        {data.items.map((g) => (
          <Meter key={g.slug} id={`collection-${g.slug}`} label={g.name} n={count(g)} total={g.slugs.length} to={`${route.path}/${g.slug}`} />
        ))}
      </div>
      <ReferenceLink className="credit inline-block mt-[calc(var(--u)*8)]" href="https://gtatown.com/garage/vehicles" target="_blank" rel="noopener noreferrer">Data: GTA Town</ReferenceLink>
    </div>
  );
}

export function Tour({ route }) {
  usePage(route.title, route.theme);
  const { data } = useApi("/map/pins");
  const { data: geo } = useApi("/map/geometry");
  const { done, toggle } = useProgress();
  const [params, setParams] = useSearchParams();
  const [shown, setShown] = useState(30);
  const sets = useMemo(() => (data ? data.kinds.map((k, i) => ({ ...k, i })).filter((k) => k.group === "Collectibles") : []), [data]);
  const set = sets.find((k) => k.key === params.get("set")) || sets[0];
  const from = geo?.districts.find((d) => d.name === params.get("from")) || geo?.districts[0];
  const patch = (key, value) => { setShown(30); setParams((prev) => { const n = new URLSearchParams(prev); n.set(key, value); return n; }, { replace: true }); };

  const order = useMemo(() => {
    if (!set || !from) return null;
    const pool = data.pins.filter((p) => p[1] === set.i && !isDone(done,foundKey(set.key, p[0])));
    return planPins([from.x,from.y],pool);
  }, [data, set, from, done]);
  const line = useMemo(() => (order && from ? [[from.x, from.y], ...order.map((p) => [p[2], p[3]])] : null), [order, from]);
  const points = useMemo(() => (order && from ? [...order.map((p) => ({ x: p[2], y: p[3], r: 2.2, colour: set.colour })), { x: from.x, y: from.y, r: 5, colour: "#fff9cb", ring: true }] : null), [order, from, set]);

  if (!data || !geo || !set || !from) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  return (
    <div className="wrap page-head" data-testid="tour-page">
      <PageHead route={route} />
      <div className="flex flex-wrap items-end gap-4 mt-[calc(var(--u)*10)]">
        <ChoicePicker showLabel label="Collectible set" value={set.key} onChange={(v) => patch("set", v)}
          options={sets.map((k) => [k.key, `${k.name} (${k.count})`])} testId="tour-set-select" />
        <ChoicePicker showLabel label="Start from" value={from.name} onChange={(v) => patch("from", v)}
          options={geo.districts.map((d) => [d.name, d.name])} testId="tour-from-select" />
        <Link to={mapLayerHref(set.key)} className="btn btn--ghost" data-testid="tour-map-link"><MapPin aria-hidden="true" /> Open this layer on the map</Link>
      </div>
      <div className="grid gap-[calc(var(--u)*8)] lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] mt-[calc(var(--u)*8)] items-start">
        <div className="lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)]">
          <MiniMap points={points} line={line} label={`Route through ${order.length} ${set.name}`} />
          <p className="xs mute mt-3 mb-0">The route combines nearest uncollected points with bounded route optimisation. It uses straight-line map distances, not roads or travel times. <ReferenceLink className="credit" href={geo.credit_url} target="_blank" rel="noopener noreferrer">Open GTA 6 Map · CC BY 4.0</ReferenceLink></p>
        </div>
        <div data-testid="tour-stops">
          <Meter id="tour-progress" label={`${set.name} found`} n={set.count - order.length} total={set.count} colour={set.colour} />
          {order.length === 0 ? <p className="lead mt-[calc(var(--u)*6)]" data-testid="tour-complete">Set complete. Every pin in this set is marked as found.</p> : (
            <ol className="list-none m-0 p-0 grid gap-2 mt-[calc(var(--u)*4)]">
              {order.slice(0, shown).map((p, i) => (
                <li key={p[0]}>
                  <Row id={`tour-stop-${p[0]}`} name={p[4]} sub={`Stop ${i + 1}`} to={`/map?pin=${encodeURIComponent(p[0])}`} lead={<span className="count flex-none">{i + 1}</span>}>
                    <button type="button" className="chip flex-none" onClick={() => toggle(foundKey(set.key, p[0]))} data-testid={`tour-found-${p[0]}`}><Check aria-hidden="true" /> Found</button>
                  </Row>
                </li>
              ))}
            </ol>
          )}
          {shown < order.length && <button type="button" className="btn btn--ghost mt-[calc(var(--u)*5)]" onClick={() => setShown((n) => n + 60)} data-testid="tour-show-more">Show more stops ({order.length - shown} left)</button>}
        </div>
      </div>
    </div>
  );
}
