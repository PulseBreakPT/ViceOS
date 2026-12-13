import { useEffect, useMemo, useRef, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Link, useLocation } from "react-router-dom";
import { ArrowLeft, ChevronDown, ChevronRight, Eye, EyeOff, Heart, Search, Sparkles, X } from "lucide-react";
import { NAV_GROUPS, navigationModel, initialNavigation, quickLinks, recentPages, navLocation } from "@/lib/navigation2.mjs";
import { useFavorites, useHistory, usePrefs, useStored } from "@/lib/store";
import { tid, resolve, useManifest } from "@/lib/routes";
import "@/global-navigation.css";
import { Mark } from "@/components/layout/Header";
import { PlatformToggle } from "@/components/kit";
import { InstallMenuAction } from "@/components/layout/InstallPromotion";

const LinkRows = ({ entries, pathname, onPick, prefix = "menu" }) => (
  <ul className="menu-list nav2-links">
    {entries.map(r => <li key={r.path}>
      <Link to={r.path} onClick={onPick} className={pathname === r.path ? "is-active" : ""}
        aria-current={pathname === r.path ? "page" : undefined} data-nav-path={r.path} data-testid={`${prefix}-link-${tid(r.path)}`}>
        <span>{r.title}{r.spoiler&&<small className="nav2-spoiler"> · Spoilers</small>}</span><ChevronRight aria-hidden="true" />
      </Link>
    </li>)}
  </ul>
);

export const Menu = ({ open, onOpenChange, onSearch, onCloseAutoFocus, requestedGroup }) => {
  const m = useManifest();
  const { pathname } = useLocation();
  const [prefs, setPrefs] = usePrefs();
  const [memory, setMemory] = useStored("vi.navigation.group", null);
  const { items: history } = useHistory();
  const { favs } = useFavorites();
  const [selection, setSelection] = useState({group:null,topic:null});
  const [expanded, setExpanded] = useState({});
  const panel = useRef(null);
  const root = useRef(null);
  const groups = useMemo(()=>navigationModel(m,true),[m]);
  const ready=Boolean(m);
  useEffect(()=>{
    if(open&&ready){setSelection(initialNavigation(m,pathname,memory,requestedGroup));setExpanded({});}
    // Keep an explicit selection while the dialog is open, including storage updates.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[open,pathname,requestedGroup,ready]);
  const close=()=>onOpenChange(false);
  const choose=(group,topic=null)=>{
    setSelection({group,topic});
    setExpanded({});
    if(group)setMemory(group);
    requestAnimationFrame(()=>{const target=group?panel:root; target.current?.focus({preventScroll:true}); target.current?.closest(".menu")?.scrollTo({top:0});});
  };
  if(!m)return null;
  const group=groups.find(g=>g.id===selection.group);
  const here=resolve(pathname);
  const current=navLocation(here.route||here.parent);
  const quick=quickLinks(m,history,favs,pathname,prefs.spoilers);
  const recent=recentPages(m,history,pathname,prefs.spoilers);
  const remembered=NAV_GROUPS.find(g=>g.id===memory);
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Content className="menu nav2" onCloseAutoFocus={onCloseAutoFocus} aria-describedby={undefined} data-testid="site-menu">
          <Dialog.Title className="sr-only">Site menu</Dialog.Title>
          <div className="wrap">
            <div className="menu__bar nav2-bar">
              <Mark onClick={close} testid="menu-home-link" />
              <div className="flex items-center gap-3">
                <Link to="/sitemap" onClick={close} className="nav2-all-pages" data-testid="menu-sitemap-link">All pages</Link>
                <button type="button" className="icon-btn" onClick={()=>{close();onSearch();}} aria-label="Search the companion" data-testid="menu-search-button"><Search /></button>
                <Dialog.Close className="icon-btn" aria-label="Close menu" data-testid="menu-close-button"><X /></Dialog.Close>
              </div>
            </div>
            <div className="nav2-layout" data-group-open={Boolean(group)}>
              <div className="nav2-root" ref={root} tabIndex={-1}>
                <nav aria-label="Primary" className="menu-nav menu-nav--compact">
                  <ul className="list-none m-0 p-0">
                    <li><Link to="/" onClick={close} className={pathname==="/"?"is-active":""} aria-current={pathname==="/"?"page":undefined} data-nav-path="/" data-testid="menu-link-home">Home</Link></li>
                    {groups.map(g=><li key={g.id}>
                      <button type="button" onClick={()=>choose(g.id)} aria-expanded={group?.id===g.id} aria-controls="nav2-panel" className={group?.id===g.id?"is-active":""} data-testid={`menu-group-${g.id}`}>
                        <span>{g.label}</span><small className="nav3-group-count">{g.topics.reduce((n,t)=>n+t.routes.length,Number(Boolean(g.overview)))}</small><ChevronRight aria-hidden="true"/>
                      </button>
                    </li>)}
                  </ul>
                </nav>
                <div className="nav2-quick">
                  <p className="d4 m-0">Quick access</p>
                  <div className="flex flex-wrap gap-2">
                    {quick.map(r=><Link className="chip" to={r.path} onClick={close} key={r.path} data-testid={`nav-quick-${tid(r.path)}`}>{r.title}</Link>)}
                    <Link to="/favorites" className="chip" onClick={close}><Heart aria-hidden="true"/> Favorites</Link>
                  </div>
                  {remembered&&<button type="button" className="btn btn--ghost btn--sm w-fit" onClick={()=>choose(remembered.id)} data-testid="nav-resume-group">Continue browsing {remembered.label}</button>}
                </div>
              </div>
              <section id="nav2-panel" className="nav2-panel" ref={panel} tabIndex={-1} data-testid="menu-panel" aria-label={group?.label||"Explore ViceOS"}>
                {group ? <>
                  <button type="button" className="nav2-back btn btn--ghost btn--sm" onClick={()=>choose(null)} data-testid="nav-back"><ArrowLeft aria-hidden="true"/> All categories</button>
                  <h2 className="d3 m-0">{group.label}</h2>
                  {group.overview&&<Link to={group.overview.path} onClick={close} className="btn btn--ghost btn--sm w-fit" data-nav-path={group.overview.path} data-testid={`nav-overview-${group.id}`}>Open {group.overview.title}<ChevronRight aria-hidden="true"/></Link>}
                  <div className="nav3-topics">
                    {group.topics.map(t=>{
                      const openAll=expanded[t.id] ?? (current?.group===group.id && current.topic===t.id);
                      const visible=openAll?t.routes:t.routes.slice(0,3);
                      return <section className="nav3-topic" key={t.id} aria-label={t.label}>
                        <h3 className="h3 m-0">{t.label} <small className="nav3-group-count">{t.routes.length}</small></h3>
                        <LinkRows entries={visible} pathname={pathname} onPick={close}/>
                        {t.routes.length>3&&<button type="button" className="nav3-more" aria-expanded={Boolean(openAll)} onClick={()=>setExpanded(old=>({...old,[t.id]:!openAll}))} data-testid={`nav-topic-${t.id}`}>
                          {openAll?"Show fewer":`See all ${t.routes.length} pages`} <ChevronDown aria-hidden="true"/>
                        </button>}
                      </section>;
                    })}
                  </div>
                </>:<div className="nav2-recent">
                  <h2 className="d3 m-0">{recent.length?"Recently viewed":"Find anything"}</h2>
                  {recent.length?<LinkRows entries={recent} pathname={pathname} onPick={close} prefix="nav-recent"/>:<p className="soft">Choose a category or search the companion.</p>}
                  {recent.length>0&&<Link to="/account/history" className="btn btn--ghost btn--sm w-fit" onClick={close}>View history</Link>}
                </div>}
              </section>
            </div>
            <div className="nav2-footer flex flex-wrap items-center gap-3 pb-[calc(var(--u)*6)]" data-testid="menu-preferences">
              <button type="button" className="chip" aria-pressed={prefs.spoilers} onClick={()=>setPrefs({spoilers:!prefs.spoilers})} data-testid="pref-spoilers-toggle">{prefs.spoilers?<Eye aria-hidden="true"/>:<EyeOff aria-hidden="true"/>} Spoilers {prefs.spoilers?"shown":"hidden"}</button>
              <details className="nav2-settings"><summary className="chip cursor-pointer">Preferences</summary><div className="flex flex-wrap gap-2 mt-3">
                <button type="button" className="chip" aria-pressed={prefs.motion} onClick={()=>setPrefs({motion:!prefs.motion})} data-testid="pref-motion-toggle"><Sparkles aria-hidden="true"/> Motion {prefs.motion?"on":"off"}</button>
                <PlatformToggle/><InstallMenuAction/>
              </div></details>
              <span className="xs soft">Spoiler pages remain listed with a warning. Content and search follow your spoiler preference.</span>
            </div>
            <p className="xs mute max-w-[70ch] pb-6 m-0">Unofficial fan project. Preferences, favorites and browsing history stay on this device.</p>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};
