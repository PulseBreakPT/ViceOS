import { useId, useState } from "react";
import { reviewedPhotoWidget } from "@/lib/vehiclePhoto.mjs";

export function VehiclePhoto({ entity, record }) {
  const [open, setOpen] = useState(false);
  const frameId = useId();
  const url = reviewedPhotoWidget(entity, record);
  if (!url) return null;
  return <section className="card p-[calc(var(--u)*5)] gap-3" aria-label="Vehicle photo" data-testid="vehicle-photo-card">
    <h2 className="h3">Vehicle photo</h2>
    <p className="sm soft m-0">Open the matching GTA Town card to see this exact model. It includes the source’s own photo credit.</p>
    <div className="flex flex-wrap items-center gap-3">
      <button type="button" className="btn btn--ghost" aria-expanded={open} aria-controls={frameId}
        onClick={() => setOpen(v => !v)}>{open ? "Hide vehicle photo" : "Show vehicle photo"}</button>
      <a className="credit" href={url} target="_blank" rel="noopener noreferrer">Open card on GTA Town</a>
    </div>
    <div id={frameId} hidden={!open}>
      {open && <iframe src={url} title={entity.name + " — GTA Town vehicle card"} referrerPolicy="no-referrer"
        sandbox="allow-scripts" loading="lazy" style={{ width:"100%", height:"470px", border:0, borderRadius:"var(--radius)" }} />}
    </div>
  </section>;
}
