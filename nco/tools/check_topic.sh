#!/usr/bin/env bash
# The checks of this wiki's topic, and those that run its generator: scope, categories, components, training,
# inference, problems, methods, generated views, code and trust. tests/check_docs.sh sources this file after
# core/tools/check_wiki.sh and calls them. Run alone:  bash nco/tools/check_topic.sh <root>
# Needs bash, grep, sort, uniq and perl, plus uv for the generated views and the vocabulary.
set -u

# After core_setup: the words of the topic and what its checks read.
topic_setup() {
# The words of the subject (nco/vocabulary.yaml, read as tools/build_views.py reads it): domains, component roles and
# the problem pages shared by several tags. Copies still written out below, to change together with that file: the
# geometry/ and agents/ values (checks 15, 15b, 16), the decoding grid (25, inference), the solver roles and the
# solver-type pages (24b, which also names the pages of formulate and exact-assist). Also written out: routing, and the
# scope/, train/ and similar tag names, which are no list of that file.
vocab=$(cd "$ROOT" && uv run --quiet --no-project --with pyyaml python tools/build_views.py --shell-vocabulary) || vocab=""
words() { printf '%s\n' "$vocab" | awk -v list="$1" '$1 == list { $1 = ""; sub(/^ /, ""); print }'; }
DOMAINS=$(words domains); OTHER_DOMAINS=$(words domains-without-folder); COMPS=$(words component-roles)
PROBLEM_PAGES=" $(printf '%s\n' "$vocab" | awk '$1 == "problem-page" { printf "%s=%s ", $2, $3 }')"
[ -n "$DOMAINS" ] && [ -n "$OTHER_DOMAINS" ] && [ -n "$COMPS" ] && [ "$PROBLEM_PAGES" != " " ] \
  || bad "the vocabulary could not be read (tools/build_views.py --shell-vocabulary), so checks that use it are wrong"

BENCH_DIR="$DOCS/benchmarks"
# The block `listed-benchmarks` (nco/rules 4.9) holds benchmarks with no page, so its rows are not registry rows.
registry_rows() { perl -ne '$in = 1 if /generated:begin listed-benchmarks/; print unless $in;
  $in = 0 if /generated:end listed-benchmarks/;' "$1"; }
benchmarks=$(keys <(registry_rows "$BENCH_DIR/index.md"))
other_keys="$other_keys $benchmarks"
TAX="$DOCS/taxonomy.md"
tagsof() { perl -ne 'if (/^tags:\s*\[(.*)\]/) { print join("\n", map { s/^\s+|\s+$//g; $_ } split /,/, $1), "\n"; exit }' "$DOCS/papers/$1.md"; }
TR="$DOCS/training-inference"
# The papers of a page's tables, one per row. The lists of listed papers (nco/rules 4.8: `used-`, `described-` and
# `papers-to-add` blocks) name processed papers again, so their rows are not counted.
tablerows() { perl -ne '$in = 1 if /generated:begin (?:used-|described-|columns-|papers-to-add )/;
  print "$1\n" if !$in && /^\|\s*\[`([^`]+)`\]\((?:\.\.\/)+papers\//;
  $in = 0 if /generated:end (?:used-|described-|columns-|papers-to-add )/;' "$1"; }
rowsof() { tablerows "$1" | sort -u; }
PR="$DOCS/problems"
# Problem pages live in one subfolder per domain, whose index.md is the domain overview.
problempages() { for d in $DOMAINS; do [ -d "$PR/$d" ] && ls "$PR/$d"/*.md 2>/dev/null; done | grep -vE '/(taxonomy|index)\.md$'; }
pagefile() { for d in $DOMAINS; do [ -f "$PR/$d/$1.md" ] && { echo "$d/$1"; return; }; done; }
# Problem tag -> page (several tags may share a page).
# Pages are named after their tag; only family pages shared by several tags need a mapping.
pagefor() { local tag=${1#problem/} rest
  case "$PROBLEM_PAGES" in *" $tag="*) rest=${PROBLEM_PAGES#*" $tag="}; echo "${rest%% *}";; *) echo "$tag";; esac; }
}

check_backlog_scope() {
group "Paper registry"
# 3b. Scope validation of the backlog: every note (3rd column) starts with "in scope" or "background".
noscope=$(perl -ne 'if (/^\|\s*`([^`]+)`\s*\|/) { my $k = $1; my @c = split /\|/; my $n = $c[3] // "";
  $n =~ s/^\s+//; print "$k " unless $n =~ /^(in scope|background)/ }' "$BACK")
[ -z "$noscope" ] && pass "every backlog note states its scope" || bad "backlog notes without scope prefix: $noscope"
}

check_review_pages() {
group "Reviews"
# R2. Pages match the registry, with kind/review, one scope/ tag and a Scope line.
rbad=""; for k in $reviews; do f="$DOCS/reviews/$k.md"; [ -f "$f" ] || { rbad="$rbad $k(no page)"; continue; }
  t=$(perl -ne 'if (/^tags:\s*\[(.*)\]/) { print join("\n", map { s/^\s+|\s+$//g; $_ } split /,/, $1), "\n"; exit }' "$f")
  echo "$t" | grep -qx 'kind/review' || rbad="$rbad $k(no kind/review)"
  [ "$(echo "$t" | grep -cE '^scope/(neuro-co|background)$')" -eq 1 ] || rbad="$rbad $k(scope tags)"
  grep -q '^> \*\*Scope:\*\*' "$f" || rbad="$rbad $k(no Scope line)"; done
for f in "$DOCS"/reviews/*.md; do k=$(basename "$f" .md); [ "$k" = index ] && continue
  echo "$reviews" | grep -qx "$k" || rbad="$rbad $k(page without registry row)"; done
[ -z "$rbad" ] && pass "review pages match the registry and carry their tags" || bad "reviews:$rbad"
}

check_benchmark_pages() {
group "Benchmarks"
# B1. The registry of benchmarks/index.md: unique keys, in neither the backlog, the paper registry nor the
#     reviews, each row with agent and date (nco/rules/wiki-structure.md section 3).
o=$(comm -12 <(echo "$benchmarks" | sort -u) <( (echo "$backlog"; echo "$processed"; echo "$reviews") | sort -u))
d=$(echo "$benchmarks" | sort | uniq -d)
nd=$(perl -ne 'if (/^\|\s*\[`([^`]+)`/) { my $k=$1; my @c=split /\s*\|\s*/; my $by=$c[-1]//""; print "$k " unless $by =~ /\d{4}-\d{2}-\d{2}/ && $by =~ /[A-Za-z]{3,}/ }' <(registry_rows "$BENCH_DIR/index.md"))
[ -z "$o$d$nd" ] && pass "benchmarks: not in backlog, papers or reviews, unique, agent and date recorded" || bad "benchmarks registry (overlap:$(echo $o); dup:$(echo $d); no agent/date:$nd)"
# B2. Pages match the registry, with type benchmark, kind/benchmark, one scope/ tag, at least one contrib/ tag of the
#     vocabulary and a Scope line; no page of reviews/ is a benchmark.
bbad=""; for k in $benchmarks; do f="$BENCH_DIR/$k.md"; [ -f "$f" ] || { bbad="$bbad $k(no page)"; continue; }
  t=$(perl -ne 'if (/^tags:\s*\[(.*)\]/) { print join("\n", map { s/^\s+|\s+$//g; $_ } split /,/, $1), "\n"; exit }' "$f")
  grep -qx 'type: benchmark' "$f" || bbad="$bbad $k(type is not benchmark)"
  echo "$t" | grep -qx 'kind/benchmark' || bbad="$bbad $k(no kind/benchmark)"
  [ "$(echo "$t" | grep -cE '^scope/(neuro-co|background)$')" -eq 1 ] || bbad="$bbad $k(scope tags)"
  echo "$t" | grep -qE '^contrib/(dataset|library|results)$' || bbad="$bbad $k(no contrib/ tag)"
  u=$(echo "$t" | grep '^contrib/' | grep -vE '^contrib/(dataset|library|results)$' | tr '\n' ' ')
  [ -z "$u" ] || bbad="$bbad $k(unknown contrib/ tag: ${u% })"
  grep -q '^> \*\*Scope:\*\*' "$f" || bbad="$bbad $k(no Scope line)"; done
for f in "$BENCH_DIR"/*.md; do [ -e "$f" ] || continue; k=$(basename "$f" .md); case $k in index|libraries) continue;; esac
  echo "$benchmarks" | grep -qx "$k" || bbad="$bbad $k(page without registry row)"; done
for f in "$DOCS"/reviews/*.md; do k=$(basename "$f" .md); [ "$k" = index ] && continue
  if grep -qxE 'type: benchmark' "$f" || grep -qE '^tags:.*kind/benchmark' "$f"; then bbad="$bbad $k(benchmark filed in reviews/)"; fi; done
for f in $(find "$BENCH_DIR" -mindepth 2 -name '*.md'); do bbad="$bbad $(basename "$f" .md)(page in a subfolder of benchmarks/)"; done
[ -z "$bbad" ] && pass "benchmark pages match the registry and carry their type and tags" || bad "benchmarks:$bbad"
}

check_categories() {
group "Categories"
# 15. Every processed page has a geometry/* and an agents/* tag; real-routing implies non-euclidean.
badtags=""; for k in $processed; do t=$(tagsof "$k")
  echo "$t" | grep -q '^geometry/' || badtags="$badtags $k(no geometry/)"
  echo "$t" | grep -q '^agents/'   || badtags="$badtags $k(no agents/)"
  if echo "$t" | grep -qx 'geometry/real-routing' && ! echo "$t" | grep -qx 'geometry/non-euclidean'; then badtags="$badtags $k(real-routing without non-euclidean)"; fi
done
[ -z "$badtags" ] && pass "every processed paper has geometry/ and agents/ category tags" || bad "category tags:$badtags"
# 15b. Scope validation: exactly one scope/ tag (neuro-co | background); domain/routing papers need real
#      (non n-a) geometry and agent categories; every page states its scope.
badscope=""; for k in $processed; do t=$(tagsof "$k"); n=$(echo "$t" | grep -cE '^scope/(neuro-co|background)$')
  [ "$n" -eq 1 ] || badscope="$badscope $k(scope tags: $n)"
  if echo "$t" | grep -qx 'scope/neuro-co'; then echo "$t" | grep -q '^domain/' || badscope="$badscope $k(no domain/ tag)"; fi
  if echo "$t" | grep -qx 'domain/routing'; then
    echo "$t" | grep -qE '^geometry/(euclidean|non-euclidean)$' || badscope="$badscope $k(routing without geometry category)"
    echo "$t" | grep -qE '^agents/(single|multi)$' || badscope="$badscope $k(routing without agent category)"; fi
  grep -q '^> \*\*Scope:\*\*' "$DOCS/papers/$k.md" || badscope="$badscope $k(no Scope line)"; done
[ -z "$badscope" ] && pass "scope validated: one scope/ tag, Scope line, categories consistent" || bad "scope:$badscope"
# 16. The classification matrix in taxonomy.md has one row per processed paper, matching its tags.
mat=$(perl -ne '$in = 1 if /generated:begin (?:used-|described-|papers-to-add )/; $in = 0 if /generated:end (?:used-|described-|papers-to-add )/;
  if (!$in && /^\|\s*\[`([^`]+)`\]/) { my @c = split /\|/; print join(" ", $1, map { $c[$_] =~ /●/ ? 1 : 0 } 2..6), "\n" }' "$TAX")
mk=$(echo "$mat" | awk '{print $1}')
d1=$(comm -3 <(echo "$mk" | sort -u) <(echo "$processed" | sort -u) | tr -d '\t')
mm=""; while read -r k e n r s m; do [ -z "$k" ] && continue; t=$(tagsof "$k" 2>/dev/null)
  exp="$(echo "$t" | grep -qx geometry/euclidean && echo 1 || echo 0) $(echo "$t" | grep -qx geometry/non-euclidean && echo 1 || echo 0) $(echo "$t" | grep -qx geometry/real-routing && echo 1 || echo 0) $(echo "$t" | grep -qx agents/single && echo 1 || echo 0) $(echo "$t" | grep -qx agents/multi && echo 1 || echo 0)"
  [ "$e $n $r $s $m" = "$exp" ] || mm="$mm $k"; done <<< "$mat"
[ -z "$d1$mm" ] && pass "categories matrix = processed papers, consistent with their tags" || bad "categories matrix mismatch (rows:$(echo $d1); cells vs tags:$mm)"
# 17. (removed: the category pages became generated lists on taxonomy.md.)
}

check_components() {
group "Components"
# 19. Every component role page has exactly one row per constructive or background paper, and every such paper
#     page links all five role pages.
COMP="$DOCS/components/roles"
compkeys=$(for k in $processed; do t=$(tagsof "$k"); if echo "$t" | grep -qx 'scope/background' || echo "$t" | grep -qx 'method/construct'; then echo "$k"; fi; done | sort -u)
cbad=""; for c in $COMPS; do f="$COMP/$c.md"; [ -f "$f" ] || { cbad="$cbad $c(missing page)"; continue; }
  rows=$(tablerows "$f")
  d=$(comm -3 <(echo "$rows" | sort -u) <(echo "$compkeys") | tr -d '\t' | tr '\n' ' ')
  du=$(echo "$rows" | sort | uniq -d | tr '\n' ' ')
  [ -z "${d// /}${du// /}" ] || cbad="$cbad $c(rows off: $d dup: $du)"; done
[ -z "$cbad" ] && pass "every component page has one row per processed paper" || bad "component pages:$cbad"
nolink=""; for k in $compkeys; do for c in $COMPS; do grep -q "(../components/roles/$c.md)" "$DOCS/papers/$k.md" || nolink="$nolink $k→$c"; done; done
[ -z "$nolink" ] && pass "every processed paper page links all component pages" || bad "paper pages missing component links:$nolink"
}

check_training() {
group "Training schemes"
# 21. Tags: at least one paradigm; SL needs an sl/ tag, RL an rl/ and a baseline/ tag, SI an si/ tag.
tbad=""; for k in $processed; do t=$(tagsof "$k")
  echo "$t" | grep -qE '^train/(supervised|rl|self-improvement)$' || tbad="$tbad $k(no paradigm)"
  echo "$t" | grep -qx 'train/supervised' && ! echo "$t" | grep -q '^sl/' && tbad="$tbad $k(SL without sl/)"
  echo "$t" | grep -qx 'train/rl' && ! echo "$t" | grep -q '^rl/' && tbad="$tbad $k(RL without rl/)"
  echo "$t" | grep -qx 'train/rl' && ! echo "$t" | grep -q '^baseline/' && tbad="$tbad $k(RL without baseline/)"
  echo "$t" | grep -qx 'train/self-improvement' && ! echo "$t" | grep -q '^si/' && tbad="$tbad $k(SI without si/)"
  grep -q '(../training-inference/training-schemes.md)' "$DOCS/papers/$k.md" || tbad="$tbad $k(no link to training-schemes)"
done
[ -z "$tbad" ] && pass "training tags consistent and paper pages link the training schemes" || bad "training:$tbad"
# 22. The training-schemes matrix has one row per processed paper; each paradigm page lists exactly
#     the processed papers carrying its tag.
m=$(comm -3 <(rowsof "$TR/training-schemes.md") <(echo "$processed" | sort -u) | tr -d '\t' | tr '\n' ' ')
pbad=""; for p in supervised-learning:train/supervised reinforcement-learning:train/rl self-improvement:train/self-improvement; do
  page=${p%%:*}; tag=${p#*:}; [ -f "$TR/$page.md" ] || { pbad="$pbad $page(missing)"; continue; }
  want=$(for k in $processed; do tagsof "$k" | grep -qx "$tag" && echo "$k"; done | sort -u)
  [ "$(rowsof "$TR/$page.md")" = "$want" ] || pbad="$pbad $page"; done
[ -z "${m// /}$pbad" ] && pass "training matrix and paradigm pages match the processed papers" || bad "training pages (matrix off: $m; pages out of sync:$pbad)"
}

check_inference() {
group "Inference strategies"
DEC="$TR/decoding-strategies.md"
# 25. Every processed paper has an infer/ tag, a row on decoding-strategies.md (both tables), a link to
#     it, and its strategies-grid cells match its tags.
ibad=""; [ "$(rowsof "$DEC")" = "$(echo "$processed" | sort -u)" ] || ibad="$ibad (rows != processed)"
grid=$(perl -ne 'if (/^\|\s*\[`([^`]+)`\]\(\.\.\/papers\/[^)]*\)\s*\|\s*(?:●|\s)*\|/ && tr/|// >= 8) { my @c = split /\|/; next unless @c >= 9; print join(" ", $1, map { $c[$_] =~ /●/ ? 1 : 0 } 2..8), "\n" }' "$DEC")
for k in $processed; do t=$(tagsof "$k")
  echo "$t" | grep -q '^infer/' || ibad="$ibad $k(no infer/ tag)"
  grep -q '(../training-inference/decoding-strategies.md)' "$DOCS/papers/$k.md" || ibad="$ibad $k(no link)"
  row=$(echo "$grid" | awk -v k="$k" '$1==k {print $2,$3,$4,$5,$6,$7,$8}')
  exp=""; for s in greedy ensemble sampling beam-search active-search multi-start augmentation; do echo "$t" | grep -qx "infer/$s" && exp="$exp 1" || exp="$exp 0"; done
  [ "$row" = "${exp# }" ] || ibad="$ibad $k(grid vs tags)"; done
[ -z "$ibad" ] && pass "inference: infer/ tags, rows, grid and links consistent" || bad "inference:$ibad"
}

check_problems() {
group "Problems"
# Problem pages live in one subfolder per domain, whose index.md is the domain overview.
# 23. Every scope/neuro-co paper has a problem/ tag, each tag's page exists, and the paper page links it.
pbad=""; for k in $processed; do t=$(tagsof "$k")
  echo "$t" | grep -qx 'scope/neuro-co' && ! echo "$t" | grep -q '^problem/' && pbad="$pbad $k(no problem/ tag)"
  for tag in $(echo "$t" | grep '^problem/'); do pg=$(pagefor "$tag")
    pf=$(pagefile "$pg"); [ -n "$pf" ] || { pbad="$pbad $k($tag: no page $pg.md in a domain folder)"; continue; }
    grep -q "(../problems/$pf.md)" "$DOCS/papers/$k.md" || pbad="$pbad $k(no link to $pf.md)"; done; done
stray=$(ls "$PR"/*.md 2>/dev/null | grep -v '/index\.md$' | tr '\n' ' ')
[ -z "$stray" ] || pbad="$pbad (problem pages outside a domain folder: $stray)"
[ -z "$pbad" ] && pass "every neuro-CO paper has problem/ tags with existing, linked pages" || bad "problems:$pbad"
# 24. Each problem page lists exactly the processed papers tagged with one of its problems.
ppbad=""; while IFS= read -r f; do pg=$(basename "$f" .md)
  want=$(for k in $processed; do for tag in $(tagsof "$k" | grep '^problem/'); do [ "$(pagefor "$tag")" = "$pg" ] && echo "$k"; done; done | sort -u)
  got=$(perl -ne '$in = 1 if /generated:begin problem-/; $in = 0 if /generated:end problem-/;
    print "$1\n" if $in && /^\|\s*\[`([^`]+)`\]\((?:\.\.\/)+papers\//' "$f" | sort -u)
  [ "$got" = "$want" ] || ppbad="$ppbad $pg"; done < <(problempages)
[ -z "$ppbad" ] && pass "each problem page lists exactly its processed papers" || bad "problem pages out of sync:$ppbad"
# 24d. Results live on the problem pages (tools/build_views.py checks that every paper of
#      a problem has a row in its results blocks); performance/ keeps only its guide pages, and every processed neuro-CO paper appears
#      in the ranking.
PF="$DOCS/performance"; pfbad=""
strayp=$(find "$PF" -name '*.md' | grep -vE '/performance/(index|ranking|benchmarking-guidelines|datasets)\.md$' | tr '\n' ' ')
[ -z "$strayp" ] || pfbad="$pfbad (unexpected performance pages, results belong on problem pages: $strayp)"
for k in $processed; do tagsof "$k" | grep -qx 'scope/neuro-co' || continue
  grep -q "\[\`$k\`\](../papers/$k.md)" "$PF/ranking.md" 2>/dev/null || pfbad="$pfbad $k(not in ranking.md)"; done
[ -z "$pfbad" ] && pass "performance holds only its guide pages; ranking covers every neuro-CO paper" || bad "performance:$pfbad"
# 24e. Each domain folder's index.md lists exactly the processed papers with its domain/ tag and links every problem
#      page of the folder; a domain/ tag without a folder is carried by no processed paper; no stray subfolders.
pdbad=""
for d in $DOMAINS; do
  want=$(for k in $processed; do tagsof "$k" | grep -qx "domain/$d" && echo "$k"; done | sort -u)
  if [ ! -d "$PR/$d" ]; then [ -z "$want" ] || pdbad="$pdbad $d(no folder but papers: $(echo $want))"; continue; fi
  [ -f "$PR/$d/index.md" ] || { pdbad="$pdbad $d(no index.md)"; continue; }
  [ "$(rowsof "$PR/$d/index.md")" = "$want" ] || pdbad="$pdbad $d(rows)"
  while IFS= read -r f; do [ -n "$f" ] || continue
    grep -q "($(basename "$f"))" "$PR/$d/index.md" || pdbad="$pdbad $d(no link to $(basename "$f"))"
  done < <(ls "$PR/$d"/*.md 2>/dev/null | grep -vE '/(index|taxonomy)\.md$'); done
for sub in "$PR"/*/; do [ -d "$sub" ] || continue; b=$(basename "$sub")
  echo " $DOMAINS " | grep -q " $b " || pdbad="$pdbad (unknown folder problems/$b)"; done
for k in $processed; do for tag in $(tagsof "$k" | grep '^domain/'); do
  echo " $DOMAINS $OTHER_DOMAINS " | grep -q " ${tag#domain/} " || pdbad="$pdbad $k(unknown $tag)"; done; done
[ -z "$pdbad" ] && pass "domain index pages list exactly their papers and problem pages" || bad "problem domains:$pdbad"
}

check_methods() {
group "Problems"
# 24b. Every neuro-CO paper has a method family tag; each method page lists exactly its papers; the
#      taxonomy matrix has one row per neuro-CO paper.
neuro=$(for k in $processed; do tagsof "$k" | grep -qx 'scope/neuro-co' && echo "$k"; done | sort -u)
mbad=""; for k in $neuro; do tagsof "$k" | grep -qE '^method/(construct|improve|predict-once|predict-multi|formulate|exact-assist)$' || mbad="$mbad $k(no method/ tag)"; done
ST="$DOCS/methods/solver-types"
for p in learned-solvers/constructive:construct learned-solvers/improvement:improve          learning-assisted-search/predict-once:predict-once learning-assisted-search/predict-repeatedly:predict-multi          learning-assisted-search/learning-to-formulate:formulate learning-in-exact-solvers:exact-assist; do
  page=${p%%:*}; tag=method/${p#*:}
  want=$(for k in $processed; do tagsof "$k" | grep -qx "$tag" && echo "$k"; done | sort -u)
  if [ ! -f "$ST/$page.md" ]; then [ -z "$want" ] || mbad="$mbad $page(missing, but used by: $(echo $want))"; continue; fi
  [ "$(rowsof "$ST/$page.md")" = "$want" ] || mbad="$mbad $page(rows)"; done
routing=$(for k in $neuro; do tagsof "$k" | grep -qx 'domain/routing' && echo "$k"; done | sort -u)
[ "$(rowsof "$PR/routing/taxonomy.md")" = "$routing" ] || mbad="$mbad taxonomy(rows)"
# 24c. The modular decomposition has one row per neuro-CO paper, and each paper page links it.
MOD="$DOCS/methods/modular-decomposition.md"
modrows=$(perl -ne '$in = 1 if /generated:begin modular-decomposition /; $in = 0 if /generated:end modular-decomposition /;
  print "$1\n" if $in && /^\|\s*\[`([^`]+)`\]\((?:\.\.\/)+papers\//' "$MOD" | sort -u)
[ "$modrows" = "$neuro" ] || mbad="$mbad modular-decomposition(rows)"
for k in $neuro; do grep -q '(../methods/modular-decomposition.md)' "$DOCS/papers/$k.md" || mbad="$mbad $k(no link to modular-decomposition)"; done
[ -z "$mbad" ] && pass "method tags, solver-type pages, taxonomy and modular decomposition consistent" || bad "methods:$mbad"
}

check_generated_views() {
group "Generated views"
# 28. Paper tags and generated blocks are up to date with the paper facets (tools/build_views.py).
if ! command -v uv >/dev/null 2>&1; then
  bad "generated views: uv is required for this check but is not installed"
else
  if gv=$(cd "$ROOT" && uv run --quiet --no-project --with pyyaml python tools/build_views.py --check 2>&1); then
    pass "paper tags and generated blocks match the facets"
  else
    bad "generated views stale: $(echo $gv | tr '
' ' ')"
  fi
fi
}

check_code() {
group "Code"
# 27. Each content/code/<Model>_<Author>_<Year>/ belongs to a processed paper (named in its scripts' docstrings as
#     "Code reference: <ref> (docs key <key>)"), has env_*.py, model.py and train.py, and every script names
#     the paper page and has a main block. The paper page has a ## Code section linking every script.
CODE="$ROOT/content/code"; cdbad=""
if [ -d "$CODE" ]; then for d in "$CODE"/*/; do [ -d "$d" ] || continue; r=$(basename "$d")
  echo "$r" | grep -qE '^[A-Za-z0-9-]+_[A-Za-z-]+_[0-9]{4}$' || cdbad="$cdbad $r(name is not <Model>_<Author>_<Year>)"
  [ -f "$d/model.py" ] || { cdbad="$cdbad $r(no model.py)"; continue; }
  k=$(perl -ne 'if (/^Code reference: (\S+) \(docs key ([^)]+)\)/) { print "$1 $2"; exit }' "$d/model.py")
  [ "${k%% *}" = "$r" ] || { cdbad="$cdbad $r(no matching Code reference line in model.py)"; continue; }
  k=${k#* }
  echo "$processed" | grep -qx "$k" || { cdbad="$cdbad $r(key $k not processed)"; continue; }
  page="$DOCS/papers/$k.md"
  [ -f "$d/train.py" ] || cdbad="$cdbad $r(no train.py)"
  [ -f "$d/train.json" ] || cdbad="$cdbad $r(no train.json)"
  ls "$d"env_*.py >/dev/null 2>&1 || cdbad="$cdbad $r(no env_*.py)"
  grep -qE '^## Code[[:space:]]*$' "$page" || cdbad="$cdbad $k(no ## Code section)"
  for f in "$d"*.py; do [ -f "$f" ] || continue; b=$(basename "$f")
    case "$b" in env_*.py|model.py|train.py|results.py) ;; *) cdbad="$cdbad $r(unexpected $b)";; esac
    grep -q "(../../code/$r/$b)" "$page" || cdbad="$cdbad $k(page does not link $b)"
    grep -q "^Code reference: $r (docs key $k)" "$f" || cdbad="$cdbad $r($b has no Code reference line)"
    grep -q "content/wiki/papers/$k.md" "$f" || cdbad="$cdbad $r($b does not name its paper page)"
    grep -q '__name__ == "__main__"' "$f" || cdbad="$cdbad $r($b has no main block)"
    grep -q 'sys\.path' "$f" && cdbad="$cdbad $r($b changes sys.path)"; done; done; fi
# 28. Every scope/neuro-co paper page states trained weights and validation data.
for k in $processed; do tagsof "$k" | grep -qx 'scope/neuro-co' || continue
  grep -q '^- \*\*Trained weights:\*\*' "$DOCS/papers/$k.md" || cdbad="$cdbad $k(no Trained weights line)"
  grep -q '^- \*\*Validation data:\*\*' "$DOCS/papers/$k.md" || cdbad="$cdbad $k(no Validation data line)"; done
[ -z "$cdbad" ] && pass "code folders, references, links, and weights/data lines consistent" || bad "code:$cdbad"
}

# 30. A stable paper page should have a verification event newer than its generated.at; a warning, not a failure.
# A report that cannot be made is a failure: its warnings would vanish.
check_trust() {
group "Trust (OKF 0.3 §5.3)"
if trust=$(cd "$ROOT" && uv run --quiet --no-project --with pyyaml python tools/build_views.py --trust-report 2>&1); then
  if [ -z "$trust" ]; then pass "every stable paper page has a current verification"
  else echo "$trust" | sed 's/^/  /'; results=$((results + 1)); fi
else
  bad "trust report could not be made (status $?):"; echo "$trust" | sed 's/^/        /'
fi
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  [ -n "${1:-}" ] && [ -f "$1/wikion.yaml" ] && [ -d "$1/content/wiki" ] || { echo "usage: $0 <root of a Wikion repository>" >&2; exit 2; }
  root=$(cd "$1" && pwd)
  . "$root/core/tools/check_wiki.sh" || exit 2
  core_setup "$root"
  topic_setup
  run check_backlog_scope
  run check_review_pages
  run check_benchmark_pages
  run check_categories
  run check_components
  run check_training
  run check_inference
  run check_problems
  run check_methods
  run check_generated_views
  run check_code
  run check_trust
  summary
  exit $fail
fi
