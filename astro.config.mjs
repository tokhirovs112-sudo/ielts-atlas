import { defineConfig } from "astro/config";

// Builds the site into dist/, which is what goes live.
// "file" keeps every address (pages/reading.html, not pages/reading/index.html).
export default defineConfig({
  output: "static",
  compressHTML: false,
  build: { format: "file" },
  devToolbar: { enabled: false },
});
