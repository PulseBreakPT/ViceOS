import { useState } from "react";

export const VehiclePhoto = ({ slug, name }) => {
  const [shown, setShown] = useState(false);
  if (!/^[a-z0-9-]+$/.test(slug)) return null;
  const src = `https://gtatown.com/embed/w/vehicle/${slug}?theme=dark`;
  return (
    <section className="card p-[calc(var(--u)*4)] grid gap-3" aria-label="Vehicle photo" data-testid="vehicle-photo">
      {shown ? (
        <iframe src={src} title={`${name} photo and vehicle card on GTA Town`}
          className="w-full rounded-xl border-0" style={{ height: "min(650px, calc(56.25vw + 330px))" }}
          loading="lazy" referrerPolicy="no-referrer" sandbox="allow-popups allow-popups-to-escape-sandbox"
          data-testid="vehicle-photo-frame" />
      ) : (
        <button type="button" className="btn justify-self-start" onClick={() => setShown(true)}
          data-testid="show-vehicle-photo">Show vehicle photo</button>
      )}
      <p className="xs mute m-0">
        Photo and vehicle card hosted by GTA Town.{" "}
        <a className="credit" href={src} target="_blank" rel="noopener noreferrer">Open on GTA Town</a>
      </p>
    </section>
  );
};
