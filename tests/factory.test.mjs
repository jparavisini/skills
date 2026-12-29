import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import test from "node:test";

const root = resolve(new URL("..", import.meta.url).pathname);
const runner = join(root, "skills/factory-start/scripts/run.sh");

function sandbox(t) {
  const dir = mkdtempSync(join(tmpdir(), "factory-test-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

function executable(path, text) {
  writeFileSync(path, text);
  chmodSync(path, 0o755);
}

const read = (path) => (existsSync(path) ? readFileSync(path, "utf8") : "");

const FAKE_CURL = `#!/usr/bin/env node
const { appendFileSync, readFileSync } = require('node:fs');
if (process.env.FAKE_CURL_EXIT) process.exit(Number(process.env.FAKE_CURL_EXIT));
const payload = JSON.parse(process.argv[process.argv.indexOf('--data') + 1]);
appendFileSync(process.env.FAKE_CALLS, JSON.stringify(payload) + '\\n');
const replies = JSON.parse(readFileSync(process.env.FAKE_REPLIES, 'utf8'));
const hit = replies.find(([needle]) => payload.query.includes(needle));
process.stdout.write(JSON.stringify(hit ? hit[1] : { data: {} }));
`;

function linear(t, args, { replies = [], stdin = "", env = {} } = {}) {
  const dir = sandbox(t);
  executable(join(dir, "curl"), FAKE_CURL);
  writeFileSync(join(dir, "replies.json"), JSON.stringify(replies));
  const run = spawnSync(
    join(root, "skills/factory-init/assets/linear.sh"),
    args,
    {
      input: stdin,
      encoding: "utf8",
      env: {
        PATH: `${dir}:${process.env.PATH}`,
        LINEAR_API_KEY: "key",
        LINEAR_TEAM: "ENG",
        FAKE_CALLS: join(dir, "calls"),
        FAKE_REPLIES: join(dir, "replies.json"),
        ...env,
      },
    },
  );
  const calls = read(join(dir, "calls"))
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line));
  return { ...run, calls };
}

const comment = (
  body,
  at,
  author = { user: { id: "person" }, botActor: null },
) => ({ body, createdAt: at, ...author });
const issue = (identifier, comments) => ({
  identifier,
  comments: { nodes: comments },
});

test("linear.sh intake lists the ids at intake and skips an item the factory stopped on", (t) => {
  const run = linear(t, ["intake"], {
    replies: [
      [
        "factory:intake",
        {
          data: {
            issues: {
              nodes: [
                issue("ENG-1", []),
                issue("ENG-2", [
                  comment(
                    "factory stopped: factory-next failed",
                    "2026-01-02T00:00:00.000Z",
                  ),
                ]),
                issue("ENG-3", [
                  comment(
                    "factory stopped: factory-next failed",
                    "2026-01-02T00:00:00.000Z",
                  ),
                  comment("Run it again.", "2026-01-03T00:00:00.000Z"),
                ]),
              ],
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stdout, "eng-1\neng-3\n");
});

test("linear.sh move adds the new marker, then removes every other factory label and no other label", (t) => {
  const run = linear(t, ["move", "eng-7", "build"], {
    replies: [
      [
        "issueLabels",
        { data: { issueLabels: { nodes: [{ id: "label-build" }] } } },
      ],
      [
        "issue(id: $a) { labels",
        {
          data: {
            issue: {
              labels: {
                nodes: [
                  { id: "label-triage", name: "factory:triage" },
                  { id: "label-build", name: "factory:build" },
                  { id: "label-bug", name: "bug" },
                ],
              },
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  const mutations = run.calls.filter((call) =>
    call.query.startsWith("mutation"),
  );
  assert.deepEqual(
    mutations.map((call) => [
      call.query.match(/issue(Add|Remove)Label/)[0],
      call.variables.a,
      call.variables.b,
    ]),
    [
      ["issueAddLabel", "eng-7", "label-build"],
      ["issueRemoveLabel", "eng-7", "label-triage"],
    ],
  );
});

test("linear.sh move to a step with no label fails and changes nothing", (t) => {
  const run = linear(t, ["move", "eng-7", "nowhere"], {
    replies: [["issueLabels", { data: { issueLabels: { nodes: [] } } }]],
  });
  assert.notEqual(run.status, 0);
  assert.match(run.stderr, /the label factory:nowhere does not exist/);
  assert.equal(
    run.calls.filter((call) => call.query.startsWith("mutation")).length,
    0,
  );
});

test("linear.sh comment posts stdin on the issue", (t) => {
  const run = linear(t, ["comment", "eng-7"], {
    stdin: 'factory: build | done\n\nbody "quoted"\n',
    replies: [["issue(id: $a) { id }", { data: { issue: { id: "uuid-7" } } }]],
  });
  assert.equal(run.status, 0, run.stderr);
  const post = run.calls.find((call) => call.query.includes("commentCreate"));
  assert.deepEqual(
    [post.variables.a, post.variables.b],
    ["uuid-7", 'factory: build | done\n\nbody "quoted"'],
  );
});

test("linear.sh waiting lists only the items whose newest comment a person wrote", (t) => {
  const run = linear(t, ["waiting"], {
    replies: [
      [
        "startsWith",
        {
          data: {
            issues: {
              nodes: [
                issue("ENG-1", [
                  comment("factory: plan | done", "2026-01-01T00:00:00.000Z"),
                  comment("go", "2026-01-02T00:00:00.000Z"),
                ]),
                issue("ENG-2", [
                  comment("go", "2026-01-01T00:00:00.000Z"),
                  comment(
                    "factory: plan-gate | approved",
                    "2026-01-02T00:00:00.000Z",
                  ),
                ]),
                issue("ENG-3", [
                  comment(
                    "factory wait plan-gate: approve the plan",
                    "2026-01-02T00:00:00.000Z",
                  ),
                ]),
                issue("ENG-4", [
                  comment("linked a PR", "2026-01-02T00:00:00.000Z", {
                    user: null,
                    botActor: { id: "github" },
                  }),
                ]),
                issue("ENG-5", []),
              ],
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stdout, "eng-1\n");
  assert.deepEqual(run.calls[0].variables.out, [
    "factory:intake",
    "factory:person",
    "factory:released",
  ]);
});

test("linear.sh verdict prints a person's newest comment and nothing after the factory answered it", (t) => {
  const asked = [
    comment("factory: plan | done", "2026-01-01T00:00:00.000Z"),
    comment("Split it in two.", "2026-01-02T00:00:00.000Z"),
  ];
  const reply = (comments) => [
    [
      "comments(first: 250)",
      { data: { issue: { comments: { nodes: comments } } } },
    ],
  ];
  const waiting = linear(t, ["verdict", "eng-1"], { replies: reply(asked) });
  assert.equal(waiting.stdout, "Split it in two.\n");
  const answered = linear(t, ["verdict", "eng-1"], {
    replies: reply([
      ...asked,
      comment("factory: plan-gate | sent-back", "2026-01-03T00:00:00.000Z"),
    ]),
  });
  assert.equal(answered.status, 0, answered.stderr);
  assert.equal(answered.stdout, "");
});

test("linear.sh fails when Linear fails, and never prints a result then", (t) => {
  const refused = linear(t, ["intake"], {
    replies: [["factory:intake", { errors: [{ message: "bad key" }] }]],
  });
  assert.notEqual(refused.status, 0);
  assert.equal(refused.stdout, "");
  const down = linear(t, ["intake"], { env: { FAKE_CURL_EXIT: "22" } });
  assert.notEqual(down.status, 0);
  assert.equal(down.stdout, "");
  const keyless = linear(t, ["intake"], { env: { LINEAR_API_KEY: "" } });
  assert.notEqual(keyless.status, 0);
  assert.match(keyless.stderr, /LINEAR_API_KEY is not set/);
  assert.equal(linear(t, ["merge"]).status, 2);
});

test("linear.sh search prints the open issues whose title, body or comments contain the text", (t) => {
  const open = (identifier, title, description, comments = []) => ({
    identifier,
    title,
    description,
    comments: { nodes: comments.map((body) => ({ body })) },
  });
  const run = linear(t, ["search", "empty list"], {
    replies: [
      [
        "orderBy: updatedAt",
        {
          data: {
            issues: {
              nodes: [
                open("ENG-1", "Handle an empty list", null),
                open("ENG-2", "Other", "Fails on an empty list."),
                open("ENG-3", "Third", "x", [
                  "factory: work-gate | sent-back\n\nStill wrong for an empty list.",
                ]),
                open("ENG-4", "No match", "x", ["y"]),
              ],
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(
    run.stdout,
    "eng-1\tHandle an empty list\neng-2\tOther\neng-3\tThird\n",
  );
  assert.match(
    run.calls[0].query,
    /state: \{type: \{nin: \["completed", "canceled"\]\}\}/,
  );
});

test("linear.sh active lists the ids at a step of the factory", (t) => {
  const run = linear(t, ["active"], {
    replies: [
      [
        "startsWith",
        {
          data: {
            issues: {
              nodes: [{ identifier: "ENG-1" }, { identifier: "ENG-2" }],
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stdout, "eng-1\neng-2\n");
  assert.deepEqual(run.calls[0].variables.out, [
    "factory:intake",
    "factory:person",
    "factory:released",
  ]);
});

const copied = {
  id: "ENG-7",
  title: "Fix sum",
  body: "The done-when.",
  url: "https://linear.test/ENG-7",
  labels: ["bug", "factory:triage"],
  comments: [{ author: "Ann", at: "2026-01-01T00:00:00.000Z", body: "go" }],
};

function offline(t, args, { stdin = "" } = {}) {
  const dir = sandbox(t);
  writeFileSync(join(dir, "eng-7.json"), JSON.stringify(copied));
  writeFileSync(
    join(dir, "issues.json"),
    JSON.stringify([
      { id: "eng-1", title: "Handle an empty list", body: null, comments: [] },
      {
        id: "eng-2",
        title: "Other",
        body: "x",
        comments: ["about an empty list"],
      },
      { id: "eng-3", title: "No match", body: "x", comments: [] },
    ]),
  );
  const run = spawnSync(
    join(root, "skills/factory-init/assets/linear.sh"),
    args,
    {
      input: stdin,
      encoding: "utf8",
      env: { PATH: process.env.PATH, FACTORY_ITEMS: dir },
    },
  );
  const ops = read(join(dir, "eng-7.ops"))
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line));
  return { ...run, dir, ops, copy: JSON.parse(read(join(dir, "eng-7.json"))) };
}

test("with FACTORY_ITEMS set, linear.sh reads and searches the copies with no key", (t) => {
  const item = offline(t, ["read", "eng-7"]);
  assert.equal(item.status, 0, item.stderr);
  assert.deepEqual(JSON.parse(item.stdout), copied);
  assert.deepEqual(item.ops, []);
  const found = offline(t, ["search", "empty list"]);
  assert.equal(found.stdout, "eng-1\tHandle an empty list\neng-2\tOther\n");
});

test("with FACTORY_ITEMS set, a comment and a move change the copy and add one line each to the outbox", (t) => {
  const said = offline(t, ["comment", "eng-7"], {
    stdin: 'factory: triage | done | build\n\nbody "quoted"\n',
  });
  assert.equal(said.status, 0, said.stderr);
  assert.deepEqual(said.ops, [
    { op: "comment", body: 'factory: triage | done | build\n\nbody "quoted"' },
  ]);
  assert.equal(said.copy.comments.length, 2);
  assert.equal(said.copy.comments[1].author, "factory");
  assert.equal(
    said.copy.comments[1].body,
    'factory: triage | done | build\n\nbody "quoted"',
  );
  assert.match(said.copy.comments[1].at, /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/);
  const moved = offline(t, ["move", "eng-7", "build"]);
  assert.equal(moved.status, 0, moved.stderr);
  assert.deepEqual(moved.ops, [{ op: "move", to: "build" }]);
  assert.deepEqual(moved.copy.labels, ["bug", "factory:build"]);
});

test("with FACTORY_ITEMS set, a comment is a record with an outcome the skills name, or a line of the driver", (t) => {
  const skills = ["factory-next", "factory-stage"].map((name) =>
    read(join(root, "skills", name, "SKILL.md")),
  );
  const named = [
    ...skills.join("\n").matchAll(/`factory: <(?:step|gate)> \| ([a-z-]+)`/g),
  ].map((m) => m[1]);
  const outcomes = [
    ...new Set([...named, "done", "escalated", "nothing-to-do", "failed"]),
  ];
  assert.deepEqual([...outcomes].sort(), [
    "approved",
    "done",
    "escalated",
    "failed",
    "nothing-to-do",
    "sent-back",
  ]);
  for (const first of [
    ...outcomes.map((outcome) => `factory: build | ${outcome}`),
    "factory: review | done | approve",
    "factory wait plan-gate: approve the plan.",
    "factory stopped: factory-next failed",
  ]) {
    const taken = offline(t, ["comment", "eng-7"], {
      stdin: `${first}\n\nThe body.\n`,
    });
    assert.equal(taken.status, 0, `${first}: ${taken.stderr}`);
  }
  for (const first of [
    "factory: triage | person",
    "factory: triage | done |",
    "factory: build",
    "factory: build | Done",
    "go",
    "factory says go",
  ]) {
    const refused = offline(t, ["comment", "eng-7"], {
      stdin: `${first}\n\nfactory: build | done\n`,
    });
    assert.equal(refused.status, 1, first);
    assert.ok(refused.stderr.includes(`Not: ${first}`), first);
    assert.deepEqual(refused.ops, [], first);
    assert.equal(refused.copy.comments.length, 1, first);
  }
});

test("with FACTORY_ITEMS set, linear.sh refuses every command that needs Linear", (t) => {
  for (const args of [
    ["intake"],
    ["waiting"],
    ["verdict", "eng-7"],
    ["active"],
    ["replay", "eng-7", "ops", "2026-01-02T10:00:00Z"],
    ["read"],
  ]) {
    const run = offline(t, args);
    assert.equal(run.status, 2, args.join(" "));
    assert.match(run.stderr, /FACTORY_ITEMS is set/);
  }
});

test("linear.sh snapshot copies each item and the open issues that search reads", (t) => {
  const dir = sandbox(t);
  const run = linear(t, ["snapshot", join(dir, "items"), "eng-7", "eng-8"], {
    replies: [
      ["orderBy: updatedAt", { data: { issues: { nodes: [] } } }],
      [
        "issue(id: $a) { identifier title",
        {
          data: {
            issue: {
              identifier: "ENG-7",
              title: "Fix sum",
              description: "The done-when.",
              url: "https://linear.test/ENG-7",
              labels: { nodes: [{ name: "factory:triage" }] },
              comments: { nodes: [] },
            },
          },
        },
      ],
    ],
  });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(read(join(dir, "items/issues.json")).trim(), "[]");
  for (const id of ["eng-7", "eng-8"]) {
    assert.deepEqual(
      JSON.parse(read(join(dir, `items/${id}.json`))).labels,
      ["factory:triage"],
      id,
    );
  }
});

test("linear.sh comment writes the comment at a given time, or now", (t) => {
  const replies = [
    ["issue(id: $a) { id }", { data: { issue: { id: "uuid-7" } } }],
  ];
  const then = linear(t, ["comment", "eng-7", "2026-01-02T10:00:00.001Z"], {
    replies,
    stdin: "factory: x\n",
  });
  assert.equal(then.status, 0, then.stderr);
  assert.match(
    then.calls[1].query,
    /commentCreate\(input: \{issueId: \$a, body: \$b, createdAt: \$at\}\)/,
  );
  assert.equal(then.calls[1].variables.at, "2026-01-02T10:00:00.001Z");
  const now = linear(t, ["comment", "eng-7"], {
    replies,
    stdin: "factory: x\n",
  });
  assert.equal(now.calls[1].variables.at, null);
});

test("linear.sh replay posts the comments and makes the moves in order, at the time the run read the item", (t) => {
  const dir = sandbox(t);
  writeFileSync(
    join(dir, "ops"),
    [
      {
        op: "comment",
        body: "factory: triage | done | build\n\nOne pull request.",
      },
      { op: "move", to: "build" },
      { op: "comment", body: "factory: build | done" },
    ]
      .map((line) => JSON.stringify(line))
      .join("\n") + "\n",
  );
  const run = linear(
    t,
    ["replay", "eng-7", join(dir, "ops"), "2026-01-02T10:00:00Z"],
    {
      replies: [
        ["issue(id: $a) { id }", { data: { issue: { id: "uuid-7" } } }],
        [
          "issueLabels",
          { data: { issueLabels: { nodes: [{ id: "label-build" }] } } },
        ],
        [
          "issue(id: $a) { labels",
          { data: { issue: { labels: { nodes: [] } } } },
        ],
      ],
    },
  );
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(
    run.calls
      .filter((call) => call.query.startsWith("mutation"))
      .map((call) => [call.variables.b, call.variables.at]),
    [
      [
        "factory: triage | done | build\n\nOne pull request.",
        "2026-01-02T10:00:00.001Z",
      ],
      ["label-build", null],
      ["factory: build | done", "2026-01-02T10:00:00.003Z"],
    ],
  );
});

test("linear.sh replay checks every line before it writes, so no agent writes as a person and no replay stops half way", (t) => {
  const dir = sandbox(t);
  const at = "2026-01-02T10:00:00Z";
  const good = { op: "comment", body: "factory: build | done" };
  const lines = (...ops) =>
    writeFileSync(
      join(dir, "ops"),
      ops.map((each) => `${JSON.stringify(each)}\n`).join(""),
    );
  const refused = [
    [{ op: "comment", body: "go" }, /not: \{"op":"comment","body":"go"\}/],
    [{ op: "comment", body: null }, /not: \{"op":"comment","body":null\}/],
    [
      { op: "label", to: "x" },
      /replay knows a move and a comment that starts with 'factory'/,
    ],
    [{ op: "move", to: 7 }, /not: \{"op":"move","to":7\}/],
  ];
  for (const [line, message] of refused) {
    lines(good, line);
    const run = linear(t, ["replay", "eng-7", join(dir, "ops"), at]);
    assert.notEqual(run.status, 0);
    assert.match(run.stderr, message);
    assert.equal(run.calls.length, 0);
  }
  lines(good, { op: "move", to: "nowhere" });
  const unknown = linear(t, ["replay", "eng-7", join(dir, "ops"), at], {
    replies: [["issueLabels", { data: { issueLabels: { nodes: [] } } }]],
  });
  assert.notEqual(unknown.status, 0);
  assert.match(unknown.stderr, /the label factory:nowhere does not exist/);
  assert.equal(
    unknown.calls.filter((call) => call.query.startsWith("mutation")).length,
    0,
  );
  writeFileSync(join(dir, "ops"), "not json\n");
  assert.match(
    linear(t, ["replay", "eng-7", join(dir, "ops"), at]).stderr,
    /is not JSON lines/,
  );
  lines(good);
  const timeless = linear(t, ["replay", "eng-7", join(dir, "ops"), "now"]);
  assert.notEqual(timeless.status, 0);
  assert.match(
    timeless.stderr,
    /the time must be like 2026-01-02T10:00:00Z, not: now/,
  );
  assert.equal(timeless.calls.length, 0);
});

const FAKE_AGENT = `#!/bin/sh
prompt=$(cat)
printf '%s\\n' "$prompt" >> "$FACTORY_TEST/prompts"
case $prompt in
  *factory-next*)
    turn=$(($(cat "$FACTORY_TEST/turn") + 1))
    echo "$turn" > "$FACTORY_TEST/turn"
    [ -f "$FACTORY_TEST/next.$turn" ] || { echo 'the gateway is down' >&2; exit 1; }
    cat "$FACTORY_TEST/next.$turn"
    ;;
  *)
    echo "$(git rev-parse --abbrev-ref HEAD) $prompt" >> "$FACTORY_TEST/stages"
    [ ! -f "$FACTORY_TEST/stage-fails" ] || { echo 'pnpm verify failed'; exit 1; }
    ;;
esac
`;
const TEST_DECLARATION = `# Factory

## Source

- read: \`cat "$FACTORY_TEST/item"\`
- comment: \`{ echo "== {id}"; cat; } >> "$FACTORY_TEST/comments"\`
- branch: \`factory/{id}\`

## Agents

- fake: \`"$FACTORY_TEST/agent"\`

## Steps

### checks

- tests: run \`test -f "$FACTORY_TEST/tests-pass"\`
`;

function drive(
  t,
  answers,
  { verdict, setup = () => {}, declared = TEST_DECLARATION } = {},
) {
  const dir = sandbox(t);
  const repo = join(dir, "repo");
  mkdirSync(join(repo, ".factory"), { recursive: true });
  if (declared) writeFileSync(join(repo, ".factory/factory.md"), declared);
  writeFileSync(join(repo, "README.md"), "fixture\n");
  const git = (...args) =>
    spawnSync(
      "git",
      [
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@example.com",
        "-c",
        "commit.gpgsign=false",
        ...args,
      ],
      {
        cwd: repo,
        encoding: "utf8",
      },
    );
  git("init", "--quiet", "--initial-branch=main");
  git("add", "--all");
  assert.equal(git("commit", "--quiet", "--message", "fixture").status, 0);
  executable(join(dir, "agent"), FAKE_AGENT);
  writeFileSync(join(dir, "turn"), "0");
  answers.forEach((answer, index) =>
    writeFileSync(join(dir, `next.${index + 1}`), answer),
  );
  setup(dir);
  const run = spawnSync(
    "sh",
    [runner, "eng-5", ...(verdict === undefined ? [] : [verdict])],
    {
      cwd: repo,
      encoding: "utf8",
      env: { PATH: process.env.PATH, HOME: dir, FACTORY_TEST: dir },
    },
  );
  const log = (name) => read(join(dir, name));
  return {
    ...run,
    comments: log("comments"),
    prompts: log("prompts"),
    stages: log("stages"),
  };
}

test("run.sh prints the wait and leaves no comment when nothing answered the item", (t) => {
  const run = drive(t, ["wait plan-gate: approve the plan\n"]);
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stdout, "wait plan-gate: approve the plan\n");
  assert.equal(run.comments, "");
  assert.equal(run.prompts, "Use the factory-next skill: item eng-5.\n");
});

test("run.sh comments the answer when a verdict starts no step, so the verdict is never applied twice", (t) => {
  const run = drive(
    t,
    ["Applied the approval.\nwait work-gate: approve the pull request\n"],
    { verdict: "go" },
  );
  assert.equal(run.status, 0, run.stderr);
  assert.equal(
    run.comments,
    "== eng-5\nfactory wait work-gate: approve the pull request\n",
  );
  assert.equal(
    run.prompts,
    "Use the factory-next skill: item eng-5. Verdict: go\n",
  );
  const out = drive(t, ["stop\n"], { verdict: "One more thing." });
  assert.equal(out.status, 0, out.stderr);
  assert.equal(out.stdout, "stop\n");
  assert.equal(out.comments, "");
});

test("run.sh runs each step in the item's worktree and passes the verdict once", (t) => {
  const run = drive(
    t,
    ["run build fake\n", "wait work-gate: approve the pull request\n"],
    {
      verdict: "Add a test.",
    },
  );
  assert.equal(run.status, 0, run.stderr);
  assert.match(
    run.stages,
    /^factory\/eng-5 Use the factory-stage skill: step build, item eng-5\. The declaration is \S+\/repo\/\.factory\/factory\.md\.\n$/,
  );
  assert.deepEqual(
    run.prompts.split("\n").filter((line) => line.includes("factory-next")),
    [
      "Use the factory-next skill: item eng-5. Verdict: Add a test.",
      "Use the factory-next skill: item eng-5.",
    ],
  );
  assert.equal(run.comments, "");
  assert.equal(run.stdout, "wait work-gate: approve the pull request\n");
});

test("run.sh starts the worktree from the item's branch on the remote", (t) => {
  const run = drive(t, ["run build fake\n", "wait work-gate: approve\n"], {
    setup: (dir) => {
      const git = (cwd, ...args) => {
        const done = spawnSync(
          "git",
          [
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "commit.gpgsign=false",
            ...args,
          ],
          {
            cwd,
            encoding: "utf8",
          },
        );
        assert.equal(done.status, 0, done.stderr);
        return done.stdout.trim();
      };
      const repo = join(dir, "repo");
      git(dir, "init", "--quiet", "--bare", "origin.git");
      git(repo, "remote", "add", "origin", join(dir, "origin.git"));
      git(repo, "checkout", "--quiet", "-b", "factory/eng-5");
      writeFileSync(join(repo, "work.txt"), "the first build\n");
      git(repo, "add", "--all");
      git(repo, "commit", "--quiet", "--message", "the first build");
      git(repo, "push", "--quiet", "origin", "factory/eng-5");
      git(repo, "checkout", "--quiet", "main");
      git(repo, "branch", "--quiet", "-D", "factory/eng-5");
      executable(
        join(dir, "agent"),
        FAKE_AGENT.replace(
          'echo "$(git rev-parse',
          'echo "$(cat work.txt 2>&1) $(git rev-parse',
        ),
      );
    },
  });
  assert.equal(run.status, 0, run.stderr);
  assert.match(run.stages, /^the first build factory\/eng-5 /);
});

test("run.sh records a check that declares no run command, and stops", (t) => {
  const run = drive(t, ["run lint\n", "wait work-gate: approve\n"], {
    verdict: "approve",
  });
  assert.equal(run.status, 1);
  assert.match(
    run.comments,
    /^== eng-5\nfactory: lint \| failed\n\n```\nThe declaration has no `run` command for the check 'lint'\.\n```\n$/,
  );
  const external = drive(t, ["run review\n", "wait work-gate: approve\n"], {
    declared: `${TEST_DECLARATION}- review: an outside review. \`touch "$FACTORY_TEST/ran"\` is no run command.\n`,
  });
  assert.equal(external.status, 1);
  assert.match(
    external.comments,
    /factory: review \| failed\n\n```\nThe declaration has no `run` command/,
  );
});

test("run.sh fills the item id into a run check", (t) => {
  const run = drive(t, ["run ci\n", "wait work-gate: approve\n"], {
    declared: `${TEST_DECLARATION}- ci: run \`echo "built {id}"\`. It waits for the build.\n`,
  });
  assert.equal(run.status, 0, run.stderr);
  assert.match(
    run.comments,
    /^== eng-5\nfactory: ci \| done\n\n```\nbuilt eng-5\n```\n$/,
  );
});

test("run.sh records a run check by its exit code and goes on", (t) => {
  const failing = drive(t, ["run tests\n", "wait work-gate: approve\n"]);
  assert.equal(failing.status, 0, failing.stderr);
  assert.match(failing.comments, /^== eng-5\nfactory: tests \| failed\n/);
  const passing = drive(t, ["run tests\n", "wait work-gate: approve\n"], {
    setup: (dir) => writeFileSync(join(dir, "tests-pass"), ""),
  });
  assert.match(passing.comments, /^== eng-5\nfactory: tests \| done\n/);
});

test("run.sh records a step that fails, with the end of its output, and stops", (t) => {
  const run = drive(t, ["run build fake\n", "wait work-gate: approve\n"], {
    setup: (dir) => writeFileSync(join(dir, "stage-fails"), ""),
  });
  assert.equal(run.status, 1);
  assert.match(
    run.comments,
    /^== eng-5\nfactory: build \| failed\n\n```\npnpm verify failed\n```\n$/,
  );
  assert.equal(
    run.prompts.split("\n").filter((line) => line.includes("factory-next"))
      .length,
    1,
  );
});

test("run.sh stops when a step runs and leaves no record", (t) => {
  const run = drive(t, [
    "run build fake\n",
    "run build fake\n",
    "run build fake\n",
  ]);
  assert.equal(run.status, 1);
  assert.equal(run.stages.split("\n").filter(Boolean).length, 1);
  assert.match(
    run.comments,
    /^== eng-5\nfactory: build \| failed\n\n```\nThe step ran and left no record\.\n```\n$/,
  );
});

test("run.sh says on the item why it stopped when factory-next fails or gives no answer", (t) => {
  const down = drive(t, []);
  assert.equal(down.status, 1);
  assert.match(
    down.comments,
    /^== eng-5\nfactory stopped: factory-next failed\n\n```\nthe gateway is down\n```\n$/,
  );
  const vague = drive(t, ["I think the item is fine.\n"]);
  assert.equal(vague.status, 1);
  assert.match(
    vague.comments,
    /^== eng-5\nfactory stopped: factory-next gave no answer\n\n```\nI think the item is fine\.\n```\n$/,
  );
});

test("run.sh exits 2 and touches no item when the declaration or an argument is missing", (t) => {
  const undeclared = drive(t, [], { declared: null });
  assert.equal(undeclared.status, 2);
  assert.match(undeclared.stderr, /factory\.md is missing/);
  const kindless = drive(t, [], {
    declared: TEST_DECLARATION.replace(/- fake: .*\n/, ""),
  });
  assert.equal(kindless.status, 2);
  assert.match(kindless.stderr, /declares no agent kind/);
  assert.equal(spawnSync("sh", [runner], { encoding: "utf8" }).status, 2);
  const injected = spawnSync("sh", [runner, "eng-5;touch${IFS}pwned"], {
    encoding: "utf8",
    cwd: tmpdir(),
  });
  assert.equal(injected.status, 2);
  assert.match(injected.stderr, /the item id may hold only/);
  assert.equal(undeclared.comments + kindless.comments, "");
});
