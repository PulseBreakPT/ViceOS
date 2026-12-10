import { useState } from "react";
import { useApi } from "@/lib/api";
import { ChoicePicker } from "@/components/ChoicePicker";
import { BEST_TIER_SORT, BEST_TIER_LABEL, sortByOverallTier } from "@/lib/rankingPalette.mjs";
export const isEquipment = category => ["vehicles","weapons"].includes(category);
export function useTierSort(category) {
  const [sort,setSort] = useState("default");
  const {data} = useApi(sort === BEST_TIER_SORT && isEquipment(category) ? `/tiers/${category}?by=overall` : null, {keepPreviousData:false});
  return {sort,setSort,items: rows => sort === BEST_TIER_SORT && data ? sortByOverallTier(rows,{[category]:data}) : rows};
}
export function TierSort({value,onChange,id="tier-sort"}) {
  return <ChoicePicker label="Sort by" value={value} onChange={onChange} testId={id}
    options={[["default","Featured order"],[BEST_TIER_SORT,BEST_TIER_LABEL]]} />;
}
