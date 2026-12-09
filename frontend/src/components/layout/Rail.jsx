import { useLocation } from "react-router-dom";
import { SECTION_ICONS } from "@/lib/categories";
import { menuGroupFor, MENU_GROUPS } from "@/lib/menuGroups";
import { resolve, useManifest } from "@/lib/routes";

export const Rail = ({ onGroup }) => {
  const manifest = useManifest();
  const { pathname } = useLocation();
  if (!manifest) return null;
  const here = resolve(pathname);
  const current = menuGroupFor(here.route || here.parent);
  return (
    <nav className="rail-nav glass" aria-label="Sections" data-testid="site-rail">
      {MENU_GROUPS.map(group => {
        const Icon = SECTION_ICONS[group.id];
        const active = pathname !== "/" && current === group.id;
        return (
          <button key={group.id} type="button" onClick={() => onGroup(group.id)} className={active ? "is-active" : ""}
            aria-label={group.label} aria-haspopup="dialog" aria-current={active ? "true" : undefined} data-testid={`rail-${group.id}`}>
            <Icon aria-hidden="true" /><span aria-hidden="true">{group.label}</span>
          </button>
        );
      })}
    </nav>
  );
};
