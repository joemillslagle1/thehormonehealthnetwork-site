# Content for the lab-range lookup. 30 markers. Rules:
#  - only ranges that can be cited (tokens {KEY} -> refs.py); no invented "optimal" ranges
#  - "op" kind = debated / opinion / research-only, labelled as such with a source
#  - no lab-company sources or links
TITLE = "Lab Range Lookup: What Common Hormone, Thyroid and Health Labs Measure"
DESCRIPTION = ("Search 30 common lab markers, from testosterone and TSH to ApoB and ferritin. See what each measures, commonly cited ranges with sources, "
               "what can move the number and tips for prepping your blood draw.")
INTRO = ("Search 30 common markers. Every range has a cited source, and the range printed on your own lab report is the one that counts.")
DISCLAIMER_SHORT = ("Education only. A number outside a range isn't a diagnosis, and one inside isn't a clean bill of health.")
GENERAL_VARY = ("Ranges vary by lab, assay and the group used to set them, and often by sex and age. Your lab's printed range is the one that applies to your result.")

CATS = [("hormones", "Sex hormones"), ("thyroid", "Thyroid"), ("blood", "Blood & iron"), ("metabolic", "Blood sugar"),
        ("heart", "Heart & lipids"), ("vitamins", "Vitamins"), ("organs", "Liver, kidney & prostate")]

# range kinds: ref = commonly cited reference range; dp = guideline decision point; op = opinion / debated / research-only; none = no numeric range given
M = []
def add(**k): M.append(k)

add(id="total-testosterone", name="Total testosterone", aka="Total T, serum testosterone", cat="hormones", sex="both",
 measures="All the testosterone in your blood: the part attached to proteins (mostly SHBG and albumin) plus the small free portion. {ES18}",
 ranges=[
  ("ref", "Adult males 17-50: 249-836 ng/dL. Over 50: 193-740 ng/dL. Females 17-50: 8.4-48.1 ng/dL. Over 50: 2.9-40.1 ng/dL. (MedlinePlus examples.) {ML_TEST}"),
  ("ref", "Harmonized reference range from four large cohorts: 264-916 ng/dL (2.5th to 97.5th percentile) in healthy, non-obese men 19-39. {TRAVISON}"),
  ("dp", "The Endocrine Society guideline uses the lower limit of that harmonized range (264 ng/dL) as a reference point. The AUA treats total T under 300 ng/dL as a reasonable cut-off to support a diagnosis of low testosterone, alongside symptoms and two early-morning measurements. {ES18}{AUA}")],
 vary="MedlinePlus notes the range varies by lab. The Endocrine Society says assay differences are a big reason, which is why it recommends accurate, certified assays. {ML_TEST}{ES18}",
 moves=["Time of day: in men 30-40, testosterone was 20-25% lower around 4 PM than at 8 AM. {BRAMBILLA}",
        "Age: it naturally drops with age. {ML_TEST}",
        "Chronic illness, obesity, sleep apnea, low thyroid function, pituitary or hypothalamus problems, testicular disease and overtraining can all lower it. {ML_TEST}",
        "The Endocrine Society says not to test during an acute illness or while someone is taking short-term opioids, and to repeat a low result before diagnosing. {ES18}"],
 prep=["Morning draw, fasting. The guideline says to confirm with at least two separate early-morning fasting samples. {ES18}",
       "Tell your provider about medicines you take; they may ask you to stop some first. Don't stop anything without asking. {ML_TEST}"],
 articles=["labs-before-and-on-trt", "low-testosterone-by-age"])

add(id="free-testosterone", name="Free testosterone", aka="Free T", cat="hormones", sex="both",
 measures="The small share of testosterone that isn't bound to proteins. Only about 2-4% of circulating testosterone is unbound. {ES18}",
 ranges=[("none", "No single range to quote. The Endocrine Society says free testosterone assays are not standardized and labs should set their own ranges. It prefers equilibrium dialysis or a calculation from total T, SHBG and albumin. {ES18}")],
 vary="Method matters a lot: direct analog assays and calculated or dialysis-based values can differ. {ES18}",
 moves=["Anything that shifts SHBG moves free testosterone for the same total T (see the SHBG card). {ES18}",
        "Same drivers as total testosterone: time of day, illness, medicines. {ES18}"],
 prep=["Same as total testosterone: early-morning fasting draw. {ES18}",
       "Ask which method your lab uses (dialysis vs calculated) so you know what you're comparing. {ES18}"],
 articles=["labs-before-and-on-trt"])

add(id="shbg", name="SHBG (sex hormone-binding globulin)", aka="SHBG", cat="hormones", sex="both",
 measures="A protein made mostly by the liver that carries sex hormones around the blood. Hormones attached to it are mostly unavailable to your tissues. {ML_SHBG}",
 ranges=[("none", "We left numbers out on purpose: the only numeric SHBG ranges we found were on commercial lab pages, which we don't use or link. Check the range printed on your own report.")],
 vary="Reference ranges differ by lab, sex and age. {ML_SHBG}",
 moves=["Tends to be lower with obesity, diabetes, glucocorticoids, some progestins and androgenic steroids, nephrotic syndrome, hypothyroidism, acromegaly, and certain SHBG gene variants. {ES18}",
        "Tends to be higher with aging, HIV, cirrhosis or hepatitis, hyperthyroidism, some anticonvulsants, and estrogens. {ES18}"],
 prep=["MedlinePlus says no special preparation is needed. {ML_SHBG}"],
 articles=["labs-before-and-on-trt", "at-home-hormone-tests"])

add(id="estradiol", name="Estradiol (E2)", aka="E2", cat="hormones", sex="both",
 measures="The main estrogen. It's made in the ovaries and, in smaller amounts, from testosterone in men and in fat tissue. {ML_E2}",
 ranges=[("ref", "Male: 10-50 pg/mL. Female, premenopausal: 30-400 pg/mL. Female, postmenopausal: 0-30 pg/mL. (MedlinePlus; results vary with sex and age.) {ML_E2}")],
 vary="MedlinePlus notes values vary by lab, and premenopausal values cover a very wide span. {ML_E2}",
 moves=["Associated with abnormal results: gynecomastia in men, missed periods, reduced ovarian function, Klinefelter or Turner syndrome, and rapid weight loss or low body fat. {ML_E2}"],
 prep=["Medicines that may affect results include birth control pills, some antibiotics (ampicillin, tetracycline), corticosteroids, DHEA supplements, estrogen, phenothiazines and testosterone. Tell your provider, and don't stop anything without asking. {ML_E2}"],
 articles=["at-home-hormone-tests"])

add(id="lh", name="LH (luteinizing hormone)", aka="Luteinizing hormone", cat="hormones", sex="both",
 measures="A pituitary hormone that tells the testicles to make testosterone and, in women, triggers ovulation. {ML_LH}",
 ranges=[("ref", "Men over 18: 1.8-8.6 IU/L. Women before menopause: 5-25 IU/L, peaking higher mid-cycle. After menopause: 7.7-58.5 IU/L. {ML_LH}")],
 vary="Varies by lab, and for women by cycle phase. {ML_LH}",
 moves=["Higher in women who aren't ovulating, with PCOS or after menopause, and in men with testicular problems such as Klinefelter syndrome. Lower when the pituitary isn't making enough. {ML_LH}",
        "Testosterone therapy lowers LH and FSH because the body's feedback signal turns the pituitary down. {HSIEH13}",
        "In the Endocrine Society workup, LH and FSH help tell primary (testicular) from secondary (pituitary or hypothalamic) hypogonadism. {ES18}"],
 prep=["Your provider may ask you to pause medicines that affect it (birth control pills, hormone therapy, testosterone, DHEA). Women who menstruate may be told to test on a specific cycle day. {ML_LH}"],
 articles=["labs-before-and-on-trt", "at-home-hormone-tests"])

add(id="fsh", name="FSH (follicle-stimulating hormone)", aka="FSH", cat="hormones", sex="both",
 measures="A pituitary hormone that supports sperm production in men and egg development in women. {ML_FSH}",
 ranges=[("ref", "Adult males: 1.5-12.4 mIU/mL. Females still menstruating: 4.7-21.5 mIU/mL. After menopause: 25.8-134.8 mIU/mL. {ML_FSH}")],
 vary="Differs by age and sex, and between labs. {ML_FSH}",
 moves=["In men, higher values can point to testicular damage (alcohol, chemotherapy, radiation), Klinefelter syndrome or certain hormone treatments. Lower values can reflect pituitary or hypothalamus problems. {ML_FSH}",
        "In the Endocrine Society workup it helps separate primary from secondary hypogonadism, which affects fertility options. {ES18}"],
 prep=["Medicines and cycle timing can matter, so follow your provider's instructions. {ML_FSH}"],
 articles=["at-home-hormone-tests"])

add(id="prolactin", name="Prolactin", aka="PRL", cat="hormones", sex="both",
 measures="A pituitary hormone best known for milk production, but it also affects sex hormones in men and women. {ML_PRL}",
 ranges=[("ref", "Men: under 20 ng/mL. Non-pregnant women: under 25 ng/mL. Pregnant women: under 500 ng/mL. {ML_PRL}")],
 vary="MedlinePlus notes ranges vary slightly by lab. {ML_PRL}",
 moves=["High levels are associated with chest wall injury or irritation, hypothalamus disease, thyroid disease, kidney disease, and pituitary tumors that make prolactin. {ML_PRL}",
        "Medicines that can raise it include antidepressants, estrogens, H2 blockers, metoclopramide, opioids, phenothiazines, risperidone and verapamil. {ML_PRL}",
        "In men with secondary hypogonadism, the Endocrine Society says to check prolactin and iron saturation to find the cause. {ES18}"],
 prep=["No special preparation is needed. {ML_PRL}"],
 articles=[])

add(id="progesterone", name="Progesterone", aka="Serum progesterone", cat="hormones", sex="f",
 measures="A hormone made after ovulation that prepares the uterus for pregnancy. Small amounts also occur in men and after menopause. {ML_PROG}",
 ranges=[("ref", "Female, pre-ovulation: under 1 ng/mL. Female, mid-cycle: 5-20 ng/mL. Male: under 1 ng/mL. Postmenopausal: under 1 ng/mL. Pregnancy has its own, much higher ranges. {ML_PROG}")],
 vary="It depends heavily on the day of the cycle: levels start rising midway through the cycle, keep rising for about 6-10 days, then fall if the egg isn't fertilized. {ML_PROG}",
 moves=["Cycle timing, pregnancy and many medicines. {ML_PROG}"],
 prep=["Many medicines can interfere. Your provider will tell you if you should pause any. Timing in your cycle matters too. {ML_PROG}"],
 articles=["at-home-hormone-tests"])

add(id="dhea-s", name="DHEA-S (DHEA-sulfate)", aka="DHEAS", cat="hormones", sex="both",
 measures="An adrenal hormone that your body converts to sex hormones. It's more stable through the day than DHEA itself. {ML_DHEAS}",
 ranges=[("ref", "Males: 18-29: 110-510 ug/dL; 30-39: 110-370; 40-49: 45-345; 50-59: 25-240; over 59: under 204. Females: 18-29: 45-320; 30-39: 40-325; 40-49: 25-220; 50-59: 15-170; over 59: under 145. {ML_DHEAS}")],
 vary="Differs sharply by sex and age. {ML_DHEAS}",
 moves=["Falls with age. {ML_DHEAS}",
        "Adrenal tumors, congenital adrenal hyperplasia and PCOS can raise it. Adrenal insufficiency, pituitary problems and glucocorticoid medicines can lower it. {ML_DHEAS}"],
 prep=["No special preparation, but tell your provider if you take DHEA or DHEA-S supplements. {ML_DHEAS}"],
 articles=[])

add(id="cortisol", name="Cortisol (morning)", aka="AM cortisol", cat="hormones", sex="both",
 measures="The main stress hormone, made by the adrenal glands. It rises in the early morning and falls through the day. {ML_CORT}",
 ranges=[("ref", "Typical 8 AM sample: about 5-25 mcg/dL (138-690 nmol/L). {ML_CORT}")],
 vary="Time of day is built into the range, so the draw time matters. {ML_CORT}",
 moves=["Too high can point to Cushing syndrome and too low to adrenal insufficiency (Addison disease). {ML_CORT}",
        "Steroid medicines (pills, and some creams, injections or eye drops) can change results, and so can acute illness or stress. {ML_CORT}"],
 prep=["Usually drawn early in the morning. Your provider may advise avoiding strenuous exercise the day before and will review medicines with you. {ML_CORT}"],
 articles=[])

add(id="tsh", name="TSH (thyroid-stimulating hormone)", aka="Thyrotropin", cat="thyroid", sex="both",
 measures="A pituitary signal that tells the thyroid how hard to work. High TSH usually means the thyroid is underactive; low usually means overactive. {ML_TSH}",
 ranges=[
  ("ref", "0.4-4.8 uU/mL. Some labs use a higher upper limit for older adults, even as high as 7 uU/mL. Pregnancy has different ranges. {ML_TSH}"),
  ("ref", "The AACE/ATA hypothyroidism guideline says to use your lab's range. In its reference population from the NHANES III survey, the normal range was 0.45-4.12 mIU/L. {AACE_ATA}"),
  ("op", "Debated: some experts have argued the upper limit should be 2.5-3.0 mIU/L. The AACE/ATA guideline discusses that proposal and the arguments against changing the standard range, so we're not treating it as an established cut-off. {AACE_ATA}")],
 vary="MedlinePlus says experts don't fully agree on the upper limit, and ranges vary by lab. {ML_TSH}",
 moves=["It varies during the day, which is why early-morning testing is suggested. {ML_TSH}",
        "Lower TSH can come from Graves disease, nodules, too much iodine, too much thyroid hormone medicine, and drugs such as steroids, dopamine and opioids. {ML_TSH}",
        "Biotin supplements can interfere with some thyroid immunoassays. {ATA}"],
 prep=["Early morning is best. {ML_TSH}",
       "The ATA says biotin should not be taken for 2 days before blood is drawn for thyroid function tests (check with your clinician). {ATA}"],
 articles=["thyroid-blood-tests-explained", "thyroid-panel-self-order", "biotin-thyroid-lab-interference"])

add(id="free-t4", name="Free T4", aka="FT4, free thyroxine", cat="thyroid", sex="both",
 measures="The unbound, active form of the main thyroid hormone. The ATA says it reflects thyroid function more accurately than total T4. {ATA}",
 ranges=[("ref", "A typical normal range: 0.8-1.9 ng/dL (10.3-24.5 pmol/L). MedlinePlus adds that the range comes from a large population and isn't necessarily normal for an individual. {ML_FT4}")],
 vary="Varies by lab and method. {ML_FT4}",
 moves=["You can have symptoms of thyroid disease with a normal free T4, which is why TSH is read alongside it. {ML_FT4}",
        "Estrogens (such as birth control pills or pregnancy) raise binding proteins and cause high total T4 and T3. In those situations the ATA says it's better to ask for TSH and free T4. {ATA}",
        "Biotin can affect the result. {ML_FT4}"],
 prep=["Tell your provider about supplements, especially biotin (vitamin B7). {ML_FT4}"],
 articles=["thyroid-blood-tests-explained", "thyroid-panel-self-order"])

add(id="free-t3", name="Free T3 / Total T3", aka="FT3, triiodothyronine", cat="thyroid", sex="both",
 measures="The most active thyroid hormone. The ATA says T3 testing is rarely helpful in hypothyroidism because it's the last test to become abnormal, though it's often useful for diagnosing hyperthyroidism. It also says free T3 is possible to measure but often not reliable, and so not typically helpful. {ATA}",
 ranges=[("ref", "Total T3: 78-158 ng/dL (1.2-2.4 nmol/L). Free T3: 210-440 pg/dL as printed by MedlinePlus (3.2-6.8 pmol/L). Normal values are age-specific under age 20. {ML_T3}")],
 vary="Varies by lab and age. {ML_T3}",
 moves=["Medicines that can raise T3 measurements include birth control pills, estrogens and methadone. {ML_T3}",
        "Estrogens (birth control pills, pregnancy) raise binding proteins and so push total T3 and T4 up. {ATA}"],
 prep=["Your provider will say whether to pause medicines first. Don't stop any on your own. {ML_T3}"],
 articles=["thyroid-blood-tests-explained", "thyroid-panel-self-order"])

add(id="hematocrit", name="Hematocrit", aka="HCT", cat="blood", sex="both",
 measures="The percentage of your blood volume made up of red blood cells. {ML_HCT}",
 ranges=[("ref", "Male: 37-48%. Female: 34-43%. {ML_HCT}"),
         ("dp", "On testosterone: the Endocrine Society advises caution before starting if hematocrit is above 48% (above 50% at high altitude), and defines erythrocytosis as hematocrit above 54%, which testosterone therapy can cause in some men. {ES18}")],
 vary="MedlinePlus says results vary slightly by lab, and different MedlinePlus pages quote slightly different adult ranges, which shows how much sources differ. {ML_HCT}",
 moves=["Testosterone raises it, more at higher doses and levels and more in older men. {ES18}",
        "Dehydration, smoking, low oxygen levels, high altitude, polycythemia vera and some lung or heart diseases can raise it. Bleeding, chronic disease and nutrient deficiencies can lower it. {ML_HCT}"],
 prep=["No special preparation is needed. {ML_HCT}"],
 articles=["hematocrit-on-trt", "labs-before-and-on-trt"])

add(id="hemoglobin", name="Hemoglobin", aka="Hgb", cat="blood", sex="both",
 measures="The oxygen-carrying protein in red blood cells. {ML_HGB}",
 ranges=[("ref", "Male: 13.8-17.2 g/dL. Female: 12.1-15.1 g/dL. {ML_HGB}"),
         ("dp", "WHO anaemia thresholds (2024): below 13.0 g/dL for adult men and below 12.0 g/dL for non-pregnant women. {WHO_HB}")],
 vary="Ranges vary slightly by lab. WHO notes cutoffs also shift with altitude and smoking, so your clinician may adjust. {ML_HGB}{WHO_HB}",
 moves=["Low values come with anemia from blood loss, iron or other nutrient deficiency, chronic disease and bone marrow problems. High values can come with dehydration, smoking, lung disease and polycythemia. {ML_HGB}"],
 prep=["No special preparation is needed. {ML_HGB}"],
 articles=["hematocrit-on-trt"])

add(id="ferritin", name="Ferritin", aka="Iron stores", cat="blood", sex="both",
 measures="A protein that stores iron. Ferritin is the best blood marker of how much iron you have in storage. {WHO_FERR}",
 ranges=[("ref", "Male: 30-400 ng/mL. Female: 13-150 ng/mL. MedlinePlus adds that the lower the level, even within the normal range, the more likely stores are short. {ML_FERR}"),
         ("dp", "WHO 2020: below 15 ug/L suggests iron deficiency in apparently healthy adults, and below 70 ug/L when infection or inflammation is present. Above 200 ug/L in men or 150 ug/L in menstruating women may signal iron overload risk in otherwise healthy people. {WHO_FERR}")],
 vary="Labs differ, and the cutoffs shift with inflammation. {ML_FERR}{WHO_FERR}",
 moves=["Ferritin goes up with inflammation, so a normal value can hide low iron. WHO suggests interpreting it with an inflammation marker like CRP. {WHO_FERR}",
        "High: liver disease, autoimmune disease, repeated transfusions, hyperthyroidism, hemochromatosis. Low: low iron intake, bleeding, heavy periods, poor absorption. {ML_FERR}"],
 prep=["Your provider may ask you to fast for 12 hours and test in the morning. {ML_FERR}"],
 articles=[])

add(id="a1c", name="Hemoglobin A1C", aka="HbA1c, A1C", cat="metabolic", sex="both",
 measures="The share of hemoglobin coated with sugar, reflecting average blood sugar over roughly the past 2-3 months. {ADA26}",
 ranges=[("dp", "ADA 2026 diagnostic criteria (NGSP-certified lab method): prediabetes 5.7-6.4%; diabetes 6.5% or higher, confirmed with a second abnormal test unless there are clear symptoms. Below 5.7% is not in the prediabetes range. {ADA26}")],
 vary="Results depend on the lab method being certified and standardized. {ADA26}",
 moves=["Conditions that change red blood cell turnover can skew A1C, including iron deficiency anemia, pregnancy, hemoglobin variants, G6PD deficiency and HIV. {ADA26}"],
 prep=["Unlike glucose tests, A1C doesn't carry an 8-hour fasting requirement. {ADA26}"],
 articles=["a1c-fasting-insulin-homa-ir"])

add(id="fasting-glucose", name="Fasting glucose", aka="FPG, fasting blood sugar", cat="metabolic", sex="both",
 measures="Blood sugar after at least 8 hours without calories. {ADA26}",
 ranges=[("ref", "MedlinePlus: 70-99 mg/dL (3.9-5.5 mmol/L) is considered normal for a fasting test. {ML_GLU}"),
         ("dp", "ADA 2026: impaired fasting glucose (prediabetes) is 100-125 mg/dL. 126 mg/dL or higher meets the diagnostic criterion for diabetes, confirmed unless symptoms are clear. {ADA26}")],
 vary="MedlinePlus says normal ranges vary slightly by lab. {ML_GLU}",
 moves=["ADA lists high diurnal variation in glucose as a drawback of glucose tests, and says recent physical activity, illness or acute stress can affect glucose concentrations. {ADA26}"],
 prep=["Fasting means no calories for at least 8 hours. {ADA26}{ML_GLU}"],
 articles=["a1c-fasting-insulin-homa-ir"])

add(id="fasting-insulin", name="Fasting insulin / HOMA-IR", aka="Insulin resistance estimate", cat="metabolic", sex="both",
 measures="Insulin is the hormone that moves sugar into cells. HOMA-IR is a calculation from fasting insulin and fasting glucose that estimates insulin resistance. {EPIRCE}",
 ranges=[("none", "No standard clinical cut-off. ADA's diagnostic criteria for diabetes and prediabetes use glucose and A1C, not insulin. {ADA26}"),
         ("op", "Research only: one population study in Spain (the EPIRCE study) proposed HOMA-IR cut-offs by sex and age, such as a 90th percentile of 3.46 in the general sample, and the authors note there is great variability in the thresholds used across studies. Treat as context, not a diagnosis. {EPIRCE}")],
 vary="Insulin assays aren't standardized across labs, and HOMA-IR cut-offs differ by population. {EPIRCE}",
 moves=["Needs a fasting sample. Anything that affects fasting glucose also shifts HOMA-IR. {ADA26}"],
 prep=["Fasting for at least 8 hours is the standard definition. {ADA26}"],
 articles=["a1c-fasting-insulin-homa-ir"])

add(id="apob", name="ApoB (apolipoprotein B)", aka="Apo B", cat="heart", sex="both",
 measures="A direct count of cholesterol-carrying particles that can clog arteries (one ApoB per particle). {UIC26}",
 ranges=[("dp", "The 2026 ACC/AHA dyslipidemia guideline lists ApoB of 120 mg/dL or higher as a risk-enhancing factor. It suggests ApoB testing can be useful once LDL-C and non-HDL-C goals are met, especially with triglycerides above 200 mg/dL, diabetes or LDL-C below 70 mg/dL. {ACCAHA26}{UIC26}")],
 vary="Units and reference intervals differ by lab; the guideline figure is a risk-enhancer, not a normal range. {UIC26}",
 moves=["Reflects the same drivers as LDL cholesterol: saturated fat intake, weight, inactivity, genetics and certain medicines. {AHA_CHOL}"],
 prep=["Ask your clinician whether the lab wants fasting; the 2026 guideline gives separate fasting and non-fasting triglyceride thresholds, so non-fasting lipid panels are in use. {UIC26}"],
 articles=["apob-lp-a-guide"])

add(id="lpa", name="Lipoprotein(a), Lp(a)", aka="Lp(a)", cat="heart", sex="both",
 measures="An LDL-like particle with an added protein, mostly set by your genes. {UIC26}",
 ranges=[("dp", "2026 ACC/AHA: 125 nmol/L (about 50 mg/dL) or higher is a risk-enhancing factor, and 250 nmol/L (about 100 mg/dL) or higher carries roughly twice the risk. {ACCAHA26}{UIC26}")],
 vary="Labs report in mg/dL or nmol/L and the two aren't perfectly interchangeable, so check which unit your report uses. {UIC26}",
 moves=["It's largely genetically determined and tends to stay stable over time, so a single measurement is generally considered sufficient. {UIC26}"],
 prep=["No special preparation is described in the guideline summary. {UIC26}"],
 articles=["apob-lp-a-guide"])

add(id="ldl", name="LDL cholesterol (LDL-C)", aka="LDL", cat="heart", sex="both",
 measures="The cholesterol carried in LDL particles, the main target of cholesterol treatment. {AHA_CHOL}",
 ranges=[("dp", "There isn't one normal number for everyone. The AHA says goals depend on your risk. The 2026 ACC/AHA guideline sets very-high-risk secondary prevention targets of LDL-C below 55 mg/dL and non-HDL-C below 85 mg/dL, and counts persistently elevated LDL-C of 160-189 mg/dL as a risk enhancer. {AHA_CHOL}{ACCAHA26}{UIC26}")],
 vary="Whether it's measured or calculated, and the lab's report format, can change the number slightly. {AHA_CHOL}",
 moves=["Saturated fat in the diet, inactivity, overweight, tobacco and genetics (such as familial hypercholesterolemia). {AHA_CHOL}"],
 prep=["Ask your clinician whether to fast. The 2026 guideline lists separate fasting and non-fasting triglyceride thresholds. {UIC26}"],
 articles=["apob-lp-a-guide"])

add(id="hdl", name="HDL cholesterol (HDL-C)", aka="HDL", cat="heart", sex="both",
 measures="The cholesterol carried in HDL particles. {AHA_CHOL}",
 ranges=[("none", "The AHA says HDL is not a treatment target and shouldn't be interpreted alone, and we found no source giving a single cited range, so we've left one out. {AHA_CHOL}")],
 vary="Reports usually flag low values using sex-specific cutoffs on the lab's own range. {AHA_CHOL}",
 moves=["Physical activity, healthy weight, avoiding tobacco and a heart-healthy diet are associated with healthier HDL. {AHA_CHOL}"],
 prep=["Ask your clinician whether the lipid panel needs fasting. {UIC26}"],
 articles=["apob-lp-a-guide"])

add(id="triglycerides", name="Triglycerides", aka="TG", cat="heart", sex="both",
 measures="The main fat that circulates in blood after meals. {AHA_CHOL}",
 ranges=[("ref", "The AHA lists under 150 mg/dL as normal. {AHA_CHOL}"),
         ("dp", "2026 ACC/AHA: persistently elevated triglycerides (150 mg/dL or higher fasting, 175 mg/dL or higher non-fasting) count as a risk enhancer, and 1,000 mg/dL or higher raises pancreatitis concern. {UIC26}{ACCAHA26}")],
 vary="Fasting vs non-fasting changes what counts as high. {UIC26}",
 moves=["Age, excess weight, inactivity, smoking, alcohol and refined carbohydrates. {AHA_CHOL}"],
 prep=["Fasting vs non-fasting matters for interpreting this one, so ask which your lab wants. {UIC26}"],
 articles=["apob-lp-a-guide"])

add(id="hscrp", name="hs-CRP (high-sensitivity C-reactive protein)", aka="hsCRP", cat="heart", sex="both",
 measures="A blood marker of low-grade inflammation, made mostly by the liver. {AHA_CRP}",
 ranges=[("dp", "AHA toolkit: a value of 2 mg/L or higher, confirmed on repeat testing, is the level associated with higher cardiovascular risk. Values above 10 mg/L usually reflect an acute process, so repeat when you're well. The 2026 ACC/AHA guideline counts hs-CRP of 2 mg/L or more on more than one occasion as a risk enhancer. {AHA_CRP}{UIC26}")],
 vary="This is a risk-marker threshold, not a diagnosis. {AHA_CRP}",
 moves=["Acute illness, infection or injury can push it up temporarily. {AHA_CRP}"],
 prep=["Avoid testing during an infection or acute illness; repeat once you've recovered if the first result is very high. {AHA_CRP}"],
 articles=[])

add(id="vitamin-d", name="Vitamin D, 25-hydroxy [25(OH)D]", aka="25-OH vitamin D", cat="vitamins", sex="both",
 measures="The main circulating form of vitamin D and the standard marker of vitamin D status. It reflects recent intake from food, supplements and sun. {ODS_D}",
 ranges=[("dp", "NIH Office of Dietary Supplements: below 30 nmol/L (12 ng/mL) is a deficiency risk. 30 to below 50 nmol/L (12 to below 20 ng/mL) is inadequate for some people. 50 nmol/L (20 ng/mL) or higher is adequate for most. Above 125 nmol/L (50 ng/mL) may carry adverse effects. {ODS_D}"),
         ("op", "You'll see higher \"optimal\" targets online. NIH says optimal serum levels haven't been established, and we couldn't find a guideline that sets one, so we don't list a target. {ODS_D}")],
 vary="Assays vary between labs, which NIH lists as a reason it's hard to compare results. {ODS_D}",
 moves=["Season and sun exposure, skin tone, age, body weight, supplements and fortified food all matter. {ODS_D}",
        "It has a half-life of roughly 15 days, so one draw reflects recent weeks, not a lifetime. {ODS_D}"],
 prep=["The NIH fact sheet gives no draw-prep rules, so follow your lab's instructions. {ODS_D}"],
 articles=["vitamin-d-summer-levels"])

add(id="b12", name="Vitamin B12", aka="Cobalamin", cat="vitamins", sex="both",
 measures="A vitamin needed for nerves and red blood cell production. {ML_B12}",
 ranges=[("ref", "MedlinePlus: 299-1054 pg/mL (219-773 pmol/L) is the normal range. Below 299 pg/mL is a possible sign of deficiency, to be confirmed with methylmalonic acid (MMA). {ML_B12}"),
         ("dp", "Other sources cut it differently: NIH ODS says below 200-250 pg/mL is generally subnormal, with MMA checked at 150-399 pg/mL. A 2025 American Family Physician review uses below 180 pg/mL for deficiency and 180-350 pg/mL as borderline needing an MMA. {ODS_B12}{AFP_B12}")],
 vary="This is a good example of cutoffs differing by source. Ask your clinician which they use. {ML_B12}{ODS_B12}{AFP_B12}",
 moves=["Metformin, acid-reducing medicines, GI surgery, pernicious anemia and a vegan diet are associated with lower B12. {ODS_B12}"],
 prep=["MedlinePlus says not to eat or drink for about 6-8 hours before the test, and that some medicines (such as colchicine, H2 blockers and metformin) can affect results. {ML_B12}"],
 articles=[])

add(id="creatinine", name="Creatinine / eGFR", aka="Kidney function", cat="organs", sex="both",
 measures="Creatinine is a waste product from muscle. Kidneys filter it, so it's used (with age and sex) to estimate kidney filtration as eGFR. {ML_CREAT}{NIDDK_CKD}",
 ranges=[("ref", "Men: 0.7-1.3 mg/dL (62-115 umol/L). Women: 0.5-0.95 mg/dL (44-84 umol/L). {ML_CREAT}"),
         ("dp", "NIDDK: chronic kidney disease is diagnosed when eGFR stays below 60 mL/min/1.73 m2, or there are markers of kidney damage like albumin in the urine, for more than 3 months. {NIDDK_CKD}")],
 vary="Creatinine varies with body size and muscle mass; women often run lower. {ML_CREAT}",
 moves=["Muscle mass, size, and some medicines (cimetidine, famotidine, ranitidine, certain antibiotics like trimethoprim) can change creatinine. {ML_CREAT}"],
 prep=["Your provider may ask you to temporarily stop certain medicines, including cimetidine, famotidine, ranitidine and some antibiotics. Tell them everything you take. {ML_CREAT}"],
 articles=[])

add(id="alt", name="ALT (alanine aminotransferase)", aka="Liver enzyme, SGPT", cat="organs", sex="both",
 measures="A liver enzyme that leaks into blood when liver cells are irritated. {ACG17}",
 ranges=[("dp", "The ACG guideline cites upper limits of normal for truly healthy people of about 29-33 IU/L for men and 19-25 IU/L for women, and recommends further evaluation when ALT is above the normal range. {ACG17}")],
 vary="Many labs print wider ranges than those healthy-population limits. Use the one on your report and ask about it. {ACG17}",
 moves=["The ACG evaluation covers viral hepatitis, fatty liver disease, alcohol, hemochromatosis, and prescribed and over-the-counter medicines and supplements. {ACG17}"],
 prep=["A medication and supplement history is part of interpretation, so list everything you take. {ACG17}"],
 articles=[])

add(id="psa", name="PSA (prostate-specific antigen)", aka="Prostate-specific antigen", cat="organs", sex="m",
 measures="A protein made by prostate cells (normal and cancerous). {NCI_PSA}",
 ranges=[("dp", "NCI: PSA above 4.0 ng/mL has traditionally been considered abnormal, though cutoffs from 2.5 (younger men) to 5 (older men) are sometimes used. Finasteride or dutasteride lower PSA, so a lower cutoff may apply. {NCI_PSA}"),
         ("dp", "Testosterone therapy: the Endocrine Society recommends against starting TRT with PSA above 4 ng/mL (or above 3 ng/mL in higher-risk men) without urological evaluation, and says to refer to a urologist if PSA rises by more than 1.4 ng/mL in the first 12 months or exceeds 4.0 ng/mL. {ES18}")],
 vary="There's no single PSA value that separates normal from cancer. {NCI_PSA}",
 moves=["Prostate infection or inflammation or a recent biopsy can raise it for a month or two. Vigorous exercise such as cycling and ejaculation can transiently raise it. {NCI_PSA}"],
 prep=["NCI notes some activities may raise PSA; ask your clinician about avoiding ejaculation and strenuous exercise for about two days beforehand and about waiting after an infection. {NCI_PSA}"],
 articles=["trt-prostate-cancer-risk", "labs-before-and-on-trt"])

# --- Left out (for the report / README) ---
LEFT_OUT = [
 ("Numeric SHBG, free testosterone and HDL ranges", "We couldn't find a standardized range from a source we can cite. The cards explain why and cite what moves each one."),
 ("Reverse T3", "The ATA says reverse T3 measurement doesn't help determine whether hypothyroidism exists in healthy, non-hospitalized people, and we have no citable range."),
 ("Uric acid, homocysteine, folate and IGF-1", "We don't yet have a solid, non-commercial reference source for these."),
 ("\"Optimal\" or longevity ranges", "Not published. Where people debate cut-offs (TSH, vitamin D, HOMA-IR), the card labels it opinion or research only, with a source."),
 ("Reference ranges from commercial lab companies", "We don't use or link them."),
]
