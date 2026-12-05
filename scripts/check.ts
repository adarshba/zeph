import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync, statSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { dirname, join, relative, resolve } from "node:path";

const root = resolve(import.meta.dir, "..");
const plugin = join(root, "plugins/zeph");
const full = process.argv.includes("--full");

type Gate = { name: string; skip?: string; run: () => Promise<string[]> | string[] };

const files = Bun.spawnSync(["git", "ls-files", "--cached", "--others", "--exclude-standard"], { cwd: root })
  .stdout.toString()
  .split("\n")
  .filter(Boolean)
  .map((file) => join(root, file))
  .filter((file) => existsSync(file) && statSync(file).isFile());
const text = files
  .filter((file) => file !== import.meta.path && !/\.(png|jpe?g|gif|lockb)$/.test(file))
  .map((file) => ({ file, body: readFileSync(file, "utf8") }));
const markdown = text.filter(({ file }) => file.endsWith(".md"));

const creditLine = "Built on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).";
const credit = new Set([
  `README.md:${creditLine}`,
  `plugins/zeph/README.md:${creditLine}`,
  ".github/README:Built on pstack by Lauren Tan (MIT):",
  ".github/README:https://github.com/cursor/plugins/tree/main/pstack",
]);

const grep = (pattern: RegExp, scope = text, allowed = new Set<string>()) =>
  scope.flatMap(({ file, body }) =>
    body
      .split("\n")
      .flatMap((line, index) =>
        pattern.test(line) && !allowed.has(`${relative(root, file)}:${line}`)
          ? [`${relative(root, file)}:${index + 1}: ${line.trim().slice(0, 120)}`]
          : [],
      ),
  );

const exec = async (cmd: string[], cwd = root, env: Record<string, string> = {}) => {
  const proc = Bun.spawn(cmd, { cwd, env: { ...process.env, ...env }, stdout: "pipe", stderr: "pipe" });
  const [stdout, stderr, code] = await Promise.all([
    new Response(proc.stdout).text(),
    new Response(proc.stderr).text(),
    proc.exited,
  ]);
  return { code, output: stdout + stderr };
};

const failure = async (cmd: string[], cwd = root, env: Record<string, string> = {}) => {
  const { code, output } = await exec(cmd, cwd, env);
  return code === 0 ? [] : [`${cmd.join(" ")} exited ${code}`, ...output.trim().split("\n").slice(-15)];
};

const manifest: unknown = JSON.parse(readFileSync(join(plugin, ".claude-plugin/plugin.json"), "utf8"));
const listed =
  manifest && typeof manifest === "object" && "skills" in manifest && Array.isArray(manifest.skills)
    ? manifest.skills.filter((folder): folder is string => typeof folder === "string")
    : [];
const skillFolders = [...new Set(["./skills/", ...listed].map((folder) => join(plugin, folder)))];
const skills = skillFolders.flatMap((folder) =>
  readdirSync(folder).map((skill) => ({ skill, path: join(folder, skill, "SKILL.md") })),
);

const frontmatter = (path: string): unknown => Bun.YAML.parse(readFileSync(path, "utf8").split(/^---$/m)[1] ?? "");
const field = (head: unknown, key: string) =>
  head && typeof head === "object" && key in head ? Reflect.get(head, key) : undefined;

const denyFile = join(homedir(), ".config/zeph/deny.txt");
const denied = existsSync(denyFile)
  ? readFileSync(denyFile, "utf8")
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
  : undefined;

const linkTargets = (body: string) =>
  [...body.matchAll(/\]\(\s*(<[^>]*>|[^)\s]+)[^)]*\)|^\[[^\]]+\]:\s*(<[^>]*>|\S+)/gm)]
    .map(([, inline, reference]) => (inline ?? reference ?? "").replace(/^<|>$/g, "").split("#")[0] ?? "")
    .filter((target) => target && !/^[a-z][a-z0-9+.-]*:/i.test(target) && !target.startsWith("/"));

const gates: Gate[] = [
  { name: "marketplace manifest", run: () => failure(["claude", "plugin", "validate", root]) },
  { name: "plugin manifest", run: () => failure(["claude", "plugin", "validate", plugin]) },
  { name: "no upstream names", run: () => grep(/\bpstack\b|poteto/i, text, credit) },
  {
    name: "no employer identifiers",
    ...(denied ? {} : { skip: `no ~/${relative(homedir(), denyFile)}` }),
    run: () => (denied?.length ? grep(new RegExp(denied.join("|"), "i")) : []),
  },
  {
    name: "harness-neutral prose",
    run: () =>
      grep(
        /\bCursor\b|\bcursor\b(?! (position|movement))|api2\.cursor|Cmd\+Shift|`Task`|\bAskQuestion\b|\bgeneralPurpose\b|readonly: ?true|run_in_background|\btodolist\b|\.cursor\/|\.mdc\b|Custom Modes?|cloud agents?|cursor-team-kit|\/deslop|control-(ui|cli)|\bcreate-skill\b|\bAutomations\b|Agent Skills format|claude-(opus|fable|sonnet|haiku)-\d|gemini-\d|grok-|subagent_type|Option\+Enter|-fast\b/,
        markdown.filter(({ file }) => file.startsWith(plugin) && file !== join(plugin, "skills/pilot/references/harness.md")),
        credit,
      ),
  },
  {
    name: "skill frontmatter",
    run: () =>
      skills.flatMap(({ skill, path }) => {
        if (!existsSync(path)) return [`${skill}: no SKILL.md`];
        const head = frontmatter(path);
        const name = field(head, "name");
        const description = field(head, "description");
        return [
          ...(name === skill ? [] : [`${skill}: name is ${String(name)}`]),
          ...(typeof description === "string" && description.trim() ? [] : [`${skill}: no description`]),
        ];
      }),
  },
  {
    name: "relative links resolve",
    run: () =>
      markdown.flatMap(({ file, body }) =>
        linkTargets(body).flatMap((target) =>
          existsSync(resolve(dirname(file), target)) ? [] : [`${relative(root, file)} -> ${target}`],
        ),
      ),
  },
  {
    name: "readmes in step",
    run: () => {
      const [readme = "", plain = ""] = ["README.md", ".github/README"].map((path) =>
        readFileSync(join(root, path), "utf8").replace(/[ \t]+#.*$/gm, ""),
      );
      const flat = plain.replace(/\s+/g, " ");
      const fenced = /^```\w*\n([\s\S]*?)^```/gm;
      const content = [
        ...[...readme.matchAll(fenced)].flatMap(([, block = ""]) => block.split("\n")),
        ...[...readme.replace(fenced, "").matchAll(/`([^`]+)`/g)].map(([, span = ""]) => span),
      ].map((entry) => entry.replace(/\s+/g, " ").trim());
      return content
        .filter((entry) => !new RegExp(`(?<![\\w-])${entry.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\w-])`).test(flat))
        .map((entry) => `.github/README lacks: ${entry}`);
    },
  },
  {
    name: "third-party notices",
    run: () => {
      const listing = text.find(({ file }) => file === join(root, "THIRD_PARTY.md"))?.body ?? "";
      const rows = [...listing.matchAll(/^\| `([^`]+)` \|.*\| `([0-9a-f]{40})` \|.*\| `([^`]+)` \|$/gm)];
      if (!rows.length) return ["THIRD_PARTY.md lists no files"];
      return rows.flatMap(([, path = "", commit = "", notice = ""]) => {
        const file = join(root, path);
        if (!existsSync(file)) return [`${path}: missing`];
        return [
          ...(readFileSync(file, "utf8").includes(commit) ? [] : [`${path}: no header naming ${commit}`]),
          ...(existsSync(join(root, notice)) ? [] : [`${path}: notice ${notice} missing`]),
        ];
      });
    },
  },
];

const fullGates: Gate[] = [
  {
    name: "pilot scripts",
    run: async () => {
      const cwd = join(plugin, "skills/pilot/scripts");
      return [
        ...(await failure(["bun", "install", "--frozen-lockfile"], cwd)),
        ...(await failure(["bun", "run", "test"], cwd)),
        ...(await failure(["bun", "run", "typecheck"], cwd)),
      ];
    },
  },
  {
    name: "statechart scripts",
    run: async () => {
      const cwd = join(root, "tests/statechart");
      return [
        ...(await failure(["npm", "install", "--no-audit", "--no-fund", "--no-package-lock"], cwd)),
        ...(await failure(["npm", "test"], cwd, { TMPDIR: realpathSync(tmpdir()) })),
      ];
    },
  },
  {
    name: "tokeneconomizer hook",
    run: async () => {
      const scratch = mkdtempSync(join(tmpdir(), "te-gate-"));
      try {
        const home = join(scratch, "state");
        const repo = join(scratch, "repo");
        mkdirSync(repo);
        const payload = { hook_event_name: "SessionStart", session_id: "gate", cwd: repo, source: "startup" };
        const proc = Bun.spawn([join(plugin, "scripts/te-hook")], {
          stdin: new Blob([JSON.stringify(payload)]),
          stdout: "pipe",
          stderr: "pipe",
          env: { ...process.env, HOME: scratch, TE_CORE_PATH: "", TOKENECONOMIZER_HOME: home },
        });
        const [stdout, stderr, code] = await Promise.all([
          new Response(proc.stdout).text(),
          new Response(proc.stderr).text(),
          proc.exited,
        ]);
        const json: unknown = (() => {
          try {
            return JSON.parse(stdout);
          } catch {
            return undefined;
          }
        })();
        const launcherWritten = existsSync(join(home, "bin/te"));
        return [
          ...(code === 0 ? [] : [`te-hook exited ${code}`, stderr.trim().slice(-400)]),
          ...(json && typeof json === "object" ? [] : [`te-hook printed no JSON: ${stdout.trim().slice(0, 200)}`]),
          ...(launcherWritten ? [] : ["core did not load: the fail-open {} came back and no bin/te was written"]),
          ...(existsSync(join(home, "errors.log")) ? ["core raised errors: see errors.log"] : []),
        ];
      } finally {
        rmSync(scratch, { recursive: true, force: true });
      }
    },
  },
  {
    name: "live routing smoke",
    run: async () => {
      const { code, output } = await exec([
        "claude",
        "-p",
        "--model",
        "opus",
        "--plugin-dir",
        plugin,
        "/zeph:pilot read-only: name the playbook you would pick for 'why does this regex fail' and its absolute path. Do not spawn subagents or edit files.",
      ]);
      const playbook = join(plugin, "skills/pilot/playbooks/investigation.md");
      return code === 0 && output.includes(playbook) ? [] : [`expected ${playbook} in reply`, output.trim().slice(-400)];
    },
  },
];

let failed = 0;
for (const gate of full ? [...gates, ...fullGates] : gates) {
  if (gate.skip) {
    console.log(`skip ${gate.name} (${gate.skip})`);
    continue;
  }
  const problems = await gate.run();
  console.log(`${problems.length ? "FAIL" : "ok  "} ${gate.name}`);
  for (const problem of problems.slice(0, 20)) console.log(`     ${problem}`);
  if (problems.length > 20) console.log(`     … ${problems.length - 20} more`);
  failed += problems.length ? 1 : 0;
}
process.exit(failed ? 1 : 0);
