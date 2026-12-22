---
type: paper
title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
description: "Pointer Network for the orienteering problem with time windows whose Transformer set encoder is re-run at every step, with keys from the previous step and a one-step lookahead graph mask; trained by REINFORCE on tourists generated for one region."
section: papers
facets:
  scope: neuro-co
  domains: [routing]
  problems: [optw]
  geometry: [euclidean]
  agents: [single]
  solver: {role: [construct], learner: task-model, generation: autoregressive, composition: standalone, learned_output: [node-or-edge-choice], generality: single-problem}
  training: {paradigm: [rl], rl: [reinforce], baseline: [shared]}
  inference: [greedy, sampling, beam-search, active-search]
  environment: {fleet: [single-tour], reward: [neg-prize], dynamics: [deterministic], sampling: [on-the-fly], distribution: [other-generator]}
  components: {embedding: [linear-projection], encoder: [self-attention, recurrent-key-attention, lookahead-graph-mask], decoder: [lstm], decision-head: [additive-pointer, tanh-clipping], feasibility: [mask]}
described_in: {optw: "Sec. 2"}
keywords: [pointer-network, dynamic-encoding, tourist-trip-design]
artifacts:
  official_code: {url: https://github.com/mustelideos/optw_rl, commit: 'a21f70183b6a92bbfa71fa67b8cbb36b59888dcf', checked: 2026-12-10}
  weights: {status: partial, loads: strict}
  validation_data: generated-by-script
training_summary:
- {problems: ['optw'], origin: 'paper', optimizer: 'adam', learning_rate: 1.0e-04, batch_size: 32, epochs: 500000, instances_per_epoch: 1, source: 'Training (Sec. 4.4)', note: 'one generated tourist per step; decayed ×0.96 every 5,000 steps to 1e-5'}
environment_summary:
- {problems: ['optw'], distribution: 'other-generator', sampling: 'on-the-fly', train_sizes: {min: 48, max: 288}, test_sizes: {min: 48, max: 288}, source: 'Secs. 4.1, 4.2', note: 'benchmark regions of 48 to 288 locations, one model per region; new start, times and scores per tourist'}
rows:
  registry:
  - ['Gama and Fernandes, *A RL Approach to the OPTW*, arXiv 2011.03647v2, 2021 (journal: C&OR 133:105357)', 'OPTW (tourist trip design)', 'arXiv 2011.03647v2 PDF', '`mustelideos/optw_rl` @ `a21f701`', '[mustelideos/optw_rl](https://github.com/mustelideos/optw_rl) (linked by the paper)', 'Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code (2026-12-10)']
  problem-optw:
  - ['One tour, start to end node within $[T_{start},T_{end}]$; time windows, visit durations, optional locations; maximize score', 'Solomon (56, 100 locations), Cordeau (20, 48–288), Gavalas (33 one-day, 100–200); main subset of 28', 'Subset of 28, beam 128, gap to ILS on generated tourists: −3.06% / −4.90% / −11.52% (Solomon / Cordeau / Gavalas; negative is better)', 'One model per region, trained on generated tourists', 'Secs. 2, 4.1, 5; Table 5.1 [^RLOPTW_Gama_2021]']
  results-optw-1:
  - cells: ['Model per region, beam 128', 'Table 5.1 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'ILS', values: {'Solomon (12)': 429.99, 'Cordeau (8)': 253.69, 'Gavalas (8)': 299.99}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 438.72, gap: -3.06}
        'Cordeau (8)': {value: 266.61, gap: -4.90}
        'Gavalas (8)': {value: 333.80, gap: -11.52}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  - cells: ['Model per region, active search + beam 128', 'Table 5.2 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'ILS', values: {'Solomon (12)': 429.99, 'Cordeau (8)': 253.69, 'Gavalas (8)': 299.99}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 439.76, gap: -3.25}
        'Cordeau (8)': {value: 267.32, gap: -5.14}
        'Gavalas (8)': {value: 334.50, gap: -11.73}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  - cells: ['Global model fine-tuned per region, beam 128', 'Table 5.3 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'ILS', values: {'Solomon (12)': 429.99, 'Cordeau (8)': 253.69, 'Gavalas (8)': 299.99}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 437.59, gap: -2.93}
        'Cordeau (8)': {value: 265.60, gap: -4.55}
        'Gavalas (8)': {value: 333.26, gap: -11.35}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  results-optw-2:
  - cells: ['Model per region, beam 128', 'Table 5.1 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'best-known', values: {'Solomon (12)': 575.58, 'Cordeau (8)': 428.0, 'Gavalas (8)': 310.75}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 571.33, gap: 0.46}
        'Cordeau (8)': {value: 418.25, gap: 2.10}
        'Gavalas (8)': {value: 313.88, gap: -0.67}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  - cells: ['Model per region, active search + beam 128', 'Table 5.2 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'best-known', values: {'Solomon (12)': 575.58, 'Cordeau (8)': 428.0, 'Gavalas (8)': 310.75}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 571.00, gap: 0.50}
        'Cordeau (8)': {value: 420.25, gap: 1.64}
        'Gavalas (8)': {value: 316.12, gap: -1.67}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  - cells: ['Global model fine-tuned per region, beam 128', 'Table 5.3 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'best-known', values: {'Solomon (12)': 575.58, 'Cordeau (8)': 428.0, 'Gavalas (8)': 310.75}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (12)': {value: 566.08, gap: 1.22}
        'Cordeau (8)': {value: 417.62, gap: 2.17}
        'Gavalas (8)': {value: 316.75, gap: -1.43}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  results-optw-3:
  - cells: ['Global model fine-tuned per region, beam 128', 'Table 5.4 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'ILS', values: {'Solomon (56)': 480.5, 'Cordeau (20)': 279.16, 'Gavalas (33)': 300.71}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (56)': {value: 487.26, gap: -2.63}
        'Cordeau (20)': {value: 293.99, gap: -5.08}
        'Gavalas (33)': {value: 333.26, gap: -11.04}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  results-optw-4:
  - cells: ['Global model fine-tuned per region, beam 128', 'Table 5.4 [^RLOPTW_Gama_2021]']
    reported:
      metric: value
      objective: max
      reference: {to: 'best-known', values: {'Solomon (56)': 624.59, 'Cordeau (20)': 498.5, 'Gavalas (33)': 307.64}, per_instance: true}
      decimals: {value: 2, gap: 2}
      values:
        'Solomon (56)': {value: 607.55, gap: 2.19}
        'Cordeau (20)': {value: 482.75, gap: 2.91}
        'Gavalas (33)': {value: 311.15, gap: -0.82}
    reproduction:
      status: 'not-run'
      note: 'Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).'
  component-embedding:
  - ['7 static per location (coordinates, duration, opening, closing, score, $T_{end}$) and 8 dynamic time features', 'Separate linear maps with tanh, concatenated to $d=128$', 'Start and end nodes are rows like any other', 'None (set input)', 'Secs. 2, 3.1, 4.3, 4.4 [^RLOPTW_Gama_2021]']
  component-encoder:
  - ['Transformer with recurrent keys and lookahead graph mask, re-run at every step', '2 layers, 8 heads, ff 256, $d=128$', 'Skip connections and layer normalization', 'No (set encoder)', '—', 'Secs. 3.1–3.1.3, 4.4 [^RLOPTW_Gama_2021]']
  component-decoder:
  - ['LSTM hidden and cell state (128)', 'Set-encoder representation of the current location, of this step (Sec. 3.2); the released code and the reimplementation use the previous step''s', 'None', 'Light decoder; the encoder is re-run at every step', 'Previous step set encoding (as keys)', 'Secs. 3.1.2, 3.2, 3.3, 4.4 [^RLOPTW_Gama_2021]']
  component-decision-head:
  - ['Additive: $w^\top\tanh(W_1h^e_j+W_2h^d)$', '$C\tanh(u)$ with $C=10$', 'Non-admissible locations set to $-\infty$', 'Softmax', 'Sec. 3.3, Eqs. 3.7–3.9; $C=10$ in Sec. 4.4 [^RLOPTW_Gama_2021]']
  component-feasibility:
  - ['OPTW', 'Arrive and wait by closing time; enough time to visit and reach the end node by $T_{end}$; no revisits (Eqs. 2.1–2.2). Attention uses a one-step lookahead graph (Sec. 3.1.3)', 'Code builds the graph differently and adds self-loops (paper page, differences 11–13)', 'Secs. 2, 3.1.3 [^RLOPTW_Gama_2021]']
  categories:
  - ['2-D Euclidean OPTW. The paper speaks of travel times and of distances (Secs. 2, 4.1); that travel time equals distance is read from the code.']
  training-environments:
  - fields:
      train: 'RL (REINFORCE, batch-mean baseline)'
      fleet: 'Single tour'
      episode: 'start node → end node'
      transition: 'time advances by travel, wait and visit; admissible set and attention graph recomputed'
      reward: 'Total score of the visited locations (maximized)'
      instances: 'Tourists generated on the fly for one benchmark region [^RLOPTW_Gama_2021]'
  training-schemes:
  - fields:
      paradigm: 'RL'
      algorithm: 'REINFORCE (Alg. 1)'
      baseline: 'Mean score of the 32 solutions of the same tourist'
      notes: 'Also transfer learning and per-region fine-tuning of a global model (Sec. 4.6) [^RLOPTW_Gama_2021]'
  training-rl:
  - fields:
      algorithm: 'REINFORCE (Alg. 1)'
      baseline: 'Batch-mean score; the batch holds 32 solutions of one generated tourist'
      reward: 'Total score'
      optimizer: 'Adam, $10^{-4}$ decayed ×0.96 every 5000 steps to $10^{-5}$; fine-tuning $10^{-5}$'
      data: 'One tourist per step, generated on the fly; 500,000 steps (fine-tuning 50,000)'
      notes: 'The released code adds an entropy bonus (0.01) and gradient clipping (1)'
      source: 'Sec. 4.4; official code [^RLOPTW_Gama_2021]'
  modular-decomposition:
  - ['Construct', 'OPTW', 'Node: 7 static, 8 dynamic time features', 'Linear + tanh, 128', 'Transformer with recurrent keys and lookahead graph mask, re-run each step', 'LSTM', 'Additive, $C\tanh$ with $C=10$', 'Next location, appending', 'Time-window and end-time mask', 'RL: REINFORCE, batch-mean baseline', 'Greedy, sampling, beam search, active search', 'None [^RLOPTW_Gama_2021]']
  routing-taxonomy:
  - ['OPTW', 'undirected', 'one tour', 'total score (max)', 'static', 'benchmark regions with generated tourists [^RLOPTW_Gama_2021]']
  solver-construct:
  - ['Pointer network with a recurrent set encoder, trained by RL per region [^RLOPTW_Gama_2021]']
  decoding-detail:
  - ['Greedy; sampling (in training); beam search; active search followed by beam search', 'Beam up to 128; active search 128 epochs', 'Active search raises the 28-region generated means (438.72 → 439.76 Solomon) at about 27–50 s per instance against under 0.5 s', 'Sec. 4.5; Tables 5.1, 5.2 [^RLOPTW_Gama_2021]']
  datasets:
  - ['64 fixed generated tourists per region (Sec. 4.2), not released with the paper; the official repository has the script that generates them', 'Solomon, Cordeau and Gavalas OPTW benchmark instances', '[Code repository](RLOPTW_Gama_2021.md#code-repository) [^RLOPTW_Gama_2021]']
ideas_from_papers:
- id: I75
  idea: 'Study more systematically how recursion in the set encoder and the lookahead graph mask affect performance, here and in other uses of pointer networks.'
  source: '[`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md), Sec. 6: "future work could offer a more systematic study on how these variations impact"'
  status: 'open'
  addressed_by: '—'
- id: I76
  idea: 'Warm up the model with supervised learning on heuristic solutions before reinforcement learning, or train a hybrid with real tour and tourist-feedback data.'
  source: '[`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md), Sec. 6 (supervised warm-up; hybrid supervised and reinforcement learning)'
  status: 'open'
  addressed_by: '—'
- id: I77
  idea: 'Try other exploration strategies in training than independent sampling, for example Monte Carlo tree search.'
  source: '[`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md), Sec. 6: "It would be interesting to try different exploration strategies"'
  status: 'open'
  addressed_by: '—'
- id: I78
  idea: 'Put more than one generated tourist in each training batch.'
  source: '[`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md), Sec. 6 (k > 1 in the sampling-with-replacement estimator)'
  status: 'open'
  addressed_by: '—'
results_setups:
  results-optw-1:
    title: "generated tourists, the paper's 28 instance-regions"
    text: "Generated tourists per region: a new start location, start and end times and scores on the region's locations and time windows. Reference: iterated local search (ILS). A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference."
    columns: ["Method / inference", "Solomon (12)", "Cordeau (8)", "Gavalas (8)", "Reproduction", "Source"]
    ranking: {label: "OPTW, generated tourists, 28 regions", columns: ["Solomon (12)", "Cordeau (8)", "Gavalas (8)"], metric: gap, better: lower}
  results-optw-2:
    title: "benchmark instances, the same 28 instance-regions"
    text: "One instance per region, as published. Reference: the best-known score the paper lists. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference."
    columns: ["Method / inference", "Solomon (12)", "Cordeau (8)", "Gavalas (8)", "Reproduction", "Source"]
    ranking: {label: "OPTW, benchmark instances, 28 regions", columns: ["Solomon (12)", "Cordeau (8)", "Gavalas (8)"], metric: gap, better: lower}
  results-optw-3:
    title: "generated tourists, all instance-regions"
    text: "Generated tourists per region. Reference: ILS. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference."
    columns: ["Method / inference", "Solomon (56)", "Cordeau (20)", "Gavalas (33)", "Reproduction", "Source"]
    ranking: {label: "OPTW, generated tourists, all regions", columns: ["Solomon (56)", "Cordeau (20)", "Gavalas (33)"], metric: gap, better: lower}
  results-optw-4:
    title: "benchmark instances, all instance-regions"
    text: "One instance per region. Reference: the best-known score the paper lists. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference."
    columns: ["Method / inference", "Solomon (56)", "Cordeau (20)", "Gavalas (33)", "Reproduction", "Source"]
    ranking: {label: "OPTW, benchmark instances, all regions", columns: ["Solomon (56)", "Cordeau (20)", "Gavalas (33)"], metric: gap, better: lower}
tags: [paper, pointer-network, dynamic-encoding, tourist-trip-design, scope/neuro-co, domain/routing, problem/optw, geometry/euclidean, agents/single, method/construct, learner/task-model, gen/autoregressive, comp/standalone, out/node-or-edge-choice, general/single-problem, train/rl, rl/reinforce, baseline/shared, infer/greedy, infer/sampling, infer/beam-search, infer/active-search, fleet/single-tour, reward/neg-prize, dynamics/deterministic, sampling/on-the-fly, distribution/other-generator]
sources:
  - id: arxiv
    resource: https://arxiv.org/abs/2011.03647v2
    title: "arXiv:2011.03647v2, 29 Jun 2021"
    author: "Gama, Fernandes"
    last_modified: 2021-06-29T00:00:00Z
  - id: code
    resource: https://github.com/mustelideos/optw_rl/tree/a21f70183b6a92bbfa71fa67b8cbb36b59888dcf
    title: "mustelideos/optw_rl at commit a21f701 (MIT licence)"
columns:
  layers_per_step: {answer: '0', source: 'Secs. 3.2, 3.3, Eq. 3.7'}
  reencodes: {answer: 'yes', source: 'Sec. 3 (new set representation at every iteration), Sec. 3.2'}
  distance_at_decoding: {answer: 'no', source: 'Sec. 3.3, Eq. 3.7'}
  candidate_subset: {answer: 'no', source: 'Sec. 3.3, Eqs. 3.7 to 3.9'}
columns_generated: {by: claude-code/claude-sonnet-5-5, at: 2026-12-18T22:50:39+00:00}
columns_verified:
  - by: claude-code/claude-fable-5-2#scientific-validator
    at: 2026-12-18T22:52:38+00:00
    cells: {layers_per_step: 'cf14ac0eb89a', reencodes: 'c3ed8126e699', distance_at_decoding: 'c4a1b50c978c', candidate_subset: 'c3b40d1ee35b'}
  - by: claude-code/claude-fable-5-2#scientific-validator
    at: 2026-12-20T00:10:27+00:00
    cells: {layers_per_step: 'cf14ac0eb89a', reencodes: 'c3ed8126e699', distance_at_decoding: 'c4a1b50c978c', candidate_subset: 'c3b40d1ee35b'}
  - by: claude-code/claude-fable-5-2#scientific-validator
    at: 2026-12-20T00:27:36+00:00
    cells: {layers_per_step: 'cf14ac0eb89a', reencodes: 'c3ed8126e699', distance_at_decoding: 'c4a1b50c978c', candidate_subset: 'c3b40d1ee35b'}
source_access: { route: arxiv, licence: arXiv.org perpetual non-exclusive license }
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-20T00:27:07+00:00 }
status: draft
verified:
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T18:33:26+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T19:53:30+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T19:57:16+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-11T01:26:08+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:52:25+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T13:29:17+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-20T00:10:27+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-20T00:27:36+00:00 }
analysis_usage:
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-11T01:19:35+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-10T17:45:00+00:00, stage: analysis, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-10T18:15:00+00:00, stage: integration, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-10T18:13:00+00:00, stage: code, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T18:21:00+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T18:33:26+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T19:53:30+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T19:56:18+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T19:57:16+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-11T01:26:08+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:52:25+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-18T13:14:03+00:00, stage: integration, source: not reported}
  - {by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T13:29:17+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-20T00:00:15+00:00, stage: code, source: not reported}
  - {by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-20T00:10:27+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-20T00:27:07+00:00, stage: integration, source: not reported}
  - {by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-20T00:27:36+00:00, stage: validation, source: not reported}
changelog:
- at: '2026-12-10'
  by: Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code
  summary: 'Added [`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md): paper page from arXiv v2, compared with the official code at `a21f701`, a reimplementation that loads the two released checkpoints, and results for the four OPTW setups.'
- at: '2026-12-20'
  by: Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code
  summary: 'Scored the released weights of [`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md) on tourists from the official generator: the beam search means equal the paper''s (199.64 and 339.16); active search was not run.'

---

# A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)

> **Scope:** `scope/neuro-co` — a pointer network trained with RL to construct OPTW tours.
>
> **Traceability status (analyzed 2026-12-10):** read against the arXiv PDF
> [arXiv:2011.03647v2](https://arxiv.org/abs/2011.03647v2) (29 Jun 2021). Sections, equations, algorithms and tables
> below refer to that version. The journal version was not read. The official code was read at
> [`a21f701`](https://github.com/mustelideos/optw_rl/tree/a21f70183b6a92bbfa71fa67b8cbb36b59888dcf). The PDF is not stored in this repository. This page was
> submitted by one of the paper's authors, and no review by this wiki's maintainers is independent of the authors.

## Citation

- Ricardo Gama and Hugo L. Fernandes. "A Reinforcement Learning Approach to the Orienteering Problem with Time
  Windows." arXiv:2011.03647 (v1 2020-11-07, v2 2021-06-29).
- **Venue:** published in Computers & Operations Research 133:105357 (2021),
  [doi:10.1016/j.cor.2021.105357](https://doi.org/10.1016/j.cor.2021.105357) (Crossref record, retrieved 2026-12-10).

### BibTeX

```bibtex
@article{Gama2021,
  author = {Gama, Ricardo and Fernandes, Hugo L.},
  title = {{A Reinforcement Learning Approach to the Orienteering Problem with Time Windows}},
  journal = {Computers \& Operations Research},
  volume = {133},
  pages = {105357},
  year = {2021},
  doi = {10.1016/j.cor.2021.105357},
  eprint = {2011.03647},
  archivePrefix = {arXiv},
}
```

## Code repository

- **Official:** [mustelideos/optw_rl](https://github.com/mustelideos/optw_rl) at `a21f701` (2021-12-05), PyTorch, MIT licence (Copyright (c) 2020
  mustelideos), retrieved 2026-12-10. The paper's last sentence of Sec. 6 refers to it.
- **Code from other sources:** `src/neural_net.py` says its Transformer comes from
  [JayParks/transformer](https://github.com/JayParks/transformer), which had no licence file when checked, and
  [jadore801120/attention-is-all-you-need-pytorch](https://github.com/jadore801120/attention-is-all-you-need-pytorch)
  (MIT, Copyright (c) 2017 Victor Huang), both checked 2026-12-10. The reimplementation here does not copy that file:
  its attention is written from Eqs. 3.1–3.6.
- **Trained weights:** released for two regions only: `results/pr01/model_w/model_article_uni_samp/` and
  `results/t101/model_w/model_article_corr_samp/`, each `model_500000.pkl` with its training arguments.
- **Validation data:** `generate_instances.py` generates 64 tourists per region (seed 2925; the device argument
  defaults to `cuda`, where only the correlated-score noise is drawn; the other draws use PyTorch's CPU generator).
  The benchmark instance files are in `data/benchmark/`; they are not copied here.
- **Not in the repository:** the ILS baseline, the transfer-learning and global-model training, per-region
  fine-tuning, the ablations and the statistical tests.

## Problem(s) addressed

<!-- box: M1 -->
- **Orienteering Problem with Time Windows (OPTW)** (Sec. 2): $n$ locations with coordinates, a score $r_i$, a time
  window $[o_i,c_i]$ and a visit duration $d_i$. A route starts at $v_1$ no earlier than $T_{start}$, ends at $v_n$
  by $T_{end}$, never repeats a location and maximizes the total score.
- A next location $v_j$ is admissible when $a_j+wait_j\le c_j$ and $a_j+wait_j+d_j+\Delta_{jn}\le T_{end}$
  (Eqs. 2.1, 2.2), with arrival time $a_j$ and $wait_j=\max(0,o_j-a_j)$. Sec. 2 also describes the closing time as
  the time at which a visit has to stop, while Eq. 2.1 only constrains its start.
- **Tourist Trip Design reading** (Sec. 2): coordinates, time windows and durations belong to the region; start
  location, start and end times and scores belong to the tourist.
- **Benchmarks** (Secs. 4.1, 4.6): Solomon (56 instances, 100 locations), Cordeau (20, 48 to 288) and the 33 one-day
  Gavalas instances (100 to 200). Most experiments use 28 of them: Solomon c101, c102, r101, r102, rc101, rc102,
  c201, c202, r201, r202, rc201, rc202; Cordeau pr01–pr04 and pr11–pr14; Gavalas t101, t105, t114, t117 and
  t201–t204.

## Input features

<!-- box: M2 -->
- **Static, 7 per location** (Sec. 4.3; $T_{max}$ is defined in Sec. 4.2): coordinates, visit duration, opening time, closing time, score and
  $T_{end}$. Coordinates are min-max scaled to $[-1,1]^2$, scores divided by $1.1\,S^b_{max}$ and times by
  $T_{max}=\max\{T^b_{day},T^b_{end}+4\}$, the same for every tourist of a region.
<!-- box: M2 -->
- **Dynamic, 8 per location** (Sec. 4.3): time left until opening and until closing, time elapsed since
  $T_{start}$ and time left to $T_{end}$, each now and again assuming travel to that location, all divided by
  $T_{end}-T_{start}$.
<!-- box: M3.1 -->
- **Embedding** (Secs. 3.1, 4.4): static and dynamic features go through separate linear maps with tanh and are
  concatenated to $d_e=128$.

## Architecture / structure

A pointer network with a set encoder, a sequence encoder and a pointing mechanism (Fig. 3.1).

<!-- box: M3.2 -->
- **Set encoder** (Secs. 3, 3.1.1, 4.4): 2 Transformer layers, 8 heads, $d=128$, feed-forward 256 with ReLU, skip
  connections and layer normalization. It is re-run at **every construction step** with the current dynamic features.
<!-- box: M3.2 -->
- **Recurrent keys** (Secs. 3.1.1, 3.1.2, Eqs. 3.2, 3.3, 3.6): at step $l$ the keys are $k_i=W_kh^{e,l-1}_i$, from the previous
  step's output, in every layer; queries and values come from the current layer input.
<!-- box: M3.2 -->
- **Lookahead graph mask** (Sec. 3.1.3): location $i$ attends to $j$ only if $[v_{current},v_i,v_j,v_n]$ is a
  feasible sequence. The paper says other scores are set to zero.
<!-- box: M3.3 -->
- **Sequence encoder** (Secs. 3.2, 4.4): an LSTM with 128 hidden units; its input is the current location's set-encoder
  representation of the current step. First hidden and cell states are learned, initialized from
  $U[-1/\sqrt{d_h},1/\sqrt{d_h}]$ (Sec. 4.4).
<!-- box: M3.4, M4 -->
- **Pointing** (Sec. 3.3, Eqs. 3.7–3.9): additive attention $w^\top\tanh(W_1h^e_j+W_2h^d)$, clipped to
  $C\tanh(\cdot)$ with $C=10$ (Sec. 4.4), then a softmax over the admissible locations. The chosen location is appended.
<!-- box: M5 -->
- **Mask** (Secs. 2, 3.3): visited and non-admissible locations (Eqs. 2.1, 2.2) get $-\infty$.
<!-- box: M8 -->
- **Composition:** a standalone constructive model.

## Training

<!-- box: M6 -->
- **REINFORCE** (Sec. 4.4, Alg. 1): each step generates **one** tourist, samples $B=32$ solutions for it and uses
  their mean score as the baseline.
<!-- box: M6 -->
- **Optimization** (Sec. 4.4): Adam, learning rate $10^{-4}$ decayed by 0.96 every 5,000 steps down to $10^{-5}$;
  Xavier uniform initialization; 500,000 epochs (steps) from scratch, 50,000 at a fixed $10^{-5}$ for fine-tuning.
- **Training schemes** (Secs. 4.6, 5; labels as in Fig. 5.3 and Tables B.3–B.8): one model per region (`model`); the same stopped at 50,000 epochs (`st`); a global
  model trained on a group without the evaluated regions (`tl`), then fine-tuned (`tl+ft`); a global model on all
  regions of a group, then fine-tuned (`global+ft`).
- Training might take up to 72 hours (Sec. 6). The number of training seeds is not stated.

## Inference / search strategies

<!-- box: M7 -->
- **Greedy** (used to monitor training) and **sampling** (used in training) (Sec. 4.5).
<!-- box: M7 -->
- **Beam search** over total route probability, keeping up to 128 partial solutions; the finished solution with the
  highest score is returned (Sec. 4.5). The paper adds that the number of beams cannot exceed the number of
  locations.
<!-- box: M7 -->
- **Active search** (Alg. 2, Sec. 4.5): 128 epochs of REINFORCE on the test instance, then beam search.
- Hardware (Sec. 4.6): AMD Threadripper 1920X, 64 GB, one GTX 1080 Ti.

## Reported results

Mean total score. The gap is $(\text{reference}-\text{model})/\text{reference}$ (Sec. 4.7), so negative is better;
the group values are means of per-region gaps (not stated there; checked against Tables B.1–B.8). Generated rows are
means over 64 tourists per region.

| Setting (table) | Group | ILS | Model | Gap to ILS | Best known | Gap to best known | Time (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| Beam search, 28 regions (5.1) | Solomon generated | 429.99 | 438.72 | −3.06% | — | — | 0.155 |
| | Cordeau generated | 253.69 | 266.61 | −4.90% | — | — | 0.245 |
| | Gavalas generated | 299.99 | 333.80 | −11.52% | — | — | 0.349 |
| | Solomon benchmark | 558.83 | 571.33 | −2.19% | 575.58 | 0.46% | 0.301 |
| | Cordeau benchmark | 401.62 | 418.25 | −3.90% | 428.00 | 2.10% | 0.412 |
| | Gavalas benchmark | 307.50 | 313.88 | −1.70% | 310.75 | −0.67% | 0.344 |
| Active search + beam, 28 regions (5.2) | Solomon generated | 429.99 | 439.76 | −3.25% | — | — | 27.069 |
| | Cordeau generated | 253.69 | 267.32 | −5.14% | — | — | 39.252 |
| | Gavalas generated | 299.99 | 334.50 | −11.73% | — | — | 49.553 |
| | Solomon benchmark | 558.83 | 571.00 | −2.16% | 575.58 | 0.50% | 47.682 |
| | Cordeau benchmark | 401.62 | 420.25 | −4.38% | 428.00 | 1.64% | 61.512 |
| | Gavalas benchmark | 307.50 | 316.12 | −2.71% | 310.75 | −1.67% | 48.184 |

- **Global model fine-tuned per region** (Tables 5.3, 5.4): on the 28 regions, gaps to ILS −2.93 / −4.55 / −11.35%
  (generated) and −1.41 / −3.79 / −2.46% (benchmark); on all 109 regions, −2.63 / −5.08 / −11.04% (generated) and
  −0.35 / −4.77 / −4.52% (benchmark), Solomon / Cordeau / Gavalas.
- **Training length and transfer** (Sec. 5, Figs. 5.3, 5.4): after 50,000 epochs the models already score above ILS
  on generated tourists; the transferred model beats it without fine-tuning, and fine-tuning improves it but stays
  below training from scratch.
- **Score sampling for Gavalas** (Sec. 5, Fig. 5.5): ignoring the score–duration correlation when generating
  tourists gives weaker results.
- **Ablations** (App. A, Figs. A.1–A.3, global model): removing the recurrent keys or replacing the lookahead graph
  by a complete graph gives worse results. The paper prints no numbers for them.

## Limitations / notes (paper-stated)

- Training from scratch takes long: it might take up to 72 hours (Sec. 6).
- The architecture's effect is not studied systematically (Sec. 6).
- Admissibility rules, lookahead and features must be rewritten for another problem, and training instances should
  follow that application's distribution (Sec. 6).
- Stochastic beam search as an exploration strategy was tried briefly and gave worse results (Sec. 6).

## Training environment & reward

Tag vocabulary: [taxonomy](../taxonomy.md#environment).

- **Paradigm:** RL (`train/rl`), REINFORCE with the batch-mean baseline of one tourist.
- **Fleet:** one tour from a start node to an end node (`fleet/single-tour`); in the benchmarks both are the same
  point.
- **Episode:** starts at $v_1$ at $T_{start}$ and ends when $v_n$ is chosen.
<!-- box: M5 -->
- **State transitions:** the clock moves by travel, waiting and visit duration; the visited set, admissible set and
  attention graph are recomputed.
- **Masks** (Secs. 2, 3.1.3, 3.3, 4.2): the pointer allows unvisited locations that satisfy Eqs. 2.1 and 2.2; attention
  follows the lookahead graph. In the benchmarks the end location is the same point as the start, kept as a separate
  node. There is no capacity or split delivery.
- **In the code:** a location once ruled out stays out; the graph has self-loops; the start node is admissible only
  for the first encoder pass; a finished solution leaves the batch and its later log-probabilities and entropy count
  zero. The reward is the sum of the scores, maximized, with an entropy bonus.
- **Reward:** the total score of the visited locations, maximized (`reward/neg-prize`: cost is its negative, under the
  hard limit $T_{end}$).
- **Instances:** a new tourist per step (Secs. 4.2, 4.4). Start location uniform in $[0,100]^2$ ($[-100,100]^2$ for
  Cordeau), also the end. With the day normalized to 24, start time uniform from $T^b_{start}-4$ to
  $\min\{15,T^b_{end}+4\}$ and end time uniform from $\max\{12,T_{start}+4\}$ (the sampled start) to $T^b_{end}+4$,
  rounded to integers. Scores uniform in $[1,1.1\,S^b_{max}]$, or, for the correlated Gavalas scheme,
  $s_i\sim\mathcal N(S^b_{max}d_i/d_{max},100)$ clipped to that interval (Eq. 4.1).
- **Dynamics:** deterministic.

## Paper vs. implementation consistency

Official code at `a21f701` against arXiv v2. "Here" says which one the reimplementation follows.

| # | Topic | Paper | Official code | Here |
|---|---|---|---|---|
| 1 | Entropy bonus and gradient clipping | none (Alg. 1) | entropy 0.01, clip 1 | paper by default; `train.py --beta` and `--max-grad-norm` give the code values; `results.py` active search uses neither |
| 2 | LSTM input | current step's representation (Sec. 3.2) | previous step's | code (assumed to be how the released weights were trained) |
| 3 | Mean of correlated scores | $S^b_{max}d_i/d_{max}$ (Eq. 4.1) | $1.1\,S^b_{max}d_i/d_{max}$ | paper |
| 4 | Coordinate scaling | min-max to $[-1,1]^2$ | divided by 100 | code (weights) |
| 5 | Visit-duration scaling | by $T_{max}$, reading the visit duration as one of the time features (Sec. 4.3) | by the largest duration | code (weights) |
| 6 | LSTM first states | $U[-1/\sqrt{d_h},1/\sqrt{d_h}]$ | Xavier overwrites them | paper (only affects new training) |
| 7 | Masked attention | scores set to zero (Sec. 3.1.3) | scores set to $-10^{32}$ | code (excluded from the softmax) |
| 8 | Uniform scores | $[1,1.1\,S^b_{max}]$ | integers below $\mathrm{round}(1.1\,S^b_{max})$, so the upper end is excluded | paper |
| 9 | Distances | "rounded" to 1 or 2 decimals (Sec. 4.1) | cut (floor) | code |
| 10 | Pointer bias | none written (Eq. 3.7) | $W_2$ has a bias | code (weights) |
| 11 | Lookahead graph | feasible $[v_{current},v_i,v_j,v_n]$ | only $j$ must be admissible from the current node; self-loops added | code |
| 12 | Admissible set | a function of the sub-sequence built so far, the current node and time (Sec. 2); it does not say a ruled-out node stays out | a node once ruled out stays out | code |
| 13 | Wait at $j$ in the lookahead | from $o_j$ | computed from $o_i$ | paper |
| 14 | Beam width | at most the number of locations (Sec. 4.5) | at most the number of admissible (partial tour, location) pairs | code |
| 15 | LSTM input within a batch | the current location of each solution (Sec. 3.2) | in training and active search, once a solution with a lower batch index has finished, others can get the representation of the wrong location (`RunEpisode` indexes the current locations by a position in the previous active list); beam search is not affected. Found by reading the code and reproduced by running it (below) | paper (each solution's own location; from the previous step, as in difference 2) |
| 16 | New start and end times | uniform on intervals of a day normalized to 24, rescaled and rounded (Sec. 4.2) | integers from `torch.randint` in the instance's time units, bounds truncated, upper end excluded | paper |

- **Difference 13 gives the same graph.** Reasoned from the code: $j$ enters the graph only if it is admissible from
  the current node, which already implies $o_j\le c_j$ and $o_j+d_j+\Delta_{jn}\le T_{end}$, so adding the wait
  at $j$ cannot change either test. Also tested with a re-implementation of the released lines, not by running the
  released class: all 176 benchmark files, 5,995 states of random feasible walks (benchmark and resampled tour times),
  37,889,886 edges in float32, no differing entry.
- **Difference 15 in a run of the released code.** `RunEpisode`, released weights, the benchmark tourist, 32
  stochastic solutions, seeds 0–2, on CPU: wrong LSTM inputs were 0, 0 and 9 of about 670 on pr01, and 24, 41 and 26
  of about 715 on t101 (each solution's first input is not counted). A wrong input is the solution's own
  representation of another location: the one held by the solution whose batch number (from 0) equals this solution's
  position in the previous active list. That is its current location, the end location if it has just finished, or the
  start location if it finished earlier. The run was reported by the person who asked for this processing; it was not
  repeated here. Its script, which reads the instances with this repository's `env_optw.py`, was checked by reading;
  the script and its output are not in this repository. The effect on training and on the reported results was not
  measured.
- **Not stated in the paper**, taken from the code: the day column used for a Gavalas file, the keys before the first
  step (the current inputs), self-loops in the graph, the biases of the attention output projection and of the LSTM, rounding the correlated scores and the score
  bound to integers, and the active-search learning rate ($10^{-5}$).
- **Initialization.** The attention matrices get Xavier uniform as $128\times128$ linear layers here; the official
  code applies it to $8\times128\times16$ tensors, with bounds about 2.9 times smaller. This only affects new
  training.

## Code

Reimplementation [`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md) in this repository: [`env_optw.py`](../../code/RLOPTW_Gama_2021/env_optw.py),
[`model.py`](../../code/RLOPTW_Gama_2021/model.py), [`train.py`](../../code/RLOPTW_Gama_2021/train.py),
[`results.py`](../../code/RLOPTW_Gama_2021/results.py).

- **Environment:** OPTW with the tourist generator of Sec. 4.2 and the loaders for the three benchmark formats.
  Without instance files, training uses a small synthetic region so that it runs without downloads.

- **Training and inference:** REINFORCE with the batch-mean baseline, one or several regions, fine-tuning from a
  checkpoint; greedy, sampling, beam search and active search.

- **Not reimplemented:** ILS, the ablations of App. A and the statistical tests.

- **Differences** from the paper and from the official code are in the table above and marked in the code.

- **Weights:** both released checkpoints load with `strict=True` after renaming and reshaping the attention matrices.

- **Reproduction with the released weights** (2026-12-10, and 2026-12-19 for the rows with tourists from the official script; Python 3.14.0, PyTorch 2.15.0, CPU, macOS arm64; one instance at a time, beam width 128):

  | Instance | Greedy | Beam 128 | Active search + beam | Paper (beam / active search) |
  |---|---:|---:|---:|---:|
  | pr01 benchmark | 306 | 308 | 308 | 308 / 308 |
  | t101 benchmark | 397 | 399 | 399 | 399 / 399 |
  | pr01, 64 generated tourists | 188.77 | 193.78 | not run | 199.64 / 199.48 |
  | t101, 64 generated tourists | 309.30 | 318.20 | not run | 339.16 / 339.78 |
  | pr01, 64 tourists from the official script | 193.61 | 199.64 | not run | 199.64 / 199.48 |
  | t101, 64 tourists from the official script | 330.64 | 339.16 | not run | 339.16 / 339.78 |

  The benchmark beam scores (308, 399) equal those of the official README. With tourists drawn by the official
  repository's `generate_instances.py` at `a21f701` (seed 2925, `--device cpu`; Python 3.11.14, PyTorch 2.2.2,
  pandas 1.5.3, NumPy 1.26.4; run on 2026-12-19; the script and its output are not part of this repository), and scored
  with `results.py --tourists` (Python 3.14.0, PyTorch 2.15.0, CPU), the beam search means equal the paper's beam
  search means (Table B.2). Active search was not run on them. The rows with tourists drawn by `env_optw.py` are not a
  reproduction: it follows the paper's rules where the official script does not (differences 3, 8 and 16; 3 applies to
  t101 and 8 to pr01), and its tourists score lower. How much of that gap comes from those differences and how much
  from drawing other tourists was not measured. `env_optw.py` also computes travel times from single-precision
  coordinates: against the files of the official script, 7 pairs of locations of t101 (none of pr01) and the
  start-location times of 4 of the 128 tourists differ by 0.01. `--tourists` uses the file's travel times.

- **Status:** `smoke-tested`: every smoke test and a short training run pass (`nco/tests/test_code.py`); no full
  training run.

- **Licence:** the official code is MIT; the scripts state it as their upstream licence.

## Components

Its modules are compared in the [modular decomposition](../methods/modular-decomposition.md): [embeddings](../components/roles/embedding.md) ·
[encoder](../components/roles/encoder.md) · [decoder](../components/roles/decoder.md) ·
[pointer mechanism](../components/roles/decision-head.md) · [masking](../components/roles/feasibility.md). Blocks:
[recurrent-key attention](../components/blocks/recurrent-key-attention.md) ·
[lookahead graph mask](../components/blocks/lookahead-graph-mask.md).

Training is compared in [training schemes](../training-inference/training-schemes.md) and
[reinforcement learning](../training-inference/reinforcement-learning.md), inference in
[decoding strategies](../training-inference/decoding-strategies.md). Problem studied:
[OPTW](../problems/routing/optw.md).

## Cross-references

- Related, as plain text: Pointer Networks by Vinyals et al. (base architecture), Bello et al. (RL training and active search),
  Nazari et al. (static and dynamic features) and Kool et al. (Transformer encoder for routing).
