"""OPTW environment and tourist generator (Secs. 2, 4.2 and 4.3).

Code reference: RLOPTW_Gama_2021 (docs key RLOPTW_Gama_2021).
Wiki page: content/wiki/papers/RLOPTW_Gama_2021.md (Problem(s) addressed; Input features;
Training environment & reward).

A region is a fixed set of locations with their coordinates, visit durations and time windows. A tourist is a start
location, a start and an end time and one score per location (Sec. 2). Node 0 is the start and node n - 1 is the end,
a copy of the start. Node columns: x, y, visit duration, opening, closing, score, end time of the tour.

Upstream licence: MIT (https://github.com/mustelideos/optw_rl at a21f701), approved by a person 2026-12-10.
Copyright (c) 2020 mustelideos.
"""

from __future__ import annotations

import random
import tempfile
from dataclasses import dataclass
from pathlib import Path

import torch

X, Y, DURATION, OPEN, CLOSE, SCORE, END = range(7)
N_STATIC, N_DYNAMIC = 7, 8  # Sec. 4.3


@dataclass
class Region:
    """One instance-region with the tourist of its benchmark file."""

    name: str
    nodes: torch.Tensor  # [n, 7]
    decimals: int  # distances are cut to this many decimals
    square: tuple[float, float]  # range of a new start location (Sec. 4.2)

    @property
    def day(self) -> float:
        """Length of the region's day, the largest time stamp of the instance (Sec. 4.2)."""
        return float(max(self.nodes[0, END], self.nodes[:, CLOSE].max()))

    @property
    def time_scale(self) -> float:
        """T_max, an upper bound on every sampled time stamp (Sec. 4.2)."""
        return float(int(max(self.day, float(self.nodes[0, END]) + int(self.day * 4 / 24))))

    @property
    def score_scale(self) -> float:
        """1.1 S^b_max, an upper bound on every sampled score (Sec. 4.2)."""
        return float(round(1.1 * float(self.nodes[1:-1, SCORE].max())))


def load_region(path: str) -> Region:
    """Read a benchmark file: Solomon and Cordeau (TOPTW format) or Gavalas (TTDP format) (Sec. 4.1).

    OFFICIAL CODE: src/utils.py at a21f701. The file name gives the group; a Gavalas file uses the time windows of
    its start day (NOT STATED in the paper). Distances are cut, not rounded (difference 9 on the wiki page).
    """
    name = Path(path).stem
    rows = [[float(v) for v in line.split()] for line in Path(path).read_text().splitlines() if line.strip()]
    if name.startswith("t"):
        day = int(rows[0][2])
        start = [*rows[1][1:5], rows[1][5], rows[1][6]]
        pois = [[*row[1:5], row[6 + 2 * day], row[7 + 2 * day]] for row in rows[2:]]
        table = [start, *pois]
    else:
        table = [[*row[1:5], row[-2], row[-1]] for row in rows[2:]]
    end_time = table[0][5]
    nodes = torch.tensor([[x, y, d, o, c, s, end_time] for x, y, d, s, o, c in [*table, table[0]]])
    decimals = 1 if name.startswith(("r", "c")) else 2
    return Region(name, nodes, decimals, (-100.0, 100.0) if name.startswith("pr") else (0.0, 100.0))


def random_region(n_pois: int, seed: int) -> Region:
    """A synthetic region for runs without a benchmark file.

    DEVIATION: the paper trains on benchmark regions only (Sec. 4.1); this keeps train.py free of downloads.
    """
    g = torch.Generator().manual_seed(seed)
    end_time = 400.0
    xy = torch.rand(n_pois + 1, 2, generator=g) * 100
    duration = torch.randint(5, 31, (n_pois + 1,), generator=g).float()
    opening = torch.randint(0, 200, (n_pois + 1,), generator=g).float()
    closing = opening + torch.randint(60, 200, (n_pois + 1,), generator=g).float()
    score = torch.randint(1, 51, (n_pois + 1,), generator=g).float()
    duration[0], opening[0], closing[0], score[0] = 0.0, 0.0, end_time, 0.0
    ends = torch.full((n_pois + 1,), end_time)
    nodes = torch.stack([xy[:, 0], xy[:, 1], duration, opening, closing, score, ends], dim=1)
    return Region(f"random{n_pois}", torch.cat([nodes, nodes[:1]]), 2, (0.0, 100.0))


def distances(nodes: torch.Tensor, decimals: int) -> torch.Tensor:
    """Euclidean travel times cut to `decimals` (Sec. 4.1). nodes [n, 7] -> [n, n]."""
    xy = nodes[:, :2].double()
    scale = 10**decimals
    return (torch.floor(torch.cdist(xy, xy, compute_mode="donot_use_mm_for_euclid_dist") * scale) / scale).float()


def sample_times(region: Region, rng: random.Random) -> tuple[float, float]:
    """Start and end time of a new tourist (Sec. 4.2), rounded to integers."""
    hour = region.day / 24
    start_b, end_b = float(region.nodes[0, OPEN]), float(region.nodes[0, END])
    # Difference 16 on the wiki page: the official code draws integers here, with the upper end excluded.
    start = rng.uniform(start_b - 4 * hour, min(15 * hour, end_b + 4 * hour))
    low = max(12 * hour, start + 4 * hour)
    # NOT STATED: what happens when the lower bound passes the upper one; the end time is then the lower bound.
    end = rng.uniform(low, max(low, end_b + 4 * hour))
    return float(round(start)), float(round(end))


def sample_scores(region: Region, correlated: bool, g: torch.Generator) -> torch.Tensor:
    """Scores of a new tourist (Sec. 4.2, Eq. 4.1), integers in [1, 1.1 S^b_max]. Returns [n]."""
    n = region.nodes.size(0)
    top = region.score_scale
    if not correlated:
        # Difference 8 on the wiki page: the paper's interval includes its upper end, the official code's does not.
        return torch.randint(1, int(top) + 1, (n,), generator=g).float()
    s_max = region.nodes[1:-1, SCORE].max()
    duration = region.nodes[:, DURATION]
    # Eq. 4.1: N(S^b_max d_i / d_max, 100). Difference 3: the official code uses 1.1 S^b_max in the mean.
    mean = s_max * duration / duration[1:-1].max()
    drawn = mean + 10 * torch.randn(n, generator=g)
    return drawn.clamp(1, top).round()  # OFFICIAL CODE: src/sampling_norm_utils.py rounds to integers


def sample_tourist(region: Region, correlated: bool, g: torch.Generator) -> torch.Tensor:
    """One new tourist of the region (Sec. 4.2). Returns nodes [n, 7]."""
    rng = random.Random(int(torch.randint(0, 2**31, (1,), generator=g)))
    nodes = region.nodes.clone()
    nodes[:, SCORE] = sample_scores(region, correlated, g)
    nodes[0, SCORE] = nodes[-1, SCORE] = 0
    low, high = region.square
    here = torch.tensor([rng.uniform(low, high), rng.uniform(low, high)])
    nodes[0, :2] = nodes[-1, :2] = here
    start, end = sample_times(region, rng)
    nodes[:, END] = end
    nodes[0, OPEN] = nodes[-1, OPEN] = start
    nodes[0, CLOSE] = nodes[-1, CLOSE] = end
    return nodes


# wiki: M1
class OPTWEnv:
    """Batched OPTW tours of one region. `cost` is minus the collected score, which training minimizes."""

    def __init__(self, region: Region, device: torch.device, correlated: bool = False) -> None:
        self.region = region
        self.device = device
        self.correlated = correlated
        self.n = region.nodes.size(0)

    def generate(self, batch_size: int, generator: torch.Generator | None = None) -> dict:
        """`batch_size` new tourists: nodes [B, n, 7] and travel times dist [B, n, n]."""
        g = generator or torch.default_generator
        nodes = [sample_tourist(self.region, self.correlated, g) for _ in range(batch_size)]
        return self.pack(torch.stack(nodes))

    def pack(self, nodes: torch.Tensor) -> dict:
        """The instance dict of nodes [B, n, 7]."""
        dist = torch.stack([distances(one, self.region.decimals) for one in nodes])
        return {"nodes": nodes.to(self.device), "dist": dist.to(self.device)}

    def load_tourists(self, path: str) -> list[dict]:
        """Single-row instances from a file written by the official repository's generate_instances.py.

        The file holds one (nodes [n, 7], start time, travel times [n, n]) per tourist; the file's travel times
        are used.
        """
        saved = torch.load(path, map_location="cpu", weights_only=True)
        return [
            {"nodes": nodes[None].float().to(self.device), "dist": dist[None].float().to(self.device)}
            for nodes, _start, dist in saved
        ]

    def reset(self, inst: dict) -> None:
        """Start every tour at node 0 at the tourist's start time; node 0 stays open until `leave_start`."""
        self.nodes, self.dist = inst["nodes"], inst["dist"]
        b = self.nodes.size(0)
        self.rows = torch.arange(b, device=self.nodes.device)
        self.time = self.nodes[:, 0, OPEN].clone()  # [B]
        self.current = torch.zeros(b, dtype=torch.long, device=self.nodes.device)
        self.score = torch.zeros(b, device=self.nodes.device)
        self.done = torch.zeros(b, dtype=torch.bool, device=self.nodes.device)
        self.admissible = torch.ones(b, self.n, dtype=torch.bool, device=self.nodes.device)
        self._restrict()

    def leave_start(self) -> None:
        """Remove the start node from the admissible set, after the first encoder pass."""
        self.admissible[self.rows, 0] = False

    def _arrival(self) -> torch.Tensor:
        return self.time[:, None] + self.dist[self.rows, self.current]  # [B, n]

    # wiki: M5
    def _restrict(self) -> None:
        """Eqs. 2.1 and 2.2. OFFICIAL CODE: src/solution_construction.py never re-admits a node (difference 12)."""
        arrival = self._arrival()
        start = torch.maximum(arrival, self.nodes[:, :, OPEN])
        leave = start + self.nodes[:, :, DURATION] + self.dist[:, :, -1]
        self.admissible &= (start <= self.nodes[:, :, CLOSE]) & (leave <= self.nodes[:, 0, END, None])

    # wiki: M5
    def mask(self) -> torch.Tensor:
        """True for admissible next nodes [B, n]; a finished tour only stays at the end node."""
        stay = torch.zeros_like(self.admissible)
        stay[:, -1] = True
        return torch.where(self.done[:, None], stay, self.admissible)

    # wiki: M3.2
    def attention_graph(self) -> torch.Tensor:
        """Lookahead graph [B, n, n] (Sec. 3.1.3): i connects to j if going i, then j, then the end is feasible.

        OFFICIAL CODE: src/solution_construction.py (difference 11 on the wiki page): only j has to be admissible
        from the current node, and every node connects to itself.
        """
        opening = self.nodes[:, :, OPEN]
        leave_i = torch.maximum(self._arrival(), opening) + self.nodes[:, :, DURATION]
        arrival_j = leave_i[:, :, None] + self.dist  # [B, i, j]
        start_j = torch.maximum(arrival_j, opening[:, None, :])  # waiting at j, as in the paper (difference 13)
        # added left to right, as the official code does: in float32 the grouping can move an edge across the end time
        end_j = start_j + self.nodes[:, None, :, DURATION] + self.dist[:, None, :, -1]
        graph = self.mask()[:, None, :] & (start_j <= self.nodes[:, None, :, CLOSE])
        graph &= end_j <= self.nodes[:, 0, END, None, None]
        return graph | torch.eye(self.n, dtype=torch.bool, device=graph.device)

    # wiki: M2
    def static_features(self) -> torch.Tensor:
        """The 7 static features of Sec. 4.3, [B, n, 7].

        OFFICIAL CODE: src/sampling_norm_utils.py data_scaler: coordinates over 100 (difference 4) and visit
        durations over the largest one (difference 5).
        """
        x = self.nodes.clone()
        x[:, :, :2] /= 100.0
        x[:, :, DURATION] /= x[:, :, DURATION].amax(dim=1, keepdim=True)
        x[:, :, [OPEN, CLOSE, END]] /= self.region.time_scale
        x[:, :, SCORE] /= self.region.score_scale
        return x

    # wiki: M2
    def dynamic_features(self) -> torch.Tensor:
        """The 8 time features of Sec. 4.3, now and on arrival at each node, over the tour length. [B, n, 8]."""
        begin = self.nodes[:, 0, OPEN, None]
        end = self.nodes[:, :, END]
        opening, closing = self.nodes[:, :, OPEN], self.nodes[:, :, CLOSE]
        now = self.time[:, None].expand_as(opening)
        arrival = self._arrival()
        features = [opening - now, closing - now, end - now, now - begin]
        features += [arrival - begin, opening - arrival, closing - arrival, end - arrival]
        return torch.stack(features, dim=2) / (self.nodes[:, 0, END] - self.nodes[:, 0, OPEN])[:, None, None]

    def step(self, action: torch.Tensor) -> None:
        """Visit node `action` [B]: wait for its opening, collect its score and stay for its duration."""
        active = ~self.done
        chosen = self.nodes[self.rows, action]
        start = torch.maximum(self.time + self.dist[self.rows, self.current, action], chosen[:, OPEN])
        self.time = torch.where(active, start + chosen[:, DURATION], self.time)
        self.score = self.score + chosen[:, SCORE] * active
        self.current = torch.where(active, action, self.current)
        self.done = self.done | (self.current == self.n - 1)
        self.admissible[self.rows, self.current] = False
        self._restrict()

    def select(self, index: torch.Tensor) -> None:
        """Keep, copy or reorder partial tours by row, for beam search."""
        for name in ("nodes", "dist", "time", "current", "score", "done", "admissible"):
            setattr(self, name, getattr(self, name)[index])
        self.rows = torch.arange(index.numel(), device=index.device)

    def all_done(self) -> bool:
        """Whether every tour has reached the end node."""
        return bool(self.done.all())

    def cost(self) -> torch.Tensor:
        """Minus the collected score [B]."""
        return -self.score


def _check_loaders() -> None:
    """The three file formats on made-up two-location files (not copied from any benchmark)."""
    toptw = "1 1 2 0\n0 0\n0 3 4 0 0 0 0 0 100\n1 6 8 5 7 1 1 1 10 90\n"
    cordeau = "1 1 2 0\n0 0\n0 3 4 0 0 0 0 0 100\n1 6 8 5 7 1 2 1 4 10 90\n"
    week = " ".join(f"{day} {50 + day}" for day in range(7))
    start_week = " ".join("0 100" for _ in range(7))
    gavalas = f"1 1 2\n0 3 4 0 0 {start_week}\n1 6 8 5 7 0 {week} 36\n"
    cases = (("r9", toptw, 10, 90), ("pr9", cordeau, 10, 90), ("t9", gavalas, 2, 52))
    with tempfile.TemporaryDirectory() as folder:
        for name, text, opening, closing in cases:
            path = Path(folder) / f"{name}.txt"
            path.write_text(text)
            region = load_region(str(path))
            assert region.nodes.shape == (3, 7), name
            assert region.nodes[1].tolist() == [6, 8, 5, opening, closing, 7, 100], name
            assert torch.equal(region.nodes[0], region.nodes[-1]), name
            assert float(distances(region.nodes, region.decimals)[0, 1]) == 5.0, name


def _check_graph_order(env: OPTWEnv) -> None:
    """An edge that exists only if the end time is summed left to right (made-up numbers, three locations)."""
    opening, duration, back = 83.52, 2.06, 29.66
    end = float(torch.tensor(opening) + torch.tensor(duration) + torch.tensor(back))
    nodes = torch.zeros(1, 3, 7)
    nodes[0, :, CLOSE], nodes[0, :, END] = end, end
    nodes[0, 1, OPEN], nodes[0, 1, DURATION] = opening, duration
    dist = torch.zeros(1, 3, 3)
    dist[0, 1, 2] = back
    env.n = 3
    env.reset({"nodes": nodes, "dist": dist})
    assert bool(env.attention_graph()[0, 0, 1]), "the end time was not summed in the official order"


def _check_tourist_file(env: OPTWEnv) -> None:
    """A file in the official generator's format comes back with its nodes and travel times."""
    made = env.generate(2, torch.Generator().manual_seed(0))
    saved = [(made["nodes"][i], made["nodes"][i, 0, OPEN].reshape(1), made["dist"][i] + i) for i in range(2)]
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "inp_val.pt")
        torch.save(saved, path)
        loaded = env.load_tourists(path)
    assert len(loaded) == 2
    for i, inst in enumerate(loaded):
        assert torch.equal(inst["nodes"], made["nodes"][i : i + 1])
        assert torch.equal(inst["dist"], made["dist"][i : i + 1] + i), "the file's travel times were not used"


if __name__ == "__main__":
    # Smoke test: random admissible tours of sampled tourists end in time and never repeat a location.
    _check_loaders()
    _check_graph_order(OPTWEnv(random_region(2, seed=0), torch.device("cpu"), correlated=False))
    _check_tourist_file(OPTWEnv(random_region(5, seed=2), torch.device("cpu"), correlated=False))
    torch.manual_seed(0)
    env = OPTWEnv(random_region(20, seed=1), torch.device("cpu"), correlated=True)
    inst = env.generate(16)
    env.reset(inst)
    env.leave_start()
    visited = []
    while not env.all_done():
        mask = env.mask()
        graph = env.attention_graph()
        assert bool(graph.diagonal(dim1=1, dim2=2).all()), "every node must connect to itself"
        action = torch.multinomial(mask.float(), 1).squeeze(1)
        active = ~env.done
        visited.append(torch.where(active, action, -1))
        env.step(action)
        assert bool((env.time <= env.nodes[:, 0, END]).all()), "a tour passed its end time"
    tours = torch.stack(visited, dim=1)
    for b, tour in enumerate(tours.tolist()):
        nodes = [v for v in tour if v >= 0]
        assert len(nodes) == len(set(nodes)) and nodes[-1] == env.n - 1
        assert float(env.cost()[b]) == -float(env.nodes[b, nodes, SCORE].sum())
    print(f"env_optw ok: {tours.size(0)} tours, mean score {float(env.score.mean()):.1f}")
