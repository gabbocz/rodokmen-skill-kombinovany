// Složka v iCloudu: synchronizace občas přidá do dist/ kopie s „ 2“ v názvu („en 2“). Astro je nesmaže
// a nahrály by se na web. Před buildem se smažou, jen v dist/ a jen když vedle leží původní název.
import { existsSync, readdirSync, rmSync } from "node:fs";
import { join } from "node:path";

if (existsSync("dist"))
  for (const n of readdirSync("dist")) {
    const m = n.match(/^(.+) \d+(\.[^.]+)?$/);
    if (m && existsSync(join("dist", m[1] + (m[2] || "")))) {
      rmSync(join("dist", n), { recursive: true, force: true, maxRetries: 8, retryDelay: 500 });
      console.log(`uklid_dist: smazána kopie z iCloudu dist/${n}`);
    }
  }
