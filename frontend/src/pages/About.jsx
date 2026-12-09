import { ReferenceLink } from "@/components/PublisherSources";
import { Link } from "react-router-dom";
import { useApi } from "@/lib/api";
import { usePage } from "@/lib/page";
import { SectionHead, Status } from "@/components/kit";
import { PageHead } from "@/components/Page";

const LEGEND = [
  ["official", "Published by Rockstar Games on its public Grand Theft Auto VI pages. Shown in Rockstar's own words."],
  ["community", "Documented by community databases from the released game. Useful and detailed, but it can be corrected over time."],
  ["speculative", "Rumour or expectation with no official confirmation. Always labelled, never mixed into confirmed facts."],
  ["unknown", "Not known yet. The companion says so instead of filling the gap."],
];
const SOURCES = [
  ["Rockstar Games", "https://www.rockstargames.com/VI", "Characters, regions, radio stations, music, editions, GTA+, news, videos, screenshots and artwork. Images, video and audio previews are loaded directly from Rockstar's servers and remain © Rockstar Games."],
  ["GTA Town", "https://gtatown.com/creators/data", "Vehicles, weapons, cheats, trophies, missions and challenges, used under the GTA Town data licence. Every record links back to its page with a “Data: GTA Town” credit."],
  ["Open GTA 6 Map", "https://github.com/fbritoferreira/gta6", "Coastlines, roads, districts and every map pin, by fbritoferreira, licensed CC BY 4.0. Geometry is simplified for this companion."],
];

export default function About({ route }) {
  usePage(route.title, route.theme);
  const { data: meta } = useApi("/meta");
  const total = meta ? Object.values(meta.counts).reduce((a, b) => a + b, 0) : null;
  const synced = meta?.synced_at || meta?.seeded_at;
  return (
    <div className="wrap page-head" data-testid="about-page">
      <PageHead route={route} />

      <section className="section grid gap-[calc(var(--u)*4)] lg:grid-cols-2">
        <div className="card p-[calc(var(--u)*7)] gap-4" data-testid="about-disclaimer">
          <h2 className="d3">Not affiliated with Rockstar Games</h2>
          <p className="body soft m-0">
            GTA VI Companion is not affiliated with, endorsed by or sponsored by Rockstar Games or Take-Two Interactive. Grand Theft Auto, Grand Theft Auto VI
            and all related names, logos and imagery are trademarks and copyrights of their respective owners. The site's code and design are original work.
          </p>
        </div>
        <div className="card p-[calc(var(--u)*7)] gap-4" data-testid="about-privacy">
          <h2 className="d3">Your data stays here</h2>
          <p className="body soft m-0">
            There are no accounts. Favorites, quiz results, tracker progress, compare picks and preferences are saved in this browser's local storage and never sent anywhere.
            Clearing your browser data removes them.
          </p>
        </div>
      </section>

      <section className="section" data-testid="about-legend">
        <SectionHead title="How entries are labelled" count={LEGEND.length} />
        <div className="grid gap-[calc(var(--u)*3)] md:grid-cols-2">
          {LEGEND.map(([status, text]) => (
            <div key={status} className="card p-[calc(var(--u)*6)] gap-3" data-testid={`about-legend-${status}`}>
              <Status value={status} />
              <p className="sm soft m-0">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="section" data-testid="about-sources">
        <SectionHead title="Sources and licences" count={SOURCES.length} />
        <div className="grid gap-[calc(var(--u)*3)]">
          {SOURCES.map(([name, url, text]) => (
            <div key={name} className="card p-[calc(var(--u)*6)] gap-3">
              <h3 className="d3">{name}</h3>
              <p className="sm soft m-0 max-w-[80ch]">{text}</p>
              <ReferenceLink className="credit w-fit" href={url} target="_blank" rel="noopener noreferrer" data-testid={`about-source-${name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`}>{url.replace("https://", "")}</ReferenceLink>
            </div>
          ))}
        </div>
        {meta && (
          <p className="sm soft mt-[calc(var(--u)*6)]" data-testid="about-data-status">
            The database currently holds {total.toLocaleString()} entries and {meta.pins.toLocaleString()} map pins
            {synced ? `, last synced ${new Date(synced).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}` : ""}. Sources are re-checked weekly.
          </p>
        )}
        <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
          <Link to="/guides" className="btn" data-testid="about-guides-link">Read the guides</Link>
          <Link to="/methodology" className="btn btn--ghost" data-testid="about-methodology-link">Methodology</Link>
          <Link to="/licence/data" className="btn btn--ghost" data-testid="about-licence-link">Data License</Link>
          <Link to="/" className="btn btn--ghost" data-testid="about-home-link">Back to home</Link>
        </div>
      </section>
    </div>
  );
}
