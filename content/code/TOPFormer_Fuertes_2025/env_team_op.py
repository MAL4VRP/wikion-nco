"""Team Orienteering Problem environment and instance generator (Secs. 3 and 5.1).

Code reference: TOPFormer_Fuertes_2025 (docs key TOPFormer_Fuertes_2025).
Wiki page: content/wiki/papers/TOPFormer_Fuertes_2025.md (Training environment & reward; Paper vs. implementation
consistency). The file is named after the problem tag `team-op`, with an underscore so that Python can import it.

An instance has n places in the unit square, one depot and a time limit T shared by the m agents (Sec. 3). Node 0 is
the start depot, nodes 1..n the places and node n + 1 the end depot, a copy of the start (Sec. 5.1: one depot).
Every agent leaves the start depot; at each step every agent moves to one node, and an agent that has reached the end
depot stays there. Travel times are Euclidean distances (Sec. 3).

Upstream licence: MIT (https://github.com/danifuertes/top-former at 8522847), approved by a person 2026-12-23.
Copyright (c) 2018 Wouter Kool (the repository adapts wouterkool/attention-learn-to-route, MIT).
"""

from __future__ import annotations

import torch

PRIZE_TYPES = ("const", "unif", "dist")  # Sec. 5.1, after Fischetti et al. (1998)
# OFFICIAL CODE: problems/top/state_top.py at 8522847 subtracts this from every limit for numerical stability.
EPSILON = 1e-6


def draw_prizes(depot: torch.Tensor, loc: torch.Tensor, prize_type: str, generator: torch.Generator) -> torch.Tensor:
    """Prizes of the places [B, n] (Sec. 5.1).

    const: every prize is 1. unif: U(0.01, 1), drawn on the grid 0.01, ..., 1.00 (item H on the wiki page).
    dist: grows with the distance to the depot, 0.01 + 0.99 d / max d cut to the same grid.
    OFFICIAL CODE: the formulas of problems/top/problem_top.py (generate_instance) at 8522847.
    """
    if prize_type == "const":
        return torch.ones(loc.shape[:2])
    if prize_type == "unif":
        return (1 + torch.randint(0, 100, loc.shape[:2], generator=generator)) / 100
    distance = (depot[:, None] - loc).norm(dim=-1)
    return (1 + (distance / distance.max(dim=-1, keepdim=True).values * 99).int()).float() / 100


# wiki: M1
class TeamOPEnv:
    """Batched TOP with m agents that move at the same steps (Secs. 3 and 4.4)."""

    def __init__(self, n: int, n_agents: int, prize_type: str, max_length: float, device: torch.device) -> None:
        assert prize_type in PRIZE_TYPES
        self.n, self.n_agents, self.prize_type, self.max_length = n, n_agents, prize_type, max_length
        self.device = device

    def generate(self, batch: int, generator: torch.Generator | None = None) -> dict[str, torch.Tensor]:
        """Random instances: depot and places uniform in the unit square, one time limit T (Sec. 5.1)."""
        depot = torch.rand(batch, 2, generator=generator)
        loc = torch.rand(batch, self.n, 2, generator=generator)
        prize = draw_prizes(depot, loc, self.prize_type, generator)
        instance = {"depot": depot, "loc": loc, "prize": prize, "max_length": torch.full((batch,), self.max_length)}
        return {k: v.to(self.device) for k, v in instance.items()}

    def reset(self, instance: dict[str, torch.Tensor]) -> None:
        """Every agent at the start depot with zero length; nothing visited."""
        depot, loc = instance["depot"], instance["loc"]
        b = loc.size(0)
        self.coords = torch.cat((depot[:, None], loc, depot[:, None]), dim=1)  # [B, n + 2, 2]
        zero = loc.new_zeros(b, 1)
        self.prize = torch.cat((zero, instance["prize"], zero), dim=1)  # [B, n + 2]
        self.end = self.coords.size(1) - 1
        # Latest length at which an agent may stand on each node and still reach the end depot within T (Eq. 7).
        self.limit = instance["max_length"][:, None] - (self.coords[:, -1:] - self.coords).norm(dim=-1) - EPSILON
        self.lengths = loc.new_zeros(b, self.n_agents)
        self.current = torch.zeros(b, self.n_agents, dtype=torch.long, device=loc.device)
        self.visited = torch.zeros(b, self.end + 1, dtype=torch.bool, device=loc.device)
        self.total = loc.new_zeros(b)
        self.steps = 0

    def position(self, agent: int) -> torch.Tensor:
        """Coordinates of one agent's current node [B, 2]."""
        return self.coords.gather(1, self.current[:, agent, None, None].expand(-1, 1, 2)).squeeze(1)

    # wiki: M2
    def remaining(self) -> torch.Tensor:
        """Remaining time of every agent divided by the time limit [B, m], the scalar of the agent embedding (Eq. 16).

        OFFICIAL CODE: nets/attention_model.py (_get_parallel_step_context) at 8522847 divides by the limit of the
        start depot, T - d(start, end) - EPSILON, which is T - EPSILON with one depot (item D on the wiki page).
        """
        return (self.limit[:, self.end, None] - self.lengths) / self.limit[:, :1]

    # wiki: M5
    def mask(self) -> torch.Tensor:
        """Feasible next nodes of every agent [B, m, n + 2], True if allowed (Eq. 18).

        A place is allowed if it is not visited and the agent can still reach the end depot within T after it. The
        start depot is never allowed; the end depot always is, also for an agent already there (OFFICIAL CODE:
        problems/top/state_top.py, get_mask, at 8522847). Places taken by earlier agents at the same step are blocked
        in model.select_actions (Sec. 4.4).
        """
        masks = []
        for agent in range(self.n_agents):
            arrival = self.lengths[:, agent, None] + (self.coords - self.position(agent)[:, None]).norm(dim=-1)
            at_end = (self.current[:, agent] == self.end)[:, None]
            masks.append(~(self.visited | at_end | (arrival > self.limit)))
        mask = torch.stack(masks, dim=1)
        mask[..., 0] = False
        mask[..., self.end] = True
        return mask

    def step(self, actions: torch.Tensor) -> None:
        """Move every agent to its chosen node; actions [B, m], in the order the agents chose them."""
        self.current = self.current.clone()  # the model's gather of this step's last nodes keeps the old tensor
        for agent in range(self.n_agents):
            previous = self.position(agent)
            self.current[:, agent] = actions[:, agent]
            self.lengths[:, agent] += (self.position(agent) - previous).norm(dim=-1)
            self.total += self.prize.gather(1, actions[:, agent, None]).squeeze(1)
            self.visited.scatter_(1, actions[:, agent, None], True)
        self.steps += 1

    def all_done(self) -> bool:
        """True when every agent of every instance has reached the end depot."""
        return self.steps > 0 and bool((self.current == self.end).all())

    def cost(self) -> torch.Tensor:
        """Negative total prize collected by all agents [B] (Eq. 9); the training minimizes it."""
        return -self.total


if __name__ == "__main__":
    # Smoke test: random feasible actions, with the agents choosing in turn; check the TOP constraints (Eqs. 2-7).
    g = torch.Generator().manual_seed(0)
    batch = 4
    for prize_type in PRIZE_TYPES:
        env = TeamOPEnv(n=10, n_agents=3, prize_type=prize_type, max_length=2.0, device=torch.device("cpu"))
        instance = env.generate(batch, g)
        assert instance["prize"].min() >= 0.01 and instance["prize"].max() <= 1.0
        env.reset(instance)
        routes = [[[0] for _ in range(env.n_agents)] for _ in range(batch)]
        while not env.all_done():
            mask = env.mask()
            actions = torch.empty(batch, env.n_agents, dtype=torch.long)
            for agent in range(env.n_agents):
                actions[:, agent] = torch.multinomial(mask[:, agent].float(), 1, generator=g).squeeze(1)
                rows = (actions[:, agent] != env.end).nonzero().squeeze(1)
                mask[rows, agent + 1 :, actions[rows, agent]] = False  # the place is taken for the later agents
            env.step(actions)
            for b in range(batch):
                for agent in range(env.n_agents):
                    routes[b][agent].append(int(actions[b, agent]))
        for b in range(batch):
            places = [v for route in routes[b] for v in route if 0 < v < env.end]
            assert len(places) == len(set(places)), "a place visited twice"
            for agent, route in enumerate(routes[b]):
                points = env.coords[b, route]
                length = float((points[1:] - points[:-1]).norm(dim=-1).sum())
                assert route[-1] == env.end and length <= float(instance["max_length"][b]) + 1e-5, "time limit"
                assert abs(length - float(env.lengths[b, agent])) < 1e-4
            assert abs(float(env.prize[b, places].sum()) + float(env.cost()[b])) < 1e-4
    print("env ok: routes feasible for", ", ".join(PRIZE_TYPES))
