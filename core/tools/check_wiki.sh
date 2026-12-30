#!/usr/bin/env bash
# The checks of a Wikion's wiki that need nothing of its topic: the registries, BibTeX, the OKF format, the log, links,
# tables, math and the rules naming no agent tool. A repository's own check command sources this file and the topic's
# checks and calls them (tests/check_docs.sh). Run alone, it runs the checks below:  bash core/tools/check_wiki.sh <root>
# Needs bash, grep, sort, uniq and perl.
set -u

fail=0
results=0
current_group=""
pass() { printf '  ok    %s\n' "$1"; results=$((results + 1)); }
bad()  { printf '  FAIL  %s\n' "$1"; fail=1; results=$((results + 1)); }
# The name of a group is printed before its first check.
group() { [ "$current_group" = "$1" ] || { echo "$1"; current_group=$1; }; }
# Run one check: a check that is missing, or prints no result, fails instead of passing unnoticed.
run() {
  local before=$results
  if ! declare -F "$1" >/dev/null; then bad "the check $1 is missing"; return; fi
  "$@"
  [ "$results" -gt "$before" ] || bad "the check $1 printed no result"
}
summary() {
echo
[ $fail -eq 0 ] && echo "All checks passed." || echo "Some checks FAILED."
}

# The paths and registries the checks read, from the repository's root.
core_setup() {
ROOT=$1
DOCS="$ROOT/content/wiki"
PROC="$DOCS/papers/index.md"   # the generated registry
BACK="$ROOT/content/meta/backlog.md"
INDEX_PAGES="index"   # non-paper pages allowed in content/wiki/papers/

# First-column keys of a Markdown table: rows starting with "| `key`" or "| [`key`](...)".
keys() { perl -ne 'print "$1\n" if /^\|\s*\[?`([^`]+)`/' "$1"; }

processed=$(keys "$PROC")
backlog=$(keys "$BACK")
REV="$DOCS/reviews/index.md"
reviews=$(keys "$REV")
plist=$(echo $processed | tr ' ' '|')
# Keys of the other processed pages that the topic registers outside papers/ and reviews/ (its benchmarks, say):
# topic_setup adds them, and the link policy (check 10) treats them as it treats reviews.
other_keys=""
}

check_registry_lists() {
group "Paper registry"
# 1. A paper is never both processed and in the backlog.
both=$(comm -12 <(echo "$processed" | sort -u) <(echo "$backlog" | sort -u))
[ -z "$both" ] && pass "processed ∩ backlog = ∅" || bad "in both the registry and content/meta/backlog.md: $(echo $both)"

# 2./3. No duplicate entries in either list.
dup=$(echo "$processed" | sort | uniq -d)
[ -z "$dup" ] && pass "no duplicate keys in the registry" || bad "duplicate keys in the registry: $(echo $dup)"
dup=$(echo "$backlog" | sort | uniq -d)
[ -z "$dup" ] && pass "no duplicate keys in content/meta/backlog.md" || bad "duplicate keys in content/meta/backlog.md: $(echo $dup)"
}

check_registry_pages() {
group "Paper registry"
# 4. Every processed paper has its page.
miss=""; for k in $processed; do [ -f "$DOCS/papers/$k.md" ] || miss="$miss $k"; done
[ -z "$miss" ] && pass "every processed paper has content/wiki/papers/<key>.md" || bad "processed but no page:$miss"

# 5. content/wiki/papers/ holds only processed papers (plus the index pages).
extra=""; for f in "$DOCS"/papers/*.md; do k=$(basename "$f" .md)
  case " $INDEX_PAGES " in *" $k "*) continue;; esac
  echo "$processed" | grep -qx "$k" || extra="$extra $k"; done
[ -z "$extra" ] && pass "content/wiki/papers/ contains no unprocessed/draft pages" || bad "page without a registry row:$extra"

# 6. Every processed row names the agent and a date (Processed by column).
nodate=$(perl -ne 'if (/^\|\s*\[?`([^`]+)`/) { my $k=$1; my @c=split /\s*\|\s*/; my $by=$c[-2]//"";
  print "$k\n" unless $by =~ /\d{4}-\d{2}-\d{2}/ && $by =~ /[A-Za-z]{3,}/ }' "$PROC")
[ -z "$nodate" ] && pass "every processed row records agent and date" || bad "processed rows missing agent/date: $(echo $nodate)"

# 7. (merged into the registry of papers/index.md.)
}

check_review_registry() {
group "Reviews"
# R1. Reviews are in neither the backlog nor the paper registry, with no duplicates; each row has agent and date.
o=$(comm -12 <(echo "$reviews" | sort -u) <( (echo "$backlog"; echo "$processed") | sort -u))
d=$(echo "$reviews" | sort | uniq -d)
nd=$(perl -ne 'if (/^\|\s*\[`([^`]+)`/) { my $k=$1; my @c=split /\s*\|\s*/; my $by=$c[-1]//""; print "$k " unless $by =~ /\d{4}-\d{2}-\d{2}/ && $by =~ /[A-Za-z]{3,}/ }' "$REV")
[ -z "$o$d$nd" ] && pass "reviews: not in backlog or processed, unique, agent and date recorded" || bad "reviews registry (overlap:$(echo $o); dup:$(echo $d); no agent/date:$nd)"
}

check_bibtex() {
group "BibTeX"
# 11. Every processed paper page carries its BibTeX entry.
nobib=""; for k in $processed; do grep -q '^```bibtex' "$DOCS/papers/$k.md" || nobib="$nobib $k"; done
[ -z "$nobib" ] && pass "every processed paper page has a bibtex block" || bad "processed pages without a bibtex block:$nobib"
}

check_agent_ideas() {
local d=""
group "Agent-suggested ideas"
AI="$DOCS/ideas/from-agents.md"
# 26. ideas/from-agents.md names only processed papers in `reviewed_against` (a paper agent does not review it, so it
#     need not name them all); statuses are valid.
rev=$(perl -ne 'if (/^reviewed_against:\s*\[(.*)\]/) { print join("\n", map { s/^\s+|\s+$//g; $_ } split /,/, $1), "\n" }' "$AI" | sort -u)
grep -q '^reviewed_against:[[:space:]]*\[.*\]' "$AI" || d="no reviewed_against list;"
d="$d$(comm -23 <(echo "$rev" | grep .) <(echo "$processed" | sort -u) | tr -d '\t' | tr '\n' ' ')"
badst=$(perl -ne 'if (/^\|\s*(A\d+)\s*\|/) { my @c = map { s/^\s+|\s+$//gr } split /\|/; print "$1 " unless $c[4] =~ /^(open|strengthened|weakened|tested|superseded|dropped)$/ }' "$AI")
[ -z "${d// /}$badst" ] && pass "ideas/from-agents.md names only processed papers as reviewed; statuses valid" \
  || bad "ideas/from-agents.md (reviewed against unknown papers: $d; invalid status: $badst)"
}

check_okf() {
group "OKF v0.3"
# 14. Conformance and trust signals (OKF v0.3): reserved files, type, generated, sources, footnotes,
#     status, verified, stale_after. Past stale_after dates are a warning, not a failure.
okf=$(perl - "$DOCS" <<'PERL'
use strict; use warnings; use File::Find; use File::Basename;
my $root = shift; my @f; find({no_chdir=>1, wanted=>sub { push @f,$_ if /\.md$/ }}, $root);
my $ISO = qr/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/;
my $ACTOR = qr/^(?:[a-z][\w-]*:\S+|[\w.-]+\/\S+)$/;  # OKF 0.3 §7: <scheme>:<id> (human:, team:, process:, …) or <producer>/<version>
my @now = gmtime; my $today = sprintf("%04d-%02d-%02d",$now[5]+1900,$now[4]+1,$now[3]);
for my $f (sort @f) {
  (my $n = $f) =~ s/^\Q$root\E\/?//;
  open my $h,'<',$f or die; my @l = <$h>; close $h; s/\r?\n$// for @l;
  my $base = basename($f); my $end;
  if (@l && $l[0] eq '---') { for my $i (1..$#l) { if ($l[$i] eq '---') { $end=$i; last } } }
  my @fm = defined $end ? @l[1..$end-1] : ();
  if ($base eq 'index.md') {
    if ($n eq 'index.md') {  # OKF 0.3 §8.1: okf_version, plus optional bundle title, description and license
      print "$n: root index must declare okf_version \"0.3\"\n" unless grep { $_ eq 'okf_version: "0.3"' } @fm;
      for my $l (@fm) { print "$n: root index frontmatter allows okf_version, title, description, license (got '$l')\n"
        unless $l =~ /^(?:okf_version|title|description|license):\s/; } }
    else { print "$n: index.md must have no frontmatter\n" if defined $end; }
    next; }
  if ($base eq 'log.md') {
    print "$n: log.md must have no frontmatter\n" if defined $end;
    my @d = map { /^## (.*)$/ ? $1 : () } @l; my $p;
    for my $d (@d) { print "$n: bad date heading '$d'\n" unless $d =~ /^\d{4}-\d{2}-\d{2}$/;
      print "$n: dates must be newest first ($p before $d)\n" if defined $p && $p le $d; $p=$d; }
    next; }
  unless (defined $end) { print "$n: no YAML frontmatter\n"; next; }
  my (%k,@src,$block);
  for my $l (@fm) {
    if ($l =~ /^([A-Za-z_]+):\s*(.*)$/) { my ($key,$v)=($1,$2); $k{$key}=$v; $block=$key;
      print "$n: $key has an unquoted ': ' (invalid YAML)\n" if $v !~ /^["'\[{]/ && $v =~ /:\s/; next; }
    next unless defined $block && $block eq 'sources';
    if ($l =~ /^\s+-\s+(\w+):\s*(.*)$/) { push @src,{$1=>$2}; }
    elsif ($l =~ /^\s+(\w+):\s*(.*)$/ && @src) { $src[-1]{$1}=$2; } }
  print "$n: missing or empty type\n" unless ($k{type}//'') ne '';
  print "$n: timestamp is superseded by generated.at\n" if exists $k{timestamp};
  my $gen_by = '';
  if (($k{generated}//'') =~ /^\{\s*by:\s*(\S+?),\s*at:\s*(\S+)\s*\}$/) {
    my ($by,$at) = ($1,$2); $gen_by = $by;
    print "$n: generated.by '$by' is not an actor\n" unless $by =~ $ACTOR;
    print "$n: generated.at '$at' is not ISO 8601 with offset\n" unless $at =~ $ISO;
  } else { print "$n: missing generated: { by, at }\n"; }
  print "$n: invalid status '$k{status}'\n" if exists $k{status} && $k{status} !~ /^(?:draft|stable|deprecated)$/;
  print "$n: paper page needs a status\n" if $n =~ m{^papers/} && ($k{type}//'') eq 'paper' && !exists $k{status};
  if (exists $k{stale_after}) {
    if ($k{stale_after} !~ $ISO) { print "$n: stale_after must be an ISO 8601 datetime with offset\n"; }
    elsif (substr($k{stale_after},0,10) le $today) { print STDERR "  warn  $n: past stale_after ($k{stale_after})\n"; } }
  # Same model in a fresh read-only context is independent (core/rules/okf-conventions.md, trust); only the very
  # actor that generated the page is refused.
  if (exists $k{verified}) { my $in=0; my $seen=0;
    for my $l (@fm) { if ($l =~ /^verified:/) { $in=1 } elsif ($l =~ /^[A-Za-z_]+:/) { $in=0 }
      next unless $in; while ($l =~ /\bby:\s*([^,}\s]+)/g) { my $vby = $1; $seen++;
        print "$n: verified.by '$vby' is not an actor\n" unless $vby =~ $ACTOR;
        print "$n: verified.by '$vby' equals generated.by (not independent)\n" if $gen_by ne '' && $vby eq $gen_by; }
      while ($l =~ /\bat:\s*([^,}\s]+)/g) { print "$n: verified.at '$1' is not ISO 8601 with offset\n" unless $1 =~ $ISO; } }
    print "$n: verified has no by\n" unless $seen; }
  print "$n: sources must be a list of entries, not inline\n" if exists $k{sources} && $k{sources} ne '';
  my %id;
  for my $s (@src) {
    print "$n: source without resource\n" unless $s->{resource};
    if (defined $s->{id}) { print "$n: duplicate source id $s->{id}\n" if $id{$s->{id}}++; }
    my $r = $s->{resource}//''; (my $rr=$r) =~ s/^"|"$//g;
    if ($rr !~ m{^[a-z]+://} && $rr =~ /\.md$/) { my $p = $rr =~ m{^/} ? "$root$rr" : dirname($f)."/$rr"; print "$n: source $rr not found\n" unless -e $p; }
    print "$n: last_modified must be ISO 8601 with offset\n" if defined $s->{last_modified} && $s->{last_modified} !~ $ISO; }
  my $body = join("\n",@l[$end+1..$#l]); $body =~ s/`[^`\n]*`//g;
  my %def = map { $_=>1 } $body =~ /^\[\^([^\]]+)\]:/mg;
  my %ref; $ref{$1}=1 while $body =~ /\[\^([^\]]+)\](?!:)/g;
  for my $r (sort keys %ref) { print "$n: footnote [^$r] has no definition\n" unless $def{$r};
    print "$n: footnote [^$r] matches no sources id\n" unless $id{$r}; }
}
PERL
)
[ -z "$okf" ] && pass "OKF v0.3: reserved files, type, generated, sources, footnotes, trust fields valid" || { bad "OKF v0.3:"; echo "$okf" | sed 's/^/        /'; }
}

check_log_entries() {
group "Validation and log"
# 29. Every processed paper has a log entry (dated headings are checked in the OKF block above).
nolog=""; for k in $processed; do
  grep -qE "^[[:space:]]*- .*${k}" "$DOCS/log.md" || nolog="$nolog $k"; done
[ -z "$nolog" ] && pass "every processed paper has a content/wiki/log.md entry" || bad "processed pages without a log entry:$nolog"
}

# check_tool_paths <file or folder>...: the rules the caller names.
check_tool_paths() {
group "Tool-agnostic rules"
# 30. The canonical rules name no agent tool's adapter path or config file: tool bindings live in docs/guides/
#     (core/agents/README.md, "Using a role with a given tool").
local name names="" absent="" last="${!#}"
for name in "$@"; do
  [ -e "$ROOT/$name" ] || absent="$absent $name"
  if [ -z "$names" ]; then names=$name; elif [ "$name" = "$last" ]; then names="$names and $name"; else names="$names, $name"; fi
done
[ -z "$absent" ] || bad "rules named to the tool-path check but missing:$absent"
toolref=$(cd "$ROOT" && grep -rnE '\.claude/agents|\.opencode/|opencode\.jsonc|opencode-template' \
  "$@" 2>/dev/null)
[ -z "$toolref" ] && pass "$names name no tool adapter path" \
  || { bad "tool-specific adapter paths in canonical rules (move them to docs/guides/):"; echo "$toolref" | sed 's/^/        /'; }
}

check_links() {
group "Links"
# 8. No relative Markdown link points to a missing file.
broken=$(cd "$DOCS" && find . -name '*.md' | while read -r f; do d=$(dirname "$f")
  perl -ne 'while (/\]\(([^)\s]+)\)/g) { print "$1\n" }' "$f" | while read -r u; do
    case "$u" in http*|mailto:*|\#*) continue;; esac
    p="${u%%#*}"
    case "$p" in /*) [ -e ".$p" ] && continue;; *) [ -e "$d/$p" ] && continue;; esac
    if [ -e "./$p" ]; then echo "$f -> $u (resolves only from the bundle root: write it relative to this file, or start it with /)"
    else echo "$f -> $u"; fi; done; done)
[ -z "$broken" ] && pass "no broken internal links" || { bad "broken internal links:"; echo "$broken" | sed 's/^/        /'; }

# 9. No hyperlink to a paper page that is not processed (rule (a)).
badlink=$(cd "$DOCS" && grep -rnoE '\]\([^)]*papers/[A-Za-z0-9._-]+\.md' --include='*.md' . \
  | perl -ne 'my ($k)=/papers\/([A-Za-z0-9._-]+)\.md/; print unless $k =~ /^('"$plist"'|index|processed)$/' )
# links written relative inside content/wiki/papers/ ("[x](key.md)") are covered by check 5 + 8.
[ -z "$badlink" ] && pass "no links to unprocessed papers" || { bad "links to unprocessed paper pages:"; echo "$badlink" | sed 's/^/        /'; }

# 10. Every code-style mention of a processed paper is a link (rule (b)); its own page is exempt.
rlist=$(echo $reviews $other_keys | tr ' ' '|')
# no empty alternative, whichever list is empty: it would match an empty pair of backticks
keys=$(echo "$plist|$rlist" | tr -s '|' | sed 's/^|//; s/|$//')
unlinked=$([ -n "$keys" ] && cd "$DOCS" && P="$keys" perl -ne '
  my ($self) = $ARGV =~ m{/([^/]+)\.md$}; $self //= "";
  while (/(?<!\[)`(?:docs\/)?(papers\/)?($ENV{P})(\.md)?`(?!\])/g) {
    next if defined $3 && !defined $1;          # bare "key.md" = some other page name, not the paper
    print "$ARGV:$.: $2\n" unless $2 eq $self }
  close ARGV if eof' $(find . -name '*.md'))
[ -z "$unlinked" ] && pass "every code-style mention of a processed paper is linked" || { bad "unlinked mentions of processed papers:"; echo "$unlinked" | sed 's/^/        /'; }
}

check_tables() {
group "Tables"
# 29. Every row of a Markdown table has as many cells as its header, counting only unescaped `|` (a literal `|` in a
#     cell, also inside $...$, must be `\|`, or `\lvert`/`\rvert` in math). Fenced code blocks are skipped. Rows of
#     generated blocks are fixed in the paper's `rows:` (tools/build_views.py also refuses them).
ragged=$(cd "$DOCS" && perl -ne '
  BEGIN { sub n { my $l = shift; $l =~ s/\s+$//; my $c = () = $l =~ /(?<!\\)\|/g; $c - 1 } }
  if (/^\s*```/) { $fence = !$fence; $prev = ""; next }
  if ($fence) { $prev = ""; next }
  if (/^\|/) {
    if (!defined $cols && $prev =~ /^\|/ && /^\|[\s:|-]+\|\s*$/) { $cols = n($prev) }
    elsif (defined $cols && n($_) != $cols) { printf "%s:%d: %d cells, header has %d\n", $ARGV, $., n($_), $cols }
  } else { undef $cols }
  $prev = $_;
  if (eof) { close ARGV; undef $cols; $prev = ""; $fence = 0 }' $(find . -name '*.md' | sort))
[ -z "$ragged" ] && pass "every table row has as many cells as its header" || { bad "table rows with a different number of cells than their header:"; echo "$ragged" | sed 's/^/        /'; }
}

check_math() {
group "Math"
# 30. No damaged math escape in the text of any wiki page: a TAB or other control character (what a `\t`,
#     `\b`, `\f` or `\r` in a double-quoted YAML string becomes, copied into a generated table) or a doubled backslash
#     before a letter (`\\tanh`). Fenced code blocks and inline code are skipped. tools/build_views.py refuses the same
#     damage in the frontmatter strings, where it starts.
escapes=$(cd "$DOCS" && perl -ne '
  if (/^\s*```/) { $fence = !$fence; next }
  next if $fence;
  (my $l = $_) =~ s/`[^`]*`//g; $l =~ s/\r?\n$//;
  if ($l =~ /\t/) { print "$ARGV:$.: TAB\n" }
  elsif ($l =~ /[\x00-\x08\x0b-\x1f]/) { print "$ARGV:$.: control character\n" }
  if ($l =~ /(.{0,20}\\\\[A-Za-z]+)/) { print "$ARGV:$.: doubled backslash in \"$1\"\n" }
  if (eof) { close ARGV; $fence = 0 }' $(find . -name '*.md' | sort))
[ -z "$escapes" ] && pass "no damaged math escapes (TAB, control character, doubled backslash) in wiki pages" || { bad "damaged math escapes; in frontmatter write math as a single-quoted YAML string with single backslashes ('\$C\\tanh\$'), then rerun tools/build_views.py:"; echo "$escapes" | sed 's/^/        /'; }
}

check_writing() {
group "Writing"
# 31. A paper page opens with a short `## Summary` (core/rules/wiki-structure.md 4.12; core/tools/check_writing.py). Its
#     notes on abbreviations are printed and fail nothing.
if ! command -v uv >/dev/null 2>&1; then
  bad "writing: uv is required for this check but is not installed"
else
  if writing=$(cd "$ROOT" && uv run --quiet --no-project --with pyyaml python core/tools/check_writing.py 2>&1); then
    pass "paper pages open with a short summary: $(echo "$writing" | tail -n 1)"
  else
    bad "writing of paper pages (core/rules/wiki-structure.md 4.12):"
  fi
  echo "$writing" | grep -v 'checked, [0-9]* failed' | sed 's/^/        /'
fi
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  [ -n "${1:-}" ] && [ -f "$1/wikion.yaml" ] && [ -d "$1/content/wiki" ] || { echo "usage: $0 <root of a Wikion repository>" >&2; exit 2; }
  core_setup "$(cd "$1" && pwd)"
  run check_registry_lists
  run check_registry_pages
  run check_review_registry
  run check_bibtex
  run check_agent_ideas
  run check_okf
  run check_log_entries
  run check_tool_paths AGENTS.md core/agents core/rules core/workflows
  run check_links
  run check_tables
  run check_math
  run check_writing
  summary
  exit $fail
fi
