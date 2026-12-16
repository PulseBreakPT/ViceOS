import { useLocation } from "react-router-dom";
import { SECTION_ICONS } from "@/lib/categories";
import { NAV_GROUPS, navLocation } from "@/lib/navigation2.mjs";
import { resolve, useManifest } from "@/lib/routes";

export const Rail = ({ onGroup }) => {
  const m=useManifest();
  const {pathname}=useLocation();
  if(!m)return null;
  const here=resolve(pathname);
  const current=navLocation(here.route||here.parent)?.group;
  return <nav className="rail-nav glass nav2-rail" aria-label="Sections" data-testid="site-rail">
    {NAV_GROUPS.filter(g=>g.id!=="account").map(g=>{
      const Icon=SECTION_ICONS[g.id === "site" ? "tools" : g.id]||SECTION_ICONS.site;
      return <button key={g.id} type="button" onClick={e=>onGroup(e,g.id)} className={current===g.id?"is-active":""}
        aria-label={g.label} aria-current={current===g.id?"true":undefined} aria-haspopup="dialog" data-testid={`rail-${g.id}`}>
        <Icon aria-hidden="true"/><span>{g.label}</span>
      </button>;
    })}
  </nav>;
};
