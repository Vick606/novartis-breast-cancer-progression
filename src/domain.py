"""Domain feature extensions for Phase 16.

Adapted from the public Apache 2.0 recipes documented in
docs/community_evidence.md (caoyupeng's faded recency and liver products,
prvsiyan's patient/prior/composite blocks, Roman M's trio ingredients).
Everything here is additive to the verified 28-predictor compact panel: the
input is our own extended feature frame plus the raw prior-treatment tables.

Documented adaptations and semantics:

* PTMEDNAM 1-4 are long, endocrine-like regimens; 5-6 are short,
  chemotherapy-like (the source recipes' decoding of the masked class codes).
* Prior-therapy times are stored as positive "days ago" (-1 * study day).
* HISTGRAD 99 (Unknown) is treated as missing for derived grades.
* STAGEINITDAY is negative; p_dx_days = -STAGEINITDAY is time since staging.
* Visit-count columns are never given to a model; they only feed the stress test.
* Where the sources average repeated visit values, our median summaries are
  used instead (our pipeline computes medians, not means).
* THERAPY5 is excluded: it is a study-specific alias column, all zero in the
  registry training cohort.
* Count columns are zero for patients without records; value columns (last
  start/end, best response, ...) stay missing, as in the source prior_block.
"""

import numpy as np
import pandas as pd
import polars as pl

YEAR = 365.25
ID = "USUBJID"

QOL_COMPOSITES = ["q_function", "q_symptoms", "q_reserve0"]

VITAL_COMPOSITES = ["v_pulse_pressure", "v_shock", "v_heart_rate", "v_wpct_last"]

# Domain columns whose derivation touches the prior-treatment tables. Together
# with the original PRIOR summaries these are masked in the sensitivity arm.
DOMAIN_PRIOR_EXPLICIT = [
    "p_rc_start_365", "p_rc_end_365", "p_rc_start_1095", "p_rc_end_1095",
    "p_rc_rad", "p_rc_sur", "p_rc_max", "p_rc_dx_365", "p_rc_dx_1095",
    "p_endo_res", "p_fulv_pre", "p_fulv_line2", "p_lv_recency",
    "n_prior_any", "p_hist_days",
]

# Every prior-summary column, so an empty table still yields the schema.
COUNT_COLUMNS = [
    *[f"m_cls{k}" for k in range(1, 7)],
    *[f"m_set{k}" for k in (1, 2, 3)],
    "m_reas_prog", "m_resp_pd", "m_ongoing", "m_recent_met",
    "m_et_n", "m_ch_n", "m_adv_et", "m_adv_ch", "m_et_years",
    *[f"r_loc{k}" for k in range(1, 7)],
    *[f"r_set{k}" for k in (1, 2, 3)],
    "s_resid", "s_resid_unk",
]
VALUE_COLUMNS = [
    "m_nclass", "m_resp_best", "m_last_end", "m_last_start", "m_first_start",
    "m_et_last_end", "m_adj_et_gap", "r_last_end", "r_first_start",
    "s_last", "s_first",
]


def usable_columns(frame, least=10):
    """Columns in which at least `least` patients differ from the most common
    value (blank counts as zero), and which are not constant (prvsiyan)."""
    keep = []
    for c in frame.columns:
        col = frame[c]
        if col.nunique() > 1 and len(frame) - col.fillna(0).value_counts().iloc[0] >= least:
            keep.append(c)
    return keep


def _recency(days, tau):
    """1 / (1 + days / tau), clipped at zero days, zero when there was none."""
    return (1 / (1 + days.clip(lower=0) / tau)).fillna(0)


def _yes(condition):
    """Boolean series to float; missing conditions count as No."""
    return condition.fillna(False).astype(float)


def _prior_summaries(tables, index):
    """Counts, bests and days-ago values from the three prior-treatment
    tables, following the source prior_block and composite definitions.
    Group-bys run in Polars and cross to pandas via to_dict, so the module
    never requires pyarrow."""
    out = {c: pd.Series(np.nan, index=index) for c in VALUE_COLUMNS}
    out.update({c: pd.Series(0.0, index=index) for c in COUNT_COLUMNS})

    def to_frame(frame):
        return pd.DataFrame(frame.to_dict(as_series=False)).set_index(ID)

    def take(name, series, fill=None):
        s = pd.Series(series).reindex(index)
        out[name] = s if fill is None else s.fillna(fill)

    med = tables["PriorMED"]
    if med.height:
        M = to_frame(med.group_by(ID).agg([
            pl.col("PTMEDNAM").n_unique().alias("m_nclass"),
            *[(pl.col("PTMEDNAM") == k).sum().alias(f"m_cls{k}") for k in range(1, 7)],
            *[(pl.col("PTMEDSET") == k).sum().alias(f"m_set{k}") for k in (1, 2, 3)],
            (pl.col("PTMEDREAS") == 1).sum().alias("m_reas_prog"),
            (pl.col("PTMEDBRESP") == 4).sum().alias("m_resp_pd"),
            pl.col("PTMEDBRESP").min().alias("m_resp_best"),
            pl.col("PTMEDENDDAY").max().alias("_last_end"),
            pl.col("PTMEDSTARTDAY").min().alias("_first_start"),
            pl.col("PTMEDSTARTDAY").max().alias("_last_start"),
            (pl.col("PTMEDENDDAY").is_null() | (pl.col("PTMEDENDDAY") > 0)).sum().alias("m_ongoing"),
            ((pl.col("PTMEDSET") == 3) & (pl.col("PTMEDSTARTDAY") > -730)).sum().alias("m_recent_met"),
        ]))
        take("m_nclass", M["m_nclass"])
        for k in range(1, 7):
            take(f"m_cls{k}", M[f"m_cls{k}"], 0)
        for k in (1, 2, 3):
            take(f"m_set{k}", M[f"m_set{k}"], 0)
        take("m_reas_prog", M["m_reas_prog"], 0)
        take("m_resp_pd", M["m_resp_pd"], 0)
        take("m_resp_best", M["m_resp_best"])
        take("m_last_end", -M["_last_end"])
        take("m_first_start", -M["_first_start"])
        take("m_last_start", -M["_last_start"])
        take("m_ongoing", M["m_ongoing"], 0)
        take("m_recent_met", M["m_recent_met"], 0)

        endo = med.filter(pl.col("PTMEDNAM").is_between(1.0, 4.0))
        chemo = med.filter(pl.col("PTMEDNAM").is_between(5.0, 6.0))
        size = lambda f: to_frame(f.group_by(ID).agg(pl.len().alias("n")))["n"]
        take("m_et_n", size(endo), 0)
        take("m_ch_n", size(chemo), 0)
        take("m_adv_et", size(endo.filter(pl.col("PTMEDSET") == 3)), 0)
        take("m_adv_ch", size(chemo.filter(pl.col("PTMEDSET") == 3)), 0)
        take("m_et_last_end",
             -to_frame(endo.group_by(ID).agg(pl.col("PTMEDENDDAY").max().alias("v")))["v"])
        adjuvant = endo.filter(pl.col("PTMEDSET").is_in([1.0, 2.0]))
        take("m_adj_et_gap",
             -to_frame(adjuvant.group_by(ID).agg(
                 pl.col("PTMEDENDDAY").fill_null(1.0).max().alias("v")))["v"])
        years = endo.with_columns(
            ((pl.col("PTMEDENDDAY").fill_null(0.0) - pl.col("PTMEDSTARTDAY")) / YEAR).alias("_y"))
        take("m_et_years",
             to_frame(years.group_by(ID).agg(pl.col("_y").sum().alias("v")))["v"], 0)

    rad = tables["PriorRAD"]
    if rad.height:
        R = to_frame(rad.group_by(ID).agg([
            pl.col("RADIOENDDAY").max().alias("_last_end"),
            pl.col("RADIOSTARTDAY").min().alias("_first_start"),
            *[(pl.col("RADIOLOC") == k).sum().alias(f"r_loc{k}") for k in range(1, 7)],
            *[(pl.col("RADIOSET") == k).sum().alias(f"r_set{k}") for k in (1, 2, 3)],
        ]))
        take("r_last_end", -R["_last_end"])
        take("r_first_start", -R["_first_start"])
        for k in range(1, 7):
            take(f"r_loc{k}", R[f"r_loc{k}"], 0)
        for k in (1, 2, 3):
            take(f"r_set{k}", R[f"r_set{k}"], 0)

    sur = tables["PriorSUR"]
    if sur.height:
        S = to_frame(sur.group_by(ID).agg([
            pl.col("SURGERYDAY").max().alias("_last"),
            pl.col("SURGERYDAY").min().alias("_first"),
            (pl.col("SURGERYRESIDIS") == 1).sum().alias("s_resid"),
            (pl.col("SURGERYRESIDIS") == 99).sum().alias("s_resid_unk"),
        ]))
        take("s_last", -S["_last"])
        take("s_first", -S["_first"])
        take("s_resid", S["s_resid"], 0)
        take("s_resid_unk", S["s_resid_unk"], 0)

    return pd.DataFrame(out, index=index)


def build_domain_features(features, tables):
    """Domain extensions for one patient-indexed feature frame. Returns a
    DataFrame aligned to `features.index`; QoL composites are included and
    listed in QOL_COMPOSITES so notebooks can form panels with and without
    them."""
    F = features
    Z = pd.DataFrame(index=F.index)

    # --- patient-table derivations -------------------------------------
    dx_days = -F["STAGEINITDAY"]
    Z["p_dx_days"] = dx_days
    Z["p_logdx"] = np.log1p(dx_days.clip(lower=0)).where(dx_days.notna())
    denovo = (F["STAGEINIT"] == 8).where(F["STAGEINIT"].notna()).astype(float)
    Z["p_denovo"] = denovo
    recurrent = _yes(F["STAGEINIT"].notna() & (F["STAGEINIT"] != 8))
    Z["p_recurrent"] = recurrent
    sites = [f"METALOC{k}" for k in range(1, 7)]
    Z["p_nmeta"] = F[sites].sum(axis=1, min_count=1)
    Z["p_visceral_n"] = F[[sites[0], sites[2], sites[3], sites[4]]].fillna(0).sum(axis=1)
    soft = F[[sites[0], sites[2], sites[3], sites[4], sites[5]]].fillna(0).sum(axis=1)
    Z["p_soft_n"] = soft
    liver = (F[sites[3]] == 1).astype(float)
    Z["p_bone_only"] = _yes((F[sites[1]] == 1) & (soft == 0))
    Z["p_young"] = _yes(F["AGEGROUP"] <= 2)
    grade = F["HISTGRAD"].where(F["HISTGRAD"] != 99)
    Z["p_high"] = (grade >= 3).where(grade.notna()).astype(float)
    Z["p_prneg"] = (F["RECSTATUS2"] == 0).where(F["RECSTATUS2"].notna()).astype(float)
    Z["p_ecog"] = F["ECOG_ECOG_last"].fillna(.5)
    Z["p_ae_rib1"] = _yes(F["AEACNRIB"] == 1)
    Z["p_ae_rib2"] = _yes(F["AEACNRIB"] == 2)
    for k in range(1, 5):
        Z[f"p_ther{k}"] = F[f"THERAPY{k}"]
    Z["p_recent_dx"] = _yes(dx_days < 180)
    Z["p_dfi_y"] = (dx_days / YEAR).where(~(denovo == 1), 0)
    Z["p_late_relapse"] = _yes(recurrent.eq(1) & (dx_days > 5 * YEAR))
    Z["e_ge1"] = (F["ECOG_ECOG_max"] >= 1).where(F["ECOG_ECOG_max"].notna()).astype(float)

    # --- prior-treatment summaries and derived composites ---------------
    P = _prior_summaries(tables, F.index)
    for c in P.columns:
        Z[c] = P[c]
    Z["m_et_resist"] = _yes(Z["m_et_last_end"] < 365)
    Z["m_relapse12_adj"] = _yes(Z["m_adj_et_gap"] < 365)
    Z["m_line2"] = _yes((Z["m_relapse12_adj"] == 1) | (Z["m_adv_et"] > 0))

    # --- faded recency ---------------------------------------------------
    for tau in (365, 1095):
        Z[f"p_rc_start_{tau}"] = _recency(Z["m_last_start"], tau)
        Z[f"p_rc_end_{tau}"] = _recency(Z["m_last_end"], tau)
    Z["p_rc_rad"] = _recency(Z["r_last_end"], 730)
    Z["p_rc_sur"] = _recency(Z["s_last"], 730)
    Z["p_rc_max"] = Z[["p_rc_start_365", "p_rc_end_365", "p_rc_rad", "p_rc_sur"]].max(axis=1)
    met_dx = dx_days.where(recurrent == 1)
    Z["p_rc_dx_365"] = _recency(met_dx, 365)
    Z["p_rc_dx_1095"] = _recency(met_dx, 1095)

    Z["p_endo_res"] = _yes((Z["m_reas_prog"] > 0) |
                           ((F["PriorMED_n_records"] > 0) & (Z["m_last_end"] <= 365)))
    Z["p_early_relapse"] = _yes(recurrent.eq(1) & (dx_days < 1825))
    Z["n_prior_any"] = (F["PriorMED_n_records"].fillna(0) + F["PriorRAD_n_records"].fillna(0)
                        + F["PriorSUR_n_records"].fillna(0))
    Z["p_hist_days"] = Z[["p_dx_days", "m_first_start", "r_first_start", "s_first"]].max(axis=1)

    # --- liver products --------------------------------------------------
    Z["p_lv_recurrent"] = liver * Z["p_recurrent"]
    Z["p_lv_ecog"] = liver * (Z["p_ecog"] + .5)
    Z["p_lv_grade"] = liver * Z["p_high"].fillna(2)
    Z["p_lv_prneg"] = liver * Z["p_prneg"].fillna(0)
    Z["p_lv_young"] = liver * Z["p_young"]
    Z["p_lv_recency"] = liver * Z["p_rc_start_365"]
    Z["p_lv_multi"] = liver * _yes(Z["p_nmeta"] >= 2)

    # --- biology composites ----------------------------------------------
    Z["p_high_prneg"] = Z["p_high"].fillna(0) * Z["p_prneg"].fillna(0)
    Z["p_young_pre"] = Z["p_young"] * _yes(F["MENOSTAT"] == 1)
    Z["p_fulv_pre"] = Z["p_ther1"] * _yes(F["PriorMED_n_records"] > 0)
    Z["p_fulv_line2"] = Z["p_ther1"] * Z["m_line2"]

    # --- visit-table composites (medians substitute for the sources' means) -
    Z["v_pulse_pressure"] = F["VS_SYSBP_median"] - F["VS_DIABP_median"]
    Z["v_shock"] = F["VS_HRTRATE_median"] / F["VS_SYSBP_median"]
    Z["v_heart_rate"] = F["VS_HRTRATE_median"]
    Z["v_wpct_last"] = 100 * (F["VS_WEIGHT_last"] - F["VS_WEIGHT_first"]) / F["VS_WEIGHT_first"]

    # --- QoL composites (the ablation arm) --------------------------------
    fun = [F["QS1_SCORE1_median"], F["QS1_SCORE2_median"], F["QS2_SCORE5_median"]]
    sym = [F["QS1_SCORE3_median"], F["QS2_SCORE4_median"]]
    fun_first = [F["QS1_SCORE1_first"], F["QS1_SCORE2_first"], F["QS2_SCORE5_first"]]
    sym_first = [F["QS1_SCORE3_first"], F["QS2_SCORE4_first"]]
    Z["q_function"] = pd.concat(fun, axis=1).mean(axis=1)
    Z["q_symptoms"] = pd.concat(sym, axis=1).mean(axis=1)
    Z["q_reserve0"] = pd.concat(fun_first, axis=1).mean(axis=1) - pd.concat(sym_first, axis=1).mean(axis=1)

    return Z.astype(float)


def domain_prior_columns(domain_columns):
    """Prior-derived domain columns to mask in the sensitivity arm."""
    prefixes = ("m_", "r_", "s_")
    return sorted(c for c in domain_columns
                  if c.startswith(prefixes) or c in DOMAIN_PRIOR_EXPLICIT)
