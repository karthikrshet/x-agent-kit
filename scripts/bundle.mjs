// Bundles the MCP server and CLI into zero-install single files under server/.
import { build } from "esbuild";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);

/** Use the userland punycode package instead of Node's deprecated built-in. */
const userlandPunycode = {
  name: "userland-punycode",
  setup(b) {
    b.onResolve({ filter: /^punycode$/ }, () => ({ path: require.resolve("punycode/punycode.js") }));
  },
};

const common = {
  bundle: true,
  platform: "node",
  format: "esm",
  target: "node18",
  minifySyntax: true,
  logLevel: "warning",
  plugins: [userlandPunycode],
  banner: { js: "import { createRequire as __cr } from 'module'; const require = __cr(import.meta.url);" },
};

await build({ ...common, entryPoints: ["src/mcp.ts"], outfile: "server/x-agent-kit-mcp.mjs" });
await build({ ...common, entryPoints: ["src/cli.ts"], outfile: "server/x-agent-kit.mjs" });
console.log("bundled server/x-agent-kit-mcp.mjs and server/x-agent-kit.mjs");
