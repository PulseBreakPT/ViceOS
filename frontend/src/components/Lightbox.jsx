import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { ChevronLeft, ChevronRight, X } from "lucide-react";
import { rs } from "@/lib/api";
import { Img } from "@/components/kit";

export const Lightbox = ({ images, index, onIndex, onCloseAutoFocus }) => {
  const open = index != null;
  const img = open ? images[index] : null;
  const move = (d) => onIndex((index + d + images.length) % images.length);
  const onKey = (e) => {
    if (e.key === "ArrowRight") move(1);
    if (e.key === "ArrowLeft") move(-1);
  };
  return (
    <Dialog.Root open={open} onOpenChange={(o) => !o && onIndex(null)}>
      <Dialog.Portal>
        <Dialog.Overlay className="scrim" />
        <Dialog.Content className="lightbox" onCloseAutoFocus={onCloseAutoFocus} onKeyDown={onKey} aria-describedby={undefined} data-testid="lightbox">
          <div className="flex items-center justify-between gap-4">
            <div className="min-w-0">
              <Dialog.Title className="sm soft truncate m-0">{img?.mediaTitle || img?.alt || "Image"}</Dialog.Title>
              {img?.caption && <p className="xs soft m-0 mt-1" data-testid="lightbox-caption">{img.caption}</p>}
              {img?.mediaWidth && img?.mediaHeight && <p className="xs mute m-0 mt-1" data-testid="lightbox-dimensions">{img.mediaWidth} × {img.mediaHeight}</p>}
            </div>
            <div className="flex items-center gap-3">
              <span className="xs mute tabular-nums" data-testid="lightbox-counter">{open ? index + 1 : 0} / {images.length}</span>
              <Dialog.Close className="icon-btn" aria-label="Close image" data-testid="lightbox-close"><X /></Dialog.Close>
            </div>
          </div>
          <div className="relative min-h-0 h-full">
            {img && <img key={img.src} src={rs(img.src, 1920)} alt={img.caption || img.alt || ""} className="absolute inset-0 w-full h-full object-contain rise" data-testid="lightbox-image" />}
          </div>
          <div className="flex items-center justify-between gap-4">
            <span className="credit">Image © Rockstar Games</span>
            {images.length > 1 && (
              <div className="flex gap-2">
                <button type="button" className="icon-btn" onClick={() => move(-1)} aria-label="Previous image" data-testid="lightbox-prev"><ChevronLeft /></button>
                <button type="button" className="icon-btn" onClick={() => move(1)} aria-label="Next image" data-testid="lightbox-next"><ChevronRight /></button>
              </div>
            )}
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};

export const Gallery = ({ images, id = "gallery", cols = "grid-cols-2 lg:grid-cols-3", feature = true, editorial = false }) => {
  const [index, setIndex] = useState(null);
  const imageFocus = useDialogReturnFocus();
  const list = images.map((im) => (typeof im === "string" ? { src: im, alt: "" } : im));
  return (
    <>
      <div className={`grid ${editorial ? "media-editorial-grid" : "gap-[calc(var(--u)*3)]"} ${cols}`} data-testid={id}>
        {list.map((im, i) => (
          <button key={im.src} type="button" className={editorial ? "media-editorial-card" : `shot ${feature && i % 5 === 0 ? "col-span-2" : ""}`} onClick={(event) => { imageFocus.remember(event.currentTarget); setIndex(i); }} aria-haspopup="dialog"
            aria-label={`Open image ${i + 1}${im.mediaTitle || im.alt ? `: ${im.mediaTitle || im.alt}` : ""}`} data-testid={`${id}-item-${i}`}>
            {editorial ? (
              <>
                <span className="media-editorial-card__image">
                  <Img src={im.src} w={960} alt={im.caption || im.alt} className="w-full h-full object-cover" />
                </span>
                <span className="media-editorial-card__body">
                  <span className="media-editorial-card__title">{im.mediaTitle || im.alt || `Screenshot ${i + 1}`}</span>
                  {im.mediaWidth && im.mediaHeight && <span className="media-editorial-card__meta">{im.mediaWidth} × {im.mediaHeight}</span>}
                </span>
              </>
            ) : <Img src={im.src} w={feature && i % 5 === 0 ? 1280 : 720} alt={im.caption || im.alt} className="w-full h-full object-cover" />}
          </button>
        ))}
      </div>
      <Lightbox images={list} index={index} onIndex={setIndex} onCloseAutoFocus={imageFocus.restore} />
    </>
  );
};
