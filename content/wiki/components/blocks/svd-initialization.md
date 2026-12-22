---
type: component
title: SVD initialization
description: Initial node embeddings computed from a truncated singular value decomposition of a square cost matrix, with separate left and right parts for leaving and arriving.
section: components
tags: [components, embedding]
sources:
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:20:34+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# SVD initialization

## What it computes

SVD initialization gives every node a first vector computed from a square cost matrix $D \in \mathbb{R}^{n \times n}$, with one row and one column per node. The entry $D_{ij}$ is the cost of going from node $i$ to node $j$, and $D$ need not be symmetric. The decomposition uses only the matrix $D$, not coordinates. The block fills the [embedding](../roles/embedding.md) role.

The computation, for one instance, has these parts:

- **Standardization.** The matrix may first be standardized, $\hat D = (D - \mu(D)) / (\sigma(D) + \varepsilon)$, where $\mu(D)$ and $\sigma(D)$ are the mean and the standard deviation of all entries of $D$ and $\varepsilon$ is a small positive constant. The parts below apply to $\hat D$, or to $D$ itself when this step is left out.
- **Truncated decomposition.** Write the singular value decomposition $\hat D = U \Sigma V^\top$, with $U, V \in \mathbb{R}^{n \times n}$ orthogonal and $\Sigma$ diagonal with entries $\sigma_1 \ge \dots \ge \sigma_n \ge 0$. For a chosen rank $k$ with $1 \le k \le n$, let $U_k$ and $V_k$ hold the first $k$ columns of $U$ and $V$, and let $\Sigma_k = \operatorname{diag}(\sigma_1, \dots, \sigma_k)$. Then $\hat D \approx U_k \Sigma_k V_k^\top$; the right-hand side has rank at most $k$ and equals $\hat D$ when $k$ is at least the rank of $\hat D$.
- **Left and right parts.** With $\Sigma_k^{1/2} = \operatorname{diag}(\sqrt{\sigma_1}, \dots, \sqrt{\sigma_k})$, set
  $$X_L = U_k \Sigma_k^{1/2}, \qquad X_R = V_k \Sigma_k^{1/2}, \qquad X = [\,X_L \mid X_R\,] \in \mathbb{R}^{n \times 2k}.$$
  Row $i$ of $X$ is the raw vector of node $i$. By construction $X_L X_R^\top = U_k \Sigma_k V_k^\top \approx \hat D$: the inner product of the left part of node $i$ with the right part of node $j$ is entry $(i, j)$ of the rank-$k$ approximation. This product is in general not equal to its transpose, so the two parts together can carry a non-symmetric matrix.
- **What the rows summarize.** Since $\hat D V_k = U_k \Sigma_k$ and $\hat D^\top U_k = V_k \Sigma_k$, when $\sigma_k > 0$ one has $X_L = \hat D V_k \Sigma_k^{-1/2}$ and $X_R = \hat D^\top U_k \Sigma_k^{-1/2}$. Row $i$ of $X_L$ is therefore row $i$ of $\hat D$, the costs of leaving node $i$, multiplied by a matrix that is the same for every node, and row $i$ of $X_R$ is column $i$ of $\hat D$, the costs of arriving at node $i$, multiplied by another such matrix. Both matrices depend on the whole of $\hat D$.
- **Projection.** Other node features, such as a demand, may be concatenated to the raw vector. A learned linear map (see [linear projection](linear-projection.md)) then gives the initial embedding $h_i = W x_i + b$, where $x_i$ is the raw vector of node $i$ with any such features appended, and $W$ and $b$ are learned parameters of matching shape; the bias $b$ may be absent.

The decomposition itself has no learned parameter; only the map in the last part is trained. The singular vectors are determined only up to a joint sign change of each pair of columns of $U_k$ and $V_k$, and with more freedom when singular values tie or are zero, so $X$ is defined up to that freedom; the product $X_L X_R^\top$ is not changed by a joint sign change.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2).
<!-- generated:end text-check -->

<!-- generated:begin used-block-svd-initialization -->
| Paper |
|---|
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-svd-initialization -->
