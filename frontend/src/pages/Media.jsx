import { officialAssets, officialRef, mergeOfficialGallery } from "@/lib/officialMedia";
import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { ReferenceLink } from "@/components/PublisherSources";
import { useState } from "react";
import { Link } from "react-router-dom";
import * as Dialog from "@radix-ui/react-dialog";
import { Download, Play, X } from "lucide-react";
import { fmtDate, rs, useApi } from "@/lib/api";
import { slugify } from "@/lib/categories";
import { usePage } from "@/lib/page";
import { Img, Reveal, SectionHead } from "@/components/kit";
import { Gallery } from "@/components/Lightbox";
import { RecordSections } from "@/components/Record";
import { PageHead } from "@/components/Page";

const TABS = [["videos", "Videos"], ["screenshots", "Screenshots"], ["artwork", "Artwork"]];
const STEP = 24;

function OfficialArchive({ artworkOnly = false }) {
  const [pack, setPack] = useState("artwork-wallpapers");
  const [limit, setLimit] = useState(STEP);
  const options = [["artwork-wallpapers", "Wallpapers"], ["ultimate-edition", "Ultimate Edition"], ["vintage-vice-city", "Vintage Vice City"], ["videos", "Character clips"]].filter(([key]) => !artworkOnly || key === "artwork-wallpapers");
  const assets = officialAssets.filter(a => a.pack === pack);
  if (!assets.length) return null;
  const images = assets.filter(a => !a.video).map(a => ({src: officialRef(a.key), alt: a.title, mediaTitle: a.title, mediaWidth: a.width, mediaHeight: a.height}));
  return <section className="section" aria-label="Original official archive" data-testid="official-local-archive">
    <SectionHead title="Official media archive" count={assets.length} />
    <p className="sm soft mb-4">Original Rockstar Games media packs, optimized for browsing. Wallpapers include different aspect ratios.</p>
    {!artworkOnly && <div className="flex flex-wrap gap-2 mb-5" role="group" aria-label="Archive packs">{options.map(([key,label]) => <button key={key} type="button" className="chip" aria-pressed={key === pack} onClick={() => {setPack(key); setLimit(STEP);}}>{label}</button>)}</div>}
    {images.length > 0 && <Gallery key={pack} images={images.slice(0,limit)} id="official-archive-gallery" cols="grid-cols-2 md:grid-cols-3 xl:grid-cols-4" feature={false} />}
    {pack === "videos" && <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{assets.map(a => <article key={a.key} className="card"><video controls preload="none" playsInline className="w-full aspect-video bg-black" aria-label={a.title} src={rs(officialRef(a.key))} poster={rs(officialRef(a.key.replace(/_video_clip$/, "_01")) || officialRef("official_cover_art_landscape"), 960)} /><div className="card__body"><h3 className="h3 !text-white">{a.title}</h3><span className="xs mute">© Rockstar Games</span></div></article>)}</div>}
    {images.length > limit && <div className="flex justify-center mt-6"><button type="button" className="btn btn--ghost" onClick={() => setLimit(n => n + STEP)}>Show more ({images.length-limit} left)</button></div>}
    <p className="xs mute mt-4">All media © Rockstar Games.</p>
  </section>;
}

export default function Media({ route }) {
  usePage(route.title, route.theme);
  const { data: off } = useApi("/official");
  const { data: editorial } = useApi("/page?path=%2Fmedia");
  const [video, setVideo] = useState(null);
  const videoFocus = useDialogReturnFocus();
  const [group, setGroup] = useState("All");
  const [shown, setShown] = useState(STEP);
  const [query, setQuery] = useState("");
  if (!off) return <div className="wrap page-head pb-24" data-testid="media-loading"><div className="skeleton h-[60vh]" /></div>;

  const show = (id) => !route.only || route.only === id;
  const tabs = TABS.filter(([id]) => show(id));
  const localShots = officialAssets.filter(a => a.pack === "screenshots").map(a => ({src: officialRef(a.key), alt: a.group, group: a.group, mediaTitle: a.title, mediaWidth: a.width, mediaHeight: a.height}));
  const gallery = mergeOfficialGallery(off.gallery, localShots).filter(image => rs(image.src));
  const groups = ["All", ...new Set(gallery.map((g) => g.group))];
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const shots = gallery.filter(g =>
    (group === "All" || g.group === group) &&
    terms.every(term => [g.mediaTitle, g.alt, g.group, g.caption].filter(Boolean).join(" ").toLowerCase().includes(term))
  );
  const index = off.galleryIndex;
  const jump = (id) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });

  return (
    <>
      <div className="wrap page-head" data-testid="media-page">
        <PageHead route={route} />
        {!route.only && <Link to="/media/in-game" className="btn btn--ghost btn--sm mt-4" data-testid="media-in-game-link">In-game TV and game credits</Link>}

        {show("videos") && (
          <section id="videos" className="section scroll-mt-24">
            <SectionHead title="Videos" count={off.videos.length} />
            <div className="grid gap-[calc(var(--u)*4)] md:grid-cols-2 xl:grid-cols-3">
              {off.videos.map((v, i) => (
                <Reveal key={v.slug} delay={(i % 3) * 0.05} className="card card--hover">
                  <div className="card__media aspect-[16/9]">
                    <Img src={v.thumb} w={960} alt="" className="absolute inset-0" />
                    <span className="absolute inset-0 grid place-items-center"><span className="icon-btn !bg-white !text-[var(--ink)] !w-16 !h-16"><Play fill="currentColor" aria-hidden="true" /></span></span>
                  </div>
                  <div className="card__body">
                    <h3 className="h3 !text-white">{v.title}</h3>
                    <p className="xs mute m-0">{fmtDate(v.date)} · {v.duration}</p>
                  </div>
                  <button type="button" className="card__link bg-transparent border-0 cursor-pointer" onClick={(event) => { videoFocus.remember(event.currentTarget); setVideo(v); }} aria-haspopup="dialog" aria-label={`Play ${v.title}`} data-testid={`media-video-${v.slug}`} />
                </Reveal>
              ))}
            </div>
          </section>
        )}

        {show("videos") && editorial?.video_editorial?.sections?.length > 0 && (
          <section className="section" aria-label="Trailer guide" data-testid="media-video-editorial">
            <SectionHead title="Trailer guide" />
            <RecordSections rec={editorial.video_editorial} />
          </section>
        )}

        {show("screenshots") && (
          <section id="screenshots" className="section scroll-mt-24">
            <SectionHead title="Screenshots" count={shots.length} />
            <div className="flex flex-wrap gap-2 mb-[calc(var(--u)*5)]" role="group" aria-label="Filter screenshots">
              {groups.map((g) => (
                <button key={g} type="button" className="chip" aria-pressed={group === g} onClick={() => { setGroup(g); setShown(STEP); }} data-testid={`media-group-${slugify(g)}`}>{g}</button>
              ))}
            </div>
            <div className="flex flex-wrap gap-3 items-center mb-5">
              <label className="block flex-1 max-w-[25rem]">
                <span className="sr-only">Search screenshots</span>
                <input type="search" className="input w-full" value={query} onChange={(e) => { setQuery(e.target.value); setShown(STEP); }} placeholder="Search screenshots" data-testid="media-screenshot-search" />
              </label>
              <span className="sm soft" aria-live="polite">{shots.length} {shots.length === 1 ? "match" : "matches"}</span>
            </div>
            {index && <p className="sm soft mb-5" data-testid="media-screenshot-scope">
              {gallery.length > 0 ? `ViceOS displays ${gallery.length} reviewed screenshots.` : "The official screenshots are available on Rockstar’s gallery."}
              <ReferenceLink href={index.source} target="_blank" rel="noopener noreferrer">Rockstar Games — screenshot gallery</ReferenceLink>
              <ReferenceLink href={index.launchSource} target="_blank" rel="noopener noreferrer">Rockstar Games — Launch Gallery</ReferenceLink>
            </p>}
            {shots.length > 0
              ? <Gallery key={`${group}:${query}`} images={shots.slice(0, shown)} id="media-gallery" cols="grid-cols-2 md:grid-cols-3 xl:grid-cols-4" feature={false} />
              : gallery.length > 0 && <p className="sm soft">No screenshots match these filters.</p>}
            {shown < shots.length && (
              <div className="flex justify-center mt-[calc(var(--u)*8)]">
                <button type="button" className="btn btn--ghost" onClick={() => setShown((n) => n + STEP)} data-testid="media-show-more">Show more ({shots.length - shown} left)</button>
              </div>
            )}
          </section>
        )}

        {show("screenshots") && editorial?.gallery_editorial?.sections?.length > 0 && (
          <section className="section" aria-label="Screenshot source notes" data-testid="media-gallery-editorial">
            <SectionHead title="Screenshot source notes" />
            <RecordSections rec={editorial.gallery_editorial} />
          </section>
        )}

        {show("artwork") && (
          <section id="artwork" className="section scroll-mt-24">
            <SectionHead title={route.only ? "Official artwork" : "Artwork"} count={off.artwork.length} />
            <div className="grid-auto" style={{ "--min": "18rem" }}>
              {off.artwork.map((a, i) => (
                <Reveal key={a.title} delay={(i % 3) * 0.05} className="card">
                  {rs(a.src) && <div className="card__media aspect-[4/5]"><Img src={a.src} w={720} alt={a.title} className="absolute inset-0" /></div>}
                  <div className="card__body">
                    <h3 className="h3 !text-white">{a.title}</h3>
                    {a.download && <ReferenceLink className="btn btn--ghost btn--sm w-fit mt-2" href={a.download} target="_blank" rel="noopener noreferrer" data-testid={`media-artwork-${slugify(a.title)}`}><Download aria-hidden="true" /> Download from Rockstar</ReferenceLink>}
                  </div>
                </Reveal>
              ))}
            </div>
          </section>
        )}
        <OfficialArchive artworkOnly={route.only === "artwork"} />
        <div className="flex flex-wrap items-center gap-4 mt-[calc(var(--u)*10)]">
          {route.only && <Link to="/media" className="btn btn--ghost btn--sm" data-testid="media-all-link">All screenshots and videos</Link>}
          <ReferenceLink className="credit" href="https://www.rockstargames.com/VI/media" target="_blank" rel="noopener noreferrer">All media © Rockstar Games</ReferenceLink>
        </div>
      </div>

      {tabs.length > 1 && (
        <nav className="dock no-scrollbar" aria-label="Media sections" data-testid="media-dock">
          {tabs.map(([id, label]) => <button key={id} type="button" onClick={() => jump(id)} data-testid={`media-dock-${id}`}>{label}</button>)}
        </nav>
      )}

      <Dialog.Root open={Boolean(video)} onOpenChange={(o) => !o && setVideo(null)}>
        <Dialog.Portal>
          <Dialog.Overlay className="scrim" />
          <Dialog.Content className="dialog" onCloseAutoFocus={videoFocus.restore} aria-describedby={undefined} data-testid="video-dialog">
            {video && (
              <>
                <div className="aspect-video bg-black">
                  {video.youtube ? (
                    <iframe title={video.title} src={`https://www.youtube-nocookie.com/embed/${video.youtube}?autoplay=1&rel=0`} allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowFullScreen className="w-full h-full border-0" data-testid="video-embed" />
                  ) : rs(video.mp4) ? (
                    <video src={rs(video.mp4)} poster={rs(video.thumb, 1280)} controls autoPlay playsInline className="w-full h-full" data-testid="video-player" />
                  ) : (
                    <div className="w-full h-full grid place-items-center"><p className="sm soft">This preview is not available here. The original source is listed below the gallery.</p><ReferenceLink href="https://www.rockstargames.com/VI/media" target="_blank" rel="noopener noreferrer">Rockstar Games — media</ReferenceLink></div>
                  )}
                </div>
                <div className="flex items-start justify-between gap-4 p-[calc(var(--u)*6)]">
                  <div>
                    <Dialog.Title className="d3 m-0">{video.title}</Dialog.Title>
                    <p className="xs mute mt-2 mb-0">{fmtDate(video.date)} · {video.duration} · © Rockstar Games</p>
                    {video.description && <p className="sm soft mt-3 mb-0 max-w-[70ch]">{video.description}</p>}
                  </div>
                  <Dialog.Close className="icon-btn flex-none" aria-label="Close video" data-testid="video-close"><X /></Dialog.Close>
                </div>
              </>
            )}
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </>
  );
}
