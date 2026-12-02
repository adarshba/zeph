import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";

const root = resolve(import.meta.dir, "..");
const plugin = join(root, "plugins/zeph");
const full = process.argv.includes("--full");

type Gate = { name: string; run: () => Promise<string[]> | string[] };

const walk = (dir: string): string[] =>
  readdirSync(dir).flatMap((entry) => {
    if (entry === "node_modules" || entry === ".git") return [];
    const path = join(dir, entry);
    return statSync(path).isDirectory() ? walk(path) : [path];
  });

const files = walk(root);
const text = files
  .filter((file) => file !== import.meta.path && !/\.(png|jpe?g|gif|lockb)$/.test(file))
  .map((file) => ({ file, body: readFileSync(file, "utf8") }));
const markdown = text.filter(({ file }) => file.endsWith(".md"));

const grep = (pattern: RegExp, scope = text) =>
  scope.flatMap(({ file, body }) =>
    body
      .split("\n")
      .flatMap((line, index) => (pattern.test(line) ? [`${relative(root, file)}:${index + 1}: ${line.trim().slice(0, 120)}`] : [])),
  );

const exec = async (cmd: string[], cwd = root) => {
  const proc = Bun.spawn(cmd, { cwd, stdout: "pipe", stderr: "pipe" });
  const [stdout, stderr, code] = await Promise.all([
    new Response(proc.stdout).text(),
    new Response(proc.stderr).text(),
    proc.exited,
  ]);
  return { code, output: stdout + stderr };
};

const failure = async (cmd: string[], cwd = root) => {
  const { code, output } = await exec(cmd, cwd);
  return code === 0 ? [] : [`${cmd.join(" ")} exited ${code}`, ...output.trim().split("\n").slice(-15)];
};

const manifest: unknown = JSON.parse(readFileSync(join(plugin, ".claude-plugin/plugin.json"), "utf8"));
const skillFolders =
  manifest && typeof manifest === "object" && "skills" in manifest && Array.isArray(manifest.skills)
    ? manifest.skills.filter((folder): folder is string => typeof folder === "string")
    : ["./skills/"];
const skills = skillFolders.flatMap((folder) =>
  readdirSync(join(plugin, folder)).map((skill) => ({ skill, path: join(plugin, folder, skill, "SKILL.md") })),
);

const gates: Gate[] = [
  { name: "marketplace manifest", run: () => failure(["claude", "plugin", "validate", root]) },
  { name: "plugin manifest", run: () => failure(["claude", "plugin", "validate", plugin]) },
  { name: "no upstream names", run: () => grep(/\bpstack\b|poteto/i) },
  {
    name: "no employer identifiers",
    run: () => grep(/REDACTED|REDACTED|REDACTED|REDACTED|REDACTED|REDACTED|REDACTED|REDACTED/i),
  },
  {
    name: "harness-neutral prose",
    run: () =>
      grep(
        /\bCursor\b|`Task`|\bAskQuestion\b|\bgeneralPurpose\b|readonly: ?true|run_in_background|\btodolist\b|\.cursor\/|\.mdc\b|Custom Modes?|cloud agents?|cursor-team-kit|\/deslop|control-(ui|cli)|\bcreate-skill\b|\bAutomations\b|Agent Skills format|claude-(opus|fable|sonnet|haiku)-\d|gemini-\d|grok-|subagent_type|Option\+Enter|-fast\b/,
        markdown.filter(({ file }) => file.startsWith(plugin) && file !== join(plugin, "docs/harness.md")),
      ),
  },
  {
    name: "skill frontmatter",
    run: () =>
      skills.flatMap(({ skill, path }) => {
        if (!existsSync(path)) return [`${skill}: no SKILL.md`];
        const head = readFileSync(path, "utf8").split("---")[1] ?? "";
        const name = head.match(/^name:\s*(.+)$/m)?.[1]?.trim();
        return [
          ...(name === skill ? [] : [`${skill}: name is ${name ?? "missing"}`]),
          ...(/^description:\s*\S/m.test(head) ? [] : [`${skill}: no description`]),
        ];
      }),
  },
  {
    name: "relative links resolve",
    run: () =>
      markdown.flatMap(({ file, body }) =>
        [...body.matchAll(/\]\(((?:\.{1,2}\/|[A-Za-z][^):#\s]*\.md)[^)#\s]*)[^)]*\)/g)].flatMap(([, target = ""]) =>
          existsSync(resolve(dirname(file), target)) ? [] : [`${relative(root, file)} -> ${target}`],
        ),
      ),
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
      const cwd = join(plugin, "skills/statechart/scripts");
      return [...(await failure(["npm", "install", "--no-audit", "--no-fund"], cwd)), ...(await failure(["npm", "test"], cwd))];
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
  const problems = await gate.run();
  console.log(`${problems.length ? "FAIL" : "ok  "} ${gate.name}`);
  for (const problem of problems.slice(0, 20)) console.log(`     ${problem}`);
  if (problems.length > 20) console.log(`     … ${problems.length - 20} more`);
  failed += problems.length ? 1 : 0;
}
process.exit(failed ? 1 : 0);
