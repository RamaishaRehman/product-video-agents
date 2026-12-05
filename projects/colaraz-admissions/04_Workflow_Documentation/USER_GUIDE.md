# Colaraz Admissions: Student User Guide

> Pilot project output (written by the former guide-writer, now product-explorer, agent) for the Colaraz Admissions portal. Screenshot references point to `06_Screenshots/` (masked captures you take yourself; not included in this repo).

Portal: https://admission.colaraz.net (King Saud University, "KSU", Powered by Colaraz)

This guide describes the portal as it currently appears to a KSU student. Screenshots use the demo persona **Sarah Ahmed**. Some features in the Colaraz release notes are not yet visible on the KSU portal. Those are listed in boxes marked **Coming from the full release** and are not described as live features.

Screenshot paths are relative to this file.

---

## Contents

1. Getting started: sign up, log in, forgot password
2. Finding your way around (sidebar and top bar)
3. Dashboard
4. Profile Setup (6 tabs)
5. My Interests
6. Personal Preferences: the program catalog
7. Program details, Select and Apply Now
8. Shortlist and Selected Universities
9. AI Recommendations
10. Applications
11. Scholarships & Financial Aid
12. Deadlines
13. Support Agent
14. Your account: logout and delete account
15. FAQs and troubleshooting

---

## 1. Getting started

### 1.1 Sign up
Screenshot: `06_Screenshots/signup.png`

1. Go to https://admission.colaraz.net/login and click **Sign Up** at the bottom of the panel (or open `/signup` directly).
2. On **Create your account**, fill in:
   - **First Name** and **Last Name** (required). Enter them exactly as they appear on your official documents.
   - **Phone Number** (required). Pick your country code (default **+92**) and type your mobile number.
   - **Email Address** (required). If you don't have one, tick **I don't have an email address**.
   - **Password** (at least 8 characters) and **Confirm Password**. Click the eye icon to show or hide what you typed.
3. Tick the **I'm not a robot** reCAPTCHA.
4. Click **Signup**.

You can also sign up with **Google** or **Facebook** under "or continue with". **Login** and **Contact Support** links sit at the bottom of the panel.

### 1.2 Log in
Screenshot: `06_Screenshots/login.png`

1. Open https://admission.colaraz.net/login ("Welcome! Please login").
2. Enter your **Email Address** and **Password**. The eye icon shows the password.
3. Complete the reCAPTCHA and click **Login**.
4. Tick **Remember me on this computer** only on your own device.
5. You can also log in with **Google** or **Facebook**.

The bottom bar has **Forgot Password?**, **Sign Up** and **Contact Support**.

If you open a portal page while signed out, you are sent to the login page first. After you log in, you return to the page you wanted.

### 1.3 Forgot password
Screenshot: `06_Screenshots/forgot-password.png`

1. On the login page, click **Forgot Password?**.
2. On **Reset your password**, enter your email address and click **Send Reset Link**.
3. Open the email and follow the link. **The link expires in 10 minutes.**
4. Remembered your password after all? Click **Back to sign in**.

---

## 2. Finding your way around
Screenshot: `06_Screenshots/sidebar_expanded.png`

**Sidebar (left).** Click the small arrow on the sidebar edge to expand or collapse it. When expanded, it shows the institute name (**King Saud University, Powered by Colaraz**) and the **MAIN** menu:

| Menu item | What it is |
|---|---|
| Dashboard | Your home page |
| Profile Setup | Your 6-tab applicant profile |
| My Interests | Your degree level and fields of study |
| Personal Preferences | The program catalog |
| AI Recommendations | AI-ranked programs (unlocked by a complete profile) |
| Applications | Track your applications |
| Scholarships | Scholarships & Financial Aid |

**Top bar (right).**
- **Heart** opens **My Shortlist**, the programs you saved.
- **Graduation cap** opens **Selected Universities**, the programs you selected.
- **Your name / initials** and a **Logout** menu, which holds **Logout** and **Delete Account**.

**Chat bubble (bottom right)** opens the **Support Agent**.

---

## 3. Dashboard
Screenshot: `06_Screenshots/dashboard.png`

The dashboard greets you by name ("Good evening, Sarah Ahmed") and shows:

- **Profile Completion**: your completion percentage and how many items are left (for example "40%, 4 items left to complete"). **Complete Now** opens Profile Setup so you can carry on.
- **Active Applications**: the number of active applications, how many universities they cover ("Across N universities"), and a **Submitted N / N** progress bar.
- **Recent Applications**: your latest applications with their status. **See all →** opens Applications. If you have none yet, it says "No applications yet".
- **Upcoming Deadlines**: deadlines for applications you've started. **View all →** opens the All Deadlines page.
- **Weekly calendar**: the current week (for example "November 2026", Mon–Sun) with today highlighted. Use the **‹ ›** arrows to move between weeks. Deadlines appear here once you start an application.

> **Coming from the full release:** the release notes also describe a **total scholarship value** tile, an **activity feed** and a **Matched Scholarships** list ("Browse all") on the dashboard. These are not shown on the KSU dashboard today.

---

## 4. Profile Setup
Open it from **Profile Setup** in the sidebar, or click **Complete Now** on the dashboard. The page header ("Complete your profile") shows a **Profile Completion** bar. There are six tabs, and each tab has its own URL (`/profile?tab=...`). Fields marked `*` are required.

> **Important:** save **Personal Details** first. Saving this tab unlocks **My Interests** and **Personal Preferences** (the program catalog). A fully complete profile unlocks **AI Recommendations**.

### 4.1 Personal Details (`/profile`)
Screenshot: `06_Screenshots/profile_personal_full.png`

- **Personal details:** Email (filled in from your account), First Name*, Middle Name, Last Name*, Date of Birth*, "Have you ever used any other name?" (Yes/No), Citizenship Status*, Gender*, Country of Birth*, City of Birth*.
- **Address:** Address Line 1*, Address Line 2, Country*, State/Province*, City*, Zip / Postal Code.
- **Contact details:** Tel Number, Mobile Number* (with country code), WhatsApp Number* (with country code).
- Buttons: **Save Personal Details** and **Continue to Education**.

### 4.2 Education (`?tab=education`)
Screenshot: `06_Screenshots/profile_education_full.png`

Add each qualification in the **Add Education** form:
- Country*, Institute* (pick a country first), Level of Education*, State / Province*, City* (pick a state first), Subjects / Program, Start Date*, End Date, Result Status*, Grade / CGPA*.
- Click **Add education** to add the record to **Education Records** below. **Clear** empties the form.
- You can add several records and remove any of them individually.
- Buttons: **Back** and **Continue to Skills**.

### 4.3 Skills and Extra Curricular (`?tab=skills`)
Screenshot: `06_Screenshots/profile_skills_full.png`

- **Your Skills*** (required): type a skill, choose a level (for example *Advanced*), then press Enter or click **Add Skill**.
- **Languages**: type a language, choose a level (for example *Fluent*), then click **Add Language**.
- **Extra Curricular Activities** (sports, community service, leadership roles, clubs, volunteering): Activity Name*, Role / Position*, Description / Achievements*, then **Add activity**. Your entries appear under **Activity Records**.
- Buttons: **Back** and **Continue to Experience**.

### 4.4 Experience (`?tab=experience`)
Screenshot: `06_Screenshots/profile_experience_full.png`

- **Add Experience**: Job Title*, Company / Organization*, Total Years Experience*, Industry, Area of Expertise, Currently Working Here (Yes/No), then **Add experience**.
- Your entries appear under **Experience Records** and can be removed individually.
- Buttons: **Back** and **Continue to Documents**.

### 4.5 Documents and Tests (`?tab=documents`)
Screenshot: `06_Screenshots/profile_documents_full.png`

- **Mandatory documents\***: *Matriculation Transcript and Certificate – O level Certificate* and *Intermediate Transcript or Certificate – A Level Certificate*. Click **Click to upload file** for each one.
- **Additional documents (optional)**: **Click to upload additional documents**.
- **Standardized Tests** (SAT, IELTS, TOEFL, etc.): choose a **Test Type***, enter the score details, then click **Add Test Score**. Your scores appear under **Test Records**.
- Buttons: **Back** and **Continue to Financial Aid**.

### 4.6 Financial Aid (`?tab=preferences`)
Screenshot: `06_Screenshots/profile_financial_full.png`

- **Do you need financial aid?\*** Answer Yes or No. Choosing **No** skips the section.
- Buttons: **Back** and **Complete Profile**. Completing all tabs brings your profile to 100% and unlocks AI Recommendations.

> **Coming from the full release:** the QA document describes a **Save Draft** button on every tab and university-specific document slots. On the KSU portal, only Personal Details has its own save button (**Save Personal Details**). The other tabs use **Add …** buttons and **Continue**, and the last tab ends with **Complete Profile**.

---

## 5. My Interests (`/interests`)
Screenshot: `06_Screenshots/interests.png`

My Interests asks two quick questions and keeps your answers on file. **Personal Preferences** then opens with these filters already applied. The **Answered** bar shows your progress.

1. **Which degree level are you aiming for?\*** Pick one: Associate, Bachelor's, Doctorate, Master's or Professional Certifications.
2. **Which fields interest you?** Choose up to 3 from the list (for example Accounting, Finance & Commerce; Business & Management; Engineering & Technology; Information Technology; Medical & Bio Sciences).
3. Click **Save interests**. The button stays inactive until you change something. **Browse programs →** takes you to the catalog.

---

## 6. Personal Preferences: the program catalog (`/programs`)
Screenshot: `06_Screenshots/programs.png`

The page title reads "Find your perfect program".

- **Search bar**: "Search programs, universities, or fields…".
- **Filters** button (shows how many filters are active). It opens a panel with:
  - **Study Preference**: Associate, Bachelor's, Doctorate, Master's, Professional Certifications.
  - **Field of Study**: choose at least 1 and up to 3 fields.
  - **Apply Filters** and **Clear all**.
- **Profile** chip: your profile completion (for example 40%).
- **Shortlisted** chip: the number of programs you've saved.
- **Active Filters** row: each filter appears as a chip with **×**. Use **Clear filters** to reset them all.
- **All Programs**: the program catalog, with a count such as "55 shown of 55".

**Program cards** show:
- Program name, university (King Saud University) and location.
- **Tuition Fee** (for example "PKR 20,000/credit hr" or "PKR 25,000/sem").
- Tags for degree level (Bachelor's), intake (Fall / Spring Intake), deadline (for example "Deadline Jan 24, 2027") and duration (for example "8 semesters").
- **Heart** (bottom left) adds the program to your shortlist.
- **View Program** opens the full program page.
- **Select** adds the program to your Selected Universities.

> **Coming from the full release:** the QA document also lists filters for location, budget, institute type, intake and "scholarships only". The KSU portal currently offers Study Preference and Field of Study only.

---

## 7. Program details, Select and Apply Now
Screenshot: `06_Screenshots/view_program.png`

Click **View Program** on any card to open **Program Overview**:

- **Header**: university, program name, degree level and intake tags, and location.
- **Key figures**: **Tuition Fee**, **Application Fee** (for example **PKR 2,500**, "One fee, however many programs you apply to at this university and degree level"), **Duration**, **Application Deadline**.
- **Program Details**: Academic (degree level, specialization, duration), Intake & Dates (intake, applications open, deadline) and Location (country, state/province, city).
- **Admission Requirements** ("Your application includes"), for example **Recommendations** (at least 2 required), **Writing** (a written essay is required), **Honors and Awards** (at least one required) and **Work Experience** (part of your application).
- **Apply to this program** panel ("select the program, then start your application"):
  - **Select** adds the program to **Selected Universities** (graduation cap in the top bar).
  - **Apply Now** starts your application. The application fee shown above applies.
  - **Visit Website** opens the institute's website.
- **Back to Programs** returns you to the catalog.

---

## 8. Shortlist and Selected Universities
Screenshots: `06_Screenshots/shortlisted.png`, `06_Screenshots/selected_unis.png`

- **My Shortlist** (heart in the top bar): a side panel listing the programs you saved with the heart on a program card or an AI recommendation. It shows "N saved". When it's empty, it reads "No programs saved yet". Close it with **×**.
- **Selected Universities** (graduation cap in the top bar): a dropdown listing the programs you chose with **Select**. When it's empty, it reads "Use Select on a program card to add it here" and offers **Browse programs →**.

> **Coming from the full release:** the QA document describes a shortlist drawer that groups programs by university, with **Remove / Clear** and a **Start Application for N Programs** button. That button opens a multi-step application wizard: Personal Details, Education, Skills, Work Experience, Supporting Documents, Program Preferences, Standardized Testing, Activities, Program Priority (top 3), University Requirements, Application Essay, Recommendations, Application Fee, then Review & Submit, which returns an Application ID. None of this could be checked on the KSU portal with an empty shortlist, so it is not described here as live.

---

## 9. AI Recommendations (`/recommendations`)
Screenshot: `06_Screenshots/recommendations.png`

The page title is "Programs picked for your goals". It shows AI-ranked picks built around your career goals, profile and filters. It has the same search bar, Filters panel, Profile and Shortlisted chips, and Active Filters row as the catalog.

**How to unlock it:** while your profile is incomplete, the page shows a **Profile required** badge and the message "Complete your profile to view AI recommendations", with a **Go to Profile** button. Complete all six Profile Setup tabs to unlock it. On some Colaraz portals, you must also verify your email address.

> **Coming from the full release:** once unlocked, the docs describe recommendation cards with an **AI MATCH %**, the ability to apply directly from a recommendation, setting a **priority order** for your choices, and **re-running AI matching** at any time.

---

## 10. Applications (`/applications`)
Screenshot: `06_Screenshots/applications.png`

"Track your applications":

- Three **summary cards**: **In Progress**, **Accepted** and **Rejected**, each with a count. Click a card to filter the list below.
- **Your Applications**: shows "N programs · N universities" and the applications in the chosen category. If a category is empty, it reads "No applications in this category. Choose another summary card to view its applications."

According to the QA document, each application card shows a progress **stepper** (Submitted → Under Review → Interview → Accepted). **View Application** opens a **Status** tab ("stage n of 6" with a percentage) and an **Overview** tab (a read-only copy of what you submitted).

**The 6 application stages:**

| # | Stage | What it means |
|---|---|---|
| 1 | Submitted | Your application has been received |
| 2 | Documents | Your documents are checked: *Verified*, or *Open for Re-upload* if something needs replacing |
| 3 | Entry Test | The entry test stage |
| 4 | Interview | The interview stage |
| 5 | Offer | You receive an offer and can accept or decline it |
| 6 | Accepted | Admission confirmed |

> **Note:** the demo account has no applications, so the stepper and the View Application screen have not been seen on the KSU portal. The descriptions above come from the client QA document.

---

## 11. Scholarships & Financial Aid (`/scholarships`)
Screenshot: `06_Screenshots/scholarships.png`

"Your matched funding" lists scholarships matched to your profile once your institute publishes them. At KSU, the page currently reads: "No scholarships are available for this institute yet." On some Colaraz portals, scholarships also require a verified email.

> **Coming from the full release:** the docs describe scholarship **KPI tiles**, category chips (Merit, Need-based, Research, Government, Favorites), search, **AI Recommendations** with **Re-run AI Matching**, expandable scholarship cards, favourites, **Apply Now**, and a link to Financial Aid.

---

## 12. Deadlines (`/deadlines`)
Screenshot: `06_Screenshots/deadlines.png`

Open it from **View all →** in the dashboard's Upcoming Deadlines card. **All Deadlines** ("Stay on top of all your important dates and deadlines") lists every upcoming application deadline. Deadlines appear after you start an application. Until then, it reads "No upcoming application deadlines."

---

## 13. Support Agent
Screenshot: `06_Screenshots/support_agent.png`

1. Click the green **chat bubble** in the bottom-right corner.
2. The **Support Agent** panel opens ("Need help finding something?").
3. Type a question in the box, for example "Where do I upload my documents?", and press **Enter** to send.
4. The agent tells you where to find applications, profile settings, scholarships and other sections. If something is broken, describe the problem and it can **create a support ticket**.
5. **Clear** empties the conversation. Click **×** to close the panel.

You can also use **Contact Support** at the bottom of the login and signup pages.

> **Known issue (KSU portal, at the time of writing):** the Support Agent may reply with an error ("The chatbot upstream returned an HTML error page…"). If this happens, use **Contact Support** on the login page instead.

---

## 14. Your account

Open the **Logout ▾** menu next to your name in the top bar:
- **Logout** signs you out.
- **Delete Account** permanently deletes your account and data. You will be asked to confirm. **This cannot be undone.**

On some Colaraz portals, this menu also shows **Verify Email** while your email is still unverified.

---

## 15. FAQs and troubleshooting

**My Interests or Personal Preferences won't open.**
Save **Personal Details** in Profile Setup first. Saving it unlocks both sections.

**AI Recommendations says "Profile required".**
Complete all six Profile Setup tabs and click **Complete Profile** on the Financial Aid tab. Check the Profile Completion card on the dashboard to see how many items are left. On some portals, you also need a verified email.

**The catalog shows programs I didn't expect, or too few programs.**
Your saved interests are applied as filters automatically. Check the **Active Filters** row and click **×** on a chip, or **Clear filters**, to widen the search.

**What's the difference between the heart and Select?**
The heart saves a program to **My Shortlist** to look at later. **Select** adds it to **Selected Universities**, the programs you intend to apply to.

**How much does applying cost?**
The program page shows the **Application Fee** (for example PKR 2,500). It is "one fee, however many programs you apply to at this university and degree level".

**My reset link doesn't work.**
Reset links expire after 10 minutes. Request a new one from **Forgot Password?**.

**I don't have an email address.**
Tick **I don't have an email address** when signing up. You can add an email later. Some features (such as scholarships on some portals) need a verified email.

**Scholarships is empty.**
Your institute hasn't published scholarships yet. Check back later.

**Deadlines and calendar are empty.**
Deadlines appear once you start an application.

**The Support Agent shows an error.**
This is a known issue on the KSU portal. Use **Contact Support** on the login page.

**I want to delete my account.**
Go to **Logout ▾ → Delete Account** and confirm. This is permanent.
