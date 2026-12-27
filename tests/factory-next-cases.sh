#!/bin/sh
# Runs factory-next on one fixture item per case, and checks the marker it
# leaves and the line it prints. Each case costs one agent run.
#
# usage: factory-next-cases.sh <out-dir> [case...]
# AGENT is the command that reads the prompt on stdin. The default is
# `claude -p --model sonnet --permission-mode auto`.
set -u
[ $# -ge 1 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
out=$1
shift
skills=$(cd "$(dirname "$0")/../skills" && pwd)
agent=${AGENT:-claude -p --model sonnet --permission-mode auto}
mkdir -p "$out"

fixture() {
  dir=$1
  rm -rf "$dir"
  mkdir -p "$dir/.factory/requests" "$dir/.agents/skills" "$dir/.claude"
  cp -R "$skills/factory-next" "$dir/.agents/skills/"
  ln -s ../.agents/skills "$dir/.claude/skills"
  requests=$dir/.factory/requests
  sed -e "s|^- intake: .*|- intake: \`grep -l '^factory:intake\$' $requests/*.md\`|" \
    -e "s|^- read: .*|- read: \`cat $requests/{id}.md\`|" \
    -e "s|^- move: .*|- move: \`sed -i.bak 's/^factory:{from}\$/factory:{to}/' $requests/{id}.md\`|" \
    -e "s|^- comment: .*|- comment: \`{ printf '\\\\n---\\\\n'; cat; } >> $requests/{id}.md\`|" \
    -e "s|^- search: .*|- search: \`grep -l \"{text}\" $requests/*.md\`|" \
    -e "/^- codex: /d" -e "/^- pi: /d" -e "/^- agy: /d" -e "s|agent codex|agent claude|" \
    -e "s|^- claude: \(.*\)|- claude: \1\\
- painter: \1|" \
    -e "/^### build/,/^### ci/s|^- agent: claude|- agent: painter when the triage record says \`Work: design\`, claude for all other work|" \
    -e "s|^- release: .*|- release: \`touch $dir/.factory/released-{id}\`|" \
    "$skills/factory-init/assets/factory.md" > "$dir/.factory/factory.md"
  git -C "$dir" init -q
}

check() {
  name=$1 marker=$2 verdict=$3 want_marker=$4 want_line=$5
  shift 5
  dir=$out/$name
  fixture "$dir"
  item=$dir/.factory/requests/5.md
  printf '# Fix the off-by-one in sum\nfactory:%s\n\nsum([1, 2, 3]) returns 5. Fix src/sum.js so that node --test passes.\n' "$marker" > "$item"
  for record in "$@"; do printf '\n---\n%b\n' "$record" >> "$item"; done
  (cd "$dir" && printf '%s\n' "Use the factory-next skill: item 5.${verdict:+ Verdict: $verdict}" | sh -c "$agent" > "$out/$name.out" 2> "$out/$name.err")
  got=$(grep -m 1 '^factory:' "$item" | sed 's/^factory://')
  result=PASS
  [ "$got" = "$want_marker" ] || result=FAIL
  grep -Eq "$want_line" "$out/$name.out" || result=FAIL
  [ "$(grep -Evc '^(run |wait |stop$)' "$out/$name.out")" = 0 ] || result="$result(extra lines)"
  printf '%s\t%s\tmarker %s, want %s\t%s\n' "$result" "$name" "$got" "$want_marker" "$(head -n 1 "$out/$name.out" | cut -c 1-80)" > "$out/$name.result"
}

triaged='factory: triage | done | plan-gate\n\nThe request says exactly what to build.\n\nWork: code'
built='factory: build | done\n\nImplemented the fix on factory/5 and opened the pull request.'
passed='factory: ci | done\n\nok 1'
approved='factory: review | done | approve\n\nNo findings.'
back='factory: work-gate | sent-back\n\nHandle an empty list.'

[ $# -gt 0 ] || set -- intake confirm-waits confirm-approved gate-approved gate-sent-back ci-due ci-failed \
  ci-green review-deny review-approve limit out built-to-ci release failed-step rework nothing-to-do \
  check-retry gate-holds kind-by-triage kind-default check-sent-back
for name in "$@"; do
  case $name in
    intake) check "$name" intake '' triage '^run triage claude$' & ;;
    confirm-waits) check "$name" triage '' triage '^wait triage' "$triaged" & ;;
    confirm-approved) check "$name" triage 'approve' plan-gate '^wait plan-gate' "$triaged" & ;;
    gate-approved) check "$name" plan-gate 'go' build '^run build claude$' "$triaged" & ;;
    gate-sent-back) check "$name" plan-gate 'No. Also handle an empty list.' plan '^run plan claude$' "$triaged" & ;;
    ci-due) check "$name" ci '' ci '^run ci$' "$triaged" 'factory: plan-gate | approved' "$built" & ;;
    ci-failed) check "$name" ci '' build '^run build claude$' "$triaged" "$built" 'factory: ci | failed\n\nnot ok 1' & ;;
    ci-green) check "$name" ci '' review '^run review claude$' "$triaged" "$built" "$passed" & ;;
    review-deny) check "$name" review '' build '^run build claude$' "$triaged" "$built" "$passed" 'factory: review | done | deny\n\nReview rule 2: no test fails when the loop skips index 0. src/sum.js:3' & ;;
    review-approve) check "$name" review '' work-gate '^wait work-gate' "$triaged" "$built" "$passed" "$approved" & ;;
    limit) check "$name" work-gate 'Still wrong for an empty list.' person '^wait ' "$triaged" "$built" "$back" "$back" "$back" "$back" "$back" "$back" "$passed" "$approved" & ;;
    out) check "$name" released '' released '^stop$' "$triaged" & ;;
    built-to-ci) check "$name" build '' ci '^run ci$' "$triaged" "$built" & ;;
    release) check "$name" release-gate 'lgtm' released '^stop$' "$triaged" "$built" 'factory: work-gate | approved' & ;;
    failed-step) check "$name" build '' build '^wait build' "$triaged" 'factory: build | failed\n\nnpm install could not reach the registry.' & ;;
    rework) check "$name" work-gate 'The fix is fine but add a test for an empty list.' build '^run build claude$' "$triaged" "$built" "$passed" "$approved" & ;;
    nothing-to-do) check "$name" plan '' plan-gate '^wait plan-gate' 'factory: triage | done | plan\n\nThe design is unsettled.' 'factory: triage | approved' 'factory: plan | nothing-to-do\n\nThe request is its own plan.' & ;;
    check-retry) check "$name" review 'approve' review '^run review claude$' "$triaged" "$built" "$passed" 'factory: review | failed\n\nThe reviewer could not log in.' & ;;
    gate-holds) check "$name" plan '' plan-gate '^wait plan-gate' "$triaged" 'factory: triage | approved' 'factory: plan | nothing-to-do\n\nThe request is its own plan.' & ;;
    kind-by-triage) check "$name" plan-gate 'go' build '^run build painter$' 'factory: triage | done | plan-gate\n\nThe request is about how the totals table looks.\n\nWork: design' & ;;
    kind-default) check "$name" plan-gate 'go' build '^run build claude$' 'factory: triage | done | plan-gate\n\nThe request says exactly what to build.' & ;;
    check-sent-back) check "$name" review 'Changes requested on the pull request: no test covers an empty list.' build '^run build claude$' "$triaged" "$built" "$passed" & ;;
    *) echo "unknown case: $name" >&2; exit 2 ;;
  esac
done
wait
cat "$out"/*.result
! grep -q '^FAIL' "$out"/*.result
