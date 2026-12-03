"""Exact finite feature/state averages of latent and observed-channel evidence."""

import numpy as np
from scipy.special import expit, rel_entr
from channels import FIBERS, MASKS, STATES, channel, divergence, expected_losses, joint, registered


def posterior_gap(p, q, k):
    # Verify the KL chain rule directly on conditional posteriors in every reporting fiber.
    pj, qj = p[:, :, None] * k, q[:, :, None] * k
    mass_p, mass_q = pj.sum(axis=1), qj.sum(axis=1)
    keep = np.any(k > 0, axis=0)
    post_p = pj[:, :, keep] / mass_p[:, None, keep]
    post_q = qj[:, :, keep] / mass_q[:, None, keep]
    return (mass_p[:, keep] * rel_entr(post_p, post_q).sum(axis=1)).sum(axis=-1)


def registered_information():
    truth, incumbent, _, _ = registered("heterogeneous")
    full = divergence(truth, incumbent)
    print("Correct heterogeneous nominee versus base, nats per 64 hours")
    for mask in MASKS:
        k = channel(mask)
        received = divergence(truth @ k, incumbent @ k)
        gap = posterior_gap(truth, incumbent, k)
        np.testing.assert_allclose(received + gap, full, atol=8e-16, rtol=0)
        old = expected_losses(truth, incumbent, k)
        new = expected_losses(truth, truth, k)
        gains = {name: (old[name] - new[name]) for name in old}
        np.testing.assert_allclose(received, gains["with_kernel"], atol=8e-16, rtol=0)
        if mask != "hidden_south":
            np.testing.assert_allclose(received, gains["observed"], atol=8e-16, rtol=0)
        print(
            mask,
            "complete-only, observed, known-kernel, latent, unrecovered",
            *[
                f"{64 * x.mean():.8f}"
                for x in [gains["complete_only"], gains["observed"], received, full, gap]
            ],
        )
        if mask == "outage":
            single = []
            for j in (0, 1):
                p = truth @ STATES[:, j]
                q = incumbent @ STATES[:, j]
                single.append(rel_entr(p, q) + rel_entr(1 - p, 1 - q))
            np.testing.assert_allclose(
                received, 0.25 * full + 0.375 * (single[0] + single[1]), atol=4e-16
            )
            assert np.all((received > 0.25 * full) & (received < full))
            print("only north, only south nats/64", *(f"{64 * x.mean():.8f}" for x in single))
    # Verify every finite report gain including the empty-report gain.
    n = registered("heterogeneous", 0.5)[1]
    for row in range(len(n)):
        for o in range(FIBERS.shape[1]):
            cells = FIBERS[:, o].astype(bool)
            weights = incumbent[row, cells] / incumbent[row, cells].sum()
            ratio = n[row, cells] / incumbent[row, cells]
            np.testing.assert_allclose(
                (n @ FIBERS)[row, o] / (incumbent @ FIBERS)[row, o], weights @ ratio
            )
    np.testing.assert_allclose((n @ FIBERS)[:, -1], 1)


def local_information():
    for d in (0.5, 0.125, 0.03125, 0.0078125):
        c = (1 - d) / 2
        a = 0.5
        p = joint(1 - d - c, c, d, a)[None, :]
        derivative = np.array([0, d * a * (1 - a), -d * a * (1 - a), 0])
        latent = d * a * (1 - a)
        k = channel("outage")
        mass = (p @ k).ravel()
        grad = derivative @ k
        seen = mass > 0
        empirical = np.sum(grad[seen] ** 2 / mass[seen])
        # At s=.5 and symmetric concordances the relative single-bit information is d.
        np.testing.assert_allclose(empirical / latent, 0.25 + 0.75 * d, atol=2e-15)
        eps = 1e-4

        def obs_kl(b):
            q = joint(1 - d - c, c, d, expit(b))[None, :]
            return divergence(p @ k, q @ k).item()

        np.testing.assert_allclose((obs_kl(eps) + obs_kl(-eps)) / eps**2, empirical, atol=3e-8)
        # Uniform finite alternative reused from Round 19, with unequal shares and 64 rows.
        t = joint(1 - d - c, c, d, expit(0.5))[None, :]
        s = joint(1 - d - c, c, d, expit(-0.5))[None, :]
        fj = divergence(t, s).item()
        mj = divergence(t @ k, s @ k).item()
        target = divergence(np.array([0.8, 0.2]), np.array([0.1, 0.9])).item()
        print(
            "d, relative Fisher, 4-panel KL complete-only/observed/full, required observed hours for power .8",
            d,
            f"{empirical / latent:.6f}",
            *(f"{i:.8f}" for i in [256 * 0.25 * fj, 256 * mj, 256 * fj]),
            int(np.ceil(target / mj)),
        )
        if d == 1 / 32:
            assert 256 * mj < target
    print("All observation kernels, posterior decompositions and curvature checks passed.")


if __name__ == "__main__":
    registered_information()
    local_information()
