"""Versioned shape-only bounds for the checked R04-E03 numerical primitives.

Standard library only. These are declared arithmetic/scan/copy proxies, not
hardware FLOPs or time limits. No model, data loader or learner is imported.
The coefficient changes from R1 are intentional: actual public entry checks,
intermediate scans and screened self-statistics are all charged here.
"""
from dataclasses import dataclass


VERSION = "R04-E03-checked-operations-v1"


def scan(elements):
    """Element predicate, Boolean reduction and failure decision; empty is paid."""
    if not isinstance(elements, int) or isinstance(elements, bool) or elements < 0:
        raise ValueError("invalid scan size")
    return 2 * elements + 1


def scans(elements, calls):
    return 2 * elements + calls


def ceil_log2(n):
    return (max(2, n) - 1).bit_length()


@dataclass(frozen=True)
class Costs:
    d: int = 36
    c: int = 6
    n: int = 3102
    g: int = 662
    v: int = 671
    batch: int = 128
    epochs: int = 120
    schedule: str = "constant"
    max_width: int = 48
    period: int = 5

    def __post_init__(self):
        for name in ("d", "c", "n", "g", "v", "batch", "epochs", "max_width", "period"):
            x = getattr(self, name)
            if not isinstance(x, int) or isinstance(x, bool) or x < 1:
                raise ValueError("invalid " + name)
        if self.g < 2 or self.c < 2 or self.period != 5 or self.epochs % self.period:
            raise ValueError("gate needs two rows and horizon complete checkpoint blocks")
        if self.schedule not in ("constant", "cosine"):
            raise ValueError("unknown schedule")

    @staticmethod
    def _width(h):
        if not isinstance(h, int) or isinstance(h, bool) or h < 1:
            raise ValueError("invalid width")
        return h

    def P(self, h):
        return (self.d + self.c + 1) * self._width(h) + self.c

    def F(self, h, rows):
        self._width(h)
        return rows * (2 * (self.d * h + h * self.c) + 5 * h + 5 * self.c)

    def ce(self, rows):
        return rows * (4 * self.c + 3)

    def state_bytes(self, h):
        return 32 * self.P(h) + 16 * h + 16

    def K(self, h, hp):
        return (self.state_bytes(h) + self.state_bytes(hp)) // 2

    def A(self, h):
        # p/m/v finite:3P/12 calls; v>=0:P/4; age>=0:P/4;
        # age<=step:P/4; ids,born>=0:2h/2. Metadata bound is separate.
        return scans(6 * self.P(h) + 2 * h, 26) + 8 * h + 256

    def data(self, rows):
        # x finite, y>=0 and y<c, plus geometry/dtype entry predicates.
        return scan(rows * self.d) + 2 * scan(rows) + 32

    def hidden_checks(self, h, rows):
        return scans(rows * (2 * h + self.c), 3)

    def forward_checks(self, h, rows):
        # z,H,logits,shift,exp,den,prob finite and den>0.
        return scans(rows * (2 * h + 4 * self.c + 2), 8)

    def ce_checks(self, rows):
        # shift,exp,den,log_den,loss finite and den>0.
        return scans(rows * (2 * self.c + 4), 6)

    def copy_state(self, h, hp):
        """Exact clone vs a conservative actual edit check allowance."""
        base = self.K(h, hp) + self.A(h)
        if h == hp:
            return base
        if hp > h:
            k = hp - h
            return base + self.A(hp) + scan(k * self.c) + 4 * k + 48
        k = h - hp
        return base + self.A(hp) + 12 * k + 2 * h + 32

    def copy_bound(self, h):
        """All source/destination widths <=h, including edits rather than clone."""
        return self.K(h, h) + 2 * self.A(h) + scan(h * self.c) + 16 * h + 64

    def epoch_preamble(self, h):
        # state/data entry plus finite/positive lr and clip (four scalar scans).
        return self.A(h) + self.data(self.n) + 4 * scan(1) + 16

    def train_batch(self, h, m):
        if not isinstance(m, int) or isinstance(m, bool) or not 1 <= m <= self.batch:
            raise ValueError("invalid actual minibatch size")
        p = self.P(h)
        inherited = 3 * self.F(h, m) + 30 * p + 4 * m
        indices = 2 * scan(m) + 16
        gradients = self.forward_checks(h, m) + scans(m * (2 * self.c + 4 * h) + p, 10)
        # Global norm:4 squared blocks,4 scalar sums,total,norm,mult.
        adam_global = scans(p + 7, 11)
        # 19 finite parameter-block passes,3 positive denominator passes.
        adam_arrays = scans(22 * p, 88)
        return inherited + indices + gradients + adam_global + adam_arrays + self.A(h)

    def epoch(self, h):
        full, last = divmod(self.n, self.batch)
        return (self.epoch_preamble(h) + full * self.train_batch(h, self.batch) +
                (self.train_batch(h, last) if last else 0))

    def stream(self):
        return 5 * self.n + (1 if self.schedule == "constant" else 12) + 64

    def evaluate(self, h, rows, accuracy=False):
        if not isinstance(rows, int) or isinstance(rows, bool) or rows < 1:
            raise ValueError("invalid evaluation row count")
        # Keep the inherited mean/accuracy reduction allowances; shared logits.
        arithmetic = self.F(h, rows) + self.ce(rows) + rows + 1
        if accuracy:
            arithmetic += rows * (self.c + 1) + 2
        checks = (self.A(h) + self.data(rows) + self.forward_checks(h, rows) +
                  self.ce_checks(rows) + scan(1) * (2 if accuracy else 1))
        return arithmetic + checks

    def gate(self, h):
        return self.evaluate(h, self.g, False)

    def checkpoint(self, h):
        return self.evaluate(h, self.g, True) + self.copy_state(h, h) + 2

    def development(self, h):
        return self.evaluate(h, self.v, True)

    def output(self, h):
        return self.copy_state(h, h) + self.development(h)

    def init(self, h):
        # Engine really invokes all three _data checks after num.init.
        data_checks = self.data(self.n) + self.data(self.g) + self.data(self.v)
        old_common = 2 * (self.n + self.g + self.v) * (self.d + 3) + 64
        return 8 * self.P(h) + self.A(h) + max(data_checks, old_common) + 16

    def decision(self, h):
        return 512 + 6 * self._width(h)

    def proposal(self, h, k):
        if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= min(self.c, self.d):
            raise ValueError("invalid SVD/QR proposal size")
        n, d, c, r = self.n, self.d, self.c, min(self.c, self.d)
        inherited = self.F(h, n) + 2 * n * d * c + 10 * c * c * d + 4 * c * k * k
        # R1 scale/norm/draw arithmetic retained; add residual subtraction and
        # matrix normalization that the coarse old product proxy did not name.
        arithmetic = 8 * c * k + 2 * h * c + 2 * h + 12 + n + c * d
        sizes = n * c + 2 * c * d + c * r + r + r * d + 3 * c * k + k * k + h + 2
        checks = self.A(h) + self.data(n) + self.forward_checks(h, n) + scans(sizes, 13)
        return inherited + arithmetic + checks + 32

    def norm(self, h):
        # Full squared matrix checked, then row sums finite and nonnegative.
        # Retain R1's all-h linear min/tie allowance even though engine owns min.
        return (2 * h * self.c + 6 * h + 8 + self.A(h) +
                scan(h * self.c) + 2 * scan(h))

    def selection_pair(self, h=None, hp=None):
        """Actual widths preferred; omission explicitly reserves the max width."""
        h = self.max_width if h is None else h
        hp = self.max_width if hp is None else hp
        # 6G+4 paired arithmetic + input loss/scalar guards + gain/scalar
        # guards + score/eligibility/order/row metadata. Includes both states.
        explicit = 12 * self.g + 200 + self.A(h) + self.A(hp)
        return max(2 * (6 * self.g + 14) + 3, explicit)

    def selection_screened(self, widths):
        """All row self-statistics/recomputed CE means; count-only is a bound."""
        if isinstance(widths, int):
            if widths < 1:
                raise ValueError("no screened rows")
            widths = [self.max_width] * widths
        else:
            widths = tuple(widths)
        if not widths:
            raise ValueError("no screened rows")
        return sum(11 * self.g + 112 + self.A(h) for h in widths) + 5 * (len(widths) - 1) + 16

    def screen_sort(self, m):
        if not isinstance(m, int) or m < 0:
            raise ValueError("invalid structural row count")
        return 6 * m * ceil_log2(m) + 8 * m + 16

    def _rank_sort(self, e):
        return 6 * e * ceil_log2(e)

    def rank_cached(self, h, e):
        if not isinstance(e, int) or not 0 <= e <= h:
            raise ValueError("invalid eligible count")
        n, d, c = self.n, self.d, self.c
        gaps = max(0, e - 1)
        old = (2 * n * (d * h + h * c) + 5 * n * h + n * c + self.ce(n) +
               e * (2 * n * c + self.ce(n)) + e * (2 * n + 1) + self._rank_sort(e) +
               n * h + h * c + 2 * n * h * c + 3 * n * c + 10 + 2 * gaps)
        checked_base = self.A(h) + self.data(n) + self.hidden_checks(h, n) + self.ce_checks(n)
        checked_deletions = e * (2 * scan(n * c) + self.ce_checks(n) + scan(n) + scan(1))
        envelope_checks = scans(n * h + h * c + 2 * n * c + 2 + gaps, 7)
        # Eligibility materialization, scalar arguments and reported gap.min.
        return old + checked_base + checked_deletions + envelope_checks + 4 * h + gaps + 64

    def rank_fallback(self, h, e):
        if not isinstance(e, int) or not 0 <= e <= h:
            raise ValueError("invalid eligible count")
        if e and h <= 1:
            raise ValueError("cannot physically delete last unit")
        each = (self.copy_state(h, h - 1) + self.evaluate(h - 1, self.n, False) +
                2 * self.n + scan(self.n) + scan(1) + 16) if e else 0
        return self.evaluate(h, self.n, False) + e * each + self._rank_sort(e) + 32

    def fixed(self, h):
        return (self.init(h) + self.epochs * (self.epoch(h) + self.stream()) +
                (self.epochs // self.period + 1) * self.checkpoint(h) + self.output(h))

    def candidate_tail(self, h, after, largest):
        if after < 0 or after > self.epochs or after % self.period:
            raise ValueError("invalid tail checkpoint epoch")
        remaining = self.epochs - after
        opportunities = sum(after < e <= self.epochs for e in (20, 40, 60, 80, 100, 120))
        return (remaining * (self.epoch(h) + self.stream()) +
                (remaining // self.period) * self.checkpoint(h) + self.output(largest) +
                opportunities * self.decision(self.max_width))

    def contest_extra(self, h, hp, kind):
        if kind == "grow":
            proposal = self.proposal(h, hp - h)
        elif kind == "delete":
            if hp >= h:
                raise ValueError("deletion must shrink")
            proposal = self.norm(h)
        else:
            raise ValueError("invalid structural kind")
        return (2 * self.epoch(hp) + self.copy_state(h, h) + self.copy_state(h, hp) +
                proposal + self.gate(h) + self.gate(hp) + self.selection_pair(h, hp))

    def screened_event_bound(self, h=None, eligible=None):
        h = self.max_width if h is None else h
        e = h if eligible is None else eligible
        # q=1, at most four structural alternatives. This is deliberately loose.
        return (10 * self.epoch(h) + 5 * self.copy_bound(h) + self.proposal(h, min(5, self.c - 1, self.d)) +
                self.rank_cached(h, e) + self.rank_fallback(h, e) + 6 * self.gate(h) +
                self.selection_screened([h, h]) + self.screen_sort(4) + self.decision(h))

    def screened_fit_bound(self):
        h = self.max_width
        return (self.init(8) + self.epochs * self.stream() +
                (self.epochs // self.period) * self.screened_event_bound() +
                (self.epochs // self.period + 1) * self.checkpoint(h) + self.output(h))

    def candidate_fit_bound(self):
        return 115 * self.fixed(16) // 100

    def utility_bookkeeping(self, h):
        # Two differences/unit, both finite scans; source IDs/birth metadata,
        # work/reservation comparisons and endpoint record construction proxy.
        return 16 * self._width(h) + 64

    def utility(self, h):
        if h < 2:
            raise ValueError("all-unit deletion requires at least two units")
        continuation = self.copy_state(h, h) + 2 * self.epoch(h) + self.evaluate(h, self.v, False)
        deleted = self.copy_state(h, h - 1) + 2 * self.epoch(h - 1) + 2 * self.evaluate(h - 1, self.v, False)
        return 2 * self.stream() + continuation + h * deleted + self.utility_bookkeeping(h)

    def cohort_bounds(self):
        if (self.d, self.c, self.n, self.g, self.v, self.batch, self.epochs, self.max_width, self.period) != (36, 6, 3102, 662, 671, 128, 120, 48, 5):
            raise ValueError("future twelve-fit bound is for the frozen main shape only")
        screened = self.screened_fit_bound()
        candidate = self.candidate_fit_bound()
        scratch = self.fixed(20)
        fitting = 4 * (screened + candidate + scratch)
        utility_one = self.utility(20)
        diagnostics = 8 * utility_one
        return {"version": VERSION, "screened_each_upper": screened,
                "candidate_each_cap": candidate, "scratch_each_upper": scratch,
                "fitting_12_upper": fitting, "fitting_requested_ceiling": 200_000_000_000,
                "utility_model_each_upper": utility_one, "utility_8_upper": diagnostics,
                "utility_requested_ceiling": 20_000_000_000,
                "fitting_request_needed": fitting > 200_000_000_000,
                "utility_request_needed": diagnostics > 20_000_000_000,
                "real_data_execution_authorized": False,
                "wall_time_or_storage_proved": False}

    def storage_bounds(self):
        """Conservative future-source envelope, conditional on named quotas.

        This does not change Journal's limit or authorize a rollout. The JSON
        and path/member constraints must be verified/enforced at future freeze.
        """
        if (self.d, self.c, self.n, self.g, self.v, self.epochs, self.max_width) != (36, 6, 3102, 662, 671, 120, 48):
            raise ValueError("storage envelope is for frozen future main shape")
        state = self.state_bytes(48)
        # Before seven states + after seven + returned shortlist two; aliases
        # are serialized per appearance. 18 array members per full state.
        array_member_allowance = 1024
        fixed_archive_allowance = 4096
        json_per_call_quota = 512 * 1024
        per_call = (16 * (state + 18 * array_member_allowance) +
                    8 * max(self.n, self.g, self.v) + 32 * array_member_allowance +
                    2 * fixed_archive_allowance + json_per_call_quota)
        calls = 6400  # 6312 numerical/completion calls +88 stage/control records.
        global_peak = 128 * 1024 * 1024  # Registries, temp replacements, partial dump.
        total = calls * per_call + global_peak
        return {"state_raw_upper_bytes": state, "array_members_per_state": 18,
                "max_serialized_state_appearances_per_success": 16,
                "numerical_and_completion_calls_upper": 6312,
                "all_records_quota": calls, "per_call_envelope_bytes": per_call,
                "per_call_json_bytes_quota": json_per_call_quota,
                "array_member_overhead_bytes_quota": array_member_allowance,
                "archive_fixed_overhead_bytes_quota": fixed_archive_allowance,
                "global_temp_failure_registry_bytes_quota": global_peak,
                "conditional_peak_upper_bytes": total,
                "prior_requested_ceiling": 1024 ** 3,
                "proposed_revised_ceiling": 16 * 1024 ** 3,
                "prior_limit_certified": False,
                "quota_binding_or_enforcement_required_before_rollout": True,
                "real_data_execution_authorized": False}
