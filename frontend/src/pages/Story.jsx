import { ReferenceLink } from "@/components/PublisherSources";
import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ArrowRight, ArrowUpRight, ChevronDown, Search } from "lucide-react";
import { useAll, useApi } from "@/lib/api";
import { entityPath, slugify } from "@/lib/categories";
import { routeAt } from "@/lib/routes";
import { usePrefs, useProgress } from "@/lib/store";
import { usePage } from "@/lib/page";
import { EntityCard } from "@/components/EntityCard";
import { Credit, Empty, Img, Notice, Reveal, SectionHead, Status } from "@/components/kit";
import { Meter, PageHead, Row, Stat, Tick } from "@/components/Page";
import { SpoilerToggle } from "@/pages/Progress";
import { StoryDecisionPanel } from "@/components/StoryDecisionPanel";

const Skeleton = () => <div className="skeleton h-[40vh] mt-[calc(var(--u)*10)]" />;
const isChapter = (name) => name.startsWith("Chapter");
const chaptersOf = (meta) => Object.keys(meta?.facets?.missions?.chapter || {}).filter(isChapter).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
const split = (name) => { const [n, ...rest] = name.split(": "); return [n, rest.join(": ")]; };
const SOURCES = { "GTA Town": "https://gtatown.com/creators/data", "Rockstar Games": "https://www.rockstargames.com/VI", "Open GTA 6 Map": "https://github.com/fbritoferreira/gta6" };

// Five chapters, one day: each poster's sun sits lower than the one before.
const ChapterPoster = ({ i, of, n, title, to, label, linkId, children, ...rest }) => (
  <article className="chapter" style={{ "--hour": of > 1 ? i / (of - 1) : 0 }} {...rest}>
    <span className="chapter__numeral" aria-hidden="true">{i + 1}</span>
    <div className="chapter__copy">
      <p className="chapter__n">{n}</p>
      <h3 className="chapter__title">{to ? <Link to={to} aria-label={label} data-testid={linkId}>{title}</Link> : title}</h3>
      {children}
    </div>
  </article>
);

export function Story({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  const { data: meta } = useApi("/meta");
  const { data: leads } = useApi("/catalog/characters?limit=2");
  if (!off || !meta) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  const types = meta.facets?.missions?.type || {};
  const chapters = chaptersOf(meta);
  return (
    <div data-testid="story-page">
      <div className="wrap page-head">
        <PageHead route={route} />
        <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*8)]">
          <Link to="/walkthrough" className="btn" data-testid="story-walkthrough-link">Open the walkthrough <ArrowRight className="nudge" aria-hidden="true" /></Link>
          <Link to="/more/characters" className="btn btn--ghost" data-testid="story-characters-link">Meet the characters</Link>
        </div>
        <Reveal className="card justify-end min-h-[60vh] mt-[calc(var(--u)*12)]" data-testid="story-synopsis">
          <Img src={off.home.synopsis_bg} w={1920} alt="" className="absolute inset-0 w-full h-full object-cover" />
          <div className="absolute inset-0 media-veil" />
          <div className="relative p-[calc(var(--u)*7)] lg:p-[calc(var(--u)*14)] max-w-[64rem]">
            <Status value="official" />
            <h2 className="d2 mt-3">{off.home.synopsis_title}</h2>
            <p className="h3 !text-white mt-[calc(var(--u)*5)]">{off.home.synopsis}</p>
            <ReferenceLink className="credit inline-block mt-[calc(var(--u)*5)]" href="https://www.rockstargames.com/VI" target="_blank" rel="noopener noreferrer">Official synopsis and artwork © Rockstar Games</ReferenceLink>
          </div>
        </Reveal>
      </div>
      {leads && (
        <section className="section wrap" data-testid="story-protagonists">
          <SectionHead title="Two protagonists" count={leads.items.length} to="/more/characters" id="story-protagonists" />
          <div className="grid gap-[calc(var(--u)*4)] sm:grid-cols-2 max-w-[60rem]">{leads.items.map((e) => <EntityCard key={e.slug} e={e} />)}</div>
        </section>
      )}
      <section className="section wrap" data-testid="story-chapters">
        <SectionHead title="Chapters" count={chapters.length} to="/story/chapters" id="story-chapters" />
        <div className="chapters">
          {chapters.map((name, i) => {
            const [n, title] = split(name);
            return <ChapterPoster key={name} i={i} of={chapters.length} n={n} title={title} to={`/walkthrough?chapter=${i + 1}`} linkId={`story-chapter-${i + 1}-link`} data-testid={`story-chapter-${i + 1}`}><p className="chapter__facts">{meta.facets.missions.chapter[name]} entries</p></ChapterPoster>;
          })}
        </div>
        <ReferenceLink className="credit inline-block mt-[calc(var(--u)*4)]" href="https://gtatown.com/track/missions" target="_blank" rel="noopener noreferrer">Data: GTA Town</ReferenceLink>
      </section>
      <section className="section wrap" data-testid="story-numbers">
        <SectionHead title="By the numbers" />
        <div className="stat-row">
          <Stat id="story-missions" label="Story missions" value={types["Story mission"] || 0} to="/track/missions?f=type%3AStory%20mission" />
          <Stat id="story-tasks" label="Story tasks" value={types["Story task"] || 0} to="/track/missions?f=type%3AStory%20task" />
          <Stat id="story-side" label="Side missions" value={types["Side mission"] || 0} to="/track/side-missions" />
          <Stat id="story-gangs" label="Gangs with mapped operations" value={meta.counts.gangs || 0} to="/gangs" />
        </div>
      </section>
    </div>
  );
}

export function Walkthrough({ route }) {
  usePage(route.title, route.theme);
  const [prefs] = usePrefs();
  const { done } = useProgress();
  const { data: meta } = useApi("/meta");
  const missions = useAll("missions", prefs.spoilers);
  const [params, setParams] = useSearchParams();
  const chapters = chaptersOf(meta);
  const rawChapter=Number(params.get("chapter"));
  const at = Math.min(Math.max(1, Number.isFinite(rawChapter)?Math.floor(rawChapter):1), Math.max(1, chapters.length));
  const active = chapters[at - 1];
  const inChapter = (missions || []).filter((e) => e.facets.chapter === active);
  const main = inChapter.filter((e) => e.facets.type !== "Side mission");
  const side = inChapter.filter((e) => e.facets.type === "Side mission");
  const n = main.filter((e) => done[`missions/${e.slug}`]).length;
  const row = (e) => (
    <Tick key={e.slug} id={`missions/${e.slug}`} name={e.name} sub={[e.facets.type, e.facets.protagonist !== "Unknown" ? `Played as ${e.facets.protagonist}` : null].filter(Boolean).join(" · ")}
      to={entityPath(e)} source={e.source} masked={e.masked} lead={e.order < 999 ? <span className="count flex-none">{e.order}</span> : null} />
  );
  return (
    <>
      <div className="wrap page-head pb-[calc(var(--u)*30)]" data-testid="walkthrough-page">
        <PageHead route={route} />
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]"><SpoilerToggle /><Link to="/story/chapters" className="btn btn--ghost btn--sm" data-testid="walkthrough-chapters-link">All chapters</Link></div>
        {!missions || !active ? <Skeleton /> : (
          <>
            <section className="section" data-testid="walkthrough-chapter">
              <div className="chapter chapter--stage" style={{ "--hour": chapters.length > 1 ? (at - 1) / (chapters.length - 1) : 0 }}>
                <span className="chapter__numeral" aria-hidden="true">{at}</span>
                <div className="chapter__copy">
                  <p className="chapter__n">{split(active)[0]}</p>
                  <h2 className="chapter__title" data-testid="walkthrough-chapter-title">{split(active)[1]}</h2>
                  <Meter id="walkthrough-progress" label="Story missions and tasks done" n={n} total={main.length} />
                </div>
              </div>
              <StoryDecisionPanel key={at} chapter={at} spoilers={prefs.spoilers} />
              <div className="route-list mt-[calc(var(--u)*6)]" data-testid="walkthrough-list">{main.map(row)}</div>
            </section>
            {side.length > 0 && (
              <section className="section" data-testid="walkthrough-side">
                <SectionHead title="Side missions in this chapter" count={side.length} to="/track/side-missions" id="walkthrough-side" />
                <div className="route-list">{side.map(row)}</div>
              </section>
            )}
          </>
        )}
      </div>
      {chapters.length > 1 && (
        <nav className="dock no-scrollbar" aria-label="Chapters" data-testid="walkthrough-dock">
          {chapters.map((name, i) => <button key={name} type="button" aria-pressed={at === i + 1} onClick={() => { setParams({ chapter: String(i + 1) }, { replace: true }); window.scrollTo({ top: 0, behavior: "smooth" }); }} data-testid={`walkthrough-chapter-${i + 1}`}>{split(name)[0]}</button>)}
        </nav>
      )}
    </>
  );
}

export function Chapters({ route }) {
  usePage(route.title, route.theme);
  const [prefs] = usePrefs();
  const { done } = useProgress();
  const { data: meta } = useApi("/meta");
  const missions = useAll("missions", prefs.spoilers);
  const chapters = chaptersOf(meta);
  return (
    <div className="wrap page-head" data-testid="chapters-page">
      <PageHead route={route} count={chapters.length || undefined} />
      {!missions ? <Skeleton /> : (
        <div className="chapters mt-[calc(var(--u)*12)]" data-testid="chapters-grid">
          {chapters.map((name, i) => {
            const list = missions.filter((e) => e.facets.chapter === name);
            const main = list.filter((e) => e.facets.type !== "Side mission");
            const [n, title] = split(name);
            const got = main.filter((e) => done[`missions/${e.slug}`]).length;
            return (
              <ChapterPoster key={name} i={i} of={chapters.length} n={n} title={title} to={`/walkthrough?chapter=${i + 1}`} label={`Open ${n}: ${title} in the walkthrough`} linkId={`chapter-link-${i + 1}`} data-testid={`chapter-card-${i + 1}`}>
                <p className="chapter__facts">
                  <span>{list.filter((e) => e.facets.type === "Story mission").length} missions</span>
                  <span>{list.filter((e) => e.facets.type === "Story task").length} tasks</span>
                  {list.length - main.length > 0 && <span>{list.length - main.length} side missions</span>}
                </p>
                <div className="grid gap-2"><span className="xs mute tabular-nums" data-testid={`chapter-tally-${i + 1}`}>{got} / {main.length} done</span><span className="bar"><span style={{ transform: `scaleX(${main.length ? got / main.length : 0})` }} /></span></div>
              </ChapterPoster>
            );
          })}
        </div>
      )}
      <ReferenceLink className="credit inline-block mt-[calc(var(--u)*8)]" href="https://gtatown.com/track/missions" target="_blank" rel="noopener noreferrer">Data: GTA Town</ReferenceLink>
    </div>
  );
}

export function Songs({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(40);
  const tracks = useMemo(() => {
    if (!off) return [];
    const albums = off.album.tracks.map(t => ({
      title: t.title, artist: t.artist, where: off.album.title, href: t.href,
      tag: t.deluxe === true || t.deluxe === "True" ? "Bonus" : null,
    }));
    const singles = new Map(off.score.singles.map(s => [s.title, s]));
    for (const track of albums) {
      // Merge identical releases by the full publisher title and artist, not smart-link URL.
      if (!singles.has(track.title) || track.artist !== off.score.artist) continue;
      track.where += " · " + off.score.title;
      singles.delete(track.title);
    }
    return [
      ...albums,
      ...Array.from(singles.values(), s => ({ title: s.title, artist: off.score.artist, where: off.score.title, href: s.href })),
      ...off.radio.flatMap(st => (st.tracks || []).map(t => ({ title: t.title, artist: t.artist, where: st.name, to: `/more/radio/${st.slug}` }))),
    ];
  }, [off]);
  if (!off) return <div className="wrap page-head"><PageHead route={route} /><Skeleton /></div>;
  const needle = q.trim().toLowerCase();
  const list = tracks.filter((t) => !needle || `${t.title} ${t.artist} ${t.where}`.toLowerCase().includes(needle));
  const artists = {};
  list.forEach((t) => { (artists[t.artist] = artists[t.artist] || []).push(t); });
  const names = Object.keys(artists).sort((a, b) => artists[b].length - artists[a].length || a.localeCompare(b));
  const byArtist = route.mode === "artists";
  // Tracks arrive release by release, so consecutive rows of one release share a heading.
  const records = [];
  list.slice(0, shown).forEach((t, i) => {
    const name = t.where.split(" · ")[0];
    if (records[records.length - 1]?.name !== name) records.push({ name, songs: [] });
    records[records.length - 1].songs.push({ t, i });
  });
  const total = byArtist ? names.length : list.length;
  return (
    <div className="wrap page-head" data-testid="songs-page">
      <PageHead route={route} count={total} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*10)]">
        <label className="relative flex-1 min-w-[13rem] max-w-[28rem]">
          <span className="sr-only">Search songs and artists</span>
          <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
          <input type="search" className="input !pl-11" value={q} onChange={(e) => { setQ(e.target.value); setShown(40); }} placeholder="Search by song, artist or station" data-testid="songs-search-input" />
        </label>
        <Link to={byArtist ? "/music/songs" : "/music/artists"} className="btn btn--ghost" data-testid="songs-mode-link">{byArtist ? "View by song" : "View by artist"}</Link>
        <Status value="official" />
      </div>
      <Notice status="unknown" className="mt-[calc(var(--u)*6)] max-w-[70rem]">Only tracks Rockstar has published are listed: the official album, the score singles and the songs heard in the radio previews. Full station playlists are not catalogued yet.</Notice>
      {total === 0 && <div className="mt-[calc(var(--u)*8)]"><Empty title="Nothing matches">No published track matches “{q.trim()}”.</Empty></div>}
      {byArtist ? (
        <div className="grid-auto mt-[calc(var(--u)*8)]" style={{ "--min": "20rem" }} data-testid="artists-grid">
          {names.slice(0, shown).map((name) => (
            <article key={name} className="card p-[calc(var(--u)*5)] gap-3" data-testid={`artist-${slugify(name)}`}>
              <div className="flex items-start justify-between gap-3"><h2 className="h3 !text-white">{name}</h2><span className="count count--lg">{artists[name].length}</span></div>
              <ul className="list-none m-0 p-0 grid gap-1">{artists[name].slice(0, 5).map((t, i) => <li key={`${t.where}-${t.title}-${i}`} className="sm soft truncate">{t.title} <span className="mute">· {t.where}</span></li>)}</ul>
            </article>
          ))}
        </div>
      ) : (
        <div className="records mt-[calc(var(--u)*8)]" data-testid="songs-list">
          {records.map(({ name, songs }) => (
            <section key={name} className="record" aria-label={name}>
              <h2 className="record__title">{name}</h2>
              <ol className="record__tracks">
                {songs.map(({ t, i }) => {
                  const also = t.where.startsWith(`${name} · `) ? `Also on ${t.where.slice(name.length + 3)}` : null;
                  const Arrow = t.href ? ArrowUpRight : ArrowRight;
                  const body = (
                    <>
                      <span className="track__n">{i + 1}</span>
                      <span className="min-w-0 flex-1"><span className="track__title">{t.title}</span><span className="track__by">{[t.artist, also].filter(Boolean).join(" · ")}</span></span>
                      {t.tag && <span className="chip flex-none">{t.tag}</span>}
                      <Arrow className="track__go" aria-hidden="true" />
                    </>
                  );
                  return (
                    <li key={`${t.where}-${t.title}-${i}`}>
                      {t.href
                        ? <ReferenceLink className="track" href={t.href} target="_blank" rel="noopener noreferrer" data-testid={`song-${i}`}>{body}</ReferenceLink>
                        : <Link className="track" to={t.to} data-testid={`song-${i}`}>{body}</Link>}
                    </li>
                  );
                })}
              </ol>
            </section>
          ))}
        </div>
      )}
      {shown < total && <button type="button" className="btn btn--ghost mt-[calc(var(--u)*6)]" onClick={() => setShown((n) => n + 40)} data-testid="songs-show-more">Show more ({total - shown} left)</button>}
      <ReferenceLink className="credit block w-fit mt-[calc(var(--u)*8)]" href="https://www.rockstargames.com/VI/music" target="_blank" rel="noopener noreferrer">Track listings © Rockstar Games</ReferenceLink>
    </div>
  );
}

export function Answers({ route }) {
  usePage(route.title, route.theme);
  const { data } = useApi("/answers");
  const [q, setQ] = useState("");
  const needle = q.trim().toLowerCase();
  const list = (data?.items || []).filter((x) => !needle || `${x.q} ${x.a}`.toLowerCase().includes(needle));
  return (
    <div className="wrap page-head" data-testid="answers-page">
      <PageHead route={route} count={data?.items.length} />
      <label className="relative block max-w-[30rem] mt-[calc(var(--u)*10)]">
        <span className="sr-only">Search the answers</span>
        <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
        <input type="search" className="input !pl-11" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search questions" data-testid="answers-search-input" />
      </label>
      {!data ? <Skeleton /> : (
        <div className="answer-grid mt-[calc(var(--u)*8)]" data-testid="answers-list">
          {list.length === 0 && <Empty title="No answer yet">Nothing matches “{q.trim()}”. Answers are only written when the database can back them up.</Empty>}
          {list.map((x) => {
            const target = routeAt(x.to);
            return (
              <details key={x.q} className="card qa" data-testid={`answer-${slugify(x.q).slice(0, 48)}`}>
                <summary><span className="h3 !text-white">{x.q}</span><ChevronDown aria-hidden="true" /></summary>
                <div className="grid gap-3 px-[calc(var(--u)*5)] pb-[calc(var(--u)*5)]">
                  <p className="body m-0 max-w-[62ch]">{x.a}</p>
                  <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
                    <Status value={x.status} />
                    <Credit source={{ name: x.source, url: SOURCES[x.source] }} />
                    <Link to={x.to} className="chip chip--on">{target ? `Open ${target.title}` : "Open the entry"} <ArrowRight aria-hidden="true" /></Link>
                  </div>
                </div>
              </details>
            );
          })}
        </div>
      )}
    </div>
  );
}
