#!/bin/sh
set -eu

usage='usage: run.sh <item-id> [verdict]

Drives one item through the factory declared in .factory/factory.md until it
waits for a person. Run it from the checkout that holds the declaration.

stdout  the last factory-next answer: "wait <step>: ..." or "stop". When a
        verdict starts no step, the wait is also a comment on the item.
exit    0 the item waits or is out of the factory
        1 the run stopped, and a comment on the item says why
        2 usage or declaration error'

[ $# -ge 1 ] && [ $# -le 2 ] || { printf '%s\n' "$usage" >&2; exit 2; }
id=$1
verdict=${2:-}
case $id in
  *[!A-Za-z0-9._-]*) echo "run.sh: the item id may hold only letters, digits, '.', '_' and '-'" >&2; exit 2 ;;
esac
file=$PWD/.factory/factory.md
[ -f "$file" ] || { echo "run.sh: $file is missing" >&2; exit 2; }

declared() {
  sed -n "s/^- $1: [^\`]*\`\([^\`]*\)\`.*/\1/p" "$file" | head -n 1
}
filled() {
  declared "$1" | sed "s|{id}|$id|g"
}
check() {
  sed -n "s/^- $1: run \`\([^\`]*\)\`.*/\1/p" "$file" | head -n 1 | sed "s|{id}|$id|g"
}
agent() {
  command=$(declared "$1")
  [ -n "$command" ] || { echo "run.sh: $file declares no agent kind '$1'" >&2; return 2; }
  printf '%s\n' "$2" | sh -c "$command"
}
record() {
  { printf 'factory: %s | %s\n\n```\n' "$1" "$2"; tail -n 40; printf '```\n'; } | sh -c "$(filled comment)"
}
stopped() {
  { printf 'factory stopped: %s\n\n```\n' "$1"; tail -n 40; printf '```\n'; } | sh -c "$(filled comment)"
  exit 1
}

first=$(awk '/^## Agents/ { on = 1; next } /^## / { on = 0 } on && /^- / { sub(/^- /, ""); sub(/:.*/, ""); print; exit }' "$file")
[ -n "$first" ] || { echo "run.sh: $file declares no agent kind" >&2; exit 2; }
branch=$(filled branch)
[ -n "$branch" ] || { echo "run.sh: $file declares no branch" >&2; exit 2; }

tree=$(dirname "$PWD")/$(basename "$PWD").$(printf '%s' "$branch" | tr '/' '-')
if [ ! -d "$tree" ]; then
  if git fetch --quiet origin "+$branch:refs/remotes/origin/$branch" 2>/dev/null; then
    git worktree add --quiet -B "$branch" "$tree" "origin/$branch"
  elif git show-ref --verify --quiet "refs/heads/$branch"; then
    git worktree add --quiet "$tree" "$branch"
  else
    git worktree add --quiet -b "$branch" "$tree"
  fi
fi

log=$(mktemp -d)
trap 'rm -rf "$log"' EXIT

work() {
  name=$1
  kind=${2:-}
  if [ -n "$kind" ]; then
    (cd "$tree" && agent "$kind" "Use the factory-stage skill: step $name, item $id. The declaration is $file.") > "$log/$name" 2>&1 ||
      { record "$name" failed < "$log/$name"; return 1; }
  else
    command=$(check "$name")
    [ -n "$command" ] || { echo "The declaration has no \`run\` command for the check '$name'." | record "$name" failed; return 1; }
    if (cd "$tree" && sh -c "$command") > "$log/$name" 2>&1; then outcome='done'; else outcome='failed'; fi
    record "$name" "$outcome" < "$log/$name"
  fi
}

previous=
turn=0
while [ "$turn" -lt 60 ]; do
  turn=$((turn + 1))
  answer=$(agent "$first" "Use the factory-next skill: item $id.${verdict:+ Verdict: $verdict}" 2> "$log/next") || {
    [ -z "$answer" ] || printf '%s\n' "$answer" >> "$log/next"
    stopped 'factory-next failed' < "$log/next"
  }
  runs=$(printf '%s\n' "$answer" | grep '^run ' || true)
  if [ -z "$runs" ]; then
    last=$(printf '%s\n' "$answer" | grep -E '^(wait |stop$)' | tail -n 1)
    [ -n "$last" ] || stopped 'factory-next gave no answer' <<EOF
$answer
EOF
    [ "$turn" -gt 1 ] || [ -z "$verdict" ] || [ "$last" = stop ] || printf 'factory %s\n' "$last" | sh -c "$(filled comment)"
    printf '%s\n' "$last"
    exit 0
  fi
  verdict=
  if [ "$runs" = "$previous" ]; then
    name=$(printf '%s\n' "$runs" | head -n 1 | cut -d ' ' -f 2)
    echo 'The step ran and left no record.' | record "$name" failed
    exit 1
  fi
  previous=$runs

  pids=
  while read -r _ name kind; do
    work "$name" "$kind" &
    pids="$pids $!"
  done <<EOF
$runs
EOF
  failed=0
  for pid in $pids; do wait "$pid" || failed=1; done
  [ "$failed" -eq 0 ] || exit 1
done

stopped "the item did not settle in $turn turns" <<EOF
$answer
EOF
