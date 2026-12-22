"""Recurrent Pointer Network with a set encoder that is run again at every step (Sec. 3).

Code reference: RLOPTW_Gama_2021 (docs key RLOPTW_Gama_2021).
Wiki page: content/wiki/papers/RLOPTW_Gama_2021.md (Architecture / structure; Paper vs. implementation consistency).

The attention is written here from Eqs. 3.1-3.6, not taken from the official file, which credits two other
repositories for its Transformer. Layer widths and the choices the paper leaves open follow the official code, so
that `from_official` can load its checkpoints.

Upstream licence: MIT (https://github.com/mustelideos/optw_rl at a21f701), approved by a person 2026-12-10.
Copyright (c) 2020 mustelideos.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import torch
from torch import nn

from env_optw import N_DYNAMIC, N_STATIC


@dataclass
class ModelConfig:
    """Sizes of Sec. 4.4."""

    d_model: int = 128  # d_e = d_d = d_h
    n_heads: int = 8
    n_layers: int = 2
    ff_hidden: int = 256
    tanh_clipping: float = 10.0  # C of Eq. 3.8


class RecurrentKeyAttention(nn.Module):
    """Multi-head self-attention whose keys come from the previous step's representation (Eqs. 3.1-3.6)."""

    def __init__(self, d_model: int, n_heads: int) -> None:
        super().__init__()
        self.n_heads = n_heads
        # NOT STATED: no bias terms, as Eqs. 3.1-3.3 write none.
        self.w_q = nn.Linear(d_model, d_model, bias=False)
        self.w_k = nn.Linear(d_model, d_model, bias=False)
        self.w_v = nn.Linear(d_model, d_model, bias=False)
        self.out = nn.Linear(d_model, d_model)

    def forward(self, e: torch.Tensor, previous: torch.Tensor, graph: torch.Tensor) -> torch.Tensor:
        """e, previous [B, n, d]; graph [B, n, n] marks the pairs that attend. Returns [B, n, d]."""
        b, n, d = e.shape
        q = self.w_q(e).view(b, n, self.n_heads, -1).transpose(1, 2)
        k = self.w_k(previous).view(b, n, self.n_heads, -1).transpose(1, 2)  # Eq. 3.6
        v = self.w_v(e).view(b, n, self.n_heads, -1).transpose(1, 2)
        u = q @ k.transpose(-1, -2) / math.sqrt(q.size(-1))  # Eq. 3.3
        # Difference 7 on the wiki page: the paper says masked scores are set to zero; they are excluded here.
        a = u.masked_fill(~graph[:, None], -math.inf).softmax(dim=-1)  # Eq. 3.4
        return self.out((a @ v).transpose(1, 2).reshape(b, n, d))


class EncoderLayer(nn.Module):
    """Attention and feed-forward sublayers, each with a skip connection and layer normalization (Sec. 3.1.1)."""

    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.attention = RecurrentKeyAttention(cfg.d_model, cfg.n_heads)
        self.norm1 = nn.LayerNorm(cfg.d_model)
        self.ff = nn.Sequential(
            nn.Linear(cfg.d_model, cfg.ff_hidden), nn.ReLU(), nn.Linear(cfg.ff_hidden, cfg.d_model)
        )  # Eq. 3.5
        self.norm2 = nn.LayerNorm(cfg.d_model)

    def forward(self, e: torch.Tensor, previous: torch.Tensor, graph: torch.Tensor) -> torch.Tensor:
        """Shapes as in RecurrentKeyAttention."""
        h = self.norm1(e + self.attention(e, previous, graph))
        return self.norm2(h + self.ff(h))


# wiki: M3.2
class SetEncoder(nn.Module):
    """The stack of layers; every layer reads the keys from the same previous-step output (Sec. 3.1.2)."""

    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.layers = nn.ModuleList(EncoderLayer(cfg) for _ in range(cfg.n_layers))

    def forward(self, e: torch.Tensor, previous: torch.Tensor | None, graph: torch.Tensor) -> torch.Tensor:
        """e [B, n, d] -> h [B, n, d]. With `previous` None the keys come from `e`.

        NOT STATED: the keys before the first step. OFFICIAL CODE: src/solution_construction.py uses the inputs.
        """
        previous = e if previous is None else previous
        for layer in self.layers:
            e = layer(e, previous, graph)
        return e


# wiki: M3.1
class FeatureEmbedding(nn.Module):
    """Static and dynamic features embedded apart with tanh, then concatenated (Sec. 3.1)."""

    def __init__(self, d_model: int) -> None:
        super().__init__()
        self.static = nn.Linear(N_STATIC, d_model // 2)
        self.dynamic = nn.Linear(N_DYNAMIC, d_model // 2)

    def forward(self, static: torch.Tensor, dynamic: torch.Tensor) -> torch.Tensor:
        """static [B, n, 7], dynamic [B, n, 8] -> [B, n, d]."""
        return torch.cat((torch.tanh(self.static(static)), torch.tanh(self.dynamic(dynamic))), dim=2)


# wiki: M3.3
class SequenceEncoder(nn.Module):
    """LSTM over the visited locations, with learned first states (Secs. 3.2 and 4.4)."""

    def __init__(self, d_model: int) -> None:
        super().__init__()
        self.cell = nn.LSTMCell(d_model, d_model)
        self.h0 = nn.Parameter(torch.empty(1, d_model))
        self.c0 = nn.Parameter(torch.empty(1, d_model))

    def start(self, b: int) -> tuple[torch.Tensor, torch.Tensor]:
        """The learned first state for a batch of b, each [b, d]."""
        return self.h0.expand(b, -1), self.c0.expand(b, -1)

    def forward(self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor]:
        """One LSTM step on x [B, d]. Returns the new (hidden, cell) states, each [B, d]."""
        return self.cell(x, state)


# wiki: M3.4
class AdditivePointer(nn.Module):
    """Additive attention over the nodes with tanh clipping (Eqs. 3.7-3.9)."""

    def __init__(self, d_model: int, clipping: float) -> None:
        super().__init__()
        self.clipping = clipping
        self.w1 = nn.Linear(d_model, d_model, bias=False)
        # Difference 10 on the wiki page: Eq. 3.7 writes no bias. OFFICIAL CODE: src/neural_net.py has one.
        self.w2 = nn.Linear(d_model, d_model)
        self.v = nn.Linear(d_model, 1, bias=False)

    # wiki: M4
    def forward(self, h: torch.Tensor, query: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Log-probabilities of the next node [B, n]; h [B, n, d], query [B, d], mask True if admissible."""
        u = self.v(torch.tanh(self.w1(h) + self.w2(query)[:, None])).squeeze(-1)  # Eq. 3.7
        u = self.clipping * torch.tanh(u)  # Eq. 3.8
        return u.masked_fill(~mask, -math.inf).log_softmax(dim=-1)  # Eq. 3.9


# wiki: M8 none: a standalone constructive solver, no composition
class RecurrentPointerNetwork(nn.Module):
    """Embedding, set encoder, sequence encoder and pointer (Fig. 3.1)."""

    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.embedding = FeatureEmbedding(cfg.d_model)
        self.set_encoder = SetEncoder(cfg)
        self.sequence_encoder = SequenceEncoder(cfg.d_model)
        self.pointer = AdditivePointer(cfg.d_model, cfg.tanh_clipping)
        self.reset_parameters()

    def reset_parameters(self) -> None:
        """Xavier uniform weights and U[-1/sqrt(d), 1/sqrt(d)] first LSTM states (Sec. 4.4).

        Difference 6 on the wiki page: the official code applies Xavier to the two states as well.
        """
        states = (self.sequence_encoder.h0, self.sequence_encoder.c0)
        for p in self.parameters():
            if p.dim() > 1 and not any(p is s for s in states):
                nn.init.xavier_uniform_(p)
        for s in states:
            bound = 1 / math.sqrt(s.size(-1))
            nn.init.uniform_(s, -bound, bound)

    def step(
        self, inputs: tuple[torch.Tensor, ...], memory: tuple, current: torch.Tensor
    ) -> tuple[torch.Tensor, tuple]:
        """One construction step.

        inputs: static [B, n, 7], dynamic [B, n, 8], graph [B, n, n], mask [B, n]; memory: (h of the previous
        step [B, n, d], LSTM state); current: the node just visited [B]. Returns (log-probabilities [B, n], memory).
        """
        static, dynamic, graph, mask = inputs
        previous, state = memory
        # Difference 2 on the wiki page: Sec. 3.2 gives the LSTM this step's representation of the current node.
        # OFFICIAL CODE: src/solution_construction.py gives it the previous step's.
        # Difference 15 on the wiki page: each solution reads its own current node here.
        # OFFICIAL CODE: in a training batch, a solution can read another node once an earlier solution has finished.
        x = previous[torch.arange(current.numel(), device=current.device), current]
        h = self.set_encoder(self.embedding(static, dynamic), previous, graph)
        state = self.sequence_encoder(x, state)
        return self.pointer(h, state[0], mask), (h, state)


def official_key_map(n_layers: int) -> dict[str, str]:
    """This model's parameter names -> the names in the official checkpoint."""
    names = {
        "embedding.static": "encoder.L1",
        "embedding.dynamic": "encoder.L2",
        "pointer.w1": "decoder.W1",
        "pointer.w2": "decoder.W2",
    }
    for i in range(n_layers):
        ours, theirs = f"set_encoder.layers.{i}", f"encoder.layers.{i}"
        names |= {
            f"{ours}.attention.out": f"{theirs}.enc_self_attn.proj",
            f"{ours}.norm1": f"{theirs}.enc_self_attn.layer_norm",
            f"{ours}.ff.0": f"{theirs}.pos_ffn.w_1",
            f"{ours}.ff.2": f"{theirs}.pos_ffn.w_2",
            f"{ours}.norm2": f"{theirs}.pos_ffn.layer_norm",
        }
    out = {f"{ours}.{p}": f"{theirs}.{p}" for ours, theirs in names.items() for p in ("weight", "bias")}
    del out["pointer.w1.bias"]
    for p in ("weight_ih", "weight_hh", "bias_ih", "bias_hh"):
        out[f"sequence_encoder.cell.{p}"] = f"decoder.lstm.{p}"
    out |= {"sequence_encoder.h0": "decoder.first_h_0", "sequence_encoder.c0": "decoder.c0"}
    return out


def from_official(state: dict[str, torch.Tensor], n_layers: int) -> dict[str, torch.Tensor]:
    """An official state dict renamed and reshaped for this model; every official tensor is used once."""
    names = official_key_map(n_layers)
    out = {ours: state[theirs] for ours, theirs in names.items()}
    used = set(names.values())
    out["pointer.v.weight"] = state["decoder.V"].T
    used.add("decoder.V")
    for i in range(n_layers):
        for p in ("w_q", "w_k", "w_v"):
            key = f"encoder.layers.{i}.enc_self_attn.attention.{p}"
            # The checkpoint holds one [d, d/heads] matrix per head: [heads, d, d/heads] -> Linear [d, d].
            out[f"set_encoder.layers.{i}.attention.{p}.weight"] = state[key].permute(0, 2, 1).flatten(0, 1)
            used.add(key)
    if unused := set(state) - used:
        raise KeyError(f"official tensors without a place in this model: {sorted(unused)}")
    return out


if __name__ == "__main__":
    # Smoke test: one step on a random batch; masked nodes get probability zero.
    torch.manual_seed(0)
    cfg = ModelConfig(d_model=32, n_heads=4, ff_hidden=64)
    model = RecurrentPointerNetwork(cfg)
    b, n = 3, 6
    graph = torch.rand(b, n, n) < 0.5
    graph |= torch.eye(n, dtype=torch.bool)
    mask = torch.ones(b, n, dtype=torch.bool)
    mask[:, 1] = False
    memory = (torch.randn(b, n, cfg.d_model), model.sequence_encoder.start(b))
    inputs = (torch.rand(b, n, N_STATIC), torch.rand(b, n, N_DYNAMIC), graph, mask)
    logp, (h, _) = model.step(inputs, memory, torch.zeros(b, dtype=torch.long))
    assert logp.shape == (b, n) and h.shape == (b, n, cfg.d_model)
    assert torch.all(logp.exp()[:, 1] == 0) and torch.allclose(logp.exp().sum(-1), torch.ones(b))
    # Every parameter has exactly one official tensor, so a released checkpoint can load strictly.
    mapped = set(official_key_map(cfg.n_layers)) | {"pointer.v.weight"}
    mapped |= {
        f"set_encoder.layers.{i}.attention.{p}.weight" for i in range(cfg.n_layers) for p in ("w_q", "w_k", "w_v")
    }
    assert mapped == set(model.state_dict())
    # A made-up official checkpoint: each head's matrix lands in its own block of columns of the Linear weight.
    names, d, d_k = official_key_map(cfg.n_layers), cfg.d_model, cfg.d_model // cfg.n_heads
    state = {theirs: torch.randn_like(model.state_dict()[ours]) for ours, theirs in names.items()}
    state["decoder.V"] = torch.randn(d, 1)
    heads = torch.arange(cfg.n_heads * d * d_k, dtype=torch.float32).reshape(cfg.n_heads, d, d_k)
    for i in range(cfg.n_layers):
        state |= {f"encoder.layers.{i}.enc_self_attn.attention.{p}": heads for p in ("w_q", "w_k", "w_v")}
    model.load_state_dict(from_official(state, cfg.n_layers), strict=True)
    attention = model.set_encoder.layers[0].attention
    x = torch.randn(d)
    for h in range(cfg.n_heads):
        assert torch.allclose(attention.w_q(x)[h * d_k : (h + 1) * d_k], x @ heads[h])
    print(f"model ok: {sum(p.numel() for p in model.parameters())} parameters")
