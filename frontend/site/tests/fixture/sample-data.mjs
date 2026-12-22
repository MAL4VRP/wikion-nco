// Made-up data for the site tests, in the shape the generators write (frontend/tools/): data.json, tips.json, link-data.json and
// the network drawings. The tests use it so that they do not depend on which papers the wiki holds. The keys are those of the
// sample pages under fixture/content/wiki; no value here is a real result of any paper.
//
// A test in views.test.mjs compares the fields of these records with those of the real generated data, so a change in a
// generator shows there.
import fs from 'node:fs';
import path from 'node:path';

const AT = '2026-03-01T00:00:00+00:00';
const BEFORE = '2026-02-01T00:00:00+00:00';
const AFTER = '2026-04-01T00:00:00+00:00';
const by = 'sample/author';
const check = (at) => ({ by: 'sample/checker', at });

const COLS = ['$n=20$', '$n=50$'];
const value = (v, ours = null) => ({ text: `${v} (1.00%)`, value: v, gap: 1, ours, ours_gap: null, computed: false });
const row = (paper, ours, status = 'reproduced') => ({
  paper, method: 'RL, greedy', source: 'Table 1', metric: 'length', status, weights: ours ? 'official' : null,
  test_set: ours ? { name: 'official', instances: 1000 } : null, decoding: ours ? 'greedy' : null, note: null,
  date: ours ? '2026-03-02' : null, values: [value(3.85, ours?.[0] ?? null), value(5.72, ours?.[1] ?? null)],
});
const setup = (problem, i, rows) => ({ view: `results-${problem}-${i}`, label: `Setup ${i}`, columns: COLS, column: 1, ranked: 'gap', better: 'lower', rows });
const problemPage = (id, title, count) => ({
  id, domain: 'routing', title,
  setups: Array.from({ length: count }, (_, i) => setup(id, i + 1, [row('AM_Kool_2019', [3.861, 5.812]), row('PQ_Sample_2025', [3.912, 5.913]), row('PtrNet_Vinyals_2015', null, 'not-run')])),
});

const paper = (key, title, facets, more = {}) => ({
  key, title, status: 'stable', facets: { scope: 'neuro-co', geometry: ['euclidean'], agents: ['single'], ...facets },
  trust: 'unverified', verified_current: false, page_trust: 'unverified', columns_check: { state: 'none', trust: null, reasons: [] },
  generated: { by, at: AT }, verified: [],
  artifacts: null, training_summary: [], environment_summary: [], named_rows: {}, results: {},
  cov: { code_files: ['model.py', 'train.py'], has_train_json: true, todo_verify: 0, repro: { reproduced: 1, partial: 0, 'not-run': 1 }, result_rows: 2, repro_rows: 1 },
  ...more,
});
const solver = (role) => ({ role: [role], learner: 'neural', generation: 'autoregressive' });
const facets = (domain, problems, role) => ({
  domains: [domain], problems, solver: solver(role), training: { paradigm: ['rl'] }, inference: ['greedy'],
  environment: { fleet: ['single'], reward: ['dense'] }, components: { encoder: ['transformer'], decoder: ['attention'] },
});
const official = (name) => ({ official_code: { url: `https://github.com/sample/${name}`, commit: 'abc1234', checked: '2026-03-01' }, weights: { status: 'released', loads: 'strict' }, validation_data: 'none' });

const papers = [
  // checked once, then changed: "check outdated"
  paper('AM_Kool_2019', 'Sample routing method (Sample et al., 2019)', facets('routing', ['tsp', 'cvrp'], 'construct'), {
    verified: [check(BEFORE)], artifacts: official('one'),
    training_summary: [{ problems: ['tsp'], optimizer: 'adam', learning_rate: 0.0001, batch_size: 512, epochs: 100, instances_per_epoch: 1280, source: 'Section 1' }],
    environment_summary: [{ problems: ['tsp'], distribution: 'uniform', sampling: 'fresh', train_sizes: [20], test_sizes: [20, 50], source: 'Section 1' }],
  }),
  paper('PQ_Sample_2025', 'Sample preference method (Sample et al., 2025)', facets('routing', ['tsp'], 'construct'), {
    status: 'draft', trust: 'machine-confirmed', page_trust: 'machine-confirmed', verified_current: true, verified: [check(AFTER)], artifacts: official('two'),
  }),
  paper('PtrNet_Vinyals_2015', 'Sample pointer method (Sample et al., 2015)', facets('routing', ['tsp', 'knapsack'], 'construct')),
  // another domain, and no code markers, so no linked view
  paper('Transformer_Vaswani_2017', 'Sample sequence method (Sample et al., 2017)', facets('scheduling', ['jssp'], 'improve'), {
    trust: 'human-reviewed', page_trust: 'human-reviewed', verified_current: true, verified: [{ by: 'human:sample', at: AFTER }],
  }),
];

const benchmarks = [{
  key: 'RL4CO_Berto_2025', title: 'Sample library (Sample et al., 2025)', status: 'stable', verified_events: 0, verified_current: false, trust: 'unverified',
  generated: { by, at: AT }, verified: [], contrib: ['library'], problems: ['op', 'pctsp', 'spctsp', 'pdp'], domains: ['routing'],
  problem_names: { pdp: 'Pickup and delivery problem' },
}];

export const data = {
  checks: {
    commit: '0000000', uncommitted: false, assembled: false, at: AT, docs_ok: true, code_ok: true, code_line: '3 folders checked, 0 failed',
    by_hand: ['claim traceability'], not_run: ['ruff'],
    groups: [{ name: 'Sample checks', items: [{ state: 'ok', text: 'a check that passes' }, { state: 'warn', text: 'a check that warns' }] }],
  },
  papers,
  benchmarks,
  listed: [],
  listed_benchmarks: [],
  results: { problems: [problemPage('tsp', 'Travelling Salesman Problem (TSP)', 1), problemPage('cvrp', 'Capacitated VRP (CVRP)', 4)] },
  backlog: [{ key: 'Queued_Sample_2024', title: 'A sample paper waiting to be read (Sample et al., 2024)', scope: 'neuro-co' }],
  counts: { backlog: 1, processed: papers.length, 'processed-benchmark': benchmarks.length },
  ideas: {
    from_papers: [
      { id: 'I1', idea: 'A sample idea.', source: 'AM_Kool_2019', status: 'open', addressed_by: '', papers: ['AM_Kool_2019'] },
      { id: 'I2', idea: 'Another sample idea.', source: 'PQ_Sample_2025', status: 'tested', addressed_by: 'PQ_Sample_2025', papers: ['PQ_Sample_2025'] },
    ],
    from_agents: [{ id: 'A1', idea: 'A sample hypothesis.', grounding: 'AM_Kool_2019', status: 'open', last_change: '2026-03-01', papers: ['AM_Kool_2019'] }],
  },
};

const page = (title, file) => ({ title, path: `problems/${file}.md` });
export const tips = {
  roles: { construct: 'builds a solution step by step', improve: 'changes a whole solution' },
  problems: {
    tsp: page('Travelling Salesman Problem (TSP)', 'routing/tsp'), cvrp: page('Capacitated VRP (CVRP)', 'routing/cvrp'),
    'prize-collecting': page('Prize-collecting routing (OP, PCTSP, SPCTSP)', 'routing/prize-collecting'),
    knapsack: page('Knapsack', 'packing/knapsack'), jssp: page('Job shop scheduling (JSSP)', 'scheduling/jssp'),
  },
  problem_tags: { tsp: 'tsp', cvrp: 'cvrp', op: 'prize-collecting', pctsp: 'prize-collecting', spctsp: 'prize-collecting', knapsack: 'knapsack', jssp: 'jssp' },
};

const BOXES = [['M3.1', 'Embeddings', 'embed'], ['M3.2', 'Encoder', 'encoder'], ['M3.3', 'Decoder', 'decoder'], ['M3.4', 'Pointer', 'pointer'], ['M5', 'Feasibility', null]];
const linked = (key) => ({
  code_sha256: 'sample', graph_code_sha256: 'sample', problem: 'tsp', graph: `model-data/graphs/${key}_tsp_d2.svg`, graph_error: null,
  nodes: Object.fromEntries(BOXES.filter((b) => b[2]).map((b, i) => [String(i), b[2]])),
  steps: BOXES.map(([code, label, module], i) => ({
    code, label, cell: `sample ${label.toLowerCase()}`, paths: module ? [module] : [], note: '',
    // the snippet holds a "<", which the page must escape inside its embedded JSON
    snips: [{ file: `content/code/${key}/model.py`, start: 10 * (i + 1), label: `Model.${label.toLowerCase()}`, code: `def step_${i}(x, n):\n    return x if n < ${i + 2} else -x` }],
  })),
});
export const linkData = Object.fromEntries(['AM_Kool_2019', 'PQ_Sample_2025', 'PtrNet_Vinyals_2015'].map((k) => [k, linked(k)]));

// A drawing as torchview writes one, as far as the linked view reads it: an <svg> with one `g.node` per module, named by <title>.
const drawing = `<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg width="220pt" height="200pt" viewBox="0 0 220 200" xmlns="http://www.w3.org/2000/svg">
${BOXES.filter((b) => b[2]).map((b, i) => `<g class="node"><title>${i}</title><rect x="30" y="${10 + 45 * i}" width="160" height="32" fill="lightyellow" stroke="black"/><text x="40" y="${30 + 45 * i}" font-size="10.00">${b[2]}</text></g>`).join('\n')}
</svg>
`;

// Write the files where a build can read them: SITE_DATA_DIR=<dir>/data and MODEL_DATA=<dir>/model-data.
export function writeSample(dir, { papers = data.papers, problems = data.results.problems, links = linkData } = {}) {
  const env = { SITE_DATA_DIR: path.join(dir, 'data'), MODEL_DATA: path.join(dir, 'model-data') };
  fs.mkdirSync(env.SITE_DATA_DIR, { recursive: true });
  fs.mkdirSync(path.join(env.MODEL_DATA, 'graphs'), { recursive: true });
  for (const [name, body] of [['data', { ...data, papers, results: { problems } }], ['tips', tips], ['link-data', links]]) fs.writeFileSync(path.join(env.SITE_DATA_DIR, `${name}.json`), JSON.stringify(body));
  for (const l of Object.values(links)) fs.writeFileSync(path.join(env.MODEL_DATA, 'graphs', path.basename(l.graph)), drawing);
  return env;
}
