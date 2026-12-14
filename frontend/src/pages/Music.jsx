import { PageHead } from "@/components/Page";
import { ReferenceLink } from "@/components/PublisherSources";
import { RecordSections } from "@/components/Record";
import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, ChevronDown } from "lucide-react";
import { useApi } from "@/lib/api";
import { usePage } from "@/lib/page";
import { StationButton } from "@/lib/audio";
import { Img, Reveal, SectionHead } from "@/components/kit";

const isDeluxe = (t) => t.deluxe === true || t.deluxe === "True";

const Record = ({ rec, id, eyebrow, children }) => (
  <section className="section" data-testid={`music-${id}`}>
    <div className="card overflow-hidden">
      <Img src={rec.background} w={1920} alt="" className="absolute inset-0 w-full h-full object-cover opacity-60" />
      <div className="absolute inset-0 media-veil" />
      <div className="relative grid gap-[calc(var(--u)*8)] md:grid-cols-[minmax(0,4fr)_minmax(0,7fr)] items-end p-[calc(var(--u)*6)] lg:p-[calc(var(--u)*12)]">
        <Img src={rec.cover} w={720} alt={`${rec.title} cover art`} className="w-full max-w-[26rem] aspect-square object-cover rounded-[var(--radius)] shadow-2xl" />
        <div>
          <p className="d4">{eyebrow}</p>
          <h2 className="d2 mt-3">{rec.title}</h2>
          <div className="grid gap-3 mt-[calc(var(--u)*5)]">
            {rec.description.map((p) => <p key={p.slice(0, 32)} className="body m-0 max-w-[58ch]">{p}</p>)}
          </div>
          <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
            <ReferenceLink className="btn" href={rec.listen} target="_blank" rel="noopener noreferrer" data-testid={`music-${id}-listen`}>{rec.action || "Listen"} <ArrowUpRight aria-hidden="true" /></ReferenceLink>
            <ReferenceLink className="btn btn--ghost" href={rec.shop} target="_blank" rel="noopener noreferrer" data-testid={`music-${id}-shop`}>Shop <ArrowUpRight aria-hidden="true" /></ReferenceLink>
          </div>
          {rec.formats?.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-4" aria-label="Official physical formats" data-testid={`music-${id}-formats`}>
              {rec.formats.map(({ label, href }) => <ReferenceLink key={href} className="chip no-underline" href={href} target="_blank" rel="noopener noreferrer">{label} <ArrowUpRight className="w-3 h-3" aria-hidden="true" /></ReferenceLink>)}
            </div>
          )}
          {rec.announcement && <ReferenceLink className="credit inline-block mt-4" href={rec.announcement} target="_blank" rel="noopener noreferrer">Rockstar’s release announcement</ReferenceLink>}
        </div>
      </div>
    </div>
    {children}
  </section>
);

const scoreListeningParty = {
  startsAt: "2026-12-11T16:00:00Z",
  event: "https://etjusticepourtous.bandcamp.com/merch/grand-theft-auto-vi-original-score-by-justice-listening-party",
  album: "https://etjusticepourtous.bandcamp.com/album/grand-theft-auto-vi-original-score-by-justice",
};

function ScoreListeningParty() {
  const started = Date.now() >= Date.parse(scoreListeningParty.startsAt);
  return (
    <aside className="card rec-sec mt-[calc(var(--u)*6)] max-w-[60rem]" aria-labelledby="score-listening-party" data-testid="music-score-listening-party">
      <h3 id="score-listening-party" className="h3">Justice on Bandcamp</h3>
      <p className="body soft m-0 max-w-[62ch]">
        {started ? "The score’s release-day listening party was scheduled for " : "Justice’s original score has a free listening party on "}
        <time dateTime={scoreListeningParty.startsAt}>11 December 2026 at 16:00 UTC</time>.
        {" Pedro Winter was announced as the host of the live chat during playback."}
      </p>
      <ReferenceLink className="credit xs inline-block mt-2" href={started ? scoreListeningParty.album : scoreListeningParty.event} target="_blank" rel="noopener noreferrer">
        {started ? "Original score on Bandcamp" : "Listening party on Bandcamp"}
      </ReferenceLink>
    </aside>
  );
}

const Track = ({ n, title, sub, href, tag, id }) => {
  const body = (
    <>
      <span className="xs mute tabular-nums w-7 flex-none">{n}</span>
      <span className="min-w-0 flex-1"><span className="block font-medium truncate">{title}</span>{sub && <span className="xs soft block truncate">{sub}</span>}</span>
      {tag && <span className="chip flex-none">{tag}</span>}
      {href && <ArrowUpRight className="w-4 h-4 flex-none" aria-hidden="true" />}
    </>
  );
  return href
    ? <ReferenceLink className="check no-underline" href={href} target="_blank" rel="noopener noreferrer" data-testid={id}>{body}</ReferenceLink>
    : <div className="check !cursor-default" data-testid={id}>{body}</div>;
};

export default function Music({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  const { data: page } = useApi("/page?path=%2Fmusic");
  const stationClaims = page?.station_music?.sections
    ?.find(section => section.title === "CircoLoco Records Radio")?.blocks
    ?.map(block => block.claim_source) || [];
  const circolocoSources = [...new Map([...(page?.sources || []), ...stationClaims]
    .filter(ref => ref?.name && [
      "https://music.apple.com/us/album/addicted-single/6836401558",
      "https://circolocorecords.bandcamp.com/album/addicted-extended-mix-1",
    ].includes(ref.url)).map(ref => [ref.url, ref])).values()];
  const [all, setAll] = useState(false);
  const [edition, setEdition] = useState("all");
  if (!off) return <div className="wrap page-head pb-24" data-testid="music-loading"><div className="skeleton h-[60vh]" /></div>;
  const { album, score, radio } = off;
  const filtered = album.tracks.filter(t => edition === "all" || isDeluxe(t) === (edition === "bonus"));
  const tracks = all ? filtered : filtered.slice(0, 12);
  return (
    <div data-testid="music-page">
      <div className="wrap page-head">
        <PageHead route={route} lead="Station previews, the album tracklist and the original score — all from Rockstar's official pages.">
          <div className="flex flex-wrap justify-center gap-3 mt-[calc(var(--u)*7)]">
            <Link to="/music/songs" className="btn" data-testid="music-songs-link">Every song</Link>
            <Link to="/music/artists" className="btn btn--ghost" data-testid="music-artists-link">Every artist</Link>
          </div>
        </PageHead>
      </div>

      <div className="wrap">
        <section className="section" data-testid="music-radio">
          <SectionHead title="Radio stations" count={radio.length} to="/more/radio" id="music-radio" />
          <div className="grid-auto" style={{ "--min": "15rem" }}>
            {radio.map((s, i) => (
              <Reveal key={s.slug} delay={(i % 4) * 0.05} className="card card--hover">
                <div className="card__media aspect-square">
                  <Img src={s.art} w={640} alt="" className="absolute inset-0" />
                  <StationButton station={s} className="icon-btn absolute right-3 bottom-3 z-[2] !bg-white !text-[var(--ink)]" />
                </div>
                <div className="card__body">
                  <h3 className="h3 !text-white">{s.name}</h3>
                  <p className="xs mute m-0">{s.genre} · {s.hosts}</p>
                </div>
                <Link to={`/more/radio/${s.slug}`} className="card__link" aria-label={s.name} data-testid={`music-station-${s.slug}`} />
              </Reveal>
            ))}
          </div>
        </section>

        {page?.radio_credits?.sections?.length > 0 && (
          <section className="section" aria-label="More radio from the game credits" data-testid="music-radio-credits">
            <SectionHead title="More radio from the game credits" id="music-radio-credits" />
            <p className="body soft max-w-[62ch]">The previews above cover selected stations. Browse the rest of the credited stations for hosts and selected tracks. The Sniper of La Perle is an on-demand programme, not another station on the dial.</p>
            {page.credited_station_links?.length > 0 && (
              <nav className="flex flex-wrap gap-2 my-4" aria-label="Credited station dossiers">
                {page.credited_station_links.map(s => (
                  <Link key={s.slug} className="chip" to={`/more/radio/${s.slug}`}>{s.name}</Link>
                ))}
              </nav>
            )}
            <details className="rec-fold">
              <summary><span className="font-medium flex-1">The Sniper of La Perle</span><ChevronDown aria-hidden="true" /></summary>
              <RecordSections rec={page.radio_credits} />
            </details>
          </section>
        )}

        {page?.station_music?.sections?.length > 0 && (
          <section className="section" aria-label="Tracks credited by station" data-testid="music-station-tracks">
            <SectionHead title="Tracks credited by station" />
            <p className="body soft max-w-[62ch]">Selected titles and performers from the game credits. These are not complete station playlists or a broadcast order.</p>
            <details className="rec-fold">
              <summary><span className="font-medium flex-1">Browse the seven stations</span><ChevronDown aria-hidden="true" /></summary>
              <RecordSections rec={page.station_music} />
              {circolocoSources.length > 0 && (
                <div className="flex flex-wrap gap-3 mt-4" aria-label="CircoLoco single release sources">
                  {circolocoSources.map(ref => <ReferenceLink key={ref.url} className="credit" href={ref.url} target="_blank" rel="noopener noreferrer">{ref.name}</ReferenceLink>)}
                </div>
              )}
            </details>
          </section>
        )}

        {page?.listening_guide?.sections?.length > 0 && (
          <section className="section" aria-label="Podcasts and spoken radio" data-testid="music-listening-guide">
            <SectionHead title="Podcasts and spoken radio" id="music-listening-guide" />
            <RecordSections rec={page.listening_guide} />
          </section>
        )}

        <Record rec={album} id="album" eyebrow="Soundtrack">
          <div className="mt-[calc(var(--u)*10)] max-w-[60rem]">
            <SectionHead title="Tracklist" count={filtered.length} />
            <div className="flex flex-wrap gap-2 mb-4" role="group" aria-label="Album edition">
              {[["all", "All tracks"], ["standard", "Standard"], ["bonus", "Deluxe bonus"]].map(([key, label]) => (
                <button key={key} type="button" className={edition === key ? "chip chip--on" : "chip"} aria-pressed={edition === key} onClick={() => { setEdition(key); setAll(false); }}>{label}</button>
              ))}
            </div>
            <div className="grid gap-2" data-testid="music-tracklist">
              {tracks.map((t) => <Track key={`${t.n}-${t.title}`} n={t.n} title={t.title} sub={t.artist} href={t.href} tag={isDeluxe(t) ? "Bonus" : null} id={`music-track-${t.n}`} />)}
            </div>
            {filtered.length > 12 && (
              <button type="button" className="btn btn--ghost mt-[calc(var(--u)*5)]" onClick={() => setAll((v) => !v)} aria-expanded={all} data-testid="music-tracklist-toggle">
                {all ? "Show fewer tracks" : `Show all ${filtered.length} tracks`}
              </button>
            )}
          </div>
        </Record>

        <Record rec={score} id="score" eyebrow={`${score.artist} · ${score.release}`}>
          <ScoreListeningParty />
          <div className="mt-[calc(var(--u)*10)] max-w-[60rem]">
            <SectionHead title="Singles" count={score.singles.length} />
            <div className="grid gap-2">
              {score.singles.map((s, i) => <Track key={s.title} n={i + 1} title={s.title} sub={score.artist} href={s.href} id={`music-single-${i}`} />)}
            </div>
          </div>
        </Record>
        {page?.score_credits?.sections?.length > 0 && (
          <section className="section" aria-label="Original score credits" data-testid="music-score-credits">
            <SectionHead title="Original score credits" />
            <RecordSections rec={page.score_credits} />
          </section>
        )}
        <ReferenceLink className="credit inline-block mt-[calc(var(--u)*10)]" href="https://www.rockstargames.com/VI/music" target="_blank" rel="noopener noreferrer">Text, artwork and audio previews © Rockstar Games</ReferenceLink>
      </div>
    </div>
  );
}
