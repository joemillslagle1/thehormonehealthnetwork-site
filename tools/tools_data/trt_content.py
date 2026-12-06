# Content for the "Which TRT option fits me?" education guide.
# Text may contain {REFKEY} tokens (see data/refs.py); the builder turns them into numbered citations.
# Rules: education only, every factual sentence cited, no company/seller names, neutral on branded vs compounded.

TITLE = "Which TRT Option Fits Me? A Tap-Through Guide"
DESCRIPTION = ("Answer a few quick taps and get an educational rundown of the testosterone options people ask about: "
               "injections, gels, oral capsules, pellets and fertility-friendly alternatives, with tradeoffs, labs and questions for your doctor.")

INTRO = ("Seven quick taps, then an educational rundown of injections, gels, capsules, pellets and fertility-friendly alternatives: "
         "tradeoffs, labs usually checked and questions for your doctor. Nothing is saved or sent anywhere.")

DISCLAIMER_SHORT = ("This is education, not medical advice, a diagnosis or a recommendation. It can't tell you what you need, and it doesn't pick a "
                    "product for you. Only a licensed clinician who knows your history and your lab results can do that.")

QUESTIONS = [
 {"id": "fert", "short": "Kids", "q": "Are you hoping to have biological kids in the next few years?",
  "why": "Testosterone shuts down sperm production, so this one changes the whole conversation.",
  "a": [("soon", "Yes, soon-ish"), ("maybe", "Maybe someday, not sure"), ("no", "No plans for kids")]},
 {"id": "needle", "short": "Needles", "q": "How do you feel about needles?",
  "why": "Some options are shots, some are not.",
  "a": [("self", "Fine, I'd inject myself"), ("clinic", "OK in a clinic, not at home"), ("none", "I'd rather skip needles")]},
 {"id": "sched", "short": "Routine", "q": "What kind of routine sounds livable?",
  "why": "Dosing schedules range from twice a day to every few months.",
  "a": [("daily", "Something daily (gel, pills with meals)"), ("weekly", "Weekly or every couple of weeks"),
        ("rare", "Rarely, every few months"), ("any", "No strong preference")]},
 {"id": "skin", "short": "Skin contact", "q": "Do you have a lot of close skin contact with a partner or kids?",
  "why": "Some skin products can transfer to other people.",
  "a": [("yes", "Yes, regularly"), ("no", "Not really")]},
 {"id": "swings", "short": "Ups and downs", "q": "How do you feel about hormone ups and downs between doses?",
  "why": "Different options release testosterone differently.",
  "a": [("steady", "I'd want it as steady as possible"), ("ok", "Doesn't bother me")]},
 {"id": "cost", "short": "Cost", "q": "How much does cost matter?",
  "why": "Prices vary a lot by product, pharmacy and insurance, so this is just to flag what to ask about.",
  "a": [("big", "It's a big factor"), ("some", "Somewhat"), ("low", "Not the deciding factor")]},
 {"id": "labs", "short": "Monitoring", "q": "How do you feel about regular blood tests and check-ins?",
  "why": "Every option comes with monitoring. This helps set expectations.",
  "a": [("fine", "Fine, I'll show up"), ("min", "I'd like to keep it minimal"), ("unsure", "Not sure yet")]},
]

FLAGS = [  # optional multi-select, shown as "bring this up" notes
 ("bp", "High blood pressure",
  "FDA labels for testosterone products warn that they can raise blood pressure and say to measure it periodically. Products are not recommended for uncontrolled hypertension. {FDA25}{L_ORAL}"),
 ("apnea", "Sleep apnea (or loud snoring and daytime sleepiness)",
  "The Endocrine Society recommends against starting testosterone in men with untreated severe obstructive sleep apnea, and FDA labels list sleep apnea as a possible problem for people with risk factors. {ES18}{L_GEL}"),
 ("hct", "High red blood cell count / thick blood, smoker, or live at altitude",
  "Testosterone raises hematocrit. The Endocrine Society advises caution before starting if hematocrit is above 48% (50% at high altitude) and treats above 54% on treatment as erythrocytosis. {ES18}"),
 ("prostate", "Prostate concerns, high PSA or a family history of prostate cancer",
  "The Endocrine Society recommends against starting testosterone with prostate cancer, a palpable prostate nodule, PSA above 4 ng/mL, or PSA above 3 ng/mL with higher risk, without further urological evaluation. {ES18}"),
 ("heart", "Heart attack or stroke in the last 6 months, heart failure, or blood clots",
  "The Endocrine Society recommends against starting testosterone after a heart attack or stroke in the last 6 months, with uncontrolled heart failure, or with thrombophilia. FDA labels also carry a venous blood clot warning. {ES18}{L_GEL}"),
]

# --- Options -------------------------------------------------------------------------------------------------
OPTIONS = [
 {"id": "inj", "name": "Testosterone injections", "icon": "chain",
  "tag": "Shots: weekly, every few weeks, or every ~10 weeks",
  "how": [
    "Testosterone esters in oil (cypionate or enanthate) are injected into muscle. Typical starting doses in the Endocrine Society guideline are 75-100 mg a week or 150-200 mg every 2 weeks, and the cypionate label says it can be given at intervals of two to four weeks. {ES18}{L_CYP}",
    "A weekly under-the-skin (subcutaneous) enanthate autoinjector is also FDA-approved, with a label starting dose of 75 mg once weekly. {L_ENA}",
    "A long-acting undecanoate injection is given only in a healthcare setting: patients are observed for 30 minutes after each shot, it carries a boxed warning for serious lung oil-microembolism and allergic reactions, and the schedule is about every 10 weeks after loading doses. {L_UIN}{ES18}",
  ],
  "pros": [
    "Flexible dosing, and relatively inexpensive when self-administered, according to the Endocrine Society's formulation table. {ES18}",
    "Infrequent dosing is possible with the long-acting version. {ES18}",
  ],
  "cons": [
    "Peaks and valleys: blood levels rise above the normal range after a shot and then drift down, which may go along with fluctuations in symptoms. {ES18}",
    "The guideline notes gels cause less erythrocytosis (high red blood cell count) than injectable testosterone, so hematocrit needs close watching. {ES18}",
    "Injection-site pain, and mood or libido swings are listed as formulation-specific effects. {ES18}",
  ],
  "fda": "FDA-approved products exist for each injectable type above. {L_CYP}{L_ENA}{L_UIN}",
  "fertility": "Suppresses sperm production like every testosterone product; labels warn it can lead to azoospermia (no sperm in the ejaculate). {L_ENA}"},
 {"id": "gel", "name": "Gels and other skin products", "icon": "scale",
  "tag": "Daily, applied to the skin",
  "how": [
    "Approved skin products include 1%, 1.62% and 2% gels, an underarm solution and patches. The 1.62% gel label says to apply it once daily in the morning to clean, dry skin on the shoulders and upper arms. {ES18}{L_GEL}",
    "Doses are adjusted using morning blood levels (the 1.62% gel label checks them at about 14 and 28 days). {L_GEL}",
    "You may hear about creams too. FDA says compounded drugs are not FDA-approved, meaning FDA doesn't verify their safety, effectiveness or quality before they're marketed. FDA also says compounding serves a real need when an approved drug doesn't fit a particular patient. It's fair to ask which kind of product you're being offered. {FDACOMP}",
  ],
  "pros": [
    "Flexible dosing, easy to apply, generally good skin tolerability, and less erythrocytosis than injectable testosterone. {ES18}",
    "Less fluctuation in testosterone levels than injected esters. {ES18}",
  ],
  "cons": [
    "Transfer to a partner or child through skin-to-skin contact is possible. Labels report virilization in children after secondary exposure, and the guideline says to cover the application site and wash hands and skin before contact with others. {L_GEL}{ES18}",
    "Levels can vary from one application to the next, and skin irritation happens in a small share of users. {ES18}",
    "The 1.62% gel label says it is flammable until dry. {L_GEL}",
  ],
  "fda": "FDA-approved gels, solutions and patches exist. {FDA25} Compounded creams are not FDA-approved. {FDACOMP}",
  "fertility": "Also suppresses sperm production; the gel label warns about azoospermia. {L_GEL} In one phase III trial, men on gel had a marked reduction in sperm production. {KIM16}"},
 {"id": "oral", "name": "Oral testosterone undecanoate (capsules)", "icon": "capsule",
  "tag": "Pills, twice daily with food",
  "how": [
    "Three oral testosterone undecanoate capsules are FDA-approved (first approved in 2019). Labels say to take them with food, twice daily. {L_ORAL}{HOCHU}",
    "Each oral product is dosed differently and the labels say they are not substitutable with each other. Dose adjustments rely on a blood test drawn a set number of hours after a morning dose. {L_ORAL}",
    "This is not the old methyltestosterone tablet. The Endocrine Society does not recommend that older oral tablet because of effects on the liver and cholesterol. {ES18}",
  ],
  "pros": [
    "No needles, and no skin transfer to others. {L_ORAL}",
  ],
  "cons": [
    "Labels warn that these capsules can raise blood pressure, call for periodic blood pressure checks, and say they're not recommended for men with uncontrolled hypertension. {L_ORAL}{FDA25}",
    "Absorption depends on taking them with food, and labels call for dose titration based on timed blood tests. {L_ORAL}",
    "It's a newer category: the three products were approved in 2019 and 2022, so there's less track record than with injections or gels. {HOCHU}",
  ],
  "fda": "FDA-approved (three products, 2019 and 2022 approvals). {HOCHU}{L_ORAL}",
  "fertility": "Labels warn about azoospermia. {L_ORAL} A 2025 review notes there were no published semen-parameter data in hypogonadal men on oral testosterone, and that the AUA guideline gives no specific recommendation on its use for fertility. {HOCHU}"},
 {"id": "pellet", "name": "Testosterone pellets", "icon": "hourglass",
  "tag": "Implanted under the skin every 3-6 months",
  "how": [
    "Small pellets are placed under the skin in a minor procedure. The label's dosing guideline for replacement is 150-450 mg subcutaneously every 3 to 6 months. {L_PEL}",
    "Per the Endocrine Society, blood testosterone peaks around one month and stays in the normal range for 3 to 6 months depending on the formulation. {ES18}",
  ],
  "pros": [
    "Infrequent administration. {ES18}",
  ],
  "cons": [
    "It requires a small surgical incision, pellets can work their way out, and rarely there is a local blood collection (hematoma) or infection. {ES18}",
    "Infection and expulsion of the pellet are listed as formulation-specific adverse effects. {ES18}",
  ],
  "fda": "An FDA-approved pellet product exists. {L_PEL}",
  "fertility": "Suppresses sperm production like other testosterone products. {ES18}"},
 {"id": "fert", "name": "Fertility-preserving alternatives: hCG, clomiphene, enclomiphene", "icon": "butterfly",
  "tag": "Different tools for men who want to keep sperm production",
  "how": [
    "These aim to raise your own testosterone, or to keep the testicles working alongside testosterone, instead of simply replacing it. The AUA/ASRM guideline says clinicians may use aromatase inhibitors, hCG, SERMs (such as clomiphene) or a combination for infertile men with low testosterone, and that testosterone monotherapy should not be prescribed to men interested in current or future fertility. {AUAASRM}",
    "hCG (a hormone that mimics LH): FDA labels list it for selected cases of hypogonadotropic hypogonadism in males. In a small retrospective study of 26 men on testosterone plus low-dose hCG (500 IU every other day), no one became azoospermic and 9 of the 26 contributed to a pregnancy. {L_HCG}{HSIEH13}",
    "Clomiphene: FDA-approved for ovulation problems in women. Its label notes there are no adequate, well-controlled studies showing it works for male infertility, and that testicular tumors and gynecomastia have been reported in males. It's used off-label in men. {L_CLO}{SAFFATI24}",
    "Enclomiphene (the purified active isomer of clomiphene): in two phase III trials in overweight men with secondary hypogonadism, 16 weeks of enclomiphene raised testosterone and kept sperm concentration in the normal range, while testosterone gel did not. {KIM16}",
  ],
  "pros": [
    "Aims to protect sperm production, which standard testosterone therapy suppresses. {HSIEH13}{KIM16}",
    "Several are pills (clomiphene, enclomiphene); hCG is an injection. {HSIEH13}{KIM16}",
  ],
  "cons": [
    "Evidence is thinner than for testosterone products. The Endocrine Society's remark on clomiphene: neither its efficacy nor safety has been demonstrated in randomized trials. {ES18}",
    "Enclomiphene is not FDA-approved. A 2025 review says it never received approval and can be obtained through compounding pharmacies. {HOCHU} FDA says compounded drugs aren't approved and aren't verified for safety, effectiveness or quality before marketing. {FDACOMP}",
    "These work through the pituitary signal. Fertility can be restored with gonadotropin therapy in secondary hypogonadism, but not in primary (testicular) hypogonadism, and SERM dose escalation is unlikely to help when LH is high, which points to a testicular cause. That's why LH and FSH get checked first. {ES18}{HOCHU}",
    "Aromatase inhibitors generally shouldn't be used long term because of possible bone loss. {HOCHU}",
  ],
  "fda": "hCG: FDA-approved for selected cases in males. Clomiphene: approved for women, off-label in men. Enclomiphene: not FDA-approved. {L_HCG}{L_CLO}{HOCHU}",
  "fertility": "This whole category exists because of that issue. If kids are on the horizon, bring it up in the first appointment. {ES18}{AUAASRM}"},
]

ALSO_NOTE = ("Other forms exist too, including patches, a buccal (gum or cheek) tablet, an underarm solution and a nasal gel. {ES18} "
             "FDA's 2025 class-wide update lists oral, topical gel, transdermal patch, buccal and injection forms as currently approved. {FDA25}")

# --- Answer-driven highlights -----------------------------------------------------------------------------------
# FIT[option][question][answer] = (kind, text); kind is "match" (lines up with your tap) or "note" (heads-up).
FIT = {
 "inj": {
  "needle": {"self": ("match", "You're fine with needles. Self-administered injections are the version the guideline calls relatively inexpensive. {ES18}"),
             "clinic": ("match", "Clinic-given shots exist: the long-acting undecanoate injection is given only in a healthcare setting. {L_UIN}"),
             "none": ("note", "This one is needles by definition. Gels, capsules and pellets avoid routine self-injection (pellets still need a small procedure). {ES18}")},
  "sched": {"weekly": ("match", "Weekly or every-two-week dosing is typical, and the cypionate label allows two to four weeks. {ES18}{L_CYP}"),
            "rare": ("match", "The long-acting shot runs about every 10 weeks after loading doses (clinic only). {L_UIN}"),
            "daily": ("note", "Injections aren't a daily thing. {ES18}")},
  "swings": {"steady": ("note", "Injected esters rise high and drift down between doses, which may go along with symptom swings. {ES18}")},
  "cost": {"big": ("match", "The guideline calls self-injected testosterone relatively inexpensive, but total cost depends on the product, visits, labs and insurance, so ask for the whole monthly number. {ES18}")},
 },
 "gel": {
  "needle": {"none": ("match", "No needles. {ES18}")},
  "sched": {"daily": ("match", "Daily application fits a daily routine. {L_GEL}"),
            "weekly": ("note", "Gels are daily. {L_GEL}"), "rare": ("note", "Gels are daily. {L_GEL}")},
  "skin": {"yes": ("note", "Transfer risk matters here: labels report virilization in children after secondary exposure. Ask how to cover and wash. {L_GEL}{ES18}")},
  "swings": {"steady": ("match", "The guideline says gels fluctuate less than injected esters, though levels can vary application to application. {ES18}")},
 },
 "oral": {
  "needle": {"none": ("match", "No needles and no skin transfer. {L_ORAL}")},
  "sched": {"daily": ("match", "Capsules are twice daily with food, which suits a daily routine. {L_ORAL}"),
            "weekly": ("note", "Capsules are twice daily. {L_ORAL}"), "rare": ("note", "Capsules are twice daily. {L_ORAL}")},
 },
 "pellet": {
  "needle": {"none": ("note", "No routine self-injection, but insertion is a small surgical procedure. {ES18}")},
  "sched": {"rare": ("match", "Every 3 to 6 months is the label's dosing interval. {L_PEL}"),
            "daily": ("note", "Pellets are the opposite of daily. {L_PEL}")},
  "swings": {"steady": ("note", "Levels peak around month one and then hold for 3 to 6 months. {ES18}")},
 },
 "fert": {
  "fert": {"soon": ("match", "You said kids are on the horizon. This is the category built for that conversation. {AUAASRM}"),
           "maybe": ("match", "Not sure about kids? The guideline says to talk about it up front, and sperm banking can be considered for men who aren't azoospermic. {ES18}"),
           "no": ("note", "These are mainly discussed for men who want to keep sperm production, and they have less evidence behind them than testosterone products. {ES18}")},
  "needle": {"none": ("note", "hCG is an injection. Clomiphene and enclomiphene are pills. {HSIEH13}{KIM16}")},
 },
}

CALLOUTS = {
 "fert:soon": ("Heads-up on fertility", "If you're planning kids in the near term, the Endocrine Society recommends against starting testosterone therapy, and the AUA says exogenous testosterone should not be prescribed to men who are currently trying to conceive. The AUA/ASRM guideline says testosterone monotherapy should not be prescribed to men interested in current or future fertility. Ask about the fertility-preserving category and a semen analysis first. {ES18}{HOCHU}{AUAASRM}"),
 "fert:maybe": ("About \"maybe someday\"", "Testosterone therapy suppresses sperm production. The Endocrine Society says men unsure about future plans may want to bank sperm if they aren't azoospermic, and that a semen analysis before treatment can show whether contraception is needed. {ES18}"),
 "labs:min": ("About keeping it minimal", "Monitoring isn't optional with any option. The Endocrine Society calls for a standardized plan in the first year that includes checking symptoms, testosterone and hematocrit levels, and evaluating prostate cancer risk. Ask your clinician what the schedule looks like and where you can get the draws done. {ES18}"),
 "swings:steady": ("About steadiness", "No option is perfectly flat. Injected esters peak and drift down, gels vary between applications, and pellets peak around month one before holding. Ask how your clinician tunes dosing if you feel swings. {ES18}"),
}

# --- Labs ---------------------------------------------------------------------------------------------------------
LABS = {
 "before": [
  ("Total testosterone on two separate early-morning draws", "Guidelines and every FDA testosterone label call for it before starting. The Endocrine Society says to use fasting morning samples and an accurate assay. {ES18}{L_GEL}{L_CYP}"),
  ("LH and FSH", "They help sort out whether the problem starts in the testicles (primary) or the pituitary and hypothalamus (secondary), which matters a lot for fertility options. {ES18}"),
  ("Free testosterone and SHBG, when needed", "When total testosterone is near the lower limit or something is altering SHBG (obesity, diabetes, thyroid problems, liver disease, aging and others). {ES18}"),
  ("Prolactin and iron saturation, for secondary hypogonadism", "Part of the cause-finding workup the guideline lists. {ES18}"),
  ("Hematocrit (and hemoglobin)", "Baseline matters because testosterone raises it. Caution above 48% before starting (50% at altitude). {ES18}"),
  ("PSA and a prostate-risk conversation", "Recommended against starting if PSA is above 4 ng/mL (or above 3 with higher risk) without urological evaluation. The guideline also suggests discussing prostate monitoring for men 55 to 69. {ES18}"),
  ("Semen analysis, if fertility matters", "The guideline says to do at least two, a few weeks apart. {ES18}"),
 ],
 "after": [
  ("Testosterone, hematocrit and prostate risk in the first year", "The guideline's standardized monitoring plan, aiming for testosterone in the mid-normal range. {ES18}"),
  ("PSA", "Urology referral if there's a confirmed rise of more than 1.4 ng/mL above baseline, or a confirmed PSA above 4.0 ng/mL, in the first 12 months. {ES18}"),
  ("Blood pressure", "FDA's 2025 class-wide update adds or strengthens a blood pressure warning on all testosterone products. Labels say to measure it periodically. {FDA25}{L_GEL}"),
  ("Hemoglobin, hematocrit, liver tests and lipids", "The 1.62% gel label lists serum testosterone, PSA, hemoglobin, hematocrit, liver function tests and lipids as periodic checks. {L_GEL}"),
  ("LH and testosterone on SERMs; testosterone and sperm counts if fertility is the goal", "A 2025 review quoting the AUA says to monitor LH and testosterone when using SERMs or aromatase inhibitors. {HOCHU}"),
 ],
 "link_note": "For a deeper walk through these labs, see our guide to the labs before and on TRT, and use the lab-range lookup for typical reference ranges and what can move each number.",
}

SAFETY = {
 "traverse": ("What the big heart-safety trial found",
   "TRAVERSE, a large randomized trial in men with hypogonadism and existing or high risk of cardiovascular disease, found testosterone replacement was noninferior to placebo for major adverse cardiac events. A higher incidence of atrial fibrillation, acute kidney injury and pulmonary embolism was seen in the testosterone group. {TRAVERSE} In February 2025, FDA said it would add the TRAVERSE results to all testosterone labels, remove boxed-warning language about increased cardiovascular risk, keep the limitation of use for age-related hypogonadism, and add or strengthen blood pressure warnings. {FDA25}"),
 "against": ("When guidelines advise against starting",
   "The Endocrine Society recommends against starting testosterone therapy in men planning fertility in the near term, or with breast or prostate cancer, a palpable prostate nodule or induration, PSA above 4 ng/mL (or above 3 ng/mL with high risk) without further urological evaluation, elevated hematocrit, untreated severe obstructive sleep apnea, severe lower urinary tract symptoms, uncontrolled heart failure, a heart attack or stroke in the last 6 months, or thrombophilia. {ES18}"),
 "diagnosis": ("Where this starts",
   "Both major guidelines start with the diagnosis. The Endocrine Society says to diagnose hypogonadism only in men with symptoms and signs of testosterone deficiency and unequivocally, consistently low testosterone, and recommends against routine screening of men in the general population. The AUA says a clinician should use total testosterone below 300 ng/dL as a reasonable cut-off to support the diagnosis, on two early-morning measurements, along with symptoms or signs. {ES18}{AUA}"),
}

QUESTIONS_FOR_DOCTOR = [
 ("What were my actual numbers? Did we confirm low testosterone on two separate morning draws, and were LH and FSH checked?", "{ES18}"),
 ("What's causing it, and could something reversible be contributing, like weight, sleep apnea or an opioid?", "{ES18}"),
 ("Which product are you suggesting, is it FDA-approved for my situation, and is it a branded, generic or compounded product? What's the total monthly cost with visits and labs?", "{FDACOMP}"),
 ("How will we monitor hematocrit, PSA and blood pressure, how often, and at what numbers would we pause or change the plan?", "{ES18}{FDA25}"),
 ("How will this affect sperm production and fertility? Should I do a semen analysis or think about banking sperm first?", "{ES18}"),
 ("If I want to keep fertility options open, would hCG, clomiphene or enclomiphene make sense for me, and what's the evidence and FDA status for each?", "{AUAASRM}{HOCHU}"),
 ("What's the plan if I get side effects, or decide to stop?", "{L_GEL}"),
]

RELATED = ["labs-before-and-on-trt", "hematocrit-on-trt", "low-testosterone-by-age", "trt-sex-life-traverse",
           "trt-prostate-cancer-risk", "testosterone-boosters-label-check", "at-home-hormone-tests"]
