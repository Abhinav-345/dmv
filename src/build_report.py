"""Build the printable assignment from the saved analyses. All paths are project-relative."""
import json
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Image, Paragraph, Preformatted, Table, TableStyle

from course_methods import ROOT

W, H = A4
LEFT, RIGHT = 52, W-52
WIDTH = RIGHT-LEFT
INK, SECONDARY, RULE = "#202020", "#424242", "#c8c8c8"
STUDENT = "Tejas Singh Bhati"
PDF = ROOT / "DMV_Assignment_Tejas_Singh_Bhati.pdf"


def fonts():
    directory = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    for name, file in [("Sans", "DejaVuSans"), ("Bold", "DejaVuSans-Bold"),
                       ("Serif", "DejaVuSerif"), ("SerifBold", "DejaVuSerif-Bold"),
                       ("Mono", "DejaVuSansMono")]:
        pdfmetrics.registerFont(TTFont(name, str(directory / (file+".ttf"))))


def results(study):
    return json.loads((ROOT/"outputs"/study/"results.json").read_text(encoding="utf-8"))


def table_data(study, name):
    return pd.read_csv(ROOT/"outputs"/study/(name+".csv"))


def num(value, digits=2):
    return f"{value:,.{digits}f}"


def prob(value):
    return f"{value:.3g}"


class Report:
    """Measure each page before drawing it in a balanced, centered A4 column."""

    def __init__(self):
        self.pages = []
        self.blocks = []

    def page(self, title, *, first=False, show_title=True):
        self.blocks = []
        page = (title, self.blocks)
        if first:
            self.pages.insert(0, page)
        else:
            self.pages.append(page)
        if show_title:
            self.paragraph(title, "SerifBold", 17, 22, 14, align=TA_CENTER)

    def paragraph(self, text, font, size, leading, gap, *, align=TA_LEFT, color=INK):
        style = ParagraphStyle("text", fontName=font, fontSize=size, leading=leading,
                               textColor=HexColor(color), alignment=align)
        self.blocks.append((Paragraph(escape(text), style), gap))

    def para(self, text, size=10.6):
        self.paragraph(text, "Sans", size, size*1.40, 7)

    def caption(self, text):
        self.paragraph(text, "Sans", 9.2, 13, 10, color=SECONDARY)

    def heading(self, text):
        self.paragraph(text, "Bold", 10.8, 15.5, 5)

    def table(self, headers, rows, widths, *, destinations=()):
        if abs(sum(widths)-WIDTH) > 1:
            raise ValueError("Table width does not match the text column")
        cells = []
        for i, row in enumerate([headers, *rows]):
            line = []
            for j, value in enumerate(row):
                align = TA_RIGHT if destinations and j == len(row)-1 else TA_LEFT
                style = ParagraphStyle("cell", fontName="Bold" if i == 0 else "Sans",
                                       fontSize=9.2, leading=13, textColor=HexColor(INK),
                                       alignment=align)
                value = escape(str(value))
                if i and destinations:
                    value = f'<link href="#page-{destinations[i-1]}">{value}</link>'
                line.append(Paragraph(value, style))
            cells.append(line)
        table = Table(cells, colWidths=widths, hAlign="CENTER")
        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("LINEBELOW", (0, 0), (-1, 0), .75, HexColor(INK)),
            ("LINEBELOW", (0, 1), (-1, -1), .3, HexColor(RULE)),
        ]))
        self.blocks.append((table, 10))

    def figure(self, study, image):
        path = ROOT/"outputs"/study/(image+".png")
        self.blocks.append((Image(str(path), width=WIDTH, height=WIDTH*.67), 12))

    def code(self, lines, size=8.1, leading=11.1):
        style = ParagraphStyle("code", fontName="Mono", fontSize=size, leading=leading,
                               textColor=HexColor(INK))
        self.blocks.append((Preformatted("\n".join(lines), style), 12))

    def cover(self, c):
        def label(text, x, y, font, size, align="center"):
            c.setFillColor(HexColor(INK))
            c.setFont(font, size)
            draw = {"center": c.drawCentredString, "left": c.drawString, "right": c.drawRightString}
            draw[align](x, y, text)

        center = W/2
        c.drawImage(str(ROOT/"assets"/"iiit_sonepat.png"), center-45, H-189,
                    width=90, height=103.5, mask="auto")
        label("Indian Institute of Information Technology Sonepat", center, H-218,
              "SerifBold", 14.4)
        label("Department of Information Technology", center, H-240, "Serif", 12)
        label("Data Mining and Visualization", center, H-334, "SerifBold", 22)
        label("Practical Assignments", center, H-365, "Serif", 16)
        label("Academic Session 2026–27", center, H-390, "Serif", 11)
        author_x, faculty_x = LEFT+12, RIGHT-12
        label("Submitted By", author_x, H-476, "SerifBold", 12, "left")
        label("Submitted To", faculty_x, H-476, "SerifBold", 12, "right")
        for i, text in enumerate([STUDENT, "Roll No. 12413036", "DSA 2024–28"]):
            label(text, author_x, H-501-i*18, "Serif", 11.7, "left")
        for i, text in enumerate(["Dr. Mukesh Mann", "Faculty Incharge and Head",
                                  "Department of Information Technology"]):
            label(text, faculty_x, H-501-i*18, "Serif", 11.7, "right")

    def write(self):
        c = Canvas(str(PDF), pagesize=A4, pageCompression=1)
        c.setTitle("Data Mining and Visualization | Practical Assignments")
        c.setAuthor(STUDENT)
        c.setSubject("Section 13 | Topics 43 and 45 | IIIT Sonepat")
        c.bookmarkPage("page-1")
        c.addOutlineEntry("Cover", "page-1")
        self.cover(c)
        c.showPage()
        for number, (title, blocks) in enumerate(self.pages, 2):
            key = f"page-{number}"
            c.bookmarkPage(key)
            c.addOutlineEntry(title, key)
            sizes = [item.wrapOn(c, WIDTH, H) for item, _ in blocks]
            total = sum(h+gap for (_, h), (_, gap) in zip(sizes, blocks)) - blocks[-1][1]
            if total > H-84:
                raise ValueError(f"Page {number} exceeds the print area ({total:.0f} pt)")
            # Give the top slightly less whitespace than the bottom for optical balance.
            top = max(42, min(146, (H-total)/2-10))
            y = H-top
            for (item, gap), (width, height) in zip(blocks, sizes):
                y -= height
                item.drawOn(c, (W-width)/2, y)
                y -= gap
            c.setFont("Serif", 9)
            c.setFillColor(HexColor(SECONDARY))
            c.drawCentredString(W/2, 28, str(number))
            c.showPage()
        c.save()


ROAD_TITLE = "Topic 43. Pedestrian safety at urban intersections"
STAFF_TITLE = "Topic 45. Occupational health and well-being of uniformed personnel"


def overview(r, road, staff):
    # The contents page goes between the cover and the assembled study pages.
    numbers = {title: n for n, (title, _) in enumerate(r.pages, 3)}
    sections = [ROAD_TITLE, "ITMS dashboard", "Crash-rate distributions and data quality",
                "Traffic data reduction and model validation", STAFF_TITLE,
                "Staff well-being dashboard", "Stress distributions and data quality",
                "Survey data reduction and model validation", "Appendix A. Console output",
                "Appendix B. Python source code"]
    r.page("Contents", first=True)
    destinations = [numbers[s] for s in sections]
    r.table(["Section", "Page"], list(zip(sections, destinations)), [WIDTH-48, 48],
            destinations=destinations)
    r.heading("Study summary")
    r.para("Both studies use synthetic data generated with roll number 12413036, as permitted "
           "by Section 13 of the laboratory manual. All intersections, units and survey responses "
           "are simulated.")
    r.para(f"Across 72 intersections, the crash rate fell by {abs(road['contrast']):.2f} more "
           "crashes per 100,000 pedestrian crossings at rollout sites than at comparison sites. "
           f"Among 720 personnel in 36 units, mean stress was {staff['night_minus_day']:.1f} "
           "points higher in night units than in day units.")
    r.para("Each primary comparison uses one summary per site or unit. The predictive models "
           "are evaluated on held-out groups. Intervals and tests describe the simulated populations.")
    project_files(r)


def road_study(r, m):
    r.page(ROAD_TITLE)
    r.para("The manual asks how intelligent traffic management systems (ITMS) affect pedestrian "
           "crashes, fatalities and serious injuries, where risk remains high, and what prevents "
           "equipment deployment from translating into reliable operation.")
    r.heading("Study design")
    r.para("The simulated city contains 72 intersections in three zones. Each zone contributes six "
           "sites to each of four plans. The plans are red-light cameras, speed cameras, alcohol "
           "detection and continued comparison. The study covers the entire generated population "
           "from January 2024 to December 2025. All three interventions start in January 2025. "
           "Balanced coverage by zone is the simulated allocation rule.")
    r.para("The CSV contains monthly crossing estimates and crash counts. Nested JSON stores site "
           "identity, zone, intervention and start month. Site risk, crossing volume and season vary. "
           "The generator gives every site a common second-year decline. It gives active sites a "
           "further reduction that varies with system uptime and enforcement review delay.")
    r.heading("Primary outcome and hypotheses")
    r.para("At each site, sum the year’s pedestrian crashes, divide by total pedestrian crossings "
           "and multiply by 100,000. Subtract the 2024 rate from the 2025 rate. The primary contrast "
           "is the mean change across the three active arms minus the mean change at comparison "
           "sites. Each site has equal weight in this contrast.")
    r.para("The null hypothesis for one-way ANOVA is equal mean site-level change across all four "
           "arms. A 95% percentile interval uses 3,000 bootstrap draws of whole sites within arm. "
           "The plans have 18 sites each. Severity counts classify crashes by worst injury and are "
           "mutually exclusive. Separate casualty fields allow more than one injured or killed "
           "pedestrian in a single crash.")

    r.heading("Crash and injury rates")
    tab = table_data("road_safety", "arm_period_rates").set_index(["arm", "period"])
    arms = ["Comparison", "Red-light", "Speed", "Alcohol"]
    rows = []
    for arm in arms:
        a, b = tab.loc[(arm, "Before")], tab.loc[(arm, "After")]
        rows.append([arm, f"{a.crashes_rate:.2f} → {b.crashes_rate:.2f}",
                     f"{a.serious_rate:.2f} → {b.serious_rate:.2f}",
                     f"{a.fatal_rate:.2f} → {b.fatal_rate:.2f}"])
    r.para(f"The panel records {m['crashes']:,} simulated pedestrian crashes across "
           f"{m['crossings']:,} crossings. Of those crashes, {m['serious']:,} were classified "
           f"as serious and {m['fatal']:,} as fatal. The table pools crossings within each arm.")
    r.table(["Deployment plan", "All crashes", "Serious crashes", "Fatal crashes"], rows,
            [122, 122, 126, WIDTH-370])
    r.para("Rates per 100,000 pedestrian crossings. Each pair reads from 2024 to 2025. "
           "The comparison arm also improved, making its change important to the interpretation.", 9.5)
    cases = tab.reset_index()
    active = cases[cases.arm != "Comparison"].groupby("period").sum(numeric_only=True)
    comp = tab.loc["Comparison"]
    def pairs(frame, key):
        rate = 100000*frame[key]/frame.crossings
        return f"{rate['Before']:.2f} to {rate['After']:.2f}"
    r.heading("Change relative to comparison sites")
    r.para(f"The site-weighted contrast was {m['contrast']:.2f} crashes per 100,000 crossings "
           f"(95% bootstrap interval {m['ci'][0]:.2f} to {m['ci'][1]:.2f}). "
           f"The omnibus test gave F(3, 68) = {m['anova_f']:.2f}, p = {prob(m['anova_p'])}. "
           "This supports a difference somewhere among the four simulated arms. Individual "
           "pairwise effects would require their own comparisons.")
    r.page("ITMS dashboard")
    r.figure("road_safety", "dashboard")
    r.caption("Figure 1. The dashed line marks the January 2025 rollout. Quarterly and severity rates "
           "pool exposure before division. The location ranking uses the full post-rollout year. "
           "Uptime is defined only for active equipment.")
    r.para(f"At rollout sites, pedestrian deaths per 100,000 crossings changed from "
           f"{pairs(active, 'deaths')} and serious injuries from {pairs(active, 'serious_injuries')}. "
           f"Comparison-site rates changed from {pairs(comp, 'deaths')} for deaths and "
           f"{pairs(comp, 'serious_injuries')} for serious injuries.")
    r.para(f"In {m['low_uptime']} of {m['active_months']} active site-months, equipment was online "
           f"for less than 80% of scheduled time. Review took over four days in {m['long_review']} "
           "site-months. In a field pilot, record outage reasons and time to review beside exposure "
           "and severity. Prioritize sustained high rates, then check whether an equipment or "
           "process change improved uptime and subsequent safety outcomes.")

    hot = table_data("road_safety", "site_changes").head(3)
    r.heading("Sites for follow-up")
    r.table(["Site", "Zone", "Plan", "2024 rate", "2025 rate"], [
            [s.site_id, s.zone, s.arm, num(s.Before), num(s.After)] for s in hot.itertuples()],
            [66, 99, 116, 106, WIDTH-387])
    r.para("J005 had the highest remaining rate although its rate fell. J057 had both a high "
           "remaining rate and an increase. Review treatment eligibility at the comparison site "
           "and check device coverage and "
           "review delays at the equipped site.")

    r.page("Crash-rate distributions and data quality")
    r.figure("road_safety", "distributions")
    r.caption("Figure 2. Each observation is one intersection’s 2025 rate minus its 2024 rate. "
           "Values below zero indicate fewer crashes per crossing. The cumulative curves show "
           "the fraction of sites at or below each change. The boxes show quartiles and the "
           "violins show smoothed distributions for 18 sites per arm.")
    r.para(f"Across 72 sites, baseline mean speed had a weak association with baseline crash rate "
           f"(Pearson r = {m['corr']:.2f}, p = {prob(m['corr_p'])}). A single site or a single "
           "speed reading gives little basis for ranking risk. In observed data, changing pedestrian "
           "routes, altered reporting and treatment selection would also affect the comparison. "
           "The generator embeds an intervention effect, so the exercise cannot establish "
           "effectiveness in an actual city.")


def staff_study(r, m):
    r.page(STAFF_TITLE)
    r.para("The assignment examines occupational stress, physical and psychological well-being, "
           "work-life balance, coping and institutional support. The study asks whether the typical "
           "stress score differs across units assigned to day, rotating or night shifts.")
    r.heading("Survey design")
    r.para("The generated workforce includes 720 personnel in 36 units. Each unit contributes "
           "20 unique responses. Three zones each contain four units of each shift type. The CSV "
           "contains one survey per person. A nested JSON roster supplies each unit’s zone, "
           "shift and support-access category. The sample is a census of this simulated workforce.")
    r.para("Weekly hours and nightly sleep are measured in hours. Stress, physical well-being, "
           "work-life balance, quality of life and perceived work performance use 0–100 scales. "
           "Higher stress means more strain. Higher values on the other scales mean more favourable "
           "self-ratings. Access describes service availability. Uptake records whether a person "
           "used support. The ratings are illustrative survey measures.")
    r.heading("Statistical analysis")
    r.para("The null hypothesis is that the three shift groups have equal mean unit stress. "
           "One-way ANOVA compares 12 unit means per shift. Working within units accounts for "
           "shared conditions among respondents when constructing the comparison. Night minus day "
           "is the prespecified contrast. Its 95% interval uses 3,000 resamples of whole units "
           "within each shift. Pearson correlation relates unit mean weekly hours to unit mean stress.")
    r.para("The generator links shifts to hours and sleep, then links working conditions and "
           "support use to stress. An additional unit effect creates within-unit similarity. "
           "Physical well-being, quality of life and performance also share upstream causes. "
           "These built-in relationships guide interpretation of all reported associations.")

    r.heading("Shift profiles")
    groups = table_data("wellbeing", "shift_profiles").set_index("shift")
    r.para("The three shift groups each contain 240 personnel. Available responses supply the "
           "means for hours, sleep and work-life balance. Each outcome score is complete.")
    names = {"hours": "Weekly hours", "sleep": "Nightly sleep (hours)", "stress": "Stress",
             "physical": "Physical well-being", "balance": "Work-life balance",
             "quality": "Quality of life", "performance": "Perceived performance"}
    r.table(["Measure", "Day", "Rotating", "Night"], [
        [name]+[num(groups.loc[g, key], 1) for g in ["Day", "Rotating", "Night"]]
        for key, name in names.items()], [212, 92, 92, WIDTH-396])
    r.para(f"Mean unit stress was {m['night_minus_day']:.1f} points higher on nights than days "
           f"(95% bootstrap interval {m['ci'][0]:.1f} to {m['ci'][1]:.1f}). "
           f"The omnibus shift comparison gave F(2, 33) = {m['anova_f']:.2f}, "
           f"p = {prob(m['anova_p'])}. Weekly hours and stress moved together at unit level "
           f"(r = {m['corr']:.2f}, p = {prob(m['corr_p'])}).")
    r.page("Staff well-being dashboard")
    r.figure("wellbeing", "dashboard")
    r.caption("Figure 3. Each dot in panels A and B represents one unit of 20 personnel. Horizontal "
           "bars in panel A mark shift means. Panel C divides support users by all personnel "
           "in each access tier. Panel D compares mean self-ratings on a common scale.")
    r.heading("Support access and coping strategies")
    access = table_data("wellbeing", "support_access").set_index("access")
    r.table(["Access", "Personnel", "Support users", "Uptake"], [
        [a, int(access.loc[a, "staff"]), int(access.loc[a, "users"]),
         f"{100*access.loc[a, 'uptake']:.1f}%"] for a in ["Limited", "Standard", "Extended"]],
        [140, 110, 120, WIDTH-370])
    coping = table_data("wellbeing", "coping").sort_values("staff", ascending=False)
    r.para("Primary coping responses were " + ", ".join(
           f"{v.coping.lower()} ({v.staff})" for v in coping.itertuples()) +
           ". These counts describe preferences. Assessing whether a strategy improves outcomes "
           "would require follow-up observations.")

    r.para("Review roster hours and access to support in units that combine longer hours with "
           "higher mean stress. Offer support appointments compatible with each shift and protected "
           "time to attend. Track reach and uptake separately. Repeat the same survey after one "
           "roster cycle and compare changes across participating and comparison units. Aggregate "
           "reporting by unit keeps the framework focused on working conditions.")

    r.page("Stress distributions and data quality")
    r.figure("wellbeing", "distributions")
    r.caption("Figure 4. The histogram shows all 720 stress scores. The cumulative curves, boxes "
           "and violins separate staff by shift. The curves move to the right for night personnel, "
           "but the overlapping boxes show why shift alone cannot determine an individual’s stress.")
    r.para("The simulated workforce shows an access gap and a shift gradient. A one-wave survey "
           "cannot establish that support use changed stress. People choose whether to use services, "
           "and hours, sleep and stress were measured together. A real follow-up would need "
           "repeated measures and records of availability, scheduling barriers and uptake. "
           "The ratings provide no basis for individual clinical or personnel decisions.")


def techniques(r, study, m):
    road = study == "road_safety"
    primary = "speed (km/h)" if road else "weekly hours"
    model = m["model"]
    prefix = "Traffic" if road else "Survey"
    r.heading("Source reconciliation")
    if road:
        r.para("Start with 1,736 CSV rows. Eight are exact duplicates. Canonical site IDs link "
               "all 1,728 remaining site-months to the JSON register. The register resolves 15 zone "
               "conflicts. There are 65 originally missing speed values and seven implausible "
               "readings above 100 km/h under the simulation’s range rule. Heavy-vehicle share "
               "is missing in 65 rows. Uptime and review delay apply only after deployment.")
    else:
        r.para("Start with 725 survey rows. Five are exact duplicates. The 720 remaining IDs "
               "link to the unit roster, which resolves 12 zone conflicts. Hours, sleep and balance "
               "each have 29 originally missing values. Six further weekly-hour entries exceed "
               "168 hours and are set to missing. All stress outcomes are observed.")
    r.heading("Missing values, noise and redundant measurements")
    r.para(f"In training data, the absolute Z-score rule (>3) flagged {model['zflag']} valid "
           f"{primary} readings. Tukey’s 1.5-IQR fences flagged {model['iqrflag']}. "
           "Plausible extremes were retained. An exported smoothing example replaces observations "
           "with the median of their training quintile. That transformation is diagnostic. "
           "The regression uses the original feature after imputation.")
    association = ("deployment arm versus its derived speed-plan flag" if road
                   else "shift versus primary coping strategy")
    decision = ("The derived flag repeats plan information." if road
                else "The sample gives little evidence of an association between these categories.")
    r.para(f"The chi-square redundancy check for {association} gave "
           f"χ²({model['chi_df']}) = {model['chi']:.2f}, p = {prob(model['chi_p'])}. "
           f"{decision} This exploratory feature audit uses training rows.")

    r.page(prefix+" data reduction and model validation")
    r.heading("Imputation accuracy")
    r.para("The audit masks about 10% of observed training cells and measures reconstruction "
           f"error in original units. The table shows {primary}. Predictive models use median "
           "imputation as a fixed, reproducible baseline. The duplicate measurement was excluded "
           f"from model inputs (training Pearson r = {model['duplicate_r']:.3f}).")
    comp = table_data(study, "imputation_comparison")
    part = comp[comp.variable.eq(model["feature"])]
    r.table(["Training-mask reconstruction", "Masked values", "Mean absolute error"], [
            [v.method, v.masked_cells, num(v.MAE, 3)] for v in part.itertuples()],
            [224, 106, WIDTH-330])
    r.heading("Held-out prediction")
    desc = ("speed, heavy-vehicle share and pedestrian crossings" if road
            else "weekly hours, sleep, balance and support use")
    output = ("crashes per 100,000 crossings" if road else "stress points")
    r.para(f"The regression predicts {output} from {desc}. Whole "
           f"{'sites' if road else 'units'} were allocated as groups, with {model['train_groups']} for training "
           f"({model['train']} rows) and {model['test_groups']} for testing ({model['test']} rows). "
           "The scikit-learn pipeline fits median imputation and median/IQR scaling on training "
           "rows, then fits ordinary least squares. Held-out targets enter only the evaluation.")
    r.table(["Validation measure", "Result"], [
        ["Model mean absolute error", f"{model['mae']:.2f} {output}"],
        ["Training-median baseline error", f"{model['baseline']:.2f} {output}"],
        ["Held-out R²", num(model["r2"], 3)],
        ["Principal components 1 and 2", " + ".join(f"{100*v:.1f}%" for v in model["variance"])
                                          +" of variance"],
        ["Equal-fraction stratified training sample", f"{model['sample']} rows"],
        ["Supervised tree cut points for "+primary, ", ".join(num(v, 1) for v in model["thresholds"])]
    ], [258, WIDTH-258])
    r.para("The traffic model offers little forecasting value on unseen intersections. Its negative "
           "R² places squared error above the held-out-mean benchmark, even though absolute error "
           "is slightly lower than the training-median baseline." if road else
           "The model reduces absolute error against the training-median baseline. It explains "
           "part of the held-out variation generated by this simulation. This evaluates the "
           "workload variables as predictors of the simulated score.")
    r.heading("Data reduction")
    centers = table_data(study, "cluster_centroids")
    r.para(f"Two-component PCA retains {100*sum(model['variance']):.1f}% of training variance. "
           f"Three k-means centroids summarize the training rows. Their {primary} ranges from "
           f"{centers[model['feature']].min():.1f} to {centers[model['feature']].max():.1f}. "
           "The linear model compresses the predictor–outcome relationship into a fitted equation. "
           "The stratified extract retains about one quarter of each training stratum. The tree "
           "learns one-variable intervals by minimizing squared error against the training outcome.")
    r.heading("OLAP analysis")
    roll = table_data(study, "cube_roll_up").set_index("zone").loc["Central", "measure"]
    r.para((f"The Central-zone roll-up gives {roll:.2f} crashes per 100,000 crossings. Drill-down "
            "adds period and arm. Slice selects the after period. Dice selects after-period speed "
            "and red-light sites. Pivot lays out period by zone. Each displayed rate divides "
            "summed crashes by summed crossings before scaling." if road else
            f"The Central-zone roll-up gives mean stress {roll:.2f}. Drill-down adds shift and access. "
            "Slice selects night staff. Dice selects night staff with limited or standard access. "
            "Pivot lays out shifts by zone. Every mean divides total stress by staff count."))


def project_files(r):
    r.heading("Sources")
    r.para("Assignment objectives and submission requirements come from Dr. Mukesh Mann’s "
           "Experiments for Data Analytics and Visualization, Section 13, printed pages 43–52. "
           "Topics 43 and 45 appear on printed page 52. The institute emblem on the cover "
           "comes from the official IIIT Sonepat website (iiitsonepat.ac.in). The data, "
           "calculations and visualizations were generated for this assignment.")
    r.heading("Project files")
    r.table(["Path", "Contents"], [
        ["road_safety.py", "Traffic panel generation, analysis and dashboard"],
        ["wellbeing.py", "Survey generation, analysis and dashboard"],
        ["src/course_methods.py and src/figures.py", "Preprocessing, validation, cubes and figures"],
        ["src/build_report.py", "Builds this PDF from saved outputs"],
        ["data/road_safety and data/wellbeing", "Source CSV and nested JSON for each topic"],
        ["outputs/road_safety and outputs/wellbeing", "Reconciled data, CSV tables, logs and charts"],
        ["data/README.md", "Dictionary, units, keys and missing-value conventions"],
        ["README.md and requirements.txt", "Environment and execution instructions"]],
        [236, WIDTH-236])


def console_output(r):
    r.page("Appendix A. Console output")
    gutter = 16
    column_width = (WIDTH-gutter)/2
    style = ParagraphStyle("log", fontName="Mono", fontSize=8.4, leading=12.5)
    heading = ParagraphStyle("log heading", fontName="Bold", fontSize=11, leading=17)
    max_columns = int(column_width/pdfmetrics.stringWidth("M", "Mono", style.fontSize))
    columns = []
    for title, study in [("Road safety", "road_safety"), ("Staff well-being", "wellbeing")]:
        log = (ROOT/"outputs"/study/"console.txt").read_text(encoding="utf-8")
        lines = []
        for line in log.splitlines():
            lines.extend(textwrap.wrap(line, width=max_columns, subsequent_indent="  ",
                                       break_on_hyphens=False) or [""])
        columns.append([Paragraph(title, heading), Preformatted("\n".join(lines), style)])
    table = Table([[columns[0], "", columns[1]]], colWidths=[column_width, gutter, column_width])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    r.blocks.append((table, 14))
    r.heading("Reproducing this run")
    r.code(["python -m pip install -r requirements.txt", "python road_safety.py",
            "python wellbeing.py", "python src/build_report.py"], size=9, leading=14)
    r.para("The two analyses regenerate the four source files from the roll number and write the "
           "derived tables and 320-dpi figures. The PDF builder then reads those outputs locally.")


def source_listings(r, files):
    # Balance the parts of each file so that a few final lines do not get their own page.
    max_columns = int(WIDTH/pdfmetrics.stringWidth("M", "Mono", 8.1)) - 5
    lines_per_page = 62
    for file_number, path in enumerate(files):
        name = path.name
        lines = []
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            chunks = textwrap.wrap(line.expandtabs(4), width=max_columns,
                                   replace_whitespace=False, drop_whitespace=False) or [""]
            for j, chunk in enumerate(chunks):
                prefix = f"{i:3d}  " if j == 0 else "     "
                lines.append(prefix+chunk)
        pages = (len(lines)+lines_per_page-1)//lines_per_page
        for part in range(pages):
            start, end = part*len(lines)//pages, (part+1)*len(lines)//pages
            if file_number == 0 and part == 0:
                r.page("Appendix B. Python source code")
                r.heading(name)
            elif part == 0:
                r.page(name)
            else:
                r.page(f"{name} (continued {part+1})", show_title=False)
            r.code(lines[start:end])


def main():
    fonts()
    report = Report()
    road, staff = results("road_safety"), results("wellbeing")
    road_study(report, road)
    techniques(report, "road_safety", road)
    staff_study(report, staff)
    techniques(report, "wellbeing", staff)
    console_output(report)
    sources = [ROOT/"road_safety.py", ROOT/"wellbeing.py", ROOT/"src/course_methods.py",
               ROOT/"src/figures.py"]
    source_listings(report, sources)
    overview(report, road, staff)
    report.write()
    print(PDF)


if __name__ == "__main__":
    main()
