#!/usr/bin/env node
import { readFileSync, appendFileSync } from "node:fs";
import { parseArgs } from "node:util";
import { XClient, configFromEnv } from "./client.js";
import { splitThread, weightedLength } from "./text.js";
import { addToQueue, loadQueue, runQueue, dueItems } from "./queue.js";
import { formatReleasePost } from "./release.js";

const HELP = `x-agent-kit: X (Twitter) automation for builders

Usage:
  x-agent-kit post "<text>"                 Publish one post
  x-agent-kit thread <file|-> [--no-numbering]  Split a file into a thread and publish
  x-agent-kit preview <file|->              Show how text would be split (no posting)
  x-agent-kit count "<text>"                Weighted length check
  x-agent-kit queue add "<text>" --at <ISO> [--thread] [--id x] [--also bluesky,linkedin]
  x-agent-kit queue list
  x-agent-kit queue run                     Publish due items (used by the GitHub Action)
  x-agent-kit release --repo o/n --tag v1 --url <url> [--name N] [--notes-file f] [--template T] [--post]
  x-agent-kit whoami

Global flags:
  --dry-run          Don't call X; print what would happen (or set X_DRY_RUN=true)
  --queue <file>     Queue file (default: x-queue.yaml or $X_QUEUE_FILE)

Env: X_API_KEY X_API_SECRET X_ACCESS_TOKEN X_ACCESS_SECRET [X_BEARER_TOKEN]`;

function readInput(src: string | undefined): string {
  if (!src || src === "-") return readFileSync(0, "utf8");
  return readFileSync(src, "utf8");
}

function setOutput(name: string, value: string) {
  const out = process.env.GITHUB_OUTPUT;
  if (!out) return;
  const delim = `EOF_${Math.random().toString(36).slice(2)}`;
  appendFileSync(out, `${name}<<${delim}\n${value}\n${delim}\n`);
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      "dry-run": { type: "boolean" },
      queue: { type: "string" },
      at: { type: "string" },
      thread: { type: "boolean" },
      id: { type: "string" },
      also: { type: "string" },
      "no-numbering": { type: "boolean" },
      repo: { type: "string" },
      tag: { type: "string" },
      url: { type: "string" },
      name: { type: "string" },
      "notes-file": { type: "string" },
      notes: { type: "string" },
      template: { type: "string" },
      post: { type: "boolean" },
      help: { type: "boolean", short: "h" },
    },
  });

  const [cmd, ...rest] = positionals;
  if (!cmd || values.help) {
    console.log(HELP);
    return;
  }

  const cfg = configFromEnv();
  if (values["dry-run"]) cfg.dryRun = true;
  const client = new XClient(cfg);
  const queuePath = values.queue ?? process.env.X_QUEUE_FILE ?? "x-queue.yaml";
  const tag = client.dryRun ? "[dry-run] " : "";

  switch (cmd) {
    case "whoami":
      console.log(await client.me());
      break;

    case "count": {
      const text = rest.join(" ");
      const len = weightedLength(text);
      console.log(`${len}/${client.maxLength} ${len <= client.maxLength ? "✓ fits" : "✗ too long"}`);
      break;
    }

    case "post": {
      const p = await client.post(rest.join(" "));
      console.log(`${tag}Posted: ${p.url}`);
      setOutput("urls", p.url);
      break;
    }

    case "preview":
    case "thread": {
      const posts = splitThread(readInput(rest[0]), {
        maxLength: client.maxLength,
        numbering: !values["no-numbering"],
      });
      posts.forEach((p, i) => console.log(`--- [${i + 1}/${posts.length}] ${weightedLength(p)} chars\n${p}\n`));
      if (cmd === "thread") {
        const res = await client.thread(posts);
        console.log(`${tag}Thread posted: ${res[0]?.url}`);
        setOutput("urls", res.map((r) => r.url).join("\n"));
      }
      break;
    }

    case "queue": {
      const sub = rest[0];
      if (sub === "add") {
        if (!values.at) throw new Error("--at <ISO time> is required");
        const item = addToQueue(queuePath, {
          text: rest.slice(1).join(" "),
          at: values.at,
          thread: values.thread,
          id: values.id,
          also: values.also ? values.also.split(",").map((s) => s.trim()).filter(Boolean) : undefined,
        });
        console.log(`Queued "${item.id}" for ${item.at} in ${queuePath}`);
      } else if (sub === "list") {
        const q = loadQueue(queuePath);
        const due = new Set(dueItems(q).map((d) => d.id));
        for (const p of q.posts) {
          const flag = p.status === "pending" && due.has(p.id) ? "DUE" : p.status!.toUpperCase();
          console.log(`${flag.padEnd(8)} ${p.at}  ${p.id}  ${p.text.split("\n")[0].slice(0, 60)}`);
        }
        if (!q.posts.length) console.log("(queue is empty)");
      } else if (sub === "run") {
        const { posted, failed } = await runQueue(queuePath, client);
        for (const p of posted) {
          console.log(`${tag}✓ ${p.id} → ${p.urls?.join(", ")}`);
          for (const [n, u] of Object.entries(p.also_urls ?? {})) console.log(`   ↳ ${n}: ${u}`);
          for (const [n, e] of Object.entries(p.also_errors ?? {})) console.error(`   ↳ ${n} failed: ${e}`);
        }
        for (const f of failed) console.error(`✗ ${f.id}: ${f.error}`);
        if (!posted.length && !failed.length) console.log("Nothing due.");
        setOutput("posted_count", String(posted.length));
        if (failed.length) process.exitCode = 1;
      } else {
        throw new Error("Usage: queue add|list|run");
      }
      break;
    }

    case "release": {
      if (!values.repo || !values.tag || !values.url) throw new Error("--repo, --tag and --url are required");
      const notes = values["notes-file"] ? readFileSync(values["notes-file"], "utf8") : values.notes;
      const text = formatReleasePost(
        { repo: values.repo, tag: values.tag, url: values.url, name: values.name, body: notes },
        values.template || undefined,
        client.maxLength,
      );
      console.log(`--- ${weightedLength(text)} chars\n${text}\n---`);
      if (values.post) {
        const p = await client.post(text);
        console.log(`${tag}Posted: ${p.url}`);
        setOutput("urls", p.url);
      }
      setOutput("text", text);
      break;
    }

    default:
      console.error(`Unknown command: ${cmd}\n\n${HELP}`);
      process.exitCode = 2;
  }
}

main().catch((err) => {
  console.error(`Error: ${err instanceof Error ? err.message : String(err)}`);
  process.exit(1);
});
