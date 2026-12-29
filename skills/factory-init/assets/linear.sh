#!/bin/sh
set -eu

usage='usage: linear.sh <command>

Source commands for a factory whose items are Linear issues.

  intake                  the ids at factory:intake, in lower case, except the
                          items whose newest comment says the factory stopped
  read <id>               the item as JSON: title, body, labels, comments
  move <id> <to>          set the marker: add factory:<to>, remove every other factory: label
  comment <id> [at]       post stdin as a comment, written at the time <at> when given
  search <text>           the open issues whose title, body or comments contain the text
  waiting                 the ids in the factory whose newest comment a person wrote
  verdict <id>            that comment, or nothing
  active                  the ids at a step of the factory
  snapshot <dir> <id>...  copy each item to <dir>/<id>.json, and the open issues
                          that search reads to <dir>/issues.json
  replay <id> <file> <at> post the comments and make the moves that <file> lists.
                          It checks every line before it writes. The comments are
                          written at <at>, the time the run read the item, so a
                          review or a comment that came during the run stays newer

With FACTORY_ITEMS set to a snapshot directory, read, move, comment and search
work on the copies and need no key. A comment or a move changes the copy and
adds one line to <id>.ops, which replay reads. The job that runs an agent works
this way, so it holds no key that writes to Linear. There, a comment is a
record with a known outcome on its first line, or the driver'"'"'s wait or
stopped line.

In .factory/factory.md:

  - intake: `.factory/linear.sh intake`
  - read: `.factory/linear.sh read {id}`
  - move: `.factory/linear.sh move {id} {to}`
  - comment: `.factory/linear.sh comment {id}`
  - search: `.factory/linear.sh search "{text}"`

Needs curl, jq, LINEAR_API_KEY, and LINEAR_TEAM (the team key, such as ENG).
The labels factory:<step> must exist in the team.'

fail() { printf 'linear.sh: %s\n' "$1" >&2; exit "${2:-1}"; }
[ $# -ge 1 ] || fail "$usage" 2
record='^factory (wait|stopped)|^factory: [a-z0-9-]+ \| (done|escalated|nothing-to-do|failed|approved|sent-back)( \| [^|]+)?$'
matches='.[] | select([.title, .body, .comments[]] | any(. != null and contains($text))) | "\(.id)\t\(.title)"'

if [ -n "${FACTORY_ITEMS:-}" ]; then
  copy=$FACTORY_ITEMS/${2:-}.json
  case "$1 $#" in
    'read 2')
      cat "$copy"
      ;;
    'move 3')
      jq --arg to "factory:$3" '.labels = [.labels[] | select(startswith("factory:") | not)] + [$to]' "$copy" > "$copy.next"
      mv "$copy.next" "$copy"
      jq -cn --arg to "$3" '{op: "move", to: $to}' >> "$FACTORY_ITEMS/$2.ops"
      ;;
    'comment 2')
      body=$(cat)
      printf '%s\n' "$body" | head -n 1 | grep -Eq "$record" ||
        fail "a record starts with 'factory: <step> | <outcome>', where the outcome is done, escalated, nothing-to-do, failed, approved or sent-back, and a result follows after one more ' | '. Not: $(printf '%s\n' "$body" | head -n 1)"
      jq --arg body "$body" --arg at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" '.comments += [{author: "factory", at: $at, body: $body}]' "$copy" > "$copy.next"
      mv "$copy.next" "$copy"
      jq -cn --arg body "$body" '{op: "comment", body: $body}' >> "$FACTORY_ITEMS/$2.ops"
      ;;
    'search 2')
      jq -r --arg text "$2" "$matches" "$FACTORY_ITEMS/issues.json"
      ;;
    *)
      fail "FACTORY_ITEMS is set, so only read <id>, move <id> <to>, comment <id> and search <text> work here" 2
      ;;
  esac
  exit 0
fi

: "${LINEAR_API_KEY:?linear.sh: LINEAR_API_KEY is not set}"
: "${LINEAR_TEAM:?linear.sh: LINEAR_TEAM is not set}"

gql() {
  payload=$(jq -cn --arg query "$1" --argjson variables "$2" '{query: $query, variables: $variables}')
  response=$(curl -fsS https://api.linear.app/graphql -H "Authorization: $LINEAR_API_KEY" -H 'Content-Type: application/json' --data "$payload")
  printf '%s' "$response" | jq -e 'if .errors then error(.errors | tostring) else .data end'
}
vars() {
  jq -cn --arg team "$LINEAR_TEAM" --arg a "${1:-}" --arg b "${2:-}" --arg at "${3:-}" \
    '{team: $team, a: $a, b: $b, at: (if $at == "" then null else $at end)}'
}
label() {
  found=$(gql 'query($a: String!, $team: String!) { issueLabels(filter: {name: {eq: $a}, or: [{team: {key: {eq: $team}}}, {team: {null: true}}]}) { nodes { id } } }' "$(vars "factory:$1")")
  printf '%s' "$found" | jq -er '.issueLabels.nodes[0].id' || fail "the label factory:$1 does not exist"
}
out_of_factory='["factory:intake", "factory:person", "factory:released"]'
in_factory='issues(first: 100, filter: {team: {key: {eq: $team}}, and: [{labels: {some: {name: {startsWith: "factory:"}}}}, {labels: {every: {name: {nin: $out}}}}]})'
open_issues() {
  found=$(gql 'query($team: String!) { issues(first: 100, orderBy: updatedAt, filter: {team: {key: {eq: $team}}, state: {type: {nin: ["completed", "canceled"]}}}) { nodes { identifier title description comments(first: 20) { nodes { body } } } } }' "$(vars)")
  printf '%s' "$found" | jq '[.issues.nodes[] | {id: (.identifier | ascii_downcase), title, body: .description, comments: [.comments.nodes[].body]}]'
}
person_comment='(.comments.nodes | sort_by(.createdAt) | last) as $c
  | select($c != null and $c.user != null and $c.botActor == null and ($c.body | startswith("factory") | not))'

command=$1
shift
case $command in
  intake)
    [ $# -eq 0 ] || fail 'usage: linear.sh intake' 2
    found=$(gql 'query($team: String!) { issues(first: 100, filter: {team: {key: {eq: $team}}, labels: {some: {name: {eq: "factory:intake"}}}}) { nodes { identifier comments(first: 50) { nodes { body createdAt } } } } }' "$(vars)")
    printf '%s' "$found" | jq -r '.issues.nodes[]
      | select((.comments.nodes | sort_by(.createdAt) | last | .body // "") | startswith("factory stopped") | not)
      | .identifier | ascii_downcase'
    ;;
  read)
    [ $# -eq 1 ] || fail 'usage: linear.sh read <id>' 2
    found=$(gql 'query($a: String!) { issue(id: $a) { identifier title description url labels { nodes { name } } comments(first: 250) { nodes { body createdAt user { name } botActor { name } } } } }' "$(vars "$1")")
    printf '%s' "$found" | jq '.issue | {id: .identifier, title, body: .description, url, labels: [.labels.nodes[].name],
      comments: (.comments.nodes | sort_by(.createdAt) | map({author: (.user.name // .botActor.name), at: .createdAt, body}))}'
    ;;
  move)
    [ $# -eq 2 ] || fail 'usage: linear.sh move <id> <to>' 2
    to=$(label "$2")
    found=$(gql 'query($a: String!) { issue(id: $a) { labels { nodes { id name } } } }' "$(vars "$1")")
    gql 'mutation($a: String!, $b: String!) { issueAddLabel(id: $a, labelId: $b) { success } }' "$(vars "$1" "$to")" > /dev/null
    printf '%s' "$found" | jq -r --arg to "$to" '.issue.labels.nodes[] | select((.name | startswith("factory:")) and .id != $to) | .id' |
      while read -r from; do
        gql 'mutation($a: String!, $b: String!) { issueRemoveLabel(id: $a, labelId: $b) { success } }' "$(vars "$1" "$from")" > /dev/null
      done
    ;;
  comment)
    [ $# -ge 1 ] && [ $# -le 2 ] || fail 'usage: linear.sh comment <id> [at]' 2
    body=$(cat)
    found=$(gql 'query($a: String!) { issue(id: $a) { id } }' "$(vars "$1")")
    issue=$(printf '%s' "$found" | jq -er '.issue.id')
    gql 'mutation($a: String!, $b: String!, $at: DateTime) { commentCreate(input: {issueId: $a, body: $b, createdAt: $at}) { success } }' "$(vars "$issue" "$body" "${2:-}")" > /dev/null
    ;;
  search)
    [ $# -eq 1 ] || fail 'usage: linear.sh search <text>' 2
    open_issues | jq -r --arg text "$1" "$matches"
    ;;
  waiting)
    [ $# -eq 0 ] || fail 'usage: linear.sh waiting' 2
    found=$(gql "query(\$team: String!, \$out: [String!]) { $in_factory { nodes { identifier comments(first: 50) { nodes { body createdAt user { id } botActor { id } } } } } }" \
      "$(vars | jq -c --argjson out "$out_of_factory" '. + {out: $out}')")
    printf '%s' "$found" | jq -r ".issues.nodes[] | $person_comment | .identifier | ascii_downcase"
    ;;
  active)
    [ $# -eq 0 ] || fail 'usage: linear.sh active' 2
    found=$(gql "query(\$team: String!, \$out: [String!]) { $in_factory { nodes { identifier } } }" \
      "$(vars | jq -c --argjson out "$out_of_factory" '. + {out: $out}')")
    printf '%s' "$found" | jq -r '.issues.nodes[].identifier | ascii_downcase'
    ;;
  snapshot)
    [ $# -ge 2 ] || fail 'usage: linear.sh snapshot <dir> <id>...' 2
    dir=$1
    shift
    mkdir -p "$dir"
    open_issues > "$dir/issues.json"
    for id in "$@"; do "$0" read "$id" > "$dir/$id.json"; done
    ;;
  replay)
    [ $# -eq 3 ] || fail 'usage: linear.sh replay <id> <file> <at>' 2
    case $3 in
      [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9]Z) ;;
      *) fail "the time must be like 2026-01-02T10:00:00Z, not: $3" ;;
    esac
    bad=$(jq -c 'select(((.op == "move" and (.to | type == "string"))
      or (.op == "comment" and (.body | type == "string" and startswith("factory")))) | not)' "$2") ||
      fail "the file to replay is not JSON lines: $2"
    [ -z "$bad" ] || fail "replay knows a move and a comment that starts with 'factory', not: $(printf '%s\n' "$bad" | head -n 1)"
    jq -r 'select(.op == "move") | .to' "$2" | sort -u | while read -r to; do label "$to" > /dev/null; done
    n=0
    while read -r line; do
      n=$((n + 1))
      case $(printf '%s' "$line" | jq -r .op) in
        comment) printf '%s' "$line" | jq -r .body | "$0" comment "$1" "$(printf '%s.%03dZ' "${3%Z}" "$n")" ;;
        move) "$0" move "$1" "$(printf '%s' "$line" | jq -r .to)" ;;
      esac
    done < "$2"
    ;;
  verdict)
    [ $# -eq 1 ] || fail 'usage: linear.sh verdict <id>' 2
    found=$(gql 'query($a: String!) { issue(id: $a) { comments(first: 250) { nodes { body createdAt user { id } botActor { id } } } } }' "$(vars "$1")")
    printf '%s' "$found" | jq -r ".issue | $person_comment | \$c.body"
    ;;
  *)
    fail "$usage" 2
    ;;
esac
