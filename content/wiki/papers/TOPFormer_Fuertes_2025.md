---
type: paper
title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
description: "A centralized encoder-decoder Transformer, trained with REINFORCE and a greedy baseline, that builds the routes of all agents of the Team Orienteering Problem at the same steps."
section: papers
tags: [paper, team-orienteering, multi-agent, centralized-decoder, transformer, attention-model, scope/neuro-co, domain/routing, problem/team-op, geometry/euclidean, agents/multi, method/construct, learner/task-model, gen/autoregressive, comp/standalone, out/node-or-edge-choice, general/single-problem, train/rl, rl/reinforce, baseline/greedy-rollout, infer/greedy, fleet/multi-agent, reward/neg-prize, dynamics/deterministic, sampling/on-the-fly, distribution/uniform-unit-square]
sources:
  - id: TOPFormer_Fuertes_2025
    resource: https://arxiv.org/abs/2311.18662v4
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (arXiv v4, 20 May 2025)"
  - id: TOPFormer_Fuertes_2025_code
    resource: https://github.com/danifuertes/top-former/tree/8522847244ace0b7daa6211cc51c41954f899503
    title: "danifuertes/top-former at 8522847 (official code, MIT)"
source_access: { route: arxiv, licence: arXiv non-exclusive distribution licence 1.0 }
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-23T17:48:56+00:00 }
status: stable
verified:
  - { by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-12-23T19:21:58+01:00 }
facets:
  scope: neuro-co
  domains: [routing]
  problems: [team-op]
  geometry: [euclidean]
  agents: [multi]
  solver:
    role: [construct]
    learner: task-model
    generation: autoregressive
    composition: standalone
    learned_output: [node-or-edge-choice]
    generality: single-problem
  training: {paradigm: [rl], rl: [reinforce], baseline: [greedy-rollout]}
  inference: [greedy]
  environment:
    fleet: [multi-agent]
    reward: [neg-prize]
    dynamics: [deterministic]
    sampling: [on-the-fly]
    distribution: [uniform-unit-square]
  components:
    embedding: [linear-projection]
    encoder: [self-attention]
    decoder: [context-node, glimpse]
    decision-head: [dot-product-pointer, tanh-clipping]
    feasibility: [mask]
keywords: [team-orienteering, multi-agent, centralized-decoder, transformer, attention-model]
described_in: {team-op: 'Section 3'}
artifacts:
  official_code: {url: https://github.com/danifuertes/top-former, commit: '8522847244ace0b7daa6211cc51c41954f899503', checked: 2026-12-23}
  weights: {status: partial, loads: strict}
  validation_data: generated-by-script
training_summary:
  - {problems: [team-op], origin: paper, optimizer: adam, learning_rate: 1.0e-04, batch_size: not-stated, epochs: 100,
     instances_per_epoch: not-stated, source: 'Sec. 5.1', note: 'more than a million instances generated at random in every epoch'}
  - {problems: [team-op], origin: code, optimizer: adam, learning_rate: 1.0e-04, batch_size: 2048, epochs: 100,
     instances_per_epoch: 1280000, source: 'args.json of the released checkpoints; utils/options.py', note: 'gradient norm clipped at 1.0; rollout baseline; the default batch size of utils/options.py is 512'}
environment_summary:
  - {problems: [team-op], distribution: uniform-unit-square, sampling: on-the-fly, train_sizes: not-stated,
     test_sizes: [20, 35, 40, 50, 60, 75, 100], source: 'Sec. 5.1; Fig. 8; Tables 1-5',
     note: 'one depot; m in {2, 3, 4, 5} agents; time limit T in {1.5, 2, 2.5}, T = 2 in the comparisons; validation and test sets of 10,000 instances; VDRPMDPC instances (20, 40, 60, 100 nodes) for testing only'}
columns_generated: {by: claude-code/claude-opus-5-5, at: 2026-12-23T17:48:56+00:00}
columns_verified:
  - by: claude-code/claude-opus-5-5#scientific-validator
    at: 2026-12-23T19:21:58+01:00
    cells: {layers_per_step: 'cd8bd5465c7a', reencodes: 'c5ddc8b57a77', distance_at_decoding: 'cdb86fe509eb', candidate_subset: 'c83469ba8d82', graph_summary_in_query: 'ca16d37ebe4e', first_node_in_query: 'c9c4544c74de', skip_or_ff_before_score: 'cacd8463f425', keys_updated: 'c0b96978be46'}
columns:
  layers_per_step: {answer: '1', source: 'Sec. 4.3, Eqs. 18-19'}
  reencodes: {answer: 'no', source: 'Sec. 4.3 (the encoder computes the node embeddings only once)'}
  distance_at_decoding: {answer: 'no', source: 'Sec. 4.3, Eqs. 15-19'}
  candidate_subset: {answer: 'no', source: 'Sec. 4.3, Eq. 18'}
  graph_summary_in_query: {answer: 'yes', source: 'Sec. 4.3, Eqs. 15 and 17'}
  first_node_in_query: {answer: 'no', source: 'Sec. 4.3, Eqs. 16-17, Fig. 6'}
  skip_or_ff_before_score: {answer: 'no', source: 'Sec. 4.3, Eqs. 18-19'}
  keys_updated: {answer: 'no', source: 'Sec. 4.3 (keys and values projected from the node embeddings)'}
results_setups:
  results-team-op-1:
    title: 'Synthetic TOP instances, constant prizes, T = 2'
    text: >-
      One depot and the places drawn uniformly in the unit square; every place has prize 1, so the reward equals the
      number of places visited; time limit T = 2. Small is n = 20 places with m = 2 agents, Medium is m = 3 agents with
      n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one column), Large is n = 100 with m = 5. A cell is the average collected reward over the
      test instances and, in brackets, the gap to the highest average reward of the methods compared in the same
      table and column, in percent.
    columns: ['Method / inference', 'Small', 'Medium', 'Large', 'Reproduction', 'Source']
    ranking: {label: 'Synthetic TOP, constant prizes, T = 2', columns: ['Small', 'Medium', 'Large'], metric: value, better: higher}
  results-team-op-2:
    title: 'Synthetic TOP instances, uniform random prizes, T = 2'
    text: >-
      One depot and the places drawn uniformly in the unit square; each prize is drawn at random between 0.01 and 1;
      time limit T = 2. Small is n = 20 places with m = 2 agents, Medium is m = 3 agents with n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one
      column), Large is n = 100 with m = 5. A cell is the average collected reward over the test instances and, in
      brackets, the gap to the highest average reward of the methods compared in the same table and column, in
      percent.
    columns: ['Method / inference', 'Small', 'Medium', 'Large', 'Reproduction', 'Source']
    ranking: {label: 'Synthetic TOP, uniform prizes, T = 2', columns: ['Small', 'Medium', 'Large'], metric: value, better: higher}
  results-team-op-3:
    title: 'Synthetic TOP instances, prizes based on the distance to the depot, T = 2'
    text: >-
      One depot and the places drawn uniformly in the unit square; each prize is based on the distance of the place
      from the depot, after Fischetti et al. (1998); time limit T = 2. Small is n = 20 places with m = 2 agents,
      Medium is m = 3 agents with n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one column), Large is n = 100 with m = 5. A cell is the average
      collected reward over the test instances and, in brackets, the gap to the highest average reward of the methods
      compared in the same table and column, in percent.
    columns: ['Method / inference', 'Small', 'Medium', 'Large', 'Reproduction', 'Source']
    ranking: {label: 'Synthetic TOP, distance-based prizes, T = 2', columns: ['Small', 'Medium', 'Large'], metric: value, better: higher}
  results-team-op-4:
    title: 'VDRPMDPC package-delivery instances with noise augmentation, constant prizes, T = 2'
    text: >-
      The 14 instances of the VDRPMDPC dataset (Athanasiadis et al., 2023), with coordinates normalized to the unit
      square, and 35 copies of each whose coordinates are moved by Gaussian noise of standard deviation 0.01: 504
      instances. Every place has prize 1 and the time limit is T = 2. Small is n = 20 places with m = 2 agents,
      Medium is n = 40 and n = 60 with m = 3 (one column), Large is n = 100 with m = 5. A cell is the average
      collected reward and, in brackets, the gap to the highest average reward of the methods compared in the same
      table and column, in percent.
    columns: ['Method / inference', 'Small', 'Medium', 'Large', 'Reproduction', 'Source']
    ranking: {label: 'VDRPMDPC, constant prizes, T = 2', columns: ['Small', 'Medium', 'Large'], metric: value, better: higher}
rows:
  registry:
    - ['Fuertes, del-Blanco, Jaureguizar and García, *TOP-Former: A Multi-Agent Transformer Approach for the TOP*, arXiv 2311.18662v4, 2025 (journal: IEEE T-ITS 26(9):13799-13810)', 'TOP (team orienteering)', 'arXiv 2311.18662v4 PDF', '`danifuertes/top-former` @ `8522847`', '[danifuertes/top-former](https://github.com/danifuertes/top-former) (by the first author)', 'Claude Opus 5.5 (`claude-opus-5-5`), Claude Code (2026-12-23)']
  modular-decomposition:
    - ['L2C', 'TOP with m agents, a shared start and end depot and a time limit; one episode builds all routes, one place per agent per step', 'Coordinates and prize of each place; coordinates of the two depots; the time limit enters through the remaining time of each agent', 'Linear projections of the places (coordinates and prize) and of the depots (coordinates)', 'N = 3 multi-head attention blocks with batch normalization, run once', 'Per-agent query: projected mean of the node embeddings plus an agent embedding (last node, remaining time); masked multi-head attention over the node embeddings', 'Masked single-head attention, logits $C\tanh(\cdot)$ with $C = 10$, one softmax per agent', 'Next place (or end depot) for every agent at every step (replaces the heuristic or the solver)', 'Mask of visited places and of places from which the end depot cannot be reached in time; agents choose in turn and block the place taken', 'REINFORCE with a greedy-decoding baseline; Adam, lr $10^{-4}$, 100 epochs', 'Greedy decoding, one construction', 'Standalone']
  training-environments:
    - fields:
        train: 'RL (REINFORCE)'
        fleet: 'Fixed team of $m$ agents, all routes built together (multi-agent, stated)'
        episode: 'All agents start at the start depot; ends when every agent has reached the end depot'
        transition: 'At each step every agent appends one place or the end depot; positions, remaining times and the visited set are updated'
        reward: 'Total prize collected (the loss is its negative, Eq. 9)'
        instances: 'Uniform random places and depot in the unit square, generated anew each epoch'
  training-schemes:
    - fields:
        paradigm: 'RL'
        algorithm: 'REINFORCE (Eqs. 9-10)'
        baseline: 'Greedy decoding of the policy (Eq. 10); the code uses a greedy rollout of a frozen copy'
        notes: 'Adam, lr $10^{-4}$, 100 epochs'
  training-rl:
    - fields:
        algorithm: 'REINFORCE (Eqs. 9-10, Sec. 4.1)'
        baseline: '**Greedy rollout**: $b(\alpha)$ is the cost of the greedy routes for the instance (Eq. 10). The code trains with a frozen baseline policy replaced after a paired t-test (`--baseline rollout`)'
        reward: 'Negative total prize collected by all agents (Eq. 9)'
        optimizer: 'Adam, lr $10^{-4}$; batch not stated (512 by default in the code, 2048 in the released checkpoints); two Titan Xp GPUs'
        data: 'More than a million random instances generated in every epoch, 100 epochs; validation and test sets of 10,000 instances'
        notes: 'Sampling during training, greedy for inference and the baseline (Sec. 4.4)'
        source: 'Secs. 4.1, 4.4, 5.1 [^TOPFormer_Fuertes_2025]'
  categories:
    - ['Euclidean distances and a constant speed shared by the agents (Sec. 3); several agents with their own state, decoded by one centralized network (Secs. 4.3-4.4)']
  routing-taxonomy:
    - ['TOP', 'undirected', 'fixed team of $m$ agents', 'total prize (max)', 'static', 'uniform random instances; VDRPMDPC package-delivery instances (test only)']
  decoding-detail:
    - ['Greedy', 'One greedy construction; agents choose in turn at each step', 'Within 0.1% of the best compared method on medium and large synthetic instances (best in five of six columns) at 0.05-0.22 ms per instance on GPU, against hundreds of milliseconds to tens of seconds for ACO, PSO, GA and Gurobi (Tables 1-4)', 'Secs. 4.4, 5.2; Tables 1-5 [^TOPFormer_Fuertes_2025]']
  datasets:
    - ['Validation and test sets of 10,000 instances each (generated by `generate_data.py` with seeds 4321 and 1234 in the code); 504 VDRPMDPC instances (14 originals and 35 noisy copies of each)', 'VDRPMDPC (Athanasiadis et al., 2023)', 'More than a million random training instances per epoch, one depot; prizes constant, uniform or distance-based; T in {1.5, 2, 2.5}']
  solver-construct:
    - ['Autoregressive']
  problem-team-op:
    - ['$m$ agents from a shared start and end depot, time limit $T$, each place visited at most once; Euclidean times with a shared speed; maximize total prize (Eqs. 1-8)', 'Uniform unit square; n = 20, 35, 50, 75, 100 with m = 2-5 and T = 1.5, 2, 2.5 (Fig. 8); comparisons at T = 2: n = 20/m = 2, n = 40 and 60/m = 3, n = 100/m = 5; VDRPMDPC (504 instances)', 'Best or within 0.2% of the best of the compared methods on medium and large synthetic instances for all three prize kinds; on VDRPMDPC best on small, third on medium (after ACO and GAMMA), second to ACO on large (Tables 1-3, 5)', 'One centralized network decodes all agents at the same step; gaps are relative to the best method in each column', 'Secs. 3, 5; Tables 1-5 [^TOPFormer_Fuertes_2025]']
  component-embedding:
    - ['Coordinates and prize of each place; coordinates of the start and end depots', 'Affine maps (Eq. 11)', 'Start and end depot have their own projections (Eq. 11); the code shares one', 'None', 'Sec. 4.2 [^TOPFormer_Fuertes_2025]']
  component-encoder:
    - ['Multi-head self-attention (Transformer-like)', '$N = 3$ blocks, $\lambda = 128$, $M$ heads (8 in the code)', 'Batch normalization with residuals (Eq. 13); the code has a feed-forward sub-layer of 512', 'No', 'Mean of the node embeddings, projected in the decoder (Eq. 15)', 'Secs. 4.2, 5.1 [^TOPFormer_Fuertes_2025]']
  component-decoder:
    - ['None besides the partial routes', 'Per agent: projected mean node embedding plus an agent embedding of the last node and the remaining time (Eqs. 15-17)', 'One masked multi-head attention over the node embeddings, one query per agent', 'Light', 'Keys and values of the node embeddings (computed once)', 'Sec. 4.3 [^TOPFormer_Fuertes_2025]']
  component-decision-head:
    - ['Scaled dot product of the glimpse output with the node keys (Eq. 19)', '$C\tanh$ with $C = 10$', 'Yes, per agent (Eq. 18) and for places taken by earlier agents at the same step (Sec. 4.4)', 'One softmax over places per agent', 'Secs. 4.3-4.4 [^TOPFormer_Fuertes_2025]']
  component-feasibility:
    - ['TOP', 'Visited places; places from which the end depot cannot be reached within $T$; start depot never chosen; a place taken by an agent is blocked for the agents choosing after it at the same step', 'Code matches; the end depot is always allowed', 'Eq. 18, Sec. 4.4 [^TOPFormer_Fuertes_2025]']
  results-team-op-1:
    - cells: ['TOP-Former, greedy', 'Table 1 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.779, gap: 0.196}, Medium: {value: 38.295, gap: 0.083}, Large: {value: 82.788, gap: 0.000}}
      reproduction:
        status: reproduced
        values: {Small: 15.779, Medium: 38.295, Large: 82.788}
        decimals: 3
        weights: official
        test_set: {name: 'test sets of the README command (seed 1234), regenerated', instances: 10000}
        decoding: greedy
        note: 'Medium run on n = 50, as in Fig. 7 and the released checkpoints'
        date: 2026-12-23
    - cells: ['PN', 'Table 1 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 14.512, gap: 8.210}, Medium: {value: 36.094, gap: 5.826}, Large: {value: 80.214, gap: 3.109}}
      reproduction: {status: not-run}
    - cells: ['GPN', 'Table 1 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 14.625, gap: 7.495}, Medium: {value: 36.315, gap: 5.250}, Large: {value: 78.873, gap: 4.729}}
      reproduction: {status: not-run}
    - cells: ['GAMMA', 'Table 1 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.726, gap: 0.531}, Medium: {value: 38.221, gap: 0.277}, Large: {value: 81.108, gap: 2.029}}
      reproduction: {status: not-run}
    - cells: ['GA', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 13.280, gap: 16.003}, Medium: {value: 24.924, gap: 34.970}, Large: {value: 36.082, gap: 56.416}}
      reproduction: {status: not-run}
    - cells: ['PSO', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.798, gap: 0.076}, Medium: {value: 16.905, gap: 55.893}, Large: {value: 25.442, gap: 69.268}}
      reproduction: {status: not-run}
    - cells: ['ACO', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.800, gap: 0.063}, Medium: {value: 38.327, gap: 0.000}, Large: {value: 81.387, gap: 1.692}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (15 s)', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 14.982, gap: 5.237}, Medium: {value: 19.034, gap: 50.338}, Large: {value: 9.618, gap: 88.382}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (30 s)', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.432, gap: 2.391}, Medium: {value: 19.682, gap: 48.647}, Large: {value: 16.782, gap: 79.729}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (60 s)', 'Table 1 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 15.810, Medium: 38.327, Large: 82.788}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.810, gap: 0.000}, Medium: {value: 21.547, gap: 43.781}, Large: {value: 31.535, gap: 61.909}}
      reproduction: {status: not-run}
  results-team-op-2:
    - cells: ['TOP-Former, greedy', 'Table 2 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.266, gap: 1.771}, Medium: {value: 20.268, gap: 0.000}, Large: {value: 43.309, gap: 0.000}}
      reproduction:
        status: reproduced
        values: {Small: 8.266, Medium: 20.268, Large: 43.309}
        decimals: 3
        weights: official
        test_set: {name: 'test sets of the README command (seed 1234), regenerated', instances: 10000}
        decoding: greedy
        note: 'Medium run on n = 50, as in Fig. 7 and the released checkpoints'
        date: 2026-12-23
    - cells: ['PN', 'Table 2 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.662, gap: 8.948}, Medium: {value: 18.613, gap: 8.166}, Large: {value: 40.157, gap: 7.278}}
      reproduction: {status: not-run}
    - cells: ['GPN', 'Table 2 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.704, gap: 8.449}, Medium: {value: 19.035, gap: 6.083}, Large: {value: 41.250, gap: 4.754}}
      reproduction: {status: not-run}
    - cells: ['GAMMA', 'Table 2 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.241, gap: 2.068}, Medium: {value: 20.170, gap: 0.484}, Large: {value: 42.257, gap: 2.429}}
      reproduction: {status: not-run}
    - cells: ['GA', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.428, gap: 11.729}, Medium: {value: 14.616, gap: 27.886}, Large: {value: 22.854, gap: 47.230}}
      reproduction: {status: not-run}
    - cells: ['PSO', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.225, gap: 2.258}, Medium: {value: 10.371, gap: 48.831}, Large: {value: 15.376, gap: 64.497}}
      reproduction: {status: not-run}
    - cells: ['ACO', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.223, gap: 2.282}, Medium: {value: 19.609, gap: 3.251}, Large: {value: 41.029, gap: 5.264}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (15 s)', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.996, gap: 4.979}, Medium: {value: 10.594, gap: 47.730}, Large: {value: 4.850, gap: 88.801}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (30 s)', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.229, gap: 2.210}, Medium: {value: 10.954, gap: 45.954}, Large: {value: 8.675, gap: 79.970}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (60 s)', 'Table 2 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.415, Medium: 20.268, Large: 43.309}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.415, gap: 0.000}, Medium: {value: 11.969, gap: 40.946}, Large: {value: 18.359, gap: 57.609}}
      reproduction: {status: not-run}
  results-team-op-3:
    - cells: ['TOP-Former, greedy', 'Table 3 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.527, gap: 1.422}, Medium: {value: 19.572, gap: 0.000}, Large: {value: 41.256, gap: 0.000}}
      reproduction:
        status: reproduced
        values: {Small: 8.527, Medium: 19.572, Large: 41.256}
        decimals: 3
        weights: official
        test_set: {name: 'test sets of the README command (seed 1234), regenerated', instances: 10000}
        decoding: greedy
        note: 'Medium run on n = 50, as in Fig. 7 and the released checkpoints'
        date: 2026-12-23
    - cells: ['PN', 'Table 3 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.068, gap: 6.728}, Medium: {value: 16.422, gap: 16.094}, Large: {value: 27.750, gap: 32.737}}
      reproduction: {status: not-run}
    - cells: ['GPN', 'Table 3 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.986, gap: 7.676}, Medium: {value: 17.951, gap: 8.282}, Large: {value: 38.126, gap: 7.587}}
      reproduction: {status: not-run}
    - cells: ['GAMMA', 'Table 3 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.494, gap: 1.803}, Medium: {value: 19.476, gap: 0.490}, Large: {value: 40.657, gap: 1.452}}
      reproduction: {status: not-run}
    - cells: ['GA', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 7.334, gap: 15.214}, Medium: {value: 13.151, gap: 32.807}, Large: {value: 19.628, gap: 52.424}}
      reproduction: {status: not-run}
    - cells: ['PSO', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.650, gap: 0.000}, Medium: {value: 8.868, gap: 54.690}, Large: {value: 12.534, gap: 69.619}}
      reproduction: {status: not-run}
    - cells: ['ACO', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.650, gap: 0.000}, Medium: {value: 19.064, gap: 2.596}, Large: {value: 37.995, gap: 7.904}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (15 s)', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.054, gap: 6.890}, Medium: {value: 8.795, gap: 55.063}, Large: {value: 4.650, gap: 88.729}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (30 s)', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.380, gap: 3.121}, Medium: {value: 9.132, gap: 53.342}, Large: {value: 8.344, gap: 79.775}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (60 s)', 'Table 3 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 8.650, Medium: 19.572, Large: 41.256}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 8.620, gap: 0.347}, Medium: {value: 10.088, gap: 48.457}, Large: {value: 14.778, gap: 64.180}}
      reproduction: {status: not-run}
  results-team-op-4:
    - cells: ['TOP-Former, greedy', 'Table 5 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 16.458, gap: 0.000}, Medium: {value: 34.889, gap: 12.053}, Large: {value: 90.917, gap: 2.079}}
      reproduction: {status: not-run}
    - cells: ['PN', 'Table 5 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.236, gap: 7.425}, Medium: {value: 33.910, gap: 14.521}, Large: {value: 85.688, gap: 7.711}}
      reproduction: {status: not-run}
    - cells: ['GPN', 'Table 5 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.681, gap: 4.721}, Medium: {value: 33.112, gap: 16.534}, Large: {value: 85.861, gap: 7.524}}
      reproduction: {status: not-run}
    - cells: ['GAMMA', 'Table 5 [^TOPFormer_Fuertes_2025]']
      single: true
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 16.028, gap: 2.613}, Medium: {value: 36.181, gap: 8.797}, Large: {value: 88.222, gap: 4.981}}
      reproduction: {status: not-run}
    - cells: ['GA', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.097, gap: 8.270}, Medium: {value: 27.851, gap: 29.795}, Large: {value: 47.292, gap: 49.065}}
      reproduction: {status: not-run}
    - cells: ['PSO', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 13.792, gap: 16.199}, Medium: {value: 24.167, gap: 39.082}, Large: {value: 55.757, gap: 39.947}}
      reproduction: {status: not-run}
    - cells: ['ACO', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 16.097, gap: 2.193}, Medium: {value: 39.671, gap: 0.000}, Large: {value: 92.847, gap: 0.000}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (15 s)', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.444, gap: 6.161}, Medium: {value: 21.375, gap: 46.119}, Large: {value: 14.326, gap: 84.570}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (30 s)', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 15.778, gap: 4.132}, Medium: {value: 22.570, gap: 43.108}, Large: {value: 31.938, gap: 65.601}}
      reproduction: {status: not-run}
    - cells: ['Gurobi (60 s)', 'Table 5 [^TOPFormer_Fuertes_2025]']
      reported:
        metric: prize
        objective: max
        reference: {to: 'best method of the table, per column', values: {Small: 16.458, Medium: 39.671, Large: 92.847}}
        decimals: {value: 3, gap: 3}
        values: {Small: {value: 16.028, gap: 2.613}, Medium: {value: 24.271, gap: 38.819}, Large: {value: 41.444, gap: 55.363}}
      reproduction: {status: not-run}
changelog:
  - {at: 2026-12-23T17:48:56+00:00, by: claude-code/claude-opus-5-5, summary: "Added TOPFormer_Fuertes_2025, read against arXiv 2311.18662v4 and confronted with the official code at 8522847; submitted by its first author"}
  - {at: 2026-12-23T18:15:00+00:00, by: claude-code/claude-opus-5-5, summary: "Added content/code/TOPFormer_Fuertes_2025/; the released checkpoints load strictly and reproduce the TOP-Former values of Tables 1-3; medium setting found to be n = 50; batch size of the released checkpoints"}
ideas_from_papers:
  - {id: I79, idea: "Attention has quadratic cost in the number of nodes and a centralized model grows harder to coordinate as the number of agents increases; scaling to many more nodes and agents is left open", source: "TOPFormer_Fuertes_2025, §5.3 and §6", status: open, addressed_by: "—"}
  - {id: I80, idea: "Decentralized models that exchange critical information could spread the computation, at the risk of worse global solutions", source: "TOPFormer_Fuertes_2025, §5.3", status: open, addressed_by: "—"}
  - {id: I81, idea: "Balancing exploration and exploitation, and the GPU memory needed in training, become hard for very large TOP instances", source: "TOPFormer_Fuertes_2025, §5.3", status: open, addressed_by: "—"}
analysis_usage:
  - {by: claude-code/claude-opus-5-5, at: 2026-12-23T11:22:00+00:00, stage: analysis, source: not reported}
  - {by: claude-code/claude-opus-5-5, at: 2026-12-23T17:48:56+00:00, stage: integration, source: not reported}
  - {by: claude-code/claude-opus-5-5, at: 2026-12-23T18:15:00+00:00, stage: code, source: not reported}
  - {by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-12-23T19:21:58+01:00, stage: validation, source: not reported}
---

# TOP-Former (Fuertes et al., 2025)

> **Scope:** `scope/neuro-co`. The paper studies the Team Orienteering Problem, a combinatorial routing problem, and
> proposes a learned (neural) constructive policy for it, trained with reinforcement learning.

Submitted by an author of the paper (Daniel Fuertes, first author).

**Screening.**

- **PDF:** arXiv 2311.18662v4 (20 May 2025), read in full. The published version (IEEE Transactions on Intelligent
  Transportation Systems 26(9):13799–13810, 2025, DOI 10.1109/TITS.2025.3566157) is under CC BY 4.0 according to its
  Crossref record; it was not read, and it is not assumed to be identical to v4.
- **Venue:** peer-reviewed journal (above).
- **Code:** [danifuertes/top-former](https://github.com/danifuertes/top-former), by the first author; its README cites
  the paper. The paper itself points to a group page for code and data (footnote 1).

Claims below are L1 (checked against the arXiv PDF) unless marked L2 (also checked against the official code at
`8522847`).

## Summary

<!-- box: M1 -->
**Problem (Sec. 3).** The Team Orienteering Problem (TOP): $m$ agents leave a start depot $0$ and must reach an end
depot $n+1$ within a time limit $T$; each of the places $1, \dots, n$ has a reward $r_i$ and can be visited at most
once by any agent; the goal is to maximize the total reward (Eqs. 1–8). Distances are Euclidean and all agents move at
the same constant speed, so $t_{ij} = d_{ij}/v$. In the experiments the start and end depot are the same point (Sec.
5.1). Problem page: [team orienteering](../problems/routing/team-op.md).

**Approach.** TOP-Former is an encoder-decoder Transformer whose decoder is centralized: at every step it builds one
query per agent from the state of all agents and chooses the next place of every agent at the same step (Secs. 1,
4.3). The encoder follows the authors' earlier work (Fuertes et al., 2023), in which the problem is split into one
orienteering problem per agent; the paper sets TOP-Former against that decomposition and against GAMMA (Sankaran et
al., 2022), whose context switches between agents and decodes them one after another (Sec. 2).

**What the paper says it adds (Sec. 1, Sec. 2).** A centralized solution of the TOP that considers the state of every
agent before predicting, producing several cooperative routes at once, and that is fast enough for real-time use.

**Main results (Sec. 5.2, Tables 1–5).** On synthetic instances with three kinds of prizes, TOP-Former is the best or
within 0.2% of the best of the compared methods on medium and large instances; on small instances Gurobi (60 s), PSO
and ACO are slightly better in Tables 1 and 3, and only Gurobi (60 s) in Table 2. It needs 0.05–0.22 ms per instance on GPU (0.29–3.9 ms on CPU), against hundreds of
milliseconds to tens of seconds for ACO, PSO, GA and Gurobi (Table 4). On the VDRPMDPC package-delivery instances it is
best on small instances, third on medium ones (after ACO and GAMMA) and second to ACO on large ones (Table 5).

## Architecture

The boxes below follow the [modular decomposition](../methods/modular-decomposition.md); the solver type is
[learning to construct](../methods/solver-types/learned-solvers/constructive.md), autoregressive.

<!-- box: M2, M3.1 -->
**Input and embedding (Sec. 4.2, Eqs. 11–12).** The inputs are the coordinates $(x_i, y_i)$ and prize $r_i$ of each
place, the coordinates of the two depots and the time limit $T$. The places, the start depot and the end depot are
projected by their own affine maps, $h^i = W^i[x_i, y_i, r_i] + b^i$, $h^0 = W^0[x_0, y_0] + b^0$ and
$h^{n+1} = W^{n+1}[x_{n+1}, y_{n+1}] + b^{n+1}$, and Eq. 12 forms $h^{input} = W^{input}[h^0, h^i, h^{n+1}] + b^{input}$
with hidden dimension $\lambda = 128$ (Sec. 5.1). The time limit enters the decoder through the remaining time of each
agent.

<!-- box: M3.2 -->
**Encoder (Sec. 4.2, Eqs. 13–14).** $N = 3$ encoding blocks, each a multi-head attention with $M$ heads followed by a
second sub-layer, both with a residual connection and batch normalization:

$$h^{mha}_u = \mathrm{BN}\bigl(h^{mha}_{u-1} + \mathrm{MHA}(h^{mha}_{u-1}, h^{mha}_{u-1}, h^{mha}_{u-1})\bigr), \qquad h^{att}_u = \mathrm{BN}\bigl(h^{mha}_u + W^{mha}_u h^{mha}_u + b^{mha}_u\bigr)$$

with attention $\mathrm{SoftMax}(QK^\top / \sqrt{\lambda/M})\,V$; $h^{node} = h^{att}_N$. Batch normalization is chosen
over layer normalization because the batch is the largest the GPU allows (Sec. 5.1). The encoder runs once per
instance (Sec. 4.3). The number of heads is not stated in the paper; the code uses 8 (L2).

<!-- box: M3.3 -->
**Decoder (Sec. 4.3, Eqs. 15–18).** At every step the State Embedding builds one query per agent:

- a context vector $h^{context} = W^{context}\,\frac{1}{n}\sum_i h^{node}_i + b^{context}$ (Eq. 15);
- an agent embedding $h^{agent}_a = W^{agent}_a[t^a_l, \cdot]$ of the remaining time
  $t^a_l = T - \sum_{k} t_{\rho^a_k \rho^a_{k-1}}$ and of the agent's last node (Eq. 16). The node term is the encoder's
  embedding of that node, as Fig. 6 and the text of Sec. 4.3 say (confirmed by the author; Eq. 16 writes it with the
  node's coordinates);
- the query set $h^{state} = [h^{context} + h^{agent}_1, \dots, h^{context} + h^{agent}_m]$ (Eq. 17).

A masked multi-head attention relates every agent's query to the node embeddings (keys and values projected from
$h^{node}$), with nodes outside the allowed set $V^l$ set to $-\infty$ (Eq. 18). Its output $h^{query}$ is the query of
the decision head.

<!-- box: M3.4, M4 -->
**Decision head (Sec. 4.3, Eq. 19).** A masked single-head attention gives the logits
$\pi^{logits}_\theta = C\tanh\bigl(Q'K'^\top/\sqrt{\lambda}\bigr)$ with $C = 10$ (Sec. 5.1), where $Q'$ and $K'$ are
projections of $h^{query}$ and $h^{node}$; a softmax over the places gives each agent's distribution over its next node.
The learned output is the next place, or the end depot, of every agent at every step.

<!-- box: M5 -->
**Feasibility (Sec. 4.3, Eq. 18; Sec. 4.4).** Places already visited and places from which the end depot can no
longer be reached within $T$ are masked (hard constraints, probability 0); the agents start at the start depot. Two
agents could choose the same place at the same step, so the agents choose in turn: each choice is set to $-\infty$
for the agents that have not chosen yet, and their probabilities are renormalized with a softmax (Sec. 4.4). In the
code the start depot is never allowed and the end depot always is; an agent at the end depot stays there (L2).

<!-- box: M7 -->
**Inference (Sec. 4.4).** Sampling during training; greedy selection at inference and for the baseline. The main
tables use one greedy construction.

<!-- box: M8 -->
**Composition.** Standalone: the network alone builds the solution, with no search around it.

## Training environment & reward

<!-- box: M6 -->
- **Training paradigm:** reinforcement learning, REINFORCE (Williams, 1992) with the loss $L(\theta\mid\alpha)$ the
  expectation of the negative total reward (Eq. 9) and the gradient
  $(L(\rho^1,\dots,\rho^m) - b(\alpha))\nabla\log\pi_\theta(\rho^1,\dots,\rho^m\mid\alpha)$ (Eq. 10).
- **Baseline:** $b(\alpha)$ is the cost of the greedy routes of the instance (Eq. 10). The code trains with
  `--baseline rollout`: the greedy routes of a frozen copy of the policy, replaced when a paired t-test at
  $\alpha = 0.05$ finds the current policy better, with an exponential baseline in the first epoch (L2; see the
  consistency table).
- **Fleet model:** a fixed team of $m$ agents, each with its own route and remaining time (stated, Sec. 3); one network
  decodes all of them together (stated, Sec. 4.3).
- **Episode:** all agents start at the start depot (Sec. 4.3); the simulator updates the states until every agent has
  reached the end depot (Sec. 4.1). In the code an agent that has reached the end depot keeps choosing it until all
  have (L2).
- **State transitions:** at each step every agent appends one node; positions, remaining times and the visited set are
  updated (Secs. 4.1, 4.3).
- **Mask rules:** see Feasibility above. Split visits do not arise: a place is visited once or not at all.
- **Cost / reward:** reward = total prize collected; the loss is its negative (Eq. 9).
- **Instances:** places and depot uniform in $[0,1]^2$, one depot ($x_0 = x_{n+1}$), prizes constant ($r_i = 1$),
  uniform $U(0.01, 1)$, or based on the distance to the depot after Fischetti et al. (1998); more than a million
  instances generated at random in every epoch (Sec. 5.1). Not stated in the paper: whether one model is trained per
  $(n, m, T)$ setting; the code trains one model per run, with the graph size, number of agents and time limit as options,
  and the released archive holds one TOP-Former checkpoint per prize kind and $(n, m)$ at $T = 2$ (L2).
- **Dynamics:** deterministic.
- **Optimization:** Adam, learning rate $10^{-4}$, 100 epochs, two Titan Xp GPUs (Sec. 5.1). Batch size not stated (512 by default in
  the code, 2048 in the released checkpoints' `args.json`, L2).

See [training schemes](../training-inference/training-schemes.md) and
[reinforcement learning](../training-inference/reinforcement-learning.md).

## Results

Tables 1–3 (synthetic) and 5 (VDRPMDPC) report the average collected reward and its gap to the best method of each
column (Eq. 20), against PN, GPN, GAMMA, GA, PSO, ACO and Gurobi with 15, 30 and 60 s time limits; the non-neural
methods use 20 CPU cores (Sec. 5.2). The rows are on the [team orienteering](../problems/routing/team-op.md) page,
"Results by setup". Average time per instance (Table 4, ms):

| Method | Small CPU | Small GPU | Medium CPU | Medium GPU | Large CPU | Large GPU |
|---|---|---|---|---|---|---|
| TOP-Former | 0.289 | 0.049 | 1.124 | 0.101 | 3.947 | 0.221 |
| GAMMA | 0.316 | 0.054 | 1.360 | 0.137 | 6.937 | 0.387 |
| ACO | 640.444 | — | 3,652.111 | — | 14,913.103 | — |
| Gurobi (60 s) | 3,001.279 | — | 3,007.085 | — | 3,007.264 | — |

The medium setting has n = 40 and n = 60 in Sec. 5.1 but n = 50 in the caption of Fig. 7. The released medium
checkpoints are trained with n = 50, and on the n = 50 test sets of the README they give the medium values of
Tables 1–3 (see Code). The VDRPMDPC instances have 40 and 60 nodes (Sec. 5.1).

Fig. 8 gives TOP-Former's reward for $n \in \{20, 35, 50, 75, 100\}$, $m \in \{2, \dots, 5\}$ and
$T \in \{1.5, 2, 2.5\}$ with constant prizes.

See [decoding strategies](../training-inference/decoding-strategies.md).

## Components

- [Embedding](../components/roles/embedding.md): linear projections of places and depots.
- [Encoder](../components/roles/encoder.md): multi-head self-attention, batch normalization.
- [Decoder](../components/roles/decoder.md): context node with one query per agent, and a glimpse.
- [Decision head](../components/roles/decision-head.md): dot-product pointer with tanh clipping.
- [Feasibility](../components/roles/feasibility.md): mask, with places blocked for later agents of the same step.

## Code repository

- **Official:** [danifuertes/top-former](https://github.com/danifuertes/top-former), MIT licence (copyright line of
  the original attention-learn-to-route repository); inspected at commit `8522847244ace0b7daa6211cc51c41954f899503`
  (2026-12-23). The README states it is an adaptation of wouterkool/attention-learn-to-route (MIT), and that the ACO,
  PSO and GA baselines follow the Multi-UAV-Task-Assignment-Benchmark repositories of robin-shaun and dietmarwo.
- **Trained weights:** released through a OneDrive link in the README (`pretrained.zip`, about 500 MB), downloaded on
  2026-12-23. It holds one TOP-Former checkpoint (`epoch-99.pt`) per prize kind for the three comparison settings,
  n = 20 with m = 2, n = 50 with m = 3 and n = 100 with m = 5, all with T = 2; the other settings of Fig. 8 have
  none (hence `partial`). All nine load with `strict=True` into [model.py](../../code/TOPFormer_Fuertes_2025/model.py).
  Their `args.json` gives a batch size of 2048, against the default of 512 in `utils/options.py`.
- **Validation data:** generated by `generate_data.py` (seeds 1234 for test and 4321 for validation, as in the README;
  the test command draws every prize kind and size in one run, and `results.py` draws them in the same order);
  the VDRPMDPC instances are not in the repository (searched the code for the dataset's name on 2026-12-23).

## Paper vs. implementation consistency

Repository `danifuertes/top-former` at `8522847`, read on 2026-12-23 (not run): `nets/attention_model.py`,
`nets/graph_encoder.py`, `problems/top/problem_top.py`, `problems/top/state_top.py`, `utils/options.py`,
`utils/functions.py`, `utils/reinforce_baselines.py`, `run.py`, README. The author reviewed items A, D and H.

| # | Paper | Code | Impact | Status |
|---|---|---|---|---|
| A | Eq. 11: separate projections $W^0$, $W^{n+1}$ for the start and end depot | One shared `init_embed_depot` for both depots (`_init_embed`) | The start depot is masked in the decoder but enters the encoder, so it shapes the node and graph embeddings (author). With the two depots at the same point (Sec. 5.1), the two depot tokens are identical in the code, where Eq. 11 would make them differ | confirmed mismatch (reading); effect not tested |
| B | Eq. 12: a projection $W^{input}$ of the three embeddings | `GraphAttentionEncoder` builds its input layer `init_embed` only when `node_dim` is given; `AttentionModel` creates it without `node_dim`, so the embeddings go straight to the attention layers | One linear layer fewer before the encoder | confirmed mismatch (reading; the released checkpoints hold no such layer) |
| C | Eq. 13: the second sub-layer is one affine map | Feed-forward 128 → 512 → ReLU → 128 (`feed_forward_hidden=512`) | Encoder capacity | confirmed mismatch (reading) |
| D | Eq. 16: agent embedding of the remaining time and the last node; the node term is its encoder embedding (Fig. 6, Sec. 4.3, author) | `project_step_context` of [embedding of the current node, remaining time / $T$], no bias | Remaining time divided by $T$ in the code | consistent; code detail |
| E | Eqs. 14–15: projections with bias | Query, key, value, context and output projections without bias | Negligible | confirmed mismatch (reading) |
| F | Eqs. 17–18: one query per agent | `_one_to_many_logits` views the (agents × $\lambda$) queries as (heads × agents × $\lambda/M$), so a head of one agent slot reads part of another agent's query (with $m = 2$ and 8 heads, heads 0–3 of both slots come from agent 1, heads 4–7 from agent 2); each slot keeps its own mask | Mixing of agents inside the glimpse that the paper does not describe | confirmed mismatch (reading; the reimplementation keeps the view and reproduces the official outputs); effect not tested |
| G | Eq. 10: $b(\alpha)$ from greedy decoding of $\pi_\theta$ | README trains with `--baseline rollout` (frozen copy, paired t-test, warm-up) | The baseline policy is not the current one | possible mismatch |
| H | Sec. 5.1: $r_i \sim U(0.01, 1)$ | $(1 + \mathrm{randint}(0, 100))/100$: the values 0.01, …, 1.00, equally likely | Same distribution as intended (author); drawn on a 0.01 grid | consistent; code detail |
| I | Heads, batch size, gradient clipping not stated | 8 heads, gradient norm 1.0, 1,280,000 instances per epoch; batch 512 by default, 2048 in the `args.json` of the released checkpoints | — | not stated in the paper |

Consistent: $N = 3$, $\lambda = 128$, $C = 10$, batch normalization, Adam with learning rate $10^{-4}$, 100 epochs, the
mask rules, the sequential blocking and renormalization of Sec. 4.4, and the prize distributions (L2).

## Code

Folder [`content/code/TOPFormer_Fuertes_2025/`](../../code/TOPFormer_Fuertes_2025/), PyTorch, one environment (team
orienteering, one depot). It follows the official code (MIT, at `8522847`), credited in each docstring, so that the
released checkpoints load.

- [env_team_op.py](../../code/TOPFormer_Fuertes_2025/env_team_op.py): instance generator for the three prize kinds,
  batched environment, mask (named with an underscore, since Python cannot import `team-op`).
- [model.py](../../code/TOPFormer_Fuertes_2025/model.py): encoder, multi-agent decoder and the sequential blocking of
  Sec. 4.4, with the official module names.
- [train.py](../../code/TOPFormer_Fuertes_2025/train.py): REINFORCE with the official rollout baseline (frozen copy,
  paired t-test, one warm-up epoch) or, with `--baseline greedy`, the greedy decoding of the current policy of Eq. 10.
- [results.py](../../code/TOPFormer_Fuertes_2025/results.py): downloads the released checkpoints and evaluates them on
  the regenerated test sets.

Differences from the paper are those of the official code, items A–F of the consistency table: one projection for
both depots, no $W^{input}$, a two-layer feed-forward, no biases, the remaining time divided by $T$, and the view of the
queries of item F. Not stated in the paper and taken from the code: 8 heads, the feed-forward width 512, gradient
clipping at 1.0, 1,280,000 instances per epoch and the batch of 2048 of the released checkpoints. The paired t-test
uses a normal approximation instead of SciPy (`DEVIATION:`).

Checked against the official code on 2026-12-23: with the released checkpoints (n = 20/m = 2, n = 50/m = 3,
n = 100/m = 5), the official `AttentionModel` and `model.py` build the same routes on 256 random instances, both
greedy and sampled with the same seed, with log-likelihoods equal within $10^{-4}$.

**Status: reproduced** (Python 3.11.15, PyTorch 2.15.0, CPU, 2026-12-23). Greedy decoding of the released checkpoints on
the 10,000 test instances of the README command (seed 1234), regenerated in the official order, gives every
TOP-Former value of Tables 1–3 to three decimals; the medium column on n = 50 (see Results). The values are the
reproduction entries of the team orienteering page. Training: smoke-tested only (the short runs of `train.json`); no
full training run. VDRPMDPC (Table 5) is not run: the instances are not in the repository.

## Citation

```bibtex
@article{fuertes2025topformer,
  author  = {Fuertes, Daniel and del-Blanco, Carlos R. and Jaureguizar, Fernando and Garc{\'i}a, Narciso},
  title   = {{TOP-Former}: A Multi-Agent Transformer Approach for the Team Orienteering Problem},
  journal = {IEEE Transactions on Intelligent Transportation Systems},
  volume  = {26},
  number  = {9},
  pages   = {13799--13810},
  year    = {2025},
  doi     = {10.1109/TITS.2025.3566157},
  eprint  = {2311.18662},
  archivePrefix = {arXiv}
}
```
