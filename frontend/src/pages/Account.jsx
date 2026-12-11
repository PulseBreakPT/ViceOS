import { DENSITY_OPTIONS } from "@/lib/adaptiveDensity.mjs";
import { ChoicePicker } from "@/components/ChoicePicker";
import { useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Download, Plus, Trash2, Upload, X } from "lucide-react";
import { toast } from "sonner";
import { useApi } from "@/lib/api";
import { cat, entityPath } from "@/lib/categories";
import { useCompletion } from "@/lib/progress";
import { siblings, tid } from "@/lib/routes";
import { best, eraseData, exportData, importData, useCollections, useFavorites, useHistory, usePrefs, useProfile, useScores, useStored } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Empty, Img, PlatformToggle, SectionHead, Status } from "@/components/kit";
import { Meter, PageHead, RouteCard, Row, Seg, Stat } from "@/components/Page";
import { GAMES } from "@/pages/Play";

const EMPTY = {};
const when = (at) => new Date(at).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" });
const LocalNote = ({ children }) => <p className="sm soft max-w-[64ch] mt-[calc(var(--u)*6)] mb-0" data-testid="local-note">{children}</p>;

export function AccountHome({ route }) {
  usePage(route.title, route.theme);
  const [profile] = useProfile();
  const { favs } = useFavorites();
  const { items } = useHistory();
  const { scores } = useScores();
  const comp = useCompletion();
  const { data: leads } = useApi("/catalog/characters?limit=2");
  const faces = (leads?.items || []).filter((e) => profile.lead === "both" || e.slug.startsWith(profile.lead));
  const rounds = Object.values(scores).reduce((a, l) => a + l.length, 0);
  const pages = siblings(route).filter((r) => r.path !== route.path);
  return (
    <div className="wrap page-head" data-testid="account-page">
      <div className="flex flex-wrap items-end justify-between gap-[calc(var(--u)*8)]">
        <PageHead route={route} title={profile.name ? `Hi, ${profile.name}` : undefined} />
        {faces.length > 0 && (
          <div className="flex -space-x-4" data-testid="account-faces">
            {faces.map((e) => (
              <Link key={e.slug} to={entityPath(e)} className="block w-24 h-24 rounded-full overflow-hidden ring-4 ring-[var(--t-800)]" aria-label={e.name} data-testid={`account-face-${e.slug}`}>
                <Img src={e.image} w={240} alt="" className="w-full h-full object-cover object-top" />
              </Link>
            ))}
          </div>
        )}
      </div>
      <LocalNote>There are no accounts. Everything on these pages is kept in this browser and never uploaded. Use Settings to download a backup.</LocalNote>
      <div className="grid-auto mt-[calc(var(--u)*10)]" style={{ "--min": "14rem" }} data-testid="account-stats">
        <Stat id="account-favorites" label="Favorites" value={Object.keys(favs).length} to="/favorites" sub="Saved entries" />
        <Stat id="account-progress" label="Completion" value={comp ? `${comp.pct.toFixed(1)}%` : "—"} to="/progress" sub={comp ? `${comp.got.toLocaleString()} of ${comp.total.toLocaleString()} tracked` : "Loading"} />
        <Stat id="account-rounds" label="Rounds played" value={rounds} to="/play/leaderboards" sub="Across every game" />
        <Stat id="account-history" label="Pages viewed" value={items.length} to="/account/history" sub="The most recent 60 are kept" />
      </div>
      <section className="section" data-testid="account-pages">
        <SectionHead title="Your pages" count={pages.length} />
        <div className="grid-auto" style={{ "--min": "15rem" }}>{pages.map((r) => <RouteCard key={r.path} route={r} small />)}</div>
      </section>
      <section className="section" data-testid="account-recent">
        <SectionHead title="Recently viewed" count={Math.min(items.length, 6)} to="/account/history" id="account-recent" />
        {items.length === 0 ? <p className="body soft m-0">Pages you open will show up here.</p> : (
          <div className="grid gap-2 md:grid-cols-2 max-w-[72rem]">
            {items.slice(0, 6).map((v) => <Row key={v.path} id={`account-recent-${tid(v.path)}`} name={v.title} sub={v.path} to={v.path} />)}
          </div>
        )}
      </section>
    </div>
  );
}

export function Profile({ route }) {
  usePage(route.title, route.theme);
  const [profile, setProfile] = useProfile();
  return (
    <div className="wrap page-head" data-testid="profile-page">
      <PageHead route={route} />
      <div className="grid gap-[calc(var(--u)*4)] lg:grid-cols-2 mt-[calc(var(--u)*12)] max-w-[80rem]">
        <div className="card p-[calc(var(--u)*6)] gap-4" data-testid="profile-name">
          <label><span className="label">Display name</span>
            <input className="input" value={profile.name} maxLength={24} onChange={(e) => setProfile({ name: e.target.value })} placeholder="Player" data-testid="profile-name-input" />
          </label>
          <p className="sm soft m-0">Shown on your dashboard and inside the progress codes you share with friends.</p>
        </div>
        <div className="card p-[calc(var(--u)*6)] gap-4" data-testid="profile-lead">
          <span className="label !mb-0">Favourite protagonist</span>
          <Seg id="profile-lead" label="Favourite protagonist" value={profile.lead} options={[["jason", "Jason"], ["lucia", "Lucia"], ["both", "Both"]]} onChange={(lead) => setProfile({ lead })} />
          <p className="sm soft m-0">Sets the portrait shown on your dashboard.</p>
        </div>
        <div className="card p-[calc(var(--u)*6)] gap-4" data-testid="profile-platform">
          <span className="label !mb-0">Controller glyphs</span>
          <PlatformToggle />
          <p className="sm soft m-0">Cheat codes are drawn with the buttons of the console you pick.</p>
        </div>
        <div className="card p-[calc(var(--u)*6)] gap-4">
          <span className="label !mb-0">Share your progress</span>
          <p className="sm soft m-0">Your name travels with your progress code, and nowhere else.</p>
          <Link to="/progress/compare" className="btn btn--ghost btn--sm w-fit" data-testid="profile-compare-link">Open Progress Comparison</Link>
        </div>
      </div>
      <LocalNote>Saved automatically in this browser. Nothing is sent to a server.</LocalNote>
    </div>
  );
}

export function History({ route }) {
  usePage(route.title, route.theme);
  const { items, clear } = useHistory();
  return (
    <div className="wrap page-head" data-testid="history-page">
      <PageHead route={route} count={items.length || undefined} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
        <button type="button" className="btn btn--ghost btn--sm" disabled={!items.length} onClick={clear} data-testid="history-clear"><Trash2 aria-hidden="true" /> Clear history</button>
        <span className="xs mute">Kept on this device. The most recent 60 pages are remembered.</span>
      </div>
      {items.length === 0 ? (
        <div className="mt-[calc(var(--u)*8)] max-w-[60rem]"><Empty title="No history yet" action={<Link to="/explore" className="btn mt-2" data-testid="history-explore-link">Start exploring</Link>}>Pages you open will be listed here.</Empty></div>
      ) : (
        <div className="grid gap-2 mt-[calc(var(--u)*8)] max-w-[72rem]" data-testid="history-list">
          {items.map((v) => <Row key={v.path} id={`history-${tid(v.path)}`} name={v.title} sub={v.path} to={v.path}><span className="xs mute flex-none tabular-nums">{when(v.at)}</span></Row>)}
        </div>
      )}
    </div>
  );
}

const Toggle = ({ id, label, text, on, onChange }) => (
  <div className="card !flex-row flex-wrap items-center gap-[calc(var(--u)*5)] p-[calc(var(--u)*5)]" data-testid={`setting-${id}`}>
    <div className="flex-1 min-w-[14rem]"><h2 className="h3 !text-white">{label}</h2><p className="sm soft m-0 mt-1">{text}</p></div>
    <button type="button" role="switch" aria-checked={on} aria-pressed={on} className="btn btn--ghost btn--sm min-w-[5rem]" onClick={() => onChange(!on)} data-testid={`setting-${id}-toggle`}>{on ? "On" : "Off"}</button>
  </div>
);

export function Settings({ route }) {
  usePage(route.title, route.theme);
  const [prefs, setPrefs] = usePrefs();
  const file = useRef(null);
  const [confirm, setConfirm] = useState(false);
  const download = () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify(exportData(), null, 1)], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "gta-vi-companion-backup.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast("Backup downloaded");
  };
  const onFile = async (e) => {
    const f = e.target.files[0];
    e.target.value = "";
    if (!f) return;
    try {
      const obj = JSON.parse(await f.text());
      if (!obj || typeof obj !== "object" || Array.isArray(obj) || !Object.keys(obj).some((k) => k.startsWith("vi."))) throw new Error("not a backup");
      importData(obj);
      toast("Backup restored");
      setTimeout(() => window.location.reload(), 700);
    } catch {
      toast("That file is not a companion backup");
    }
  };
  const erase = () => {
    eraseData();
    window.location.reload();
  };
  return (
    <div className="wrap page-head" data-testid="settings-page">
      <PageHead route={route} />
      <section className="section" data-testid="settings-preferences">
        <SectionHead title="Preferences" />
        <div className="grid gap-[calc(var(--u)*3)] max-w-[72rem]">
          <Toggle id="spoilers" label="Show spoilers" text="Reveals mission names, trophy descriptions and anything else a source flags as a spoiler." on={prefs.spoilers} onChange={(v) => setPrefs({ spoilers: v })} />
          <div className="card !flex-row flex-wrap items-center gap-3 p-4" data-testid="setting-density">
            <div className="flex-1 min-w-0"><h2 className="h3 !text-white">Page density</h2><p className="sm soft m-0 mt-1">Adaptive shows more information per screen. Comfortable restores spacious layouts.</p></div>
            <ChoicePicker label="Page density" value={prefs.density==="comfortable"?"comfortable":"adaptive"} options={DENSITY_OPTIONS} onChange={density=>setPrefs({density})} testId="density-select" />
          </div>
          <Toggle id="motion" label="Motion" text="Entrance animations and smooth map movement. Your system's reduced-motion setting is always respected." on={prefs.motion} onChange={(v) => setPrefs({ motion: v })} />
          <div className="card !flex-row flex-wrap items-center gap-[calc(var(--u)*5)] p-[calc(var(--u)*5)]" data-testid="setting-platform">
            <div className="flex-1 min-w-[14rem]"><h2 className="h3 !text-white">Controller glyphs</h2><p className="sm soft m-0 mt-1">Which console's buttons are used to draw cheat codes.</p></div>
            <PlatformToggle />
          </div>
        </div>
      </section>
      <section className="section" data-testid="settings-data">
        <SectionHead title="Your data" />
        <div className="grid gap-[calc(var(--u)*3)] max-w-[72rem]">
          <div className="card p-[calc(var(--u)*5)] gap-3">
            <h2 className="h3 !text-white">Back up and restore</h2>
            <p className="sm soft m-0">Favorites, progress, scores, collections, history and preferences live in this browser only. Download them as a file to move to another device.</p>
            <div className="flex flex-wrap gap-3">
              <button type="button" className="btn btn--sm" onClick={download} data-testid="settings-export"><Download aria-hidden="true" /> Download backup</button>
              <button type="button" className="btn btn--ghost btn--sm" onClick={() => file.current.click()} data-testid="settings-import"><Upload aria-hidden="true" /> Restore from file</button>
              <input ref={file} type="file" accept="application/json,.json" className="sr-only" onChange={onFile} aria-label="Backup file" data-testid="settings-import-input" />
            </div>
          </div>
          <div className="card p-[calc(var(--u)*5)] gap-3">
            <h2 className="h3 !text-white">Erase everything</h2>
            <p className="sm soft m-0">Removes every favorite, tick, score, list and preference from this browser. This cannot be undone.</p>
            {confirm ? (
              <span className="flex flex-wrap gap-2">
                <button type="button" className="chip chip--on" onClick={erase} data-testid="settings-erase-confirm">Yes, erase my data</button>
                <button type="button" className="chip" onClick={() => setConfirm(false)} data-testid="settings-erase-cancel">Keep it</button>
              </span>
            ) : <button type="button" className="btn btn--ghost btn--sm w-fit" onClick={() => setConfirm(true)} data-testid="settings-erase"><Trash2 aria-hidden="true" /> Erase local data</button>}
          </div>
        </div>
      </section>
    </div>
  );
}

export function Notifications({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  const { data: meta } = useApi("/meta");
  const [seen, setSeen] = useStored("vi.seen", 0);
  const items = useMemo(() => {
    if (!off || !meta) return null;
    const sync = meta.synced_at || meta.seeded_at;
    const total = Object.values(meta.counts).reduce((a, b) => a + b, 0);
    return [
      ...off.news.map((n) => ({ id: `news-${n.slug}`, at: Date.parse(`${n.date}T12:00:00Z`), kind: "Official news", title: n.title, to: `/news/${n.slug}`, status: "official" })),
      ...(sync ? [{ id: "sync", at: Date.parse(sync), kind: "Database", title: `Database synced: ${total.toLocaleString()} entries and ${meta.pins.toLocaleString()} map pins`, to: "/methodology", status: "community" }] : []),
    ].sort((a, b) => b.at - a.at);
  }, [off, meta]);
  const fresh = (items || []).filter((x) => x.at > seen).length;
  return (
    <div className="wrap page-head" data-testid="notifications-page">
      <PageHead route={route} count={items ? fresh : undefined} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
        <button type="button" className="btn btn--ghost btn--sm" disabled={!fresh} onClick={() => setSeen(Date.now())} data-testid="notifications-mark-read">Mark all as read</button>
        <span className="xs mute">The companion cannot send push notifications or email. This page lists what changed since you last marked it as read.</span>
      </div>
      {!items ? <div className="skeleton h-64 mt-[calc(var(--u)*8)]" /> : (
        <div className="grid gap-2 mt-[calc(var(--u)*8)] max-w-[72rem]" data-testid="notifications-list">
          {items.map((x) => (
            <Row key={x.id} id={`notification-${x.id}`} name={x.title} sub={`${x.kind} · ${new Date(x.at).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}`} to={x.to}
              lead={<i className="dot" style={{ background: x.at > seen ? "var(--accent-1)" : "var(--t-550)" }} aria-label={x.at > seen ? "New" : "Read"} />}>
              {x.at > seen && <span className="chip chip--on flex-none">New</span>}
              <Status value={x.status} />
            </Row>
          ))}
        </div>
      )}
    </div>
  );
}

export function Saved({ route }) {
  usePage(route.title, route.theme);
  const { lists, create, remove, addItem, removeItem } = useCollections();
  const { favs } = useFavorites();
  const [name, setName] = useState("");
  const all = Object.entries(favs).sort((a, b) => b[1].at - a[1].at);
  const submit = (e) => {
    e.preventDefault();
    const n = name.trim();
    if (!n) return;
    create(n);
    setName("");
    toast(`Created “${n}”`);
  };
  return (
    <div className="wrap page-head" data-testid="saved-page">
      <PageHead route={route} count={lists.length || undefined} />
      <form className="flex flex-wrap items-end gap-3 mt-[calc(var(--u)*10)]" onSubmit={submit} data-testid="collection-form">
        <label className="flex-1 min-w-[14rem] max-w-[28rem]"><span className="label">New collection</span>
          <input className="input" value={name} maxLength={40} onChange={(e) => setName(e.target.value)} placeholder="Dream garage, Loadout, To visit…" data-testid="collection-name-input" />
        </label>
        <button type="submit" className="btn" disabled={!name.trim()} data-testid="collection-create"><Plus aria-hidden="true" /> Create</button>
      </form>
      {all.length === 0 && <LocalNote>Collections are built from your favorites. Tap the heart on any entry first, then sort it into a list here.</LocalNote>}
      {lists.length === 0 ? (
        <div className="mt-[calc(var(--u)*8)] max-w-[60rem]"><Empty title="No collections yet" action={<Link to="/favorites" className="btn btn--ghost mt-2" data-testid="saved-favorites-link">Open favorites</Link>}>Name a collection above to start sorting your favorites.</Empty></div>
      ) : (
        <div className="grid gap-[calc(var(--u)*4)] lg:grid-cols-2 mt-[calc(var(--u)*8)]" data-testid="collection-list">
          {lists.map((c) => {
            const free = all.filter(([key]) => !c.items.some((x) => x.key === key));
            return (
              <section key={c.id} className="card p-[calc(var(--u)*6)] gap-4" data-testid={`collection-${c.id}`}>
                <div className="flex items-start justify-between gap-3">
                  <h2 className="d3 break-words">{c.name} <span className="count align-middle">{c.items.length}</span></h2>
                  <button type="button" className="icon-btn icon-btn--sm" onClick={() => remove(c.id)} aria-label={`Delete the collection ${c.name}`} data-testid={`collection-delete-${c.id}`}><Trash2 /></button>
                </div>
                {c.items.length === 0 ? <p className="sm soft m-0">Empty. Add a favorite below.</p> : (
                  <div className="grid gap-2">
                    {c.items.map((x) => (
                      <Row key={x.key} id={`collection-item-${c.id}-${x.slug}`} name={x.name} sub={cat(x.category).one} to={entityPath(x)}>
                        <button type="button" className="icon-btn icon-btn--sm" onClick={() => removeItem(c.id, x.key)} aria-label={`Remove ${x.name} from ${c.name}`} data-testid={`collection-remove-${c.id}-${x.slug}`}><X /></button>
                      </Row>
                    ))}
                  </div>
                )}
                <ChoicePicker label={`Add a favorite to ${c.name}`} value="" disabled={!free.length}
                  testId={`collection-add-${c.id}`}
                  placeholder={free.length ? "Add a favorite…" : all.length ? "Every favorite is in this list" : "No favorites saved yet"}
                  options={free.map(([key, f]) => [key, `${f.name} · ${cat(f.category).one}`])}
                  onChange={(key) => { const f = favs[key]; if (f) addItem(c.id, { key, category: f.category, slug: f.slug, name: f.name }); }} />
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function Stats({ route }) {
  usePage(route.title, route.theme);
  const { favs } = useFavorites();
  const { scores } = useScores();
  const { items } = useHistory();
  const { lists } = useCollections();
  const [topics] = useStored("vi.topics", EMPTY);
  const comp = useCompletion();
  const byCat = {};
  Object.values(favs).forEach((f) => { byCat[f.category] = (byCat[f.category] || 0) + 1; });
  const games = GAMES.map(([id, label, to]) => {
    const l = scores[id] || [];
    return { id, label, to, n: l.length, best: best(l), avg: l.length ? l.reduce((a, h) => a + h.score / h.total, 0) / l.length : 0 };
  });
  const rounds = games.reduce((a, g) => a + g.n, 0);
  return (
    <div className="wrap page-head" data-testid="stats-page">
      <PageHead route={route} />
      <div className="grid-auto mt-[calc(var(--u)*10)]" style={{ "--min": "14rem" }} data-testid="stats-summary">
        <Stat id="stats-completion" label="Completion" value={comp ? `${comp.pct.toFixed(1)}%` : "—"} to="/progress" />
        <Stat id="stats-favorites" label="Favorites" value={Object.keys(favs).length} to="/favorites" />
        <Stat id="stats-rounds" label="Rounds played" value={rounds} to="/play/leaderboards" />
        <Stat id="stats-collections" label="Collections" value={lists.length} to="/account/collections" />
        <Stat id="stats-history" label="Pages in history" value={items.length} to="/account/history" />
      </div>
      <section className="section" data-testid="stats-progress">
        <SectionHead title="Progress by category" count={comp?.rows.length} to="/progress" id="stats-progress" />
        {!comp ? <div className="skeleton h-40" /> : <div className="grid-auto" style={{ "--min": "19rem" }}>{comp.rows.map((r) => <Meter key={r.key} id={`stats-row-${r.key}`} label={r.label} n={r.n} total={r.total} to={r.to} />)}</div>}
      </section>
      <section className="section" data-testid="stats-games">
        <SectionHead title="Games" count={games.length} to="/play" id="stats-games" />
        <div className="grid gap-2 max-w-[72rem]">
          {games.map((g) => (
            <Row key={g.id} id={`stats-game-${g.id}`} name={g.label} sub={g.n ? `${g.n} ${g.n === 1 ? "round" : "rounds"} · average ${Math.round(g.avg * 100)}%` : "Not played yet"} to={g.to}>
              <span className="font-semibold tabular-nums flex-none" data-testid={`stats-game-best-${g.id}`}>{g.n ? `Best ${Math.round(g.best * 100)}%` : "—"}</span>
            </Row>
          ))}
        </div>
      </section>
      {Object.keys(topics).length > 0 && (
        <section className="section" data-testid="stats-topics">
          <SectionHead title="Quiz accuracy by topic" count={Object.keys(topics).length} to="/play/quiz" id="stats-topics" />
          <div className="grid-auto" style={{ "--min": "17rem" }}>{Object.entries(topics).map(([k, t]) => <Meter key={k} id={`stats-topic-${k.toLowerCase()}`} label={k} n={t.ok} total={t.n} />)}</div>
        </section>
      )}
      <section className="section" data-testid="stats-favorites-by-category">
        <SectionHead title="Favorites by category" count={Object.keys(byCat).length} to="/favorites" id="stats-favs" />
        {Object.keys(byCat).length === 0 ? <p className="body soft m-0">Nothing saved yet. Tap the heart on any entry to keep it.</p> : (
          <dl className="grid gap-2 m-0 max-w-[48rem]">
            {Object.entries(byCat).sort((a, b) => b[1] - a[1]).map(([k, n]) => <div key={k} className="field sm"><dt>{cat(k).label}</dt><dd className="tabular-nums">{n}</dd></div>)}
          </dl>
        )}
      </section>
      <LocalNote>These numbers are computed in your browser from data stored on this device.</LocalNote>
    </div>
  );
}
