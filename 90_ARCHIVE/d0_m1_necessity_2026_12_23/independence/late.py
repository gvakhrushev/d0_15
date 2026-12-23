"""The retained component of Rg on newly born rows of the actual local clock.

Read the detector without constructing the 65536-square projector. Both G
inputs and all old names are tested. The mark selects histories. There is
neither a conditional renormalization nor a replacement for the last swap.
"""
import numpy as np


def ones(x):
    return bin(x).count("1")


def need(test, name):
    if not test:
        raise ArithmeticError(name)


def close(x, y, name, error=2e-12):
    need(np.max(np.abs(np.asarray(x) - np.asarray(y)), initial=0.) < error, name)


class Late:
    def __init__(self, clock, previous, path, p):
        self.p = p
        S, R, g = (clock[key] for key in ("S", "R", "g"))
        # Rows after the previous clock and its last real handover.
        # Each j block has one receipt and 256*2**j additional rows.
        old = previous["g"].shape[0]-1
        width = (g.shape[0]-1)//old
        self.old, self.width = old, width
        self.letters = width.bit_length()-1
        n = old*width
        pos = previous["size"] + old + 1
        take, hold, sites = [], [], []
        diag = clock["P"].diagonal()
        for j in range(1, self.letters+1):
            num = old*(1 << j)
            a = pos + 1 + 2*np.arange(num//2)
            b = a+1
            need(np.all(diag[a] == 1) and np.all(diag[b] == 0),
                 "actual retained and unretained birth ports")
            sites.append(np.arange(len(a)) + sum(map(len, take)))
            take.append(a)
            hold.append(b)
            pos += num+1
        need(pos == int(np.min(path[previous["ticks"]+self.letters+1])),
             "next cut is the whole word")
        self.sites = sites
        self.retained = R[np.concatenate(take), :]
        self.hidden = R[np.concatenate(hold), :]
        self.handoff = g
        self.origins = R[:2, :].tocsr()
        # Measurements on actual pre-g inputs. g permutes the two lists.
        raw = np.r_[np.sqrt(p), p, S.data, g.data]
        before = np.empty(n+1)
        before[path[-2]-S.shape[1]] = np.prod(raw[path[:-1]], axis=0)
        self.before = before
        self.weights = (before[1:]/p)**2
        self.w = self.weights.reshape(old, width)
        self.nu = self.w.sum(axis=1)
        self.cond = self.w/self.nu[:, None]
        close(self.nu.sum(), 1, "actual B power")
        close(self.cond, self.cond[0], "independent new lists")
        need(np.all(self.cond > 0), "all failures still have positive mass")
        close(self.retained @ (g @ before), 0, "coarse readout before any split")
        close(self.hidden @ (g @ before), 0, "coarse delay before any split")

        # Full old output on *each* complete present word. The physical
        # handoff swaps lists, the product amplitudes are unchanged. The
        # old name is already after the previous g: do not apply g twice.
        import scipy.sparse as sp
        kept = np.flatnonzero(diag[:previous['size']] == 1)
        old_action = previous['R'][kept, 1:].tocsr()
        self.strength = np.asarray(old_action.power(2).sum(axis=0)).ravel()
        close(self.strength, p*p + p*self.nu, "old retained power on each name")
        w = np.sqrt(self.cond[0])
        actual = (R[kept, :] @ g)[:, 1:].tocsr()
        self.old_map = actual
        for group in range(0, old, 16):
            rows = slice(group, group+16)
            columns = slice(group*width, (group+16)*width)
            predicted = sp.kron(old_action[:, rows], w[None, :], format="csr")
            close((actual[:, columns]-predicted).data, 0, "full old port, every column")
        lifted = sp.kron(sp.eye(old), w[:, None], format="csr")
        close((actual @ lifted - old_action).data, 0, "unchanged old input")
        self.lift = lifted
        traced = np.asarray(actual.power(2).sum(axis=0)).reshape(old, width)
        close(traced, self.strength[:, None]*self.cond, "signed old columns")
        close(traced.sum(axis=1), self.strength, "old trace on each address")
        # A complete old outcome is incompatible with an additional
        # literal read of the whole fresh path, even in a good order.
        self.full_copy = self.strength * np.sum(self.cond**2, axis=1)
        need(np.all(self.full_copy < self.strength), "copying every word loses power")

        # The last two *old* births alone. The prefix before these
        # two bits has 64 possible values on the actual previous issue.
        m = old.bit_length()-1
        need(m >= 2 and 1 << m == old, "old certificate positions")
        t = np.arange(old//4)
        pre_a = (m-1) + (1 << (m-1)) + 2*t
        last_a = m + (1 << m) + 2*np.arange(old//2)
        need(np.all(diag[np.r_[pre_a, last_a]] == 1), "three retained modes")
        # Three rows per prefix, all unaltered. Apply G^T to the last
        # two and G to the preceding row and the difference component.
        original = previous['R'][:, 1:].tocsr()
        self.dated = {name: (original[last_a+offset, :].tocsr(),
                              R[last_a+offset, 1:].tocsr())
                      for name, offset in (("P", 0), ("Q", 1))}
        need(np.all(diag[last_a+1] == 0), "dated Q references")
        level = original[pre_a, :].toarray()
        fresh = original[last_a, :].toarray().reshape(old//4, 2, old)
        signal = np.sum(fresh*fresh, axis=(0, 1))
        remainder = np.sum(level*level, axis=0)
        al = np.arange(old)
        d, a = (al >> 1) & 1, al & 1
        v = np.array([np.sqrt(p), p])
        k = np.array([-p, np.sqrt(p)])
        G = np.column_stack([v, k])
        close(signal, p**2*k[a]**2, "one late slot separates the two hypotheses")
        close(remainder, p**2*k[d]**2*v[a]**2, "one earlier slot")
        close(G.T @ G, np.eye(2), "the original command")
        mixed = G.T @ fresh
        decoded = G @ np.stack([level, mixed[:, 1, :]], axis=1)
        expect = np.zeros_like(decoded)
        expect[al//4, a, al] = -p*k[d]
        close(decoded, expect, "one coherent late flag with no false answers")
        close(np.sum(decoded**2, axis=1)+mixed[:, 0, :]**2,
              level**2 + np.sum(fresh**2, axis=1), "include the other output")
        prob = np.sum(decoded**2, axis=(0, 1))
        close(prob, np.where(d == 0, p**4, p**3), "prefix independent conclusive power")
        close(np.min(prob), p**4, "minimum old conclusive rate")
        # Measuring just the last timestamp among *old* P components is
        # weaker and totally classical. Include its absolute mass, too.
        ratio = signal/self.strength
        boundary = p/(1+p*p)
        need(max(ratio[a == 0]) <= p*p+1e-12 and min(ratio[a == 1]) >= boundary-1e-12
             and boundary > p*p, "uniform statistical separation without the two gates")
        # No conditioning: one signed contrast of the two old slots.
        contrast = signal - 2*remainder
        signed = (2*a-1)*contrast
        close(np.min(signed), p**7, "worst margin of the two classical counts")
        need(np.all(signed >= p**7 - 1e-12), "one threshold on all old words")
        # A genuine inability with either timestamp omitted: a rate alone
        # can be rescaled by the common positive fresh word probability.
        self.contrast = contrast
        self.ports = {"signed_margin": float(f"{min(signed):.12g}"),
                      "old_addresses": old, "verified_complete_words": n,
                      "old_hit_min": float(f"{min(self.strength):.12g}"),
                      "conclusive_min": float(f"{min(prob):.12g}"),
                      "last_fraction_bounds": [float(f"{z:.12g}") for z in
                        (max(ratio[a == 0]), min(ratio[a == 1]))]}

    def read(self, out, labels):
        """The label depends on the actual output of the first V."""
        # The e arm is kept separately and absorbed in no new row of R.
        # Writing the two passes explicitly also checks the order of g.
        active = np.empty_like(self.before)
        active[0] = self.before[0]
        active[1+out] = self.before[1:]
        d, q = [], []
        for label in (False, True):
            split = active.copy()
            split[1:] *= labels == label
            if label:
                split[0] = 0
            restored = np.empty_like(split)
            restored[0] = split[0]
            restored[1+out] = split[1:]
            signed = self.handoff @ restored
            d.append(self.retained @ signed)
            q.append(self.hidden @ signed)
        close(d[0]+d[1], 0, "interference cancellation on the retained response")
        close(q[0]+q[1], 0, "interference cancellation on the delay")
        pair = np.sum(np.square(d), axis=0)
        ports = np.array([pair[ids].reshape(self.old, -1).sum(axis=1) for ids in self.sites])
        total = ports.sum(axis=0)
        gapped = np.sum(np.square(q), axis=0)
        delay = np.array([gapped[ids].reshape(self.old, -1).sum(axis=1)
                          for ids in self.sites]).sum(axis=0)
        # An arbitrary Boolean grouping of the current words.
        u = (self.cond * labels[out].reshape(self.old, self.width)).sum(axis=1)
        var = u*(1-u)
        close(total / self.nu, 2*self.p**4*var, "retained conditional variance")
        close(delay / self.nu, 2*self.p**3*var, "unretained conditional variance")
        close(total + delay, 2*self.p**2*self.nu*var, "complete resolution")
        return float(total.sum()), ports

    def test(self, out, old, fresh, lost):
        # Compare full signed names of the same cost at the same old α.
        # The complete unnormalised old records are identical, even with
        # a refusal symbol or a coherent choice of the old detector.
        key = np.arange(len(old))//self.width*(self.letters+1) + np.tile(
            [ones(i) for i in range(self.width)], self.old)
        bins = self.old * (self.letters+1)
        representative = np.full(bins, -1, dtype=int)
        good = np.flatnonzero(~lost)
        representative[key[good]] = good
        errors = np.flatnonzero(lost)
        twins = representative[key[errors]]
        need(np.all(twins >= 0), "equal-price correct twin of every wrong name")
        if len(errors):
            close((self.old_map[:, errors]-self.old_map[:, twins]).data, 0,
                  "same old vector, not just the same pair of counts")
            need(np.all(old[out[errors]] != old[out[twins]]),
                 "the actual reported bit has changed")
        # The signal from existing rows detects the mismatch in a
        # comparison trial; its value for the full word has a known factor.
        contrast = self.cond.ravel() * np.repeat(self.contrast, self.width)
        need(np.array_equal(contrast*(2*old[out]-1) < 0, lost), "late word-level sign")
        d, ports = self.read(out, old)
        p = self.p
        rates = (self.cond * lost.reshape(self.old, self.width)).sum(axis=1)
        close(ports.sum(axis=0) / self.nu, 2*p**4*rates*(1-rates),
              "actual bit loss on every old name")
        need(np.all(rates <= p + 2e-13), "opposite letter bound")
        risk = np.sum(self.nu*rates)
        need(2*p**6*risk <= d+2e-15 and d <= 2*p**4*risk+2e-15,
             "linear bound including rare failures")
        need((d > 1e-17) == np.any(lost), "the output detects all actual errors")
        # The final fresh input digit has moved to the end of the first
        # list. An honest fresh record dephases the corresponding new mode
        # even without any loss of the old letter.
        fresh_direct, split = self.read(np.arange(len(old)), fresh)
        close(fresh_direct, 2*p**7, "fresh projection has a known cost")
        where = np.flatnonzero(split.sum(axis=1) > 2e-15)
        need(where.tolist() == [self.letters//2-1], "g moves c away from the final cut")
        # A trivial stamp or a late reading of the old wire is harmless
        # even for a wrong program. The second source has proportion p.
        blank, _ = self.read(out, np.zeros_like(old))
        late, _ = self.read(out[out], old)
        close([blank, late], 0., "no mark, or only the second reading")
        # Resolve the current local bit at the first passage. The two
        # assignments go to disjoint records. Keep every refusal.
        y = old[out].astype(bool)
        total_old = np.zeros(self.old)
        for flag in (False, True):
            cols = self.old_map @ self.lift.multiply((y == flag)[:, None])
            total_old += np.asarray(cols.power(2).sum(axis=0)).ravel()
        deficit = self.strength - total_old
        close(deficit, 2*self.strength*rates*(1-rates), "joint old loss")
        close(ports.sum(axis=0), self.p**4*self.nu*deficit/self.strength,
              "same defect on the old and fresh retained outputs")
        # A positive old mark on a good name reproduces every signed
        # column. On a bad name, a complementary *new* hit can still
        # certify a genuine value. It gives no old coincidence.
        bad = np.flatnonzero(rates > 1e-15)
        need(np.array_equal(bad, np.flatnonzero(deficit > 1e-11)),
             "each bad old address and only those")
        if len(bad):
            one = int(bad[0])
            ys = y.reshape(self.old, self.width)[one]
            i, j = (int(np.flatnonzero(ys == b)[0]) for b in (0, 1))
            # Compare the two signed records after cancelling the old mode.
            # Positivity would force a claimed hit on both or on neither.
            wi, wj = np.sqrt(self.cond[one, [i, j]])
            a, b = one*self.width+i, one*self.width+j
            close((wj*self.old_map[:, a]-wi*self.old_map[:, b]).data, 0,
                  "no old hit from the signed null direction")
            same = np.flatnonzero(ys == 0)
            if len(same) < 2:
                same = np.flatnonzero(ys == 1)
            i, j = same[:2]
            wi, wj = np.sqrt(self.cond[one, [i, j]])
            vec = np.zeros(self.old*self.width+1)
            vec[1+one*self.width+i], vec[1+one*self.width+j] = wj, -wi
            vec /= np.linalg.norm(vec)
            close(self.old_map @ vec[1:], 0, "conclusive bit without old hit")
            close(np.linalg.norm(self.retained @ (self.handoff @ vec))**2, p*p,
                  "the missing hit can be a genuine new response")
        # Second preparation of G has absolute B power p rather than p².
        inp1 = self.before.copy()
        inp1[0] = -p
        inp1[1:] /= np.sqrt(p)
        active = np.empty_like(inp1)
        active[0] = 0
        active[1+out] = inp1[1:]
        part = active.copy()
        part[1:] *= old
        restored = np.zeros_like(part)
        restored[1+out] = part[1:]
        hit = self.retained @ (self.handoff @ restored)
        # The retained column is real. Sum nonnegative squares explicitly
        # to avoid platform-specific arithmetic flags from a BLAS dot.
        need(hit.ndim == 1 and np.isrealobj(hit) and np.isfinite(hit).all(),
             "finite real retained column")
        close(2*float(np.square(hit).sum()), d/p, "other preparation and one of the two labels")
        return {"bad_addresses": len(bad), "old_deficit_max": float(f"{max(deficit):.12g}") if len(bad) else 0,
                "retained_birth": float(f"{d:.12g}") if d > 1e-17 else 0,
                "visible_at": (np.flatnonzero(ports.sum(axis=1) > 1e-17)+1).tolist(),
                "risk": float(f"{risk:.12g}")}
