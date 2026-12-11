import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Pause, Play, X } from "lucide-react";
import { rs } from "@/lib/api";

const AudioCtx = createContext(null);
export const useAudio = () => useContext(AudioCtx);

export const AudioProvider = ({ children }) => {
  const ref = useRef(null);
  const [station, setStation] = useState(null);
  const [playing, setPlaying] = useState(false);

  const play = useCallback((s, at) => {
    const a = ref.current;
    const src = rs(s.preview);
    if (!src) return;
    if (a.dataset.slug !== s.slug) {
      a.src = src;
      a.dataset.slug = s.slug;
      setStation(s);
    }
    if (at != null) a.currentTime = at;
    a.play().catch(() => setPlaying(false));
  }, []);
  const toggle = useCallback(() => {
    const a = ref.current;
    if (a.paused) a.play().catch(() => setPlaying(false));
    else a.pause();
  }, []);
  const stop = useCallback(() => {
    const a = ref.current;
    a.pause();
    a.removeAttribute("src");
    a.dataset.slug = "";
    setStation(null);
  }, []);

  const value = useMemo(() => ({ station, playing, play, toggle, stop }), [station, playing, play, toggle, stop]);
  return (
    <AudioCtx.Provider value={value}>
      {children}
      <audio ref={ref} preload="none" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onEnded={() => setPlaying(false)} data-testid="radio-audio-element" />
    </AudioCtx.Provider>
  );
};

export const StationButton = ({ station, className = "icon-btn", label }) => {
  const { station: current, playing, play, toggle } = useAudio();
  const active = current?.slug === station.slug && playing;
  if (!rs(station.preview)) return null;
  const onClick = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (current?.slug === station.slug) toggle();
    else play(station);
  };
  return (
    <button type="button" className={className} onClick={onClick} aria-label={`${active ? "Pause" : "Play"} ${station.name} preview`} data-testid={`station-play-${station.slug}`}>
      {active ? <Pause /> : <Play />}
      {label && <span>{active ? "Pause preview" : label}</span>}
    </button>
  );
};

export const AudioBar = () => {
  const { station, playing, toggle, stop } = useAudio();
  useEffect(() => {
    document.documentElement.style.setProperty("--audio-h", station ? "calc(var(--u) * 21)" : "0px");
  }, [station]);
  return (
    <AnimatePresence>
      {station && (
        <motion.div className="audio-bar" role="region" aria-label="Radio preview player" data-testid="audio-bar"
          initial={{ y: 140, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 140, opacity: 0 }} transition={{ duration: 0.5, ease: [0.32, 0.72, 0, 1] }}>
          <button type="button" className="audio-bar__art" onClick={toggle} aria-label={playing ? "Pause preview" : "Play preview"} data-testid="audio-bar-toggle">
            <img src={rs(station.art, 160)} alt="" />
            <span>{playing ? <Pause /> : <Play />}</span>
          </button>
          <div className="min-w-0 flex-1">
            <p className="d4 truncate !text-white" data-testid="audio-bar-station">{station.name}</p>
            <p className="xs soft truncate">{station.genre} • {station.hosts}</p>
          </div>
          <button type="button" className="icon-btn icon-btn--sm" onClick={stop} aria-label="Close player" data-testid="audio-bar-close"><X /></button>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
