// Display-only upstream transport. It never writes a dataset, uses a mirror,
// embeds a secret, or sends the visited ViceOS route or spoiler preferences.
const ORIGIN = "https://gtatown.com";
const SOURCE = ORIGIN + "/creators/data/";
const MAX_BYTES = 2 * 1024 * 1024;
const MAX_ENTRIES = 1500;
const DAY = 86400 * 1000;
const MONTH = 30 * DAY;

const definition = (path, strings, numbers, booleans) => ({ path, strings, numbers, booleans });
const schemas = Object.freeze({
  vehicles: definition("/garage/vehicles/", ["manufacturer", "summary", "type", "class", "drivetrain", "real_life", "edition"], ["speed", "acceleration", "handling", "offroad", "strength", "top_speed_mph", "seats", "price"], ["spoiler"]),
  weapons: definition("/garage/weapons/", ["manufacturer", "summary", "class", "edition", "unlock", "attachments", "real_life"], ["damage", "fire_rate", "accuracy", "range", "clip_size", "price"], ["spoiler"]),
  missions: definition(null, ["chapter", "protagonist", "summary"], ["order"], ["spoiler"]),
  trophies: definition(null, ["description", "grade"], ["gamerscore"], ["spoiler", "missable", "hidden"]),
  cheats: definition("/cheats/", ["category", "effect", "inputs", "hold", "phone_number"], [], ["spoiler", "disables_trophies", "disables_saving"]),
  challenges: definition(null, ["category", "requirement"], ["target"], ["spoiler", "missable", "quick_win"])
});

export const GTA_TOWN_CATEGORIES = Object.freeze(Object.keys(schemas));
const hasOwn = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
const unavailable = () => new Error("GTA Town catalogue unavailable or out of date");

const schemaFor = (category) => {
  if (!hasOwn(schemas, category)) throw unavailable();
  return schemas[category];
};

function validateDocument(category, document, now) {
  const schema = schemaFor(category);
  const updated = document?.updated;
  const time = typeof updated === "string" && /^\d{4}-\d{2}-\d{2}$/.test(updated) ? Date.parse(updated + "T00:00:00Z") : NaN;
  if (!Number.isFinite(time) || new Date(time).toISOString().slice(0, 10) !== updated || now - time > MONTH || time - now > DAY) {
    throw unavailable();
  }
  if (!Array.isArray(document.entries) || !document.entries.length || document.entries.length > MAX_ENTRIES || document.count !== document.entries.length) throw unavailable();

  const slugs = new Set();
  return document.entries.map((row) => {
    if (!row || typeof row !== "object" || typeof row.slug !== "string" || !/^[a-z0-9][a-z0-9-]{0,179}$/.test(row.slug) || slugs.has(row.slug)
      || typeof row.name !== "string" || !row.name.trim() || row.name.length > 300 || typeof row.url !== "string" || row.url.length > 1000) throw unavailable();
    const url = new URL(row.url);
    const tail = url.pathname.replace(/\/$/, "").split("/").at(-1);
    if (url.origin !== ORIGIN || url.username || url.password || url.search || url.hash
      || tail !== row.slug || (schema.path && !url.pathname.startsWith(schema.path))) throw unavailable();
    slugs.add(row.slug);
    for (const key of schema.strings) if (!hasOwn(row, key) || (row[key] !== null && (typeof row[key] !== "string" || row[key].length > 16000))) throw unavailable();
    for (const key of schema.numbers) if (!hasOwn(row, key) || (row[key] !== null && !Number.isFinite(row[key]))) throw unavailable();
    for (const key of schema.booleans) if (typeof row[key] !== "boolean") throw unavailable();
    // Only the fields the page uses are retained, with a followable record credit.
    const fields = [...schema.strings, ...schema.numbers, ...schema.booleans];
    return { slug: row.slug, name: row.name, source: {name: "GTA Town", licence: "Data: GTA Town", url: url.href},
      ...Object.fromEntries(fields.map((key) => [key, row[key]])) };
  });
}

async function readJson(response) {
  if (!response.ok || !/^application\/json(?:;|$)/i.test(response.headers.get("content-type") || "")
    || Number(response.headers.get("content-length") || 0) > MAX_BYTES || !response.body) throw unavailable();
  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8", {fatal:true});
  let text = "", bytes = 0;
  try {
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      bytes += value.byteLength;
      if (bytes > MAX_BYTES) throw unavailable();
      text += decoder.decode(value, {stream:true});
    }
    text += decoder.decode();
    return JSON.parse(text);
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}

export function createGtaTownClient({ fetcher = globalThis.fetch, now = Date.now, timeoutMs = 12000 } = {}) {
  const inFlight = new Map();
  async function fetchCategory(category) {
    schemaFor(category);
    const endpoint = SOURCE + category + ".json";
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const response = await fetcher(endpoint, {
        method: "GET", credentials: "omit", mode: "cors", redirect: "error", referrerPolicy: "no-referrer", signal: controller.signal,
      });
      if (response.url !== endpoint) throw unavailable();
      return validateDocument(category, await readJson(response), now());
    } catch {
      // The UI can show an independent catalogue or a retry state, not an old redistributed snapshot.
      throw unavailable();
    } finally {
      clearTimeout(timeout);
    }
  }

  return {
    load(category) {
      // Deduplicate only concurrent requests. No local storage, export or persistent cache.
      if (!inFlight.has(category)) {
        const request = fetchCategory(category).finally(() => inFlight.delete(category));
        inFlight.set(category, request);
      }
      return inFlight.get(category);
    }
  };
}

const title = (value) => String(value ?? "").replace(/[\p{L}]+/gu, (word) => word[0].toUpperCase() + word.slice(1).toLowerCase());
const edition = (value) => value?.includes("gta-plus") ? "GTA+" : value?.includes("ultimate") ? "Ultimate Edition"
  : value?.includes("preorder") ? "Pre-order bonus" : "Standard";
const fields = (...items) => items.filter(([, v]) => v !== null && v !== undefined && v !== "").map(([k, v]) => [k, String(v)]);
const stats = (row, keys) => Object.fromEntries(keys.filter((k) => row[k] !== null).map((k) => [k, row[k]]));
const money = (value) => Number.isFinite(value) ? "$" + new Intl.NumberFormat("en-US", {maximumFractionDigits:0}).format(value) : null;
const yes = (value) => value ? "Yes" : "No";
const inputList = (value) => (value ?? "").split(";").map((v) => v.trim()).filter(Boolean);
const ranks = Object.freeze({platinum:0,gold:1,silver:2,bronze:3});

// Independent ViceOS editorial classification. It is not a GTA Town fact.
const MEDITATION_ACCESS = Object.freeze({
  label: "Not missable",
  title: "The trophy is still obtainable",
  note: "The Chapter 1 tutorial is optional. If you miss it, Learn to Meditate Together becomes available after both characters can be played.",
  source: Object.freeze({
    name: "PowerPyx · alternate meditation unlock",
    url: "https://www.powerpyx.com/gta-6-all-meditation-spot-locations/",
    locus: "Chapter 1 tutorial and alternate tutorial after Coffee Break",
    status: "reported",
    checked: "2026-12-10",
  }),
});

export function toGtaTownEntry(category, row) {
  schemaFor(category);
  const base = { category, slug:row.slug, name:row.name, subtitle:null, summary:null, status:"community", spoiler:row.spoiler,
    image:null,tags:[],facets:{},stats:{},fields:[],source:row.source,order:0 };
  switch (category) {
    case "vehicles": {
      const cls = row.class || "Other";
      const kind = row.slug === "inflatable-flamingo" ? "Special item" : row.slug === "pegassi-tempesti" ? "Mission appearance"
        : cls.startsWith("Standout: ") ? "Standout" : row.class ? "Base model" : "Unclassified";
      Object.assign(base, {subtitle:row.manufacturer,summary:row.summary, facets:{type:title(row.type),class:cls.replaceAll("Standout: ",""),
        kind,manufacturer:row.manufacturer,drivetrain:row.drivetrain,edition:edition(row.edition)},
        stats:stats(row,["speed","acceleration","handling","offroad","strength"]),
        fields:fields(["Seats",row.seats],["Drivetrain",row.drivetrain],["Top speed",row.top_speed_mph && `${row.top_speed_mph} mph`],
          ["Price",money(row.price)],["Real-life counterpart",row.real_life],["Edition",edition(row.edition)]),
        price:row.price,extra:{real_life:row.real_life}});
      break;
    }
    case "weapons":
      Object.assign(base,{subtitle:row.manufacturer,summary:row.summary,masked_name:`Hidden ${row.class}`,
        facets:{class:row.class,manufacturer:row.manufacturer,edition:edition(row.edition)},
        stats:stats(row,["damage","fire_rate","accuracy","range"]),
        fields:fields(["Clip size",row.clip_size],["Price",money(row.price)],["How to unlock",row.unlock],
          ["Attachments",(row.attachments||"").replaceAll(";"," ·")],["Real-life counterpart",row.real_life]),
        price:row.price,extra:{real_life:row.real_life}});
      break;
    case "missions": {
      const value = row.chapter || "Any chapter";
      const kind = value.startsWith("Side") ? "Side mission" : value.includes("(story task)") ? "Story task" : "Story mission";
      const raw = value.replace(/^Side: | \(story task\)| - .*$/g,"");
      const chapter = raw.startsWith("any") ? "Any chapter" : raw;
      const who = title(row.protagonist||"unknown");
      Object.assign(base,{subtitle:chapter,summary:row.summary,order:row.order||999,masked_name:row.order ? `${kind} #${row.order}` : `Hidden ${kind.toLowerCase()}`,
        facets:{type:kind,chapter,protagonist:who},fields:fields(["Order",row.order],["Chapter",chapter],["Given by",value.split(" - ")[1]],["Played as",who])});
      break;
    }
    case "trophies": {
      const review = row.slug === "positive-mental-attitude" ? MEDITATION_ACCESS : null;
      Object.assign(base,{subtitle:title(row.grade),summary:row.description,order:hasOwn(ranks,row.grade)?ranks[row.grade]:9,masked_name:"Hidden trophy",
        facets:{grade:title(row.grade),missable:review?.label || (row.missable ? "Missable":"Not missable")},
        fields:fields(["Grade",title(row.grade)],["Gamerscore",row.gamerscore||null],
          [review ? "Missable (GTA Town flag)" : "Missable",yes(row.missable)],["Hidden in-game",yes(row.hidden)]),
        ...(review ? {extra:{trophyAccess:review}} : {})});
      break;
    }
    case "cheats": {
      const inputs = inputList(row.inputs);
      Object.assign(base,{subtitle:title(row.category),summary:row.effect,
        facets:{category:title(row.category),code:inputs.length||row.phone_number?"Code published":"Code unknown"},
        fields:fields(["Phone number",row.phone_number],["Disables trophies",yes(row.disables_trophies)],["Disables saving",yes(row.disables_saving)]),
        extra:{inputs,hold:inputList(row.hold),phone:row.phone_number}});
      break;
    }
    case "challenges":
      Object.assign(base,{subtitle:title(row.category),summary:row.requirement,masked_name:"Hidden challenge",
        facets:{category:title(row.category),difficulty:row.quick_win?"Quick win":"Standard"},
        fields:fields(["Target",row.target],["Missable",yes(row.missable)])});
      break;
  }
  base.facets = Object.fromEntries(Object.entries(base.facets).filter(([,v])=>v!==null&&v!==""));
  base.search = [base.name,base.subtitle,...Object.values(base.facets)].filter(Boolean).join(" ").toLowerCase();
  return base;
}
