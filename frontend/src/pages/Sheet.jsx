import { DataUnavailable } from "@/components/RouteRecovery";
import { ReferenceLink } from "@/components/PublisherSources";
import { ExplorationPilot } from "@/components/ExplorationPilots";
import ClothingVariantLookup from "@/components/ClothingVariantLookup";
import { WainkFraming } from "@/components/WainkFraming";
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Eye, Send } from "lucide-react";
import { toast } from "sonner";
import { http, useApi } from "@/lib/api";
import { cat, slugify } from "@/lib/categories";
import { CatalogueCard } from "@/components/EntityCard";
import { useManifest } from "@/lib/routes";
import { usePrefs } from "@/lib/store";
import { usePage } from "@/lib/page";
import { orderCategoryRecord } from "@/lib/categoryDetail.mjs";
import { Credit, Empty, Img, Notice, SectionHead, ShareButton, Status } from "@/components/kit";
import { LinkList, PageHead, RouteCard } from "@/components/Page";
import { EditorialContents, editorialSectionClass, RecordMetrics, RecordNav, RecordSections, RecordSource } from "@/components/Record";
import { Gallery } from "@/components/Lightbox";
import { entityOfficialImage, entityDisplayGallery } from "@/lib/officialMedia";

const usePageDoc = (route) => {
  const { data, error, mutate } = useApi(`/page?path=${encodeURIComponent(route.path)}`);
  return { page: data?.path === route.path ? data : null, error, mutate };
};
const Loading = () => <div className="skeleton h-[40vh] mt-[calc(var(--u)*10)]" data-testid="sheet-loading" />;
const Body = ({ section }) => section.body.map((p) => <p key={p.slice(0, 48)} className="body soft m-0">{p}</p>);

export function Sheet({ route }) {
  usePage(route.title, route.theme);
  const { page,error,mutate } = usePageDoc(route);
  const [prefs, setPrefs] = usePrefs();
  const m = useManifest();
  const records = page?.records || [];
  const filled = Boolean(page) && (page.sections.some((s) => s.body?.length) || records.length > 0);
  const hidden = route.spoiler && filled && !prefs.spoilers;
  const related = (route.related || []).map((p) => m.byPath[p]).filter(Boolean);
  return (
    <div className="wrap page-head" data-testid="sheet-page">
      <PageHead route={route} count={records.length || undefined}>
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*7)]">
          <Status value={filled ? page.status : "unknown"} label={filled ? undefined : "Open sheet · Unknown"} testid="sheet-status" />
          {page?.updated && <span className="xs mute">Updated {page.updated}</span>}
          <ShareButton />
        </div>
      </PageHead>
      {!page && (error ? <DataUnavailable retry={()=>mutate()} /> : <Loading />)}
      {page && !filled && (
        <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[70rem]"
          action={<Link to={`/corrections?page=${encodeURIComponent(route.path)}`} className="btn btn--sm" data-testid="sheet-contribute-link">Suggest a source</Link>}>
          No sourced entries yet.
        </Notice>
      )}
      {hidden && (
        <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[60rem]"
          action={<button type="button" className="btn btn--sm" onClick={() => setPrefs({ spoilers: true })} data-testid="sheet-reveal-spoilers"><Eye aria-hidden="true" /> Reveal spoilers</button>}>
          This page covers story spoilers. Revealing switches spoilers on across the whole companion.
        </Notice>
      )}

      {page && !hidden && (
        <>
          <section className="section" data-testid="sheet-sections">
            {filled ? <EditorialContents sections={page.sections.map((s, i) => ({ title: s.heading, id: `sheet-${i}-${slugify(s.heading)}` }))} /> : <SectionHead title="What this page will cover" count={page.sections.length} />}
            <div className="editorial-flow max-w-[64rem]">
              <ExplorationPilot path={route.path} />
              {route.path === "/style/clothes" && <ClothingVariantLookup />}
              {route.path === "/guides/waink-field-routes" && <WainkFraming />}
              {page.sections.map((s, i) => (
                <section key={s.heading} id={`sheet-${i}-${slugify(s.heading)}`} className={filled ? editorialSectionClass(s.heading) : "editorial-section"} data-testid={`sheet-section-${slugify(s.heading)}`}>
                  <div className="editorial-heading">
                    <h2 className="d3">{s.heading}</h2>
                    {(!filled || !s.body?.length || (s.status && s.status !== page.status)) && <Status value={s.body?.length ? s.status || page.status : "unknown"} />}
                  </div>
                  {s.body?.length ? <Body section={s} /> : <p className="sm mute m-0">Not documented.</p>}
                  <LinkList links={s.links} id="sheet-link" />
                </section>
              ))}
            </div>
          </section>

          {page.fields && (
            <section className="section" data-testid="sheet-records">
              <SectionHead title="Entries" count={records.length} />
              {records.length === 0 ? (
                <div className="editorial-section gap-4 max-w-[64rem]" data-testid="sheet-schema">
                  <p className="body soft m-0">Fields tracked for this catalogue:</p>
                  <div className="flex flex-wrap gap-2">{["Name", ...page.fields, "Status", "Source"].map((f) => <span key={f} className="chip">{f}</span>)}</div>
                  {page.groups?.length > 0 && (
                    <>
                      <p className="d4 mt-2">Planned categories</p>
                      <div className="flex flex-wrap gap-2">{page.groups.map((g) => <span key={g} className="chip" style={{ background: "transparent", boxShadow: "inset 0 0 0 1px var(--t-550)" }}>{g}</span>)}</div>
                    </>
                  )}
                </div>
              ) : (
                <div className="grid-auto vehicle-grid">
                  {records.map((rec) => {
                    const slug = rec.slug || slugify(rec.name);
                    const facts = Object.entries(rec.fields || {}).filter(([, v]) => v).slice(0, 3);
                    const link = route.detail ? <Link to={`${route.path}/${slug}`} className="card__link" aria-label={rec.name} data-testid={`sheet-record-link-${slug}`} /> : null;
                    return (
                      <CatalogueCard key={slug} name={rec.name} image={rec.image} icon={cat(route.rkey).icon}
                        eyebrow={route.title} testId={`sheet-record-${slug}`} link={link}>
                        {rec.summary && <p className="sm soft line-clamp-2 m-0 universal-card__summary">{rec.summary}</p>}
                        <div className="universal-card__facts">
                          <Status value={rec.status || "community"} />
                          {rec.record && <span className="chip chip--on">Full record</span>}
                          {facts.map(([k, v]) => <span key={k} className="chip chip--wrapping">{k}: {v}</span>)}
                        </div>
                      </CatalogueCard>
                    );
                  })}
                </div>
              )}
            </section>
          )}
          {page.sources?.length > 0 && (
            <p className="flex flex-wrap gap-x-4 gap-y-1 mt-[calc(var(--u)*8)]" data-testid="sheet-sources">{page.sources.map((s) => <Credit key={s.url} source={s} />)}</p>
          )}
        </>
      )}

      {related.length > 0 && (
        <section className="section" data-testid="sheet-related">
          <SectionHead title="Available now" count={related.length} />
          <div className="grid-auto" style={{ "--min": "17rem" }}>{related.map((r) => <RouteCard key={r.path} route={r} small />)}</div>
        </section>
      )}
    </div>
  );
}

export function SheetRecord({ route, slug }) {
  const { page, error,mutate } = usePageDoc(route);
  const rec = page?.records?.find((x) => (x.slug || slugify(x.name)) === slug);
  const { data: full } = useApi(rec?.record ? `/records/${route.rkey}/${slug}` : null);
  const dossier = full?.slug === slug ? orderCategoryRecord(full, route.rkey || full.key) : null;
  const known = (value) => value != null && value !== "" && !/^(unknown|not documented|n\/a|—)$/i.test(String(value).trim());
  const facts = Object.entries(rec?.fields || {}).filter(([k, v]) => !(page?.fields || []).includes(k) && known(v));
  const primaryFields = (page?.fields || []).filter(f => known(rec?.fields?.[f]));
  const mediaEntity = rec ? {...rec, category: route.rkey, slug} : null;
  const cover = entityOfficialImage(mediaEntity);
  const gallery = entityDisplayGallery(mediaEntity, dossier?.gallery || [])
    .map(im => typeof im === "string" ? {src: im, alt: rec?.name} : im)
    .filter(im => im.src !== cover);
  usePage(rec ? rec.name : null, route.theme);
  if (!page && error && error.response?.status!==404)return <div className="wrap page-head"><DataUnavailable retry={()=>mutate()} /></div>;
  if (!page && !error) return <div className="wrap page-head pb-24"><Loading /></div>;
  if (!rec) {
    return (
      <div className="wrap page-head pb-24" data-testid="record-not-found">
        <Empty title="Entry not found" action={<Link to={route.path} className="btn mt-2" data-testid="record-back-link">Back to {route.title}</Link>}>
          There is no entry with this address on the {route.title} sheet yet.
        </Empty>
      </div>
    );
  }
  return (
    <article className="wrap page-head" data-testid="record-page">
      <PageHead route={route} title={rec.name} tail={rec.name} lead={rec.summary || false}>
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*7)]"><Status value={rec.status || "community"} testid="record-status" /><ShareButton /></div>
        <RecordMetrics rec={dossier} />
        <RecordNav rec={dossier} />
      </PageHead>
      <div className="grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] mt-[calc(var(--u)*12)]">
        <div className="min-w-0 grid gap-[calc(var(--u)*3)] content-start">
          {cover && <div className="card"><div className="card__media aspect-[16/10]"><Img src={cover} w={1280} alt={rec.name} className="absolute inset-0" /></div></div>}
          {rec.record && !dossier && <Loading />}
          {!cover && gallery.length > 0 && <section className="grid gap-3" aria-label="Record cover"><Gallery images={gallery.slice(0, 1)} id={gallery.length === 1 ? "sheet-record-gallery" : "sheet-record-cover"} cols="grid-cols-1" feature={false} /><p className="xs mute m-0">{gallery[0].credit || "Image © Rockstar Games"}</p></section>}
          <RecordSections rec={dossier} />
          {gallery.length > (cover ? 0 : 1) && (
            <section aria-label="Official record gallery" className="grid gap-3">
              <h2 className="h3">Gallery</h2>
              <Gallery images={cover ? gallery : gallery.slice(1)} id="sheet-record-gallery" cols={gallery.length - (cover ? 0 : 1) === 1 ? "grid-cols-1" : undefined} feature={false} />
              <p className="xs mute m-0">Image © Rockstar Games</p>
            </section>
          )}
        </div>
        <aside className="grid gap-[calc(var(--u)*3)] content-start lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)] self-start">
          {(primaryFields.length > 0 || facts.length > 0) && <dl className="grid gap-2 m-0" data-testid="record-fields">
            {primaryFields.map((f) => <div key={f} className="field sm"><dt>{f}</dt><dd>{rec.fields[f]}</dd></div>)}
            {facts.map(([k, v]) => <div key={k} className="field sm"><dt>{k}</dt><dd>{v}</dd></div>)}
          </dl>}
        </aside>
      </div>
      {(dossier || rec.source?.url) && <footer className="section" data-testid="sheet-record-sources">
        <h2 className="h2 mb-4">Sources &amp; references</h2>
        <div className="grid gap-[calc(var(--u)*3)] max-w-[64rem]">
          <RecordSource rec={dossier} />
          {!dossier && rec.source?.url && <div className="card p-[calc(var(--u)*5)] gap-3"><p className="sm soft m-0">Source for this entry</p><Credit source={rec.source} /></div>}
        </div>
      </footer>}
    </article>
  );
}

const MessageForm = ({ kind }) => {
  const [params] = useSearchParams();
  const [form, setForm] = useState({ message: "", page: params.get("page") || "", source: "", contact: "" });
  const [state, setState] = useState("idle");
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));
  const short = form.message.trim().length < 10;
  const submit = async (e) => {
    e.preventDefault();
    if (short) { setState("invalid"); return; }
    setState("sending");
    try {
      await http.post("/messages", { kind, message: form.message.trim(), page: form.page || null, source: form.source || null, contact: form.contact || null });
      setState("sent");
      toast("Message sent. Thank you.");
    } catch {
      setState("error");
    }
  };
  if (process.env.REACT_APP_STATIC_MODE === "true") return <div className="card p-[calc(var(--u)*6)]"><p>Direct messages require the live API. Report non-private corrections or issues on GitHub.</p><ReferenceLink className="btn btn--ghost" href="https://github.com/PulseBreakPT/ViceOS/issues" target="_blank" rel="noreferrer">Open GitHub issues</ReferenceLink></div>;
  if (state === "sent") {
    return (
      <div className="card p-[calc(var(--u)*6)] gap-3" role="status" data-testid="message-sent">
        <h2 className="d3">Sent</h2>
        <p className="sm soft m-0">Thank you. Your message is stored with the companion and will be read.</p>
        <button type="button" className="btn btn--ghost btn--sm w-fit" onClick={() => { setForm({ message: "", page: "", source: "", contact: "" }); setState("idle"); }} data-testid="message-again">Send another</button>
      </div>
    );
  }
  return (
    <form className="card p-[calc(var(--u)*6)] gap-[calc(var(--u)*4)]" onSubmit={submit} noValidate data-testid="message-form">
      <h2 className="d3">{kind === "correction" ? "Send a correction" : "Send a message"}</h2>
      {kind === "correction" && (
        <label><span className="label">Page address</span><input className="input" value={form.page} onChange={set("page")} maxLength={300} placeholder="/garage/vehicles/…" data-testid="message-page-input" /></label>
      )}
      <label>
        <span className="label">{kind === "correction" ? "What is wrong?" : "Your message"}</span>
        <textarea className="textarea" value={form.message} onChange={set("message")} maxLength={4000} required aria-invalid={state === "invalid" && short} aria-describedby="message-help" data-testid="message-text-input" />
        <span id="message-help" className={`xs block mt-2 ${state === "invalid" && short ? "text-[#f4717c]" : "mute"}`} data-testid="message-help">At least 10 characters.</span>
      </label>
      {kind === "correction" && (
        <label><span className="label">Source link (optional)</span><input className="input" type="url" value={form.source} onChange={set("source")} maxLength={500} placeholder="https://" data-testid="message-source-input" /></label>
      )}
      <label><span className="label">How to reach you (optional)</span><input className="input" value={form.contact} onChange={set("contact")} maxLength={200} placeholder="Email or handle" data-testid="message-contact-input" /></label>
      {state === "error" && <p className="sm m-0 text-[#f4717c]" role="alert" data-testid="message-error">The message could not be sent. Check your connection and try again.</p>}
      <button type="submit" className="btn w-fit" disabled={state === "sending"} data-testid="message-submit"><Send aria-hidden="true" /> {state === "sending" ? "Sending…" : "Send"}</button>
    </form>
  );
};

export function Article({ route }) {
  usePage(route.title, route.theme);
  const { page,error,mutate } = usePageDoc(route);
  return (
    <article className="wrap page-head" data-testid="article-page">
      <PageHead route={route} />
      {!page ? (error ? <DataUnavailable retry={()=>mutate()} /> : <Loading />) : (
        <div className="grid gap-[calc(var(--u)*12)] lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] mt-[calc(var(--u)*14)]">
          <div className="content-start prose min-w-0" data-testid="article-body">
            <EditorialContents sections={page.sections.map((s, i) => ({ title: s.heading, id: `article-${i}-${slugify(s.heading)}` }))} />
            <div className="editorial-flow">
              <ExplorationPilot path={route.path} />
            {page.sections.map((s, i) => (
              <section key={s.heading} id={`article-${i}-${slugify(s.heading)}`} className={editorialSectionClass(s.heading)} data-testid={`article-section-${slugify(s.heading)}`}>
                <h2 className="lead">{s.heading}</h2>
                <Body section={s} />
                <LinkList links={s.links} id="article-link" />
              </section>
            ))}
            </div>
          </div>
          <aside className="grid gap-[calc(var(--u)*3)] content-start lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)] self-start">
            {route.form && <MessageForm kind={route.form} />}
            <div className="card p-[calc(var(--u)*5)] gap-3" data-testid="article-aside">
              <Status value="unknown" label="Unofficial fan project" />
              <p className="sm soft m-0">GTA VI Companion is not affiliated with, endorsed by or sponsored by Rockstar Games or Take-Two Interactive.</p>
              {page.updated && <p className="xs mute m-0">Updated {page.updated}</p>}
            </div>
          </aside>
        </div>
      )}
    </article>
  );
}

export function Notes({ route }) {
  const { page } = usePageDoc(route);
  const sections = (page?.sections || []).filter((s) => s.body?.length);
  if (!sections.length) return null;
  return (
    <section className="wrap section" data-testid="page-notes">
      <SectionHead title="Notes" count={sections.length} />
      <div className="editorial-flow max-w-[64rem]">
        {sections.map((s) => (
          <section key={s.heading} className={editorialSectionClass(s.heading)}>
            <div className="editorial-heading"><h2 className="d3">{s.heading}</h2>{s.status && <Status value={s.status} />}</div>
            <Body section={s} />
            <LinkList links={s.links} id="notes-link" />
          </section>
        ))}
      </div>
    </section>
  );
}
