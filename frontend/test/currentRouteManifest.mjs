// Generate the structural manifest from the current registry, not the historical
// checked-in report. No catalogue import, media conversion, network or file writes.
// Data-dependent records are checked separately against the real release candidate.
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const backend=fileURLToPath(new URL("../../backend/",import.meta.url));
export const currentRouteManifest=()=>JSON.parse(execFileSync(process.env.PYTHON || "python3",["-c","import json, sitemap; print(json.dumps(sitemap.build([], set(), reviewed_records={})))"],{cwd:backend,encoding:"utf8",maxBuffer:8*1024*1024}));
