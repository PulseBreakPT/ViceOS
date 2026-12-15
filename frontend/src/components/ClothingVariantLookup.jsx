import { useState } from "react";
import { Link } from "react-router-dom";
import { findClothingVariants } from "@/lib/clothingVariantLookup.mjs";

export default function ClothingVariantLookup() {
  const [query, setQuery] = useState("");
  const [character, setCharacter] = useState("all");
  const results = findClothingVariants(query, character);
  return (
    <section className="section" aria-labelledby="clothing-variant-heading" data-testid="clothing-variant-lookup">
      <h2 id="clothing-variant-heading">Find an exact clothing variant</h2>
      <p>These are sourced examples, not the full catalogue. Prices are what the source saw in the game. Check your rack and character before buying.</p>
      <div className="flex flex-wrap gap-3">
        <label><span className="label">Item or colour</span><input className="input" type="search" maxLength={120} value={query} onChange={(e) => setQuery(e.target.value)} placeholder="e.g. Manatees or Paisley" /></label>
        <label><span className="label">Character</span><select className="input" value={character} onChange={(e) => setCharacter(e.target.value)}>
          <option value="all">All, including unconfirmed</option><option value="Jason">Jason</option><option value="Lucia">Lucia</option>
        </select></label>
      </div>
      <p role="status">{results.length}{results.length === 1 ? " documented variant" : " documented variants"}</p>
      {results.length ? <ul className="space-y-3">
        {results.map((row) => <li key={row.id}>
          <strong>{row.name} · {row.variant}</strong>
          <div>{row.store} · {row.prompt}</div>
          <div>{row.character ?? "Character unconfirmed"} · ${row.price} shown{row.was != null ? ` (${"$"}${row.was} before discount in the capture)` : ""}{row.edition ? ` · ${row.edition}` : ""}</div>
          <a href={row.source} target="_blank" rel="noopener noreferrer">{row.sourceLabel}</a>
        </li>)}
      </ul> : <p>No documented match. Try just the item name or select all characters.</p>}
      <Link to="/style/stores">Browse clothing stores on ViceOS</Link>
    </section>
  );
}
