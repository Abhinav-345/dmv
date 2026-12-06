"""Topic 45. Analyse a synthetic workforce roster and a one-wave staff survey."""
import json

import numpy as np
import pandas as pd
from scipy import stats

from src.course_methods import SEED, csv, cube, folders, model_lab, output_log, reconcile
from src.figures import COLORS, TEAL, distributions, export, panels

SHIFTS = ["Day", "Rotating", "Night"]
ZONES = ["Central", "East", "West"]


def generate(raw):
    rng = np.random.default_rng(SEED)
    records, registry = [], []
    for i in range(36):
        unit, zone, shift = f"U{i+1:02}", ZONES[i//12], SHIFTS[(i//4) % 3]
        access = ["Limited", "Standard", "Extended"][(i+i//12) % 3]
        registry.append({"unit": {"key": unit, "zone": zone},
                         "welfare": {"access": access, "rota": shift}})
        unit_effect = rng.normal(0, 3)
        for j in range(20):
            hours = np.clip(rng.normal(43+3*SHIFTS.index(shift), 5), 30, 69)
            sleep = np.clip(rng.normal(7.4-.36*SHIFTS.index(shift)-.033*(hours-43), .65), 4, 9)
            support = rng.random() < {"Limited": .25, "Standard": .45, "Extended": .70}[access]
            coping = rng.choice(["Peer contact", "Exercise", "Quiet time"], p=[.42, .30, .28])
            balance = np.clip(rng.normal(72-1.05*(hours-40)-3*SHIFTS.index(shift), 9), 0, 100)
            stress = np.clip(42 + 1.1*(hours-43) - 3*(sleep-7) + .15*(60-balance)
                             + unit_effect - 3*support + rng.normal(0, 7), 0, 100)
            physical = np.clip(73-2.7*(7-sleep)-.26*(stress-42)+rng.normal(0, 8), 0, 100)
            quality = np.clip(.50*balance+.38*physical+.12*(100-stress)
                              +rng.normal(0, 6), 0, 100)
            performance = np.clip(76-.35*(stress-42)+.16*(balance-60)+rng.normal(0, 7), 0, 100)
            records.append([f"P{i*20+j+1:04}", unit, zone, hours, hours*60, sleep, balance,
                            coping, int(support), stress, physical, quality, performance])
    df = pd.DataFrame(records, columns=["person_id", "unit_id", "reported_zone", "hours",
                      "minutes_copy", "sleep", "balance", "coping", "support_used", "stress",
                      "physical", "quality", "performance"])
    for col in ["hours", "sleep", "balance"]:
        df.loc[rng.choice(df.index, 29, replace=False), col] = np.nan
    df.loc[rng.choice(df.index, 6, replace=False), "hours"] = 190
    df.loc[rng.choice(df.index, 13, replace=False), "unit_id"] = df.unit_id.str.lower()+" "
    df.loc[rng.choice(df.index, 12, replace=False), "reported_zone"] = "Unverified"
    csv(pd.concat([df, df.iloc[:5]]), raw / "staff_survey.csv")
    (raw / "unit_roster.json").write_text(json.dumps(registry, indent=2), encoding="utf-8")


def main():
    raw, out = folders("wellbeing")
    generate(raw)
    register = pd.json_normalize(json.loads((raw / "unit_roster.json").read_text()))
    register = register.rename(columns={"unit.key": "unit_id", "unit.zone": "zone",
                               "welfare.access": "access", "welfare.rota": "shift"})
    df, audit = reconcile(pd.read_csv(raw / "staff_survey.csv"), register, "unit_id",
                          ["person_id"], {"hours": (0, 168), "sleep": (0, 24),
                                         "balance": (0, 100)})
    df["staff_count"] = 1
    csv(df, out / "reconciled.csv")
    scores = ["hours", "sleep", "balance", "stress", "physical", "quality", "performance"]
    groups = df.groupby("shift")[scores].mean().loc[SHIFTS]
    csv(groups.reset_index(), out / "shift_profiles.csv")
    access = df.groupby("access").agg(staff=("person_id", "size"), users=("support_used", "sum"),
                                      stress=("stress", "mean"))
    access["uptake"] = access.users/access.staff
    csv(access.reset_index(), out / "support_access.csv")
    coping = df.groupby("coping").agg(staff=("person_id", "size"), stress=("stress", "mean"))
    csv(coping.reset_index(), out / "coping.csv")
    units = df.groupby(["unit_id", "shift"], as_index=False)[scores].mean()
    arrays = [units.loc[units["shift"] == g, "stress"].to_numpy() for g in SHIFTS]
    f, p = stats.f_oneway(*arrays)
    rng = np.random.default_rng(SEED)
    draws = [rng.choice(v, (3000, len(v)), replace=True).mean(axis=1) for v in arrays]
    interval = np.quantile(draws[2]-draws[0], [.025, .975])
    corr = stats.pearsonr(units.hours, units.stress)
    model = model_lab(df, ["hours", "sleep", "balance", "support_used"], "stress",
                      "unit_id", "shift", "minutes_copy", "coping", out)
    cube(df, ["zone", "shift", "access"], ("Night", ["Limited", "Standard"]),
         "stress", "staff_count", 1, out)
    distributions(df, "stress", "shift", SHIFTS, "Self-rated stress (0-100)", out)
    fig, axes = panels()
    averages, workload, support, functioning = axes.flat
    for i, label in enumerate(SHIFTS):
        g = units[units["shift"] == label]
        offsets = np.linspace(-.12, .12, len(g))
        averages.scatter(i+offsets, g.stress, color=COLORS[i], s=18)
        averages.hlines(g.stress.mean(), i-.25, i+.25, color="black")
        workload.scatter(g.hours, g.stress, color=COLORS[i], label=label, s=20)
    averages.set_xticks(range(3), SHIFTS)
    averages.set(title="A   Mean stress in each unit", ylabel="Unit mean (0-100)")
    workload.set(title="B   Hours and stress across units", xlabel="Mean weekly hours",
                 ylabel="Mean stress (0-100)")
    workload.legend(frameon=False, fontsize=7)
    a = access.loc[["Limited", "Standard", "Extended"]]
    support.bar(a.index, 100*a.uptake, color=TEAL)
    support.set(title="C   Support use by access level", ylabel="Staff who used support (%)",
                ylim=(0, 100))
    for i, col in enumerate(["balance", "physical", "quality", "performance"]):
        functioning.plot(SHIFTS, groups[col], color=COLORS[i], marker="o", label=col.title())
    functioning.set(title="D   Work and well-being by shift", ylabel="Mean score (0-100)")
    functioning.legend(frameon=False, fontsize=7, ncol=2)
    export(fig, out / "dashboard.png")
    metrics = dict(staff=len(df), units=len(units), unit_size=20,
                   night_minus_day=float(arrays[2].mean()-arrays[0].mean()),
                   ci=interval.tolist(), anova_f=float(f), anova_p=float(p),
                   corr=float(corr.statistic), corr_p=float(corr.pvalue),
                   top_coping=str(coping.staff.idxmax()), top_coping_n=int(coping.staff.max()),
                   model=model)
    output_log(audit, metrics, out)


if __name__ == "__main__":
    main()
