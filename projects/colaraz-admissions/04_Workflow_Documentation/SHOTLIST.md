# Shot list: Colaraz Admissions (KSU live portal)

> Pilot project output (written by the former guide-writer, now product-explorer, agent) for the Colaraz Admissions portal. Screenshot references point to `06_Screenshots/` (masked captures you take yourself; not included in this repo).

Video key: **T** = student tutorial (4–5 min), **O** = client onboarding video (90–120 s), **B** = both.
Base URL: https://admission.colaraz.net. Capture at 1920x1080.

## Safety rules (apply to every shot)
- **HOVER ONLY, never click:** Save Personal Details, Save interests, Add education / Add Skill / Add Language / Add activity / Add experience / Add Test Score, Complete Profile, Select, Apply Now, Visit Website (it opens an external site; hover only), Signup, Login, Send Reset Link, Delete Account, Logout, the Support chat send button / Enter, and the shortlist heart.
- Public pages (S-shots) are filmed headless with a fresh browser (the `signup` and `login` scenes in `05_Screen_Recordings/scenes/tutorial.scenes.js`). Typing the demo persona into fields is fine. Never submit.
- In-app shots use the live tab on port 9333 (recording agent only). Never log out or re-login.
- The privacy MASK must be on: Sarah Ahmed / sarah.ahmed@example.com / 3012345678.
- Do not show: the chatbot error, "Forbidden", loading skeletons ("Loading applications…"), or the generic "Student" name before the mask applies. Wait for the dashboard to fully load before rolling.
- Avoid framing test-data program names (Nice Program, New Nice Program, Software Test Program, Coaching Past, Bachelors in Narcotics, BBAA, "0 Semester" cards). The first 8 cards (BS IT&S, BBA, BIO Informatics, CS, Accounting, Software Engineering, Cyber Security, Finance) are clean. Don't scroll past them.
- Avoid close-ups of the program location (a different country) next to "King Saud University", and of the program detail's "Fall 2024 / Applications Open April 6, 2023" dates. Keep zooms on the fee and deadline cells and the requirement tiles. (See DISCREPANCIES.md.)
- Clicking is safe for: sidebar items, profile tab headers, the sidebar expand arrow, the heart/cap icons in the TOP BAR (they only open panels), interest/filter chips (state is not saved unless Save/Apply is pressed; prefer hover, and revert any toggle), Filters button, View Program, Back to Programs, See all / View all, calendar arrows, the chat bubble, and typing in the chat box (without sending).

---

## S. Public pages: sign up, log in, forgot password

| id | URL / route | What to show (cursor targets by visible text) | ~sec | Video |
|---|---|---|---|---|
| S01 | /login | Establish the login page: logo, "Welcome! Please login". Glide down to the **Sign Up** link in the bottom bar and click it (navigation only). | 6 | T |
| S02 | /signup | "Create your account". Hover the hint "Please enter name exactly as it appears on official documents." Type **Sarah** in First Name and **Ahmed** in Last Name. | 8 | T |
| S03 | /signup | Click the **+92** country picker to open it, close it, then type 301 2345678 in Phone Number. | 5 | T |
| S04 | /signup | Type sarah.ahmed@example.com in Email Address. Hover **I don't have an email address**. | 8 | T |
| S05 | /signup | Type the password into Password and Confirm Password (masked). Click the **eye** icon to reveal, then hide again. | 7 | T |
| S06 | /signup | Hover **I'm not a robot** (don't tick it in the live reCAPTCHA if it challenges), then hover **Signup**. Do NOT click. | 4 | T |
| S07 | /signup | Hover **Google** and **Facebook** under "or continue with". | 4 | T |
| S08 | /login | Type the email and password into the fields. Click the **eye** icon. Hover **Login** (no click). | 5 | T |
| S09 | /login | Tick **Remember me on this computer** (harmless, as the form is not submitted). | 3 | T |
| S10 | /login → /forgot-password | Click **Forgot Password?**. On "Reset your password", type the email. Zoom on "The link expires in 10 minutes." Hover **Send Reset Link**, then **Back to sign in**. | 8 | T |

## D. Dashboard and navigation

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| D01 | /dashboard | Fully loaded dashboard. Greeting "Good evening, Sarah Ahmed". Hold for 2 s. | 4 | B |
| D02 | /dashboard | Click the sidebar edge arrow **›** to expand. Reveal "King Saud University / Powered by Colaraz". Slow zoom on the brand block. | 6 | B |
| D03 | /dashboard | Hover down the sidebar: Dashboard, Profile Setup, My Interests, Personal Preferences, AI Recommendations, Applications, Scholarships. | 9 | T |
| D04 | /dashboard | Zoom on **PROFILE COMPLETION 40%**, "4 items left to complete". Hover **Complete Now**. | 7 | B |
| D05 | /dashboard | Pan to **ACTIVE APPLICATIONS** ("Across 0 universities", "Submitted 0 / 0"). | 4 | T |
| D06 | /dashboard | Pan to **Recent Applications** (hover **See all →**) and **Upcoming Deadlines** (hover **View all →**). | 6 | T |
| D07 | /dashboard | Weekly calendar "November 2026". Click **›** then **‹** to show week navigation. | 5 | T |
| D08 | /dashboard | Click the top-bar **heart** to open the **My Shortlist** panel ("0 saved", "No programs saved yet"), then close it with **×**. | 5 | T |
| D09 | /dashboard | Click the top-bar **graduation cap** to open **Selected Universities** ("Nothing selected yet", "Browse programs →"). Close it. | 5 | T |

## P. Profile Setup

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| P01 | /profile | Page "Complete your profile", Profile Completion bar 40%. Hover across the 6 tab headers: Personal Details, Education, Skills and Extra Curricular, Experience, Documents and Tests, Financial Aid. | 6 | B |
| P02 | /profile | Personal Details: slow scroll through PERSONAL DETAILS, ADDRESS and CONTACT DETAILS (masked values). Stop on the **Save Personal Details** / **Continue to Education** buttons. Hover Save (no click). | 12 | T |
| P03 | /profile?tab=education | Click the **Education** tab. Hover Country, Institute ("Select Country First"), Level of Education, Start Date, Result Status, Grade / CGPA. Hover **Add education**. Show "EDUCATION RECORDS". | 8 | T |
| P04 | /profile?tab=skills | **Skills and Extra Curricular**: hover the skill input + "Advanced" + **Add Skill**, the language input + "Fluent" + **Add Language**, then the Add Activity form. | 8 | T |
| P05 | /profile?tab=experience | **Experience**: hover Job Title, Company / Organization, Total Years Experience, Currently Working Here. Hover **Add experience**. | 4 | T |
| P06 | /profile?tab=documents | **Documents and Tests**: zoom on MANDATORY DOCUMENTS (O level / A level "Click to upload file"). Scroll to Standardized Tests; hover **Test Type**. | 9 | T |
| P07 | /profile?tab=preferences | **Financial Aid**: "Do you need financial aid?" Yes / No. Hover **Complete Profile** (no click). | 6 | T |

## I. My Interests

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| I01 | /interests | Hero "Tell us what you are looking for before you browse", ANSWERED 100% bar. | 5 | B |
| I02 | /interests | Q1 degree level: hover Associate → **Bachelor's** (already selected) → Master's. | 3 | T |
| I03 | /interests | Q2 fields "Choose up to 3": hover across chips (Accounting, Finance & Commerce [selected], Business & Management, Information Technology). Hover **Save interests** and **Browse programs →**. | 8 | T |

## G. Personal Preferences: catalog and program detail

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| G01 | /programs | "Find your perfect program". Catalog with the "All Programs" header and the "55 shown of 55" badge. Hold. | 5 | B |
| G02 | /programs | Click the search bar and type "Software" (don't press Enter if it changes the URL; clear it afterwards). | 6 | T |
| G03 | /programs | Click **Filters** to open the panel: Study Preference chips, Field of Study ("Choose at least 1 and up to 3 fields"). Hover **Apply Filters**, then close the panel without applying. | 7 | T |
| G04 | /programs | Hover the **ACTIVE FILTERS** chip "Accounting, Finance & Commerce ×" and **Clear filters** (no click). Hover the **Profile 40%** and **Shortlisted 0** chips. | 5 | T |
| G05 | /programs | Zoom on the **BS IT&S** card: Tuition Fee PKR 20,000/credit hr, Bachelor's, Fall Intake, Deadline Jan 24, 2027, 8 semesters. | 7 | B |
| G06 | /programs | Hover the **heart** at the card's bottom-left (NO click). | 3 | T |
| G07 | /programs → program detail | Click **View Program** on BS IT&S. "Program Overview" loads. | 3 | B |
| G08 | program detail | Zoom on the key figures row: Tuition Fee, **Application Fee PKR 2,500** + "One fee, however many programs…", Duration, Application Deadline. | 7 | B |
| G09 | program detail | Scroll to Program Details (Academic / Location), then to **Admission Requirements** tiles: Recommendations, Writing, Honors and Awards, Work Experience. | 8 | T |
| G10 | program detail | Hover the "Apply to this program" panel: **Select**, then **Apply Now**, then **Visit Website**. NO clicks. | 7 | B |
| G11 | program detail → /programs | Click **Back to Programs**. | 2 | T |

## A. AI Recommendations

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| A01 | /recommendations | "Programs picked for your goals". Zoom on the AI Recommendations banner: "AI-ranked picks built around your career goals, profile and filters", **Profile required** badge. | 6 | B |
| A02 | /recommendations | Zoom on "Complete your profile to view AI recommendations". Hover **Go to Profile**. | 4 | T |

## R. Applications, Scholarships, Deadlines

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| R01 | /applications | "Track your applications". Hover the summary cards **IN PROGRESS**, **ACCEPTED** and **REJECTED** (clicking a card is safe; it only filters). | 6 | B |
| R02 | /applications | "Your Applications, 0 programs · 0 universities". Keep this short; the empty state is acceptable in the tutorial only. Narration can explain the 6 stages over a chapter-card graphic (stage names from the QA doc). | 4 | T |
| R03 | /scholarships | "Scholarships & Financial Aid, Your matched funding". Empty state "No scholarships are available for this institute yet." Brief. | 4 | T |
| R04 | /dashboard → /deadlines | On the dashboard, click **View all →** in Upcoming Deadlines. The **All Deadlines** page loads. | 5 | T |

## H. Support Agent

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| H01 | /dashboard | Click the green **chat bubble** (bottom-right). The panel "Support Agent, Online, Need help finding something?" opens. | 5 | B |
| H02 | /dashboard | Click the input and type "Where do I upload my documents?". DO NOT press Enter or click send. | 6 | T |
| H03 | /dashboard | Hover the send arrow and the hint "Press Enter to send", then **Clear**. Close the panel with the **×** bubble. Never show the error reply . | 5 | T |

## X. Account menu

| id | URL / route | What to show | ~sec | Video |
|---|---|---|---|---|
| X01 | any in-app page | Click **Logout ▾** (the chevron) to open the menu showing **Logout** and **Delete Account**. Hover each (NO click), then press Esc / click away. If opening the menu is judged risky, hover the button only. | 5 | T |

---

## O. Institution-value b-roll (onboarding video)
Short, clean, slow-moving clips (3–5 s each) for cutting under benefit lines. Use the eased zoom and keep the cursor still or absent unless noted.

| id | Benefit line | URL / route | What to show | ~sec |
|---|---|---|---|---|
| O01 | "Your branded admissions portal" | /dashboard | Expanded sidebar. Slow push-in on **King Saud University / Powered by Colaraz** + KSU badge. | 4 |
| O02 | "Your branded admissions portal" | /dashboard | Wide dashboard with the personalised greeting, lime Profile Completion card and calendar. Slow drift. | 4 |
| O03 | "Guided student profiles" | /profile | Pan across the 6 profile tabs, then the Profile Completion 40% bar in the header. | 5 |
| O04 | "Guided student profiles" | /profile?tab=documents | Mandatory documents slots (O level / A level). Conveys structured, complete submissions. | 4 |
| O05 | "Fewer incomplete applications" | /dashboard | Zoom on "4 items left to complete" + **Complete Now**. | 4 |
| O06 | "Students say what they want up front" | /interests | Degree-level and field chips, with Bachelor's / Accounting highlighted. | 4 |
| O07 | "Your full program catalog, searchable" | /programs | Slow vertical scroll over the first 8 clean cards (stop before the test data), with the "55 shown of 55" badge visible at the start. | 5 |
| O08 | "Transparent fees and requirements" | program detail (BS IT&S) | Key-figures row (Tuition, Application Fee, Deadline), then the Admission Requirements tiles. | 5 |
| O09 | "Apply in a few clicks" | program detail | The "Apply to this program" panel with the cursor hovering **Apply Now** (lime button). No click. | 3 |
| O10 | "AI program & scholarship matching" | /recommendations | The AI Recommendations banner "AI-ranked picks built around your career goals, profile and filters". Crop the frame ABOVE the "Profile required" / "Complete your profile" lines so it doesn't read as locked. | 4 |
| O11 | "Track every application through 6 stages" | /applications | The three summary cards In Progress / Accepted / Rejected. Pair with an animated 6-stage graphic (Submitted → Documents → Entry Test → Interview → Offer → Accepted) built in the edit, since the live account has no applications to show the stepper. | 4 |
| O12 | "Deadlines never missed" | /dashboard | The weekly calendar strip with today highlighted. Click **›** once for motion. | 3 |
| O13 | "Support built in" | /dashboard | The chat bubble opening into the Support Agent panel (H01 framing), with the welcome message only. | 4 |
| O14 | Opening / CTA backdrop | /login (headless) | The Colaraz Admissions login hero (logo, "Welcome Back to Colaraz"). Crop out the hero stat strip (50000+ / 200+ / 40+), since the numbers differ between pages. | 4 |

---

## Totals
- Tutorial / both shots: S01–S10 (10), D01–D09 (9), P01–P07 (7), I01–I03 (3), G01–G11 (11), A01–A02 (2), R01–R04 (4), H01–H03 (3), X01 (1) = **50 shots**, about 4.8 min (288 s) of raw footage before trimming.
- Onboarding-only b-roll: O01–O14 = **14 shots**, about 57 s. The "B" shots above (D01, D02, D04, P01, I01, G01, G05, G07, G08, G10, A01, R01, H01) are also usable in the onboarding video.
- **64 shots in total.**
