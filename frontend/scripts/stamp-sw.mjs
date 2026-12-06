// `npm run build:out` dan keyin: out/sw.js ichidagi __BUILD_ID__ ni shu build identifikatoriga almashtiradi.
// Shunda har yangi versiyada sw.js o'zgaradi va brauzerlar yangilanishni ko'radi.
import { readFileSync, writeFileSync, existsSync } from "node:fs";

const swPath = "out/sw.js";
if (!existsSync(swPath)) {
  console.error("out/sw.js topilmadi — avval `next build` (build:out) bajarilishi kerak");
  process.exit(1);
}
let id = "";
try {
  id = readFileSync(".next/BUILD_ID", "utf8").trim();
} catch {
  /* yo'q bo'lsa vaqt bilan */
}
if (!id) id = new Date().toISOString().replace(/[-:.TZ]/g, "");
const src = readFileSync(swPath, "utf8");
if (!src.includes("__BUILD_ID__")) {
  console.error("sw.js da __BUILD_ID__ yo'q");
  process.exit(1);
}
writeFileSync(swPath, src.replaceAll("__BUILD_ID__", id));
console.log(`✅ sw.js versiyasi: ${id}`);
