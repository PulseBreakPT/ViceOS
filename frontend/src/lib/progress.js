import { useMemo } from "react";
import { useApi } from "@/lib/api";
import { useProgress } from "@/lib/store";
import { completionFromIndex } from "./pageIntelligence.mjs";
export { PIN_GROUPS, foundKey } from "./pageIntelligence.mjs";

// Stored marks without the internal migration flag every visitor carries.
export const markedCount = (done) => Object.keys(done).filter((k) => !k.startsWith("migration:")).length;

// Count only actual catalogue identities and pins; obsolete marks are preserved
// locally, but never counted as completed content in a newer catalogue.
export const useCompletion = () => {
  const { data: index } = useApi("/progress-index");
  const { done } = useProgress();
  return useMemo(()=>completionFromIndex(index,done),[index,done]);
};
