import { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { pushHistory } from "@/lib/store";

export const usePage = (title, theme = "indigo") => {
  const { pathname } = useLocation();
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
  useEffect(() => {
    document.title = title ? `${title} — GTA VI Companion (Unofficial)` : "GTA VI Companion — Unofficial Fan Encyclopedia";
    if (title && title !== "Page not found") pushHistory({ path: pathname, title });
  }, [title, pathname]);
};
