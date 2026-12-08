import { Link, useLocation } from "react-router-dom";
import { SECTION_ICONS } from "@/lib/categories";
import { resolve, useManifest } from "@/lib/routes";

export const Rail = () => {
  const m = useManifest();
  const { pathname } = useLocation();
  if (!m) return null;
  const here = resolve(pathname);
  const current = (here.route || here.parent)?.section;
  return (
    <nav className="rail-nav glass" aria-label="Sections" data-testid="site-rail">
      {m.sections.map((s) => {
        const Icon = SECTION_ICONS[s.id];
        return (
          <Link key={s.id} to={s.hub} className={current === s.id && pathname !== "/" ? "is-active" : ""} aria-label={s.label} aria-current={current === s.id ? "true" : undefined} data-testid={`rail-${s.id}`}>
            <Icon aria-hidden="true" /><span>{s.label}</span>
          </Link>
        );
      })}
    </nav>
  );
};
