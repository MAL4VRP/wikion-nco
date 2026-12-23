"""TOP-Former: a Transformer encoder and a decoder that builds the routes of all agents at the same steps (Sec. 4).

Code reference: TOPFormer_Fuertes_2025 (docs key TOPFormer_Fuertes_2025).
Wiki page: content/wiki/papers/TOPFormer_Fuertes_2025.md (Architecture; Paper vs. implementation consistency).

The module names, parameter shapes and the forward computation follow the official `AttentionModel`, so that the
released checkpoints load with `strict=True` and no renaming (nco/rules/code-rules.md, "Trained weights first").
Where the official computation differs from the paper's equations, the letter of the item in the page's consistency
table is given.

Upstream licence: MIT (https://github.com/danifuertes/top-former at 8522847), approved by a person 2026-12-23.
Copyright (c) 2018 Wouter Kool (the repository adapts wouterkool/attention-learn-to-route, MIT).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import torch
from torch import nn


@dataclass
class ModelConfig:
    """Sizes of Sec. 5.1; heads and feed-forward width are not stated (item I on the wiki page)."""

    d_model: int = 128  # lambda
    n_heads: int = 8  # NOT STATED: OFFICIAL CODE: nets/attention_model.py at 8522847
    n_layers: int = 3  # N
    ff_hidden: int = 512  # item C: OFFICIAL CODE: nets/graph_encoder.py at 8522847
    tanh_clipping: float = 10.0  # C of Eq. 19


class SkipConnection(nn.Module):
    """x + module(x). OFFICIAL CODE: nets/graph_encoder.py at 8522847 (the name sets the checkpoint keys)."""

    def __init__(self, module: nn.Module) -> None:
        super().__init__()
        self.module = module

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.module(x)


class MultiHeadAttention(nn.Module):
    """Multi-head self-attention with one [d, d/heads] matrix per head and no bias (Eq. 14; item E)."""

    def __init__(self, d_model: int, n_heads: int) -> None:
        super().__init__()
        d_k = d_model // n_heads
        self.W_query = nn.Parameter(torch.empty(n_heads, d_model, d_k))
        self.W_key = nn.Parameter(torch.empty(n_heads, d_model, d_k))
        self.W_val = nn.Parameter(torch.empty(n_heads, d_model, d_k))
        self.W_out = nn.Parameter(torch.empty(n_heads, d_k, d_model))
        for p in self.parameters():  # NOT STATED: OFFICIAL CODE: U(-1/sqrt(last dim), +1/sqrt(last dim))
            bound = 1 / math.sqrt(p.size(-1))
            nn.init.uniform_(p, -bound, bound)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """x [B, N, d] -> [B, N, d]."""
        q = torch.einsum("bnd,hdk->hbnk", x, self.W_query)
        k = torch.einsum("bnd,hdk->hbnk", x, self.W_key)
        v = torch.einsum("bnd,hdk->hbnk", x, self.W_val)
        attention = (q @ k.transpose(-1, -2) / math.sqrt(q.size(-1))).softmax(dim=-1)  # Eq. 14
        return torch.einsum("hbnk,hkd->bnd", attention @ v, self.W_out)  # Eq. 14, Fig. 5: concatenated heads, projected


class Normalization(nn.Module):
    """Batch normalization over every node of the batch (Sec. 5.1)."""

    def __init__(self, d_model: int) -> None:
        super().__init__()
        self.normalizer = nn.BatchNorm1d(d_model, affine=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.normalizer(x.reshape(-1, x.size(-1))).view(*x.shape)


class EncoderLayer(nn.Sequential):
    """Attention and feed-forward sub-layers, each with a skip connection and batch normalization (Eq. 13)."""

    def __init__(self, cfg: ModelConfig) -> None:
        feed_forward = nn.Sequential(
            nn.Linear(cfg.d_model, cfg.ff_hidden), nn.ReLU(), nn.Linear(cfg.ff_hidden, cfg.d_model)
        )
        super().__init__(
            SkipConnection(MultiHeadAttention(cfg.d_model, cfg.n_heads)),
            Normalization(cfg.d_model),
            SkipConnection(feed_forward),  # item C: Eq. 13 writes one affine map
            Normalization(cfg.d_model),
        )


# wiki: M3.2
class GraphAttentionEncoder(nn.Module):
    """N encoder blocks, run once per instance (Sec. 4.2).

    Item B on the wiki page: Eq. 12 projects the three embeddings with W^input first. The official model builds no
    such layer (the released checkpoints hold none), so the embeddings go straight to the blocks.
    """

    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.layers = nn.Sequential(*(EncoderLayer(cfg) for _ in range(cfg.n_layers)))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """x [B, N, d] -> node embeddings [B, N, d]."""
        return self.layers(x)


@dataclass
class DecoderCache:
    """What the decoder computes once per instance (Sec. 4.3)."""

    embeddings: torch.Tensor  # [B, N, d]
    graph_context: torch.Tensor  # [B, 1, d], projected mean of the node embeddings
    glimpse_key: torch.Tensor  # [heads, B, N, d / heads]
    glimpse_val: torch.Tensor  # [heads, B, N, d / heads]
    logit_key: torch.Tensor  # [B, N, d]


# wiki: M8 none: a standalone constructive solver, no composition
class TOPFormer(nn.Module):
    """Encoder and centralized multi-agent decoder (Fig. 3). OFFICIAL CODE: nets/attention_model.py at 8522847."""

    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.n_heads, self.tanh_clipping = cfg.n_heads, cfg.tanh_clipping
        d = cfg.d_model
        # Item A: Eq. 11 has separate W^0 and W^{n+1}; the official model shares one projection for both depots.
        self.init_embed_depot = nn.Linear(2, d)
        self.init_embed = nn.Linear(3, d)  # x, y, prize of a place (Eq. 11)
        self.embedder = GraphAttentionEncoder(cfg)
        # Item E: Eqs. 14-15 write bias terms; the official projections have none.
        self.project_node_embeddings = nn.Linear(d, 3 * d, bias=False)  # glimpse key, glimpse value, logit key
        self.project_fixed_context = nn.Linear(d, d, bias=False)
        self.project_step_context = nn.Linear(d + 1, d, bias=False)  # Eq. 16: last node, remaining time
        self.project_out = nn.Linear(d, d, bias=False)

    # wiki: M3.1
    def embed(self, instance: dict[str, torch.Tensor]) -> torch.Tensor:
        """Start depot, places and end depot embedded linearly (Eq. 11) -> [B, n + 2, d]."""
        places = torch.cat((instance["loc"], instance["prize"][..., None]), dim=-1)
        depot = self.init_embed_depot(instance["depot"])[:, None]
        return torch.cat((depot, self.init_embed(places), depot), dim=1)  # one depot: the end depot is the start

    def start(self, instance: dict[str, torch.Tensor]) -> DecoderCache:
        """Encode the instance and precompute the decoder's keys and graph context (Secs. 4.2-4.3)."""
        h = self.embedder(self.embed(instance))
        graph_context = self.project_fixed_context(h.mean(dim=1))[:, None]  # [B, 1, d]
        glimpse_key, glimpse_val, logit_key = self.project_node_embeddings(h).chunk(3, dim=-1)
        return DecoderCache(h, graph_context, self._heads(glimpse_key), self._heads(glimpse_val), logit_key)

    def _heads(self, x: torch.Tensor) -> torch.Tensor:
        b, n, d = x.shape
        return x.view(b, n, self.n_heads, d // self.n_heads).permute(2, 0, 1, 3)  # [heads, B, N, d / heads]

    # wiki: M3.3
    def queries(self, cache: DecoderCache, current: torch.Tensor, remaining: torch.Tensor) -> torch.Tensor:
        """One query per agent [B, m, d]: graph context plus the agent embedding (Eqs. 16-17).

        current [B, m] is each agent's last node and remaining [B, m] its remaining time over T (item D).
        """
        last = cache.embeddings.gather(1, current[..., None].expand(-1, -1, cache.embeddings.size(-1)))
        return cache.graph_context + self.project_step_context(torch.cat((last, remaining[..., None]), dim=-1))

    # wiki: M3.3, M3.4
    def step(
        self, cache: DecoderCache, current: torch.Tensor, remaining: torch.Tensor, mask: torch.Tensor
    ) -> torch.Tensor:
        """Log-probabilities of the next node of every agent [B, m, N]; mask [B, m, N] is True if allowed.

        Masked multi-head glimpse (Eq. 18), then a single-head score with C tanh clipping and one softmax per agent
        (Eq. 19).
        """
        query = self.queries(cache, current, remaining)
        b, m, d = query.shape
        # Item F: the official model views the [m, d] queries as [heads, m, d / heads], so the slot of one agent in a
        # head can hold part of another agent's query; each slot keeps its own agent's mask. Kept for the weights.
        q = query.reshape(b, self.n_heads, m, d // self.n_heads).transpose(0, 1)  # [heads, B, m, d / heads]
        u = q @ cache.glimpse_key.transpose(-1, -2) / math.sqrt(q.size(-1))  # [heads, B, m, N]
        heads = u.masked_fill(~mask, -math.inf).softmax(dim=-1) @ cache.glimpse_val
        glimpse = self.project_out(heads.permute(1, 2, 0, 3).reshape(b, m, d))  # [B, m, d]
        logits = glimpse @ cache.logit_key.transpose(-1, -2) / math.sqrt(d)
        logits = self.tanh_clipping * torch.tanh(logits)
        return logits.masked_fill(~mask, -math.inf).log_softmax(dim=-1)


# wiki: M4, M5
def select_actions(
    log_p: torch.Tensor, greedy: bool, generator: torch.Generator | None = None
) -> tuple[torch.Tensor, torch.Tensor]:
    """The agents choose in turn; a place taken is blocked for the later agents, whose probabilities are renormalized.

    Sec. 4.4. The end depot is never blocked. OFFICIAL CODE: nets/attention_model.py (_inner) at 8522847.
    log_p [B, m, N]. Returns (actions [B, m], log-probabilities of the actions after the blocking [B, m]).
    """
    log_p = log_p.clone()  # the blocking writes in place; log_softmax's output must stay intact for backward
    rows = torch.arange(log_p.size(0), device=log_p.device)
    actions = []
    n_agents = log_p.size(1)
    for agent in range(n_agents):
        p = log_p[:, agent].exp()
        action = p.argmax(dim=-1) if greedy else torch.multinomial(p, 1, generator=generator).squeeze(1)
        actions.append(action)
        has_later_agents = agent + 1 < n_agents
        if has_later_agents:
            end = log_p[:, agent + 1 :, -1].clone()
            log_p[rows, agent + 1 :, action] = -math.inf
            log_p[:, agent + 1 :, -1] = end
            log_p[:, agent + 1 :] = log_p[:, agent + 1 :].log_softmax(dim=-1)
    actions = torch.stack(actions, dim=1)
    return actions, log_p.gather(2, actions[..., None]).squeeze(-1)


def official_names(n_layers: int) -> set[str]:
    """The tensor names of a released checkpoint's `model` entry (read from top_const20/..., epoch-99.pt)."""
    names = {"init_embed_depot.weight", "init_embed_depot.bias", "init_embed.weight", "init_embed.bias"}
    names |= {f"project_{p}.weight" for p in ("node_embeddings", "fixed_context", "step_context", "out")}
    for i in range(n_layers):
        layer = f"embedder.layers.{i}"
        names |= {f"{layer}.0.module.W_{p}" for p in ("query", "key", "val", "out")}
        names |= {f"{layer}.2.module.{j}.{p}" for j in (0, 2) for p in ("weight", "bias")}
        for j in (1, 3):
            names |= {f"{layer}.{j}.normalizer.{p}" for p in ("weight", "bias", "running_mean", "running_var")}
            names.add(f"{layer}.{j}.normalizer.num_batches_tracked")
    return names


if __name__ == "__main__":
    # Smoke test: one step for 3 agents on a random batch; masked nodes get probability zero.
    torch.manual_seed(0)
    cfg = ModelConfig(d_model=32, n_heads=4, n_layers=2, ff_hidden=64)
    model = TOPFormer(cfg)
    b, n, m = 3, 6, 3
    instance = {"depot": torch.rand(b, 2), "loc": torch.rand(b, n, 2), "prize": torch.rand(b, n)}
    cache = model.start(instance)
    mask = torch.rand(b, m, n + 2) < 0.6
    mask[..., 0], mask[..., -1] = False, True
    log_p = model.step(cache, torch.zeros(b, m, dtype=torch.long), torch.ones(b, m), mask)
    assert log_p.shape == (b, m, n + 2) and cache.embeddings.shape == (b, n + 2, cfg.d_model)
    assert torch.all(log_p.exp()[~mask] == 0) and torch.allclose(log_p.exp().sum(-1), torch.ones(b, m))
    actions, chosen = select_actions(log_p, greedy=False)
    for row in actions.tolist():
        places = [v for v in row if v != n + 1]
        assert len(places) == len(set(places)), "two agents took one place"
    assert torch.isfinite(chosen).all()
    chosen.sum().backward()
    # Every tensor has the name it has in a released checkpoint, so one loads with strict=True.
    assert set(model.state_dict()) == official_names(cfg.n_layers)
    print(f"model ok: {sum(p.numel() for p in model.parameters())} parameters")
