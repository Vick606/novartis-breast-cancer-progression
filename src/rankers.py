"""Diverse survival rankers for the Phase 16 ranker lab.

Implements the learner families documented in docs/community_evidence.md,
adapted from public Apache 2.0 recipes (caoyupeng, prvsiyan, AlekseiProvorov,
Roman M, goodpjw2008 and the starter kit). All rankers share one contract:
fit(X, T, E) then predict(X); higher output means earlier progression. X is a
dense float matrix without missing values (the fold-encoded panel), T is the
absolute PROGRESSDAY (> 99) and E is the 0/1 event indicator.
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit


def pair_engine(T, E):
    """Comparable Harrell pairs, each listed once as (i, j): i is an event
    ranked before j. A pair is permissible when T_i < T_j with E_i = 1, or
    T_i == T_j with E_i = 1 and E_j = 0. Equal-time event pairs are excluded.
    Verified against competition_score in the Phase 16 notebook."""
    T = np.asarray(T, dtype=float)
    E = np.asarray(E, dtype=int)
    ev = E == 1
    earlier = T[:, None] < T[None, :]
    tied = (T[:, None] == T[None, :]) & (~ev[None, :])
    i, j = np.nonzero(ev[:, None] & (earlier | tied))
    return i, j


def still_watched(T, E, day):
    """Chance a patient has not dropped out before `day`: a Kaplan-Meier curve
    with progression and dropout swapped (prvsiyan's definition)."""
    days, at, size = np.unique(np.asarray(T, dtype=float), return_inverse=True,
                               return_counts=True)
    E = np.asarray(E, dtype=float)
    left = size[::-1].cumsum()[::-1]
    km = np.r_[1, np.cumprod(1 - np.bincount(at, 1 - E) / left)]
    return km[np.searchsorted(days, day, side="left")]


def hist_yes_no():
    """The exact HistGradientBoostingClassifier of AlekseiProvorov's recipe."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_iter=125, max_leaf_nodes=5,
                                          learning_rate=.045, l2_regularization=6)


class LinePairs:
    """Ridge logistic loss over comparable pairs, the smooth stand-in for
    Harrell's C (caoyupeng's balanced pair model). balance weights a pair by
    1/sqrt(size_i * size_j) so pairs involving frequent patients count less.
    l2 = 0.30 is the published setting for the balanced variant."""

    def __init__(self, l2=0.30, balance=True):
        self.l2, self.balance = float(l2), bool(balance)

    def fit(self, X, T, E):
        Z = np.asarray(X, dtype=float)
        i, j = pair_engine(T, E)
        n = len(T)
        size = np.bincount(np.r_[i, j], minlength=n)
        w = 1 / np.sqrt(size[i] * size[j]) if self.balance else np.ones(len(i))
        w = w / w.sum()

        def loss(beta):
            s = Z @ beta
            d = s[j] - s[i]
            g = w * expit(d)
            value = w @ np.logaddexp(0, d) + .5 * self.l2 * beta @ beta
            grad = Z.T @ (np.bincount(j, g, n) - np.bincount(i, g, n)) + self.l2 * beta
            return value, grad

        self.beta = minimize(loss, np.zeros(Z.shape[1]), jac=True,
                             method="L-BFGS-B").x
        return self

    def predict(self, X):
        return np.asarray(X, dtype=float) @ self.beta


class ByDay:
    """"Has the disease progressed before day h?" for several h, averaged.
    Patients censored before h are excluded; the remaining ones carry inverse
    probability-of-continuation weights clipped at 0.2 (prvsiyan/caoyupeng)."""

    def __init__(self, days, make=hist_yes_no):
        self.days, self.make = tuple(days), make

    def fit(self, X, T, E):
        X = np.asarray(X, dtype=float)
        T = np.asarray(T, dtype=float)
        E = np.asarray(E, dtype=float)
        self.models = []
        for h in self.days:
            early = (E == 1) & (T < h)
            known = early | (T >= h)
            w = 1 / still_watched(T, E, np.minimum(T[known], h)).clip(min=.2)
            self.models.append(self.make().fit(X[known], early[known].astype(int),
                                               sample_weight=w))
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        return np.mean([m.predict_proba(X)[:, 1] for m in self.models], axis=0)


def martingale_target(T, E):
    """Events minus expected events at each patient's time (Nelson-Aalen).
    Large values mean progression earlier than expected."""
    T = np.asarray(T, dtype=float)
    E = np.asarray(E, dtype=float)
    _, at, size = np.unique(T, return_inverse=True, return_counts=True)
    still = len(E) - np.cumsum(size) + size
    return E - np.cumsum(np.bincount(at, E) / still)[at]


class ETMart:
    """Extra trees on the martingale residual (starter-kit recipe): 500 trees,
    min_samples_leaf 20, max_features 0.3."""

    def __init__(self, seed=0, n=500, leaf=20, mf=0.3, n_jobs=4):
        self.kw = dict(n_estimators=n, min_samples_leaf=leaf, max_features=mf,
                       random_state=seed, n_jobs=n_jobs)

    def fit(self, X, T, E):
        from sklearn.ensemble import ExtraTreesRegressor
        self.m = ExtraTreesRegressor(**self.kw).fit(np.asarray(X, dtype=float),
                                                    martingale_target(T, E))
        return self

    def predict(self, X):
        return self.m.predict(np.asarray(X, dtype=float))


class SurvivalPFNRanker:
    """SurvivalPFN v0.1 (Apache 2.0): an in-context prior-data fitted network
    for right-censored survival data. Fit consumes the context rows in a single
    forward pass (no fine-tuning); prediction ranks by the event-time median and
    RMST, following prvsiyan's re-implementation of AlekseiProvorov's Day-100
    recipe. Times are measured from the Day-99 landmark (T - 99)."""

    def __init__(self, model_path="shi-ang/SurvivalPFN", device="cpu"):
        self.model_path, self.device = model_path, device

    def fit(self, X, T, E):
        from survivalpfn import SurvivalEstimator
        self.est = SurvivalEstimator(device=self.device, model_path=self.model_path)
        self.est.fit(X=np.asarray(X, dtype=np.float32),
                     T=np.asarray(T, dtype=np.float32) - 99.0,
                     delta=np.asarray(E, dtype=np.float32))
        return self

    def predict(self, X):
        curve = self.est.predict_event_distribution(np.asarray(X, dtype=np.float32))
        med = curve.median().detach().cpu().numpy()
        rmst = curve.rmst().detach().cpu().numpy()

        def rank01(v):
            return pd.Series(v).rank(method="average", pct=True).to_numpy()

        return 0.5 * rank01(-med) + 0.5 * rank01(-rmst)
