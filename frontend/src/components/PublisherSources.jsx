import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

const PublisherScope = createContext(null);
const ROCKSTAR_HOSTS = new Set([
  "rockstargames.com", "www.rockstargames.com", "support.rockstargames.com", "store.rockstargames.com",
]);

export function publisherSource(href) {
  try {
    const url = new URL(href);
    if (url.protocol !== "https:" || url.port || url.username || url.password || !ROCKSTAR_HOSTS.has(url.hostname)) return null;
    for (const key of [...url.searchParams.keys()]) {
      if (/^(utm_.+|trk)$/i.test(key)) url.searchParams.delete(key);
    }
    const host = url.hostname;
    const provider = host === "support.rockstargames.com" ? "Rockstar Support" : host === "store.rockstargames.com" ? "Rockstar Store" : "Rockstar Games";
    return { href: url.href, provider };
  } catch {
    return null;
  }
}

function fallbackLabel(url) {
  const part = new URL(url).pathname.split("/").filter(Boolean).at(-1);
  if (!part || part === "VI") return "GTA VI";
  if (/^[a-z0-9]{10,}$/i.test(part) && /\d/.test(part)) return "Official article";
  return part.replace(/-+/g, " ").replace(/^./, c => c.toUpperCase());
}

export function ReferenceLink({ href, children, sourceLabel, ...props }) {
  const register = useContext(PublisherScope);
  const publisher = useMemo(() => publisherSource(href), [href]);
  const label = sourceLabel || (typeof children === "string" ? children : null);
  const sourceTitle = typeof props.title === "string" ? props.title : null;
  const testId = props["data-testid"];
  useEffect(() => {
    if (!publisher || !register) return;
    return register({ ...publisher, label: label || fallbackLabel(publisher.href), note: sourceTitle, testId });
  }, [register, publisher, label, sourceTitle, testId]);
  if (publisher && register) return null;
  return <a href={href} {...props}>{children}</a>;
}

export function PublisherSources({ children }) {
  const [claims, setClaims] = useState(() => new Map());
  const register = useCallback((claim) => {
    const token = Symbol();
    setClaims(previous => new Map(previous).set(token, claim));
    return () => setClaims(previous => {
      if (!previous.has(token)) return previous;
      const next = new Map(previous);
      next.delete(token);
      return next;
    });
  }, []);
  const citations = useMemo(() => {
    const byURL = new Map();
    for (const claim of claims.values()) {
      const known = byURL.get(claim.href);
      if (known) {
        if (claim.note) known.notes.add(claim.note);
        if (!known.testId && claim.testId) known.testId = claim.testId;
      } else {
        byURL.set(claim.href, { ...claim, notes: new Set(claim.note ? [claim.note] : []) });
      }
    }
    return [...byURL.values()];
  }, [claims]);
  const singleProvider = citations.length && citations.every(s => s.provider === citations[0].provider) ? citations[0].provider : "";
  return (
    <PublisherScope.Provider value={register}>
      {children}
      {citations.length > 0 && (
        <aside className="wrap mt-8 mb-6" aria-label="Rockstar sources" data-testid="publisher-sources">
          <p className="xs soft m-0 leading-relaxed">
            {citations.length === 1 ? "Source: " : "Sources: "}{singleProvider && citations.every(s => !s.label.startsWith(singleProvider)) ? `${singleProvider} · ` : ""}
            {citations.map((s, i) => <span key={s.href}>
              {i > 0 && " · "}
              <a className="credit" href={s.href} target="_blank" rel="noopener noreferrer"
                data-testid={s.testId} title={s.notes.size ? [...s.notes].join(" · ") : undefined}>
                {s.label === s.provider ? `${s.provider} — ${fallbackLabel(s.href)}` : s.label}
              </a>
            </span>)}
          </p>
        </aside>
      )}
    </PublisherScope.Provider>
  );
}
