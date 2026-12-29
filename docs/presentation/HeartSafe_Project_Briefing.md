# HeartSafe Agent — Project Briefing for Building the Presentation

This file is the single source of facts for building a presentation about HeartSafe Agent. Every number here comes
from the project's own results files (final run: 2,001 simulated patients × 90 days, real model outputs). When a
slide needs a fact, take it from this file; do not invent numbers, quotes, partners or clinical outcomes.

Hackathon: WAI Canada Hackathon 2026 · Team #40 · Theme: AI for Good in the Era of Agents · Theme Area 4: AI for
Social Impact (Health, Agriculture & Inclusive Innovation) · Challenge 1: AI for Better & More Equitable Healthcare.

---

## 1. The project in one paragraph

HeartSafe Agent is an equity-aware AI agent that sits on top of existing remote heart-monitoring platforms (such as
Medly from the University Health Network, TELUS Home Health Monitoring and Cloud DX). After a heart-failure
hospitalization, patients in rural and remote communities send daily readings from home. HeartSafe checks whether
each alert rests on reliable data, explains it to the clinician in plain language, tracks every escalation until a
clinician closes it, follows the clinician's instruction through to the patient (and their caregiver or community
health worker), and monitors whether some communities are served worse than others. **It never makes the clinical
decision**: it checks, explains, reminds and follows up; clinicians decide.

**Tagline options:** "From prediction to accountable action." · "Every alert trusted, every escalation closed,
every patient reached." · "A safety and follow-up layer for remote heart-failure care."

---

## 2. The problem

**Facts (with sources, from the abstract):**
- Heart disease is the 2nd leading cause of death in Canada: **57,890 deaths in 2023** (Statistics Canada, 2026).
- Canadians wait a median of **59 days for an MRI** (CIHI, 2025).
- First Nations people have about **2.5×** the cardiovascular disease prevalence of non-First Nations people
  (Anand et al., Lancet 2001, cited in Bresee et al., CMAJ 2014).
- In Ontario, rural patients with stable ischemic heart disease had **29% fewer cardiology visits** than urban
  patients in the year after angiography (Tran et al., Circ CQO 2014).
- Heart disease is the leading cause of death in Mexico (**192,518 deaths in 2024**, INEGI) and in the United States (CDC).

**Three failure points HeartSafe targets:**
1. **Bad data triggers false alarms or hides real problems.** Home readings are often poorly captured: a new scale,
   weight typed in pounds, a misplaced blood-pressure cuff, missed days, a loose ECG lead. AI models are usually
   validated on limited populations and fail silently on new devices or scanners.
2. **Alerts fall through the cracks.** Nobody tracks whether a case was acknowledged, acted on and closed;
   uncertain results, delayed reviews and unresolved referrals quietly stall.
3. **The instruction never reaches the patient.** "Take an extra diuretic" is sent once; nobody checks that the
   patient received it, did it, and got better.

And the communities with the fewest specialists are the least able to catch these failures, so the gaps widen
existing health inequities.

---

## 3. Who it is for (target population)

Adults in rural and remote communities, discharged within the last 14 days after more than 48 hours in hospital for
decompensated heart failure, NYHA class II–IV, able to take readings alone or with a caregiver, monitored 30–90 days.
Excluded (following the published Medly post-discharge trial, NCT03358303): dementia or uncontrolled psychiatric
illness, long-term care, life expectancy under one year, transplant list or ventricular assist device, dialysis.
NYHA class is used because it is assessed at the bedside, without an echocardiogram. Criteria reviewed with
cardiologists.

Simulated screening: **4,400 candidates screened, 2,000 enrolled** (+1 scripted demo patient). Most common reasons
not eligible: discharged more than 14 days ago (1,383), admission under 48 h (380), dementia or uncontrolled
psychiatric illness (259), cannot take readings and no caregiver (241).

---

## 4. How it works — the flow

```
Monitoring platform (daily vitals, symptoms, alerts) ─┐
Wearable single-lead ECG (home) → ECG models ─────────┼─► RELIABILITY CHECK ─► DECISION (accept / repeat / escalate)
Cardiac MRI (regional centre) → segmentation model ───┘          │
                                                                  ▼
                                   ESCALATION (explainable review; emergency level)
                                                                  ▼
                       CLOSING THE LOOP: clinician acknowledges → reviews → resolves
                       → patient notified → confirms → acts → readings checked 24 h later
                                                                  │
EQUITY INVESTIGATION (subgroup gaps → safeguard proposals) ─► ADMINISTRATOR approves ─► back into the rules
```

People in the loop: **nurse** (verifies device changes, takes calls), **clinician** (acknowledges, reviews,
resolves, makes every decision), **administrator** (approves equity safeguards), **patient / caregiver / community
health worker** (confirms and acts on the instruction; logs sleep and breathing).

The abstract's Figure 1 shows this workflow: `docs/abstract/` (rendered in `docs/HeartSafe_Agent_Abstract.pdf`, page 2).

---

## 5. Features in detail

### 5.1 Reliability checks on every alert
- **Implausible values and unit errors** (e.g., 154 kg after 70 kg; weight in pounds; cuff artifact) → ask for a
  repeat reading, no case opened.
- **New scale:** an overnight weight jump with no symptoms → repeat; if it persists, a **nurse calls to verify**.
  Confirmed new scale → readings re-baselined (no false alarm). Same scale → the gain is real → tracked clinical case.
  In the cohort: 97 nurse verifications, 86 confirmed new scales, 11 real weight gains escalated.
- **Alerts that no longer stand** on the corrected data are filtered and logged, never silently dropped.
- **3 days without readings** → outreach task.

### 5.2 ECG: is it reliable, and what does it show?
- **Every recording is checked**, not only on alert days (weekly, on symptom days, and when the agent asks). In the
  cohort: 20,388 recordings checked, 15,492 on days with no platform alert.
- **Unusable recording** (disconnected, noisy, clipped, flat line, model uncertain, unlike the training data) →
  "please record it again" (3,947 such requests on no-alert days).
- **Normal vs abnormal:** a 5-member single-lead ECG ensemble (1D ResNet, PTB-XL lead I), calibrated, with quality
  and device-shift checks.
- **Rhythm named** by a second 3-class model: normal / atrial fibrillation (AF) / other abnormal.
  - **New AF** → reported to the care team once: **critical with symptoms**, caution without (raised to critical if
    symptoms follow).
  - **Known AF** (in the enrollment record) → logged, never reported as new (2,639 known-AF recordings; none
    reported as new).
- **Heart rate from the R-peaks**, checked against the patient's own limits set at enrollment (not a fixed 60/100 bpm).

### 5.3 Emergency level (defined with a cardiologist)
Chest pain or fainting **and** a reliable abnormal ECG at the same time. The patient is told at once: "If you feel
worse, call 911." A clinician must start a **video call within 15 minutes** and records "call 911" or "cancel the
alarm" with a reason. HeartSafe never calls 911 itself.
Cohort: 74 emergencies; median 5.1 minutes to the video call; 90.5% within 15 min, 100% within 30 min; decisions:
58 call 911, 16 cancelled; 78% happened during a true heart-failure episode. Chest pain or fainting without an
abnormal ECG stays critical (167 times).

### 5.4 Cardiac MRI
nnU-Net v2 segmentation of left ventricle, right ventricle and myocardium; volumes and ejection fraction; reliability
checks on image quality, uncertainty maps, scanner shift and plausibility. A flagged result becomes an imaging
review case.

### 5.5 Explainable review (no LLM needed)
Each case shows: why it was flagged, symptoms, patient context (age, community, NYHA, beta-blocker, caregiver),
recent trend, a plain-language summary of the ECG and MRI reports (what the model read, signal/image quality,
uncertainty, whether it was used as evidence, ejection-fraction band), data-quality notes, sleep and breathing, the
follow-up status, and a suggested next step from the program protocol. Written from templates; an optional LLM
(Claude, read-only tools) can reword it but cannot change thresholds, severities or actions. Off by default.

### 5.6 Tracked cases and follow-up watch
- Cases go **created → acknowledged → reviewed → resolved**.
- Deadlines by severity: acknowledge within 15 min (emergency), 4 h (critical), 24 h (caution), 72 h (low).
- Missed deadline → reminder; second miss → backup clinician.
- A **follow-up watch** re-checks every case and patient loop every 2 hours.
- **Only a clinician** can acknowledge, review or resolve. Every action goes into an append-only audit log.

### 5.7 Patient loop (closing the loop to the patient)
After the clinician resolves a case: instruction sent → **confirmed** → **action done** → **readings checked 24 h
later** → loop closed if improved, case reopened if not. If the patient does not confirm in time (2 h critical,
12 h caution), HeartSafe contacts the caregiver, or the community health worker. Only the patient side can confirm.
Cohort: 4,863 loops; 96% of instructions completed vs 76% with one message and no follow-up; confirmed by patient
3,980, community health worker 463, caregiver 404, not reached 16; 1,101 reopened (571 readings did not improve,
333 got worse, 181 instruction not completed, 16 unreachable). **Remote communities: 96% vs 67%.**

### 5.8 Sleep tracker and breathing exercises (patient page)
Motivated by a real need: poor sleep and shallow breathing are common in the weeks after a heart-failure admission or
open-heart surgery.
- Patient logs last night's sleep: hours, times woken, "slept propped up" (orthopnea), "woke up short of breath"
  (paroxysmal nocturnal dyspnea), what kept them awake. A chart compares with **their own usual night**.
- **Breathing exercises** with a paced timer (circle grows on the breath in, shrinks on the breath out): slow
  breathing 4 s in / 6 s out, or with a 2 s hold; 2 or 5 minutes; counted against the care team's plan (3 sessions
  a day by default). Safety notes on the page (sit upright, support the chest when coughing after surgery, stop and
  rest on dizziness, chest pain or more breathlessness).
- **Sleep rule:** worse sleep = each of the last 3 nights at least 1 h below the patient's usual, and on average at
  least 1.5 h below or under 4.5 h → a **low-priority nurse check-in call** (at most one per 21 days), never a
  clinical alert on its own. Breathlessness at night in the sleep log → caution level, the same as the platform.
- Cohort: 318 check-ins + 50 notes on open cases = 5.3 check-ins per 100 patient-months (vs 89.5 clinical cases);
  92% of poor-sleep spells led to a check-in or note; breathing sessions averaged 2.0/day vs a plan of 3.

### 5.9 Equity monitor
Compares groups (remoteness, sex, age, device, scanner vendor) with **bootstrap 95% confidence intervals**; a gap is
flagged only when a group's whole interval is worse than overall; groups under 30 are never flagged. Gaps become
**safeguard proposals with their workload cost** (e.g., a tighter acknowledgement deadline, contacting helpers
earlier); an administrator approves; the cohort is re-run to show what changed.
Gaps found: remote patients miss more reading days (18% vs 10% rural), have more unusable ECGs, and are acknowledged
more slowly; MRI segmentation is less accurate on an unseen scanner vendor (GE) and in patients aged 60+.

---

## 6. Results

### 6.1 HeartSafe vs the monitoring platform alone (simulated cohort)
Same 2,001 patients, nurses and response times in both arms; the only difference is whether HeartSafe sits between
the platform and the care team. 180,090 patient-days; 8,296 platform alert days; 359 true heart-failure episodes.

| Measure | HeartSafe | Platform alone |
|---|---|---|
| Median hours from first alert to acknowledgement (true episodes) | **6.7** | 12.8 |
| Mean hours, remote communities | **11.9** | 32.7 |
| Acknowledged within 24 h (true episodes) | **80%** | 70% |
| True heart-failure episodes escalated | 100% | 100% |
| Alerts caused by faulty readings that reached a nurse | **14%** (86% stopped) | 100% |
| False alarms per 100 patient-months | **60** | 75 |
| Cases resolved within deadline | **97%** | 85% |
| Stalled cases found | **534 of 541** | 0 of 635 |
| Patients who completed the clinician's instruction | **96%** | 76% |
| ... in remote communities | **96%** | 67% |
| Nurse queue items per 100 patient-months | **100** | 107 |
| New-AF episodes reported (median 2 days from onset) | 94% | — |
| Emergencies with a video call within 15 min | 90.5% (median 5.1 min) | — |

Workload note: HeartSafe's queue includes 1.6 scale verifications and 5.3 sleep check-ins per 100 patient-months
and still has fewer items than the platform alone, because faulty-reading alerts are stopped.

### 6.2 Models (held-out data)
| Model | Result |
|---|---|
| ECG normal/abnormal (PTB-XL lead I, 5-member ensemble) | AUROC **0.887**; on a new handheld device (AliveCor, PhysioNet/CinC 2017) **0.672** → why device shift must be checked |
| ECG reliability check | **100%** of injected faults caught (baseline wander, clipping, flat line, noise); 81% of clean ECGs accepted |
| ECG rhythm (AF) | PTB-XL: sensitivity **0.86**, specificity 0.99, AUROC 0.97; new device: 0.76 / 0.96, AUROC 0.97 |
| Heart rate from R-peaks | sinus tachycardia caught 89%, sinus bradycardia 63% |
| Cardiac MRI segmentation (nnU-Net, M&Ms, 170 held-out subjects) | LV Dice **0.89–0.94 on every vendor**, including GE and Canon never seen in training; LVEF error 3.6–5.3 points |
| MRI reliability policy | **92%** of injected faults caught; wrong predictions missed: **9 vs 60** with no check |

Accuracy rises as the least certain ECGs are set aside (accuracy-vs-coverage curve on the Model reliability page).

### 6.3 Honest limits (say these; judges respect them)
- The cohort is **simulated** (platform data are not public); results compare workflows, not clinical outcomes.
  Response times, device fault rates, sleep and exercise habits are documented assumptions, identical in both arms.
- Single-lead ECG: **20 of 49 new-AF reports** were on recordings whose true rhythm was not AF → every report asks
  for confirmation on a 12-lead ECG.
- Public datasets do not record rural or Indigenous status → extending the equity audit to these groups is future
  work with community partners under **OCAP®** principles.
- Not a medical device; not clinically validated.

---

## 7. The demo patient's story (great for a narrative slide)

Demo patient: a 68-year-old woman in a remote community, scripted in the simulation (shown as "DEMO-MARY" in the dashboard).
- **Day 0:** abnormal ECG with no alert → added to her chart for the next review.
- **Day 10:** sleep worse than usual (4.0 h a night vs her usual 6.5 h, waking 3 times) → routine nurse check-in call.
- **Days 20–23:** weight jumps +2.6 kg overnight with no symptoms → repeat requested → nurse asked to verify → nurse
  confirms **a new scale** → readings re-baselined. **The platform alone would have escalated a false alarm for days.**
- **Days 28, 35, 70, 77:** ECG recordings not usable (noise, baseline wander, clipping) → asked to record again.
- **Day 46:** 3 days without readings → outreach.
- **Day 50:** short of breath and breathless lying flat, with an abnormal ECG → **escalated**, tracked case.
- **Day 53:** after the clinician's instruction, readings did not improve → **case reopened** for the care team.
- **Day 54:** cardiac MRI on a GE scanner (one the model never saw) → ejection fraction 59%, but flagged for expert
  review because of scanner shift and uncertainty.
- **Day 55:** loop closed, readings improved.

---

## 8. The dashboard (what each screen shows)

Built with Streamlit. Roles in the sidebar: **Clinician**, **Administrator** (care-team pages), **Patient** (only the
patient's own page). Screenshots are in `docs/demo/screenshots/` (file names below); a captioned 3-minute video is
`docs/demo/heartsafe-demo.mp4`; a GIF tour is `docs/demo/heartsafe-tour.gif`.

| # | Screen | What it shows | Screenshot |
|---|---|---|---|
| 1 | Clinician queue | Open cases most urgent first; counters; follow-up watch | `01-clinician-queue.png` |
| 2 | Case review | Why flagged, symptoms, ECG/MRI in plain words, next step, vitals chart | `02-case-review.png` |
| 3 | Follow-up tab | Deadlines, reminders, patient loop steps | `03-case-followup.png` |
| 4 | Audit log | Every action, who, when | `04-case-audit.png` |
| 5 | Patient journey | Demo patient's readings with every HeartSafe action | `06-patient-journey.png`, `07-journey-actions.png`, `08-journey-cases.png` |
| 6 | Equity audit | Subgroup gaps with 95% CIs; safeguard proposals | `09-equity-gaps.png`, `10-equity-safeguards.png` |
| 7 | Results | HeartSafe vs platform alone; patient loop; heart rhythm; sleep | `11-results.png` … `14-results-sleep.png` |
| 8 | Model reliability | ECG, rhythm, MRI held-out results | `15-models-ecg.png`, `16-models-rhythm.png`, `17-models-mri.png` |
| 9 | How it works | Seven steps on one page | `18-how-it-works.png` |
| 10 | Patient: sleep | Sleep log vs own usual; saving "woke up short of breath" tells the care team | `19-patient-sleep.png`, `20-patient-sleep-saved.png` |
| 11 | Patient: breathing | Paced breathing timer, sessions vs plan, entries | `21-breathing.png` … `24-my-entries.png` |
| 12 | Back to clinician | Patient's sleep and breathing visible to the care team | `25-clinician-sees-sleep.png` |

---

## 9. What makes it different (positioning)

Prior work covers pieces: quality-control agents for image segmentation (e.g., ARGUS), subgroup-aware human–AI
decision allocation (e.g., PecMan), commercial monitoring of deployed imaging AI (e.g., Lattice Health, Aival
Monitor). **HeartSafe unifies trust assessment, equity investigation and closed-loop follow-up across home
monitoring, wearable ECG and imaging AI, along one rural care pathway**, and works on top of platforms already used
in Canada, so it can be added without replacing existing care.

What it means for rural and remote communities:
- concerning findings are less likely to be overlooked, and false alarms from faulty readings are caught;
- scarce specialist and nursing time goes to the cases that need it;
- every escalation ends with a confirmed action by the patient, not only a clinician's note;
- AI performance gaps affecting specific groups are surfaced rather than hidden.

---

## 10. Responsible AI

- The agent never diagnoses; qualified clinicians make all clinical decisions. A named ECG rhythm is reported for
  confirmation on a 12-lead ECG.
- Alert and safety rules were reviewed by a practising cardiovascular anesthesiologist and a practising
  cardiologist, who added diastolic BP, oxygen saturation, orthopnea, paroxysmal nocturnal dyspnea, chest pain,
  syncope, diuretic adherence, post-discharge potassium and creatinine, required nurse verification of device
  changes, and defined the emergency level.
- Permissions enforced in code: only a clinician closes a case; only the patient side confirms an instruction; only
  an administrator approves a safeguard. Every action is in an append-only audit log.
- The LLM (optional) cannot change thresholds, severities or actions.
- Only de-identified public data and simulated data are used.
- Equity work on rural and Indigenous status would be done with community partners under OCAP® principles.

---

## 11. Technology

- **Agent:** Python; rule-based, deterministic policy; SQLite case tracker with audit log and permissions; follow-up
  watch; equity audit with bootstrap CIs; evaluation against a platform-alone baseline. 32 automated tests.
- **Dashboard:** Streamlit + Altair.
- **ECG:** PyTorch 1D ResNet ensembles; datasets PTB-XL (21,799 12-lead ECGs, lead I used) and PhysioNet/CinC 2017
  (AliveCor handheld single-lead ECGs, device-shift test).
- **MRI:** nnU-Net v2 (2D), M&Ms multi-vendor, multi-centre dataset.
- **Compute:** trained on the University of Alberta SDRE cluster (one H200 GPU): ECG models a few minutes each,
  nnU-Net about 1 hour. Trained weights are in the repository, so nobody has to retrain.
- **Optional LLM:** Claude, with read-only tools over the case.

---

## 12. Scalability and future work

- New platforms, sites, devices or cardiac models plug in through a platform adapter and local escalation protocols;
  the reliability, follow-up and equity layers stay the same.
- Future work: pilot with a real platform export; confirm new AF on a second recording before reporting; equity audit
  on rural and Indigenous status with community partners (OCAP®); adapting to Mexico and the US (connectivity,
  privacy rules); clinical validation.

---

## 13. Likely judge questions — with answers

- **"Is this replacing nurses or clinicians?"** No. It never closes a case or makes a clinical decision; it removes
  false alarms, explains cases, and makes sure nothing is forgotten.
- **"Your data are simulated — why trust the results?"** Platform data are not public. The simulation is modelled on
  Medly's published inputs, uses the published trial's inclusion criteria, and every assumption is in one config
  file, identical for both arms. The models themselves are evaluated on real public datasets.
- **"Doesn't this add workload?"** The nurse queue is smaller (100 vs 107 items per 100 patient-months) because
  faulty-reading alerts are stopped, even after adding scale verifications and sleep check-ins.
- **"What about false AF reports?"** 20 of 49 were wrong in the simulation; each asks for a 12-lead confirmation, and
  confirming on a second recording is future work.
- **"Where is the 'agent'?"** It plans and acts across a workflow: decides accept/repeat/escalate, opens and tracks
  cases, sends reminders, contacts helpers, reopens cases, proposes safeguards — within permissions that keep
  decisions with humans.
- **"Why does ECG accuracy drop on the new device?"** AUROC 0.887 → 0.672 on AliveCor recordings: exactly the silent
  failure HeartSafe is designed to catch with device-shift and quality checks.
- **"How does it help Indigenous communities specifically?"** Remote patients benefit most in the simulation
  (instruction completion 96% vs 67%; mean acknowledgement 11.9 vs 32.7 h). Measuring outcomes by Indigenous status
  needs community partnership under OCAP®, which is planned.

---

## 14. Assets available for slides

- `docs/demo/screenshots/*.png` — 24 screenshots, 1440×900 (list in section 8).
- `docs/demo/heartsafe-demo.mp4` — 2:56 captioned walkthrough, no sound (embeds in PowerPoint).
- `docs/demo/heartsafe-tour.gif` — short looping tour.
- `docs/HeartSafe_Agent_Abstract.pdf` — the abstract; page 2 has Figure 1 (workflow diagram).
- `ecg/results/accuracy_vs_coverage.png`, `ecg/results/audit/forest_accuracy.png`,
  `imaging/results/audit/forest_lv_dice.png` — model plots (local copies, from the cluster).
- Dashboard colors: HeartSafe blue `#2a78d6`, platform-alone orange `#eb6834`, critical red `#d03b3b`,
  caution yellow `#fab219`, good green `#0ca30c`, ink `#0b0b0b` / `#52514e`, background `#fcfcfb`.

## 15. Terms (for plain-language slides)

- **NYHA class II–IV:** how much heart failure limits daily activity (II mild, IV severe).
- **Atrial fibrillation (AF):** an irregular heart rhythm that raises stroke and heart-failure risk.
- **Orthopnea / paroxysmal nocturnal dyspnea:** breathless lying flat / waking up breathless at night — warning signs
  of fluid build-up.
- **AUROC:** how well a model separates two groups (1.0 perfect, 0.5 chance).
- **Dice:** overlap between the model's outline of the heart and the expert's (1.0 perfect).
- **LVEF:** left-ventricular ejection fraction, the share of blood pumped out with each beat.
- **Device / scanner shift:** a model meeting data from a device or scanner unlike its training data.
- **Bootstrap 95% CI:** a range that shows how sure we are about a group's average.
