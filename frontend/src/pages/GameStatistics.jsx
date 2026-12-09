import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { PageHead, Stat } from "@/components/Page";
import { usePage } from "@/lib/page";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import dataset from "@/data/game-statistics.json";
import { prioritizeStatistics, statisticsHighlights } from "@/lib/statisticsPriority.mjs";

const KINDS = { official: "Official scope", progress: "Reported game progress", catalogue: "Catalogue / map estimate", technical: "Technical asset count" };
const format = value => String(value).replace(/\d+/g, n => Number(n).toLocaleString("en-US"));
const total = dataset.groups.reduce((n, group) => n + group.rows.length, 0);
const groups = prioritizeStatistics(dataset.groups);
const highlights = statisticsHighlights(groups);

function Filter({ label, value, onChange, options }) {
  return <div className="min-w-0">
    <span className="xs mute block mb-2">{label}</span>
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className="w-full min-w-0 h-11"><SelectValue /></SelectTrigger>
      <SelectContent>{options.map(([id, name]) => <SelectItem key={id} value={id}>{name}</SelectItem>)}</SelectContent>
    </Select>
  </div>;
}

function Comparison({ title, headings, rows }) {
  return <section className="section">
    <h2 className="d3 mb-4">{title}</h2>
    <div className="card overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead><tr>{headings.map((label, i) => <th key={label} scope="col" className={"px-4 py-3 font-medium soft " + (i ? "text-right" : "")}>{label}</th>)}</tr></thead>
          <tbody>{rows.map(([id, ...values]) => <tr key={id} className="border-t border-white/10">
            <th scope="row" className="px-4 py-3 font-normal">Catalogue {id}</th>
            {values.map((n, i) => <td key={i} className="px-4 py-3 text-right tabular-nums whitespace-nowrap">{n == null ? "—" : format(n)}</td>)}
          </tr>)}</tbody>
        </table>
      </div>
    </div>
  </section>;
}

export default function GameStatistics({ route }) {
  usePage(route.title, route.theme);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("all");
  const [kind, setKind] = useState("all");
  const [sort, setSort] = useState("default");
  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase();
    return groups.filter(g => category === "all" || category === g.id).map(g => ({
      ...g, rows: g.rows.filter(r => (kind === "all" || kind === r.kind) &&
        (!term || [r.label, r.value, g.title, KINDS[r.kind]].join(" ").toLowerCase().includes(term)))
        .sort((a, b) => sort === "az" ? a.label.localeCompare(b.label) : sort === "largest" ? Number(b.value.match(/\d+/)?.[0] || 0) - Number(a.value.match(/\d+/)?.[0] || 0) : 0)
    })).filter(g => g.rows.length);
  }, [category, kind, query, sort]);
  const shown = filtered.reduce((n, g) => n + g.rows.length, 0);
  const clear = () => { setQuery(""); setCategory("all"); setKind("all"); setSort("default"); };
  const showComparisons = category === "all" && kind === "all" && !query.trim();

  return <div className="wrap page-head" data-testid="game-statistics-page">
    <PageHead route={route} />
    <p className="xs mute mt-3">Research snapshot · 9 December 2026 · {total} measures · {dataset.groups.length} categories</p>
    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-8">
      {highlights.map(({ label, value }, i) => <Stat key={label} id={`game-stat-highlight-${i}`} label={label} value={format(value)} />)}
    </div>
    <div className="card p-4 sm:p-5 mt-6">
      <p className="sm soft m-0 leading-relaxed">These figures are a historical research snapshot, not an exhaustive official game census. Reported progress, catalogue estimates and technical definitions use different counting rules. Ranges, variants and overlapping categories must not be added together. Counts have not been independently reverified for this release. Some totals and subdivisions disagree.</p>
    </div>
    <section className="section" aria-label="Statistics filters">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4 items-end">
        <div className="min-w-0">
          <label htmlFor="game-stat-query" className="xs mute block mb-2">Search statistics</label>
          <div className="flex items-center gap-2 rounded-md border border-white/15 px-3 h-11">
            <Search aria-hidden="true" className="w-4 h-4 shrink-0" />
            <input id="game-stat-query" type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="ATMs, vehicles, hair…" className="w-full min-w-0 bg-transparent outline-none text-sm" />
          </div>
        </div>
        <Filter label="Category" value={category} onChange={setCategory} options={[["all","All categories"], ...groups.map(g => [g.id,g.title])]} />
        <Filter label="Count type" value={kind} onChange={setKind} options={[["all","All count types"], ...Object.entries(KINDS)]} />
        <Filter label="Sort within category" value={sort} onChange={setSort} options={[["default","Most important"],["az","Alphabetical"],["largest","Largest first (lower bound)"]]} />
      </div>
      <div className="flex flex-wrap items-center justify-between gap-3 mt-4">
        <p className="xs soft m-0" role="status">{shown} of {total} measures</p>
        <button type="button" className="btn btn--ghost btn--sm" onClick={clear}>Reset filters</button>
      </div>
    </section>
    {!filtered.length && <div className="card p-6 text-center"><h2 className="h3">No matching statistics</h2><p className="sm soft mt-2">Try a different search or reset your filters.</p></div>}
    <div className="grid gap-4 md:grid-cols-2 items-start">
      {filtered.map(group => <section key={group.id} className="card min-w-0 overflow-hidden" aria-labelledby={`stat-${group.id}`}>
        <header className="p-4 sm:p-5"><h2 id={`stat-${group.id}`} className="h3 m-0">{group.title}</h2><p className="xs mute mt-2 mb-0">{group.rows.length} measures</p></header>
        <dl className="grid grid-cols-2 gap-x-3 px-3 sm:px-5 m-0" data-testid="statistics-category-grid">
          {group.rows.map(row => <div key={row.label} className="flex min-w-0 flex-col items-start gap-1 border-t border-white/10 py-2.5">
            <dt className="min-w-0 max-w-full text-sm break-words leading-tight">
              {row.label}<span className="xs mute block mt-1 leading-tight">{KINDS[row.kind]}</span>
            </dt>
            <dd className="m-0 min-w-0 max-w-full break-words font-semibold tabular-nums text-base sm:text-lg leading-tight">{format(row.value)}</dd>
          </div>)}
        </dl>
      </section>)}
    </div>
    {showComparisons && <>
      <Comparison title="Catalogue count comparison" headings={["Inventory","Vehicles","Weapons","Missions"]} rows={dataset.comparisons.catalogues} />
      <Comparison title="Map catalogue comparison" headings={["Inventory","Markers"]} rows={dataset.comparisons.maps} />
      <p className="xs mute mt-3">Comparison letters distinguish separate reported catalogues; some may share upstream data. Technical definitions, variants and map markers are not interchangeable.</p>
    </>}
  </div>;
}
