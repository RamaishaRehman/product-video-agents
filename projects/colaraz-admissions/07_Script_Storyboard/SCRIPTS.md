# Colaraz Admissions: video scripts

> Example output of the script-writer agent for the Colaraz Admissions portal. The machine-readable versions are `tutorial.json` and `onboarding.json` in this folder (`{scene: [[line_id, narration, on-screen cue], ...]}`).

Generated from tutorial.json and onboarding.json. Est. seconds: unchanged lines use the recorded voice length (08_Voiceover/<video>/durations.json); edited lines scale the recorded length by word count; new lines use 2.6 words/sec. Real timing comes from re-running voice/tts.py.

## 1. Student tutorial (scripts/tutorial.json)

### intro

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| i1 | Welcome to Colaraz Admissions: your all-in-one hub for finding the right program, building your profile, and tracking every application. | [Title card] | 8.4 | edited |
| i2 | In this tutorial, we'll go from creating your account to browsing programs and getting help. Let's get started. | [Title card chips] | 6.1 | edited |

### signup

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| s1 | Head to admission dot colaraz dot net. If you're new here, click Sign Up at the bottom of the login page. | [Login page, click Sign Up] | 6.1 | kept |
| s2 | The signup form needs just a few details. Enter your first and last name exactly as they appear on your official documents. | [Type Sarah / Ahmed] | 8.0 | kept |
| s3 | Next, choose your country code and enter your mobile number. | [Open +92 picker, type phone] | 3.9 | kept |
| s4 | Then add your email address. This is where your verification link will be sent. | [Type email] | 4.7 | kept |
| s5 | Don't have an email yet? Tick, I don't have an email address, and you can add one later. | [Point at checkbox] | 4.8 | kept |
| s6 | Create a password with at least eight characters, and confirm it. Use the eye icon to double-check what you typed. | [Type passwords, click eye] | 7.0 | kept |
| s7 | Complete the captcha, then click Signup. | [Point at captcha, Signup] | 2.7 | kept |
| s8 | Prefer one click? You can also sign up with your Google or Facebook account. | [Point at Google / Facebook] | 4.4 | kept |

### login

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| l1 | Coming back later? Simply log in with your email address and password. | [Type email + password] | 4.5 | kept |
| l2 | Tick Remember me to stay signed in on your own computer. | [Click Remember me] | 3.1 | kept |
| l3 | And if you ever forget your password, click Forgot Password. We'll email you a secure reset link that's valid for ten minutes. | [Forgot Password page] | 7.5 | kept |

### dashboard

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| d1 | Once you're in, you land on your Dashboard, your home base. The portal is branded for your institute; here, it's King Saud University. | [Dashboard, expand sidebar] | 8.6 | kept |
| d2 | The sidebar takes you to every section: Profile Setup, My Interests, Personal Preferences, AI Recommendations, Applications, and Scholarships. | [Hover sidebar items] | 10.1 | kept |
| d3 | The Profile Completion card shows how much of your profile is done. Click Complete Now to pick up right where you left off. | [Zoom profile card] | 7.5 | kept |
| d4 | Next to it, you can see your active applications, and how many you've submitted. | [Active applications card] | 4.3 | kept |
| d5 | Further down, Recent Applications shows each application's latest status, while Upcoming Deadlines and the weekly calendar keep key dates in view. | [Scroll to lists + calendar] | 9.1 | edited |
| d7 | Click View all to see every upcoming deadline on one page. | [Click Upcoming Deadlines 'View all →', /deadlines (All Deadlines) page, then back to Dashboard] | 4.2 | new |
| d6 | Up top, the heart opens your shortlist of saved programs, and the graduation cap shows the universities you've selected. | [Open shortlist] | 7.6 | kept |

### profile

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| p1 | Now let's build your profile. Profile Setup is organised into six simple tabs. | [Profile page, tabs] | 5.6 | kept |
| p2 | Personal Details covers your identity, address and contact numbers. Fill in the required fields and click Save. Saving this tab unlocks My Interests and Personal Preferences. | [Scroll form, point Save] | 11.8 | kept |
| p3 | In Education, add each qualification: the institute, level, dates, and your grade or CGPA. | [Education tab] | 7.3 | kept |
| p4 | Skills and Extra Curricular lets you list your skills, languages, and activities like sports, clubs or volunteering. | [Skills tab] | 8.0 | kept |
| p5 | Add any work history in the Experience tab. | [Experience tab] | 2.8 | kept |
| p6 | Under Documents and Tests, upload your mandatory transcripts, and add test scores such as SAT, IELTS or TOEFL. | [Documents tab] | 8.9 | kept |
| p7 | Finally, on Financial Aid, choose Yes if you need aid, or No to skip. A complete profile means better matches. | [Financial Aid tab] | 6.6 | edited |

### interests

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| n1 | Next, open My Interests and answer two quick questions so we can tailor your search. | [Interests page] | 5.5 | kept |
| n2 | Pick the degree level you're aiming for, | [Click Bachelor's] | 2.4 | kept |
| n3 | then choose up to three fields of study. Click Save Interests, and they'll be applied automatically whenever you browse programs. | [Toggle fields, point Save] | 8.0 | kept |

### programs

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| g1 | Personal Preferences is where you explore the full program catalog. | [Programs page] | 4.2 | kept |
| g2 | Search by program, university or field, and narrow things down with filters. | [Type in search] | 5.6 | kept |
| g3 | Every card shows the tuition fee, degree level, intake, deadline and duration at a glance. | [Zoom program card] | 6.8 | kept |
| g4 | Tap the heart to shortlist a program for later. | [Point heart] | 3.2 | kept |
| g5 | Click View Program for the full overview. | [Click View Program] | 2.4 | kept |
| g6 | Here you'll find the application fee, key dates, location, and the admission requirements, such as recommendations and a written essay. | [Scroll details] | 8.6 | kept |
| g7 | When you're ready, click Select to add the program to your selected universities, then Apply Now to start your application. | [Point Select / Apply Now] | 7.3 | kept |

### tracking

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| a1 | AI Recommendations ranks programs around your profile, interests and career goals. Complete your profile to unlock your picks, then re-run matching anytime. | [AI Recommendations] | 10.1 | edited |
| a2 | In Applications, filter by In Progress, Accepted or Rejected, and follow each through six stages. | [Applications] | 7.7 | edited |
| a3 | And Scholarships shows the funding matched to your profile, as soon as your institute makes scholarships available. | [Scholarships] | 6.6 | kept |

### support

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| h1 | Stuck at any point? Click the chat button in the bottom right corner to open the Support Agent. | [Open chat] | 5.2 | kept |
| h2 | Type your question, for example, where do I upload my documents, and press Enter. | [Type question] | 5.5 | kept |
| h3 | The agent points you to the right section, and if something isn't working, just describe the problem to create a support ticket. | [Point at send / ticket hint] | 7.1 | kept |

### outro

| id | Narration | On screen | Est. s | Status |
|---|---|---|---|---|
| o1 | And that's it! Create your account, complete your profile, find your program, and apply, all with Colaraz Admissions. Good luck! | [End card] | 8.2 | edited |

**Tutorial: 44 lines, estimated narration 4:37.7 (278 s)** vs. 4:35.3 currently recorded. Target 4:00 to 4:40.

### Change log vs lines.json

All 43 original ids are kept, in their original scenes and order, with on-screen actions unchanged. Edited lines stay within +/-20% of their recorded length.

| id | Before | After | Change | Why |
|---|---|---|---|---|
| i1 | Welcome to Colaraz Admissions: your all-in-one hub for finding the right university program, building your profile, and tracking every application in one place. | Welcome to Colaraz Admissions: your all-in-one hub for finding the right program, building your profile, and tracking every application. | -17% length | Trimmed to free time for the new Deadlines line. |
| i2 | In this tutorial, we'll go from creating your account all the way to browsing programs and getting help. Let's get started. | In this tutorial, we'll go from creating your account to browsing programs and getting help. Let's get started. | -14% length | Trimmed ('all the way') to free time. |
| d5 | Further down, Recent Applications shows the latest status of each application, while Upcoming Deadlines and the weekly calendar keep important dates in view. | Further down, Recent Applications shows each application's latest status, while Upcoming Deadlines and the weekly calendar keep key dates in view. | -9% length | Tightened; same meaning. |
| d7 | (none) | Click View all to see every upcoming deadline on one page. | new line | NEW. Release notes and QA: Upcoming Deadlines 'View all' opens /deadlines (All Deadlines), visible live. Inserted after d5; needs a short new take in the dashboard recording. |
| p7 | Finally, let us know if you need financial aid. The more complete your profile, the better your matches. | Finally, on Financial Aid, choose Yes if you need aid, or No to skip. A complete profile means better matches. | +11% length | Release notes: Financial Aid is Yes/No, 'select No to skip'. Live tab shows 'Do you need financial aid? Yes / No'. |
| a1 | AI Recommendations ranks programs around your profile, interests and career goals. Complete your profile to unlock your personal picks. | AI Recommendations ranks programs around your profile, interests and career goals. Complete your profile to unlock your picks, then re-run matching anytime. | +16% length | Release notes: re-run AI matching at any time ('then' because the live KSU page is locked until the profile is complete; matches USER_GUIDE.md). |
| a2 | In Applications, track everything you've submitted, filtered by In Progress, Accepted or Rejected. | In Applications, filter by In Progress, Accepted or Rejected, and follow each through six stages. | +15% length | QA flow: applications move through 6 stages (Submitted, Documents, Entry Test, Interview, Offer, Accepted). Live summary cards In Progress / Accepted / Rejected kept. |
| o1 | And that's it! Create your account, complete your profile, find your program, and apply, all with Colaraz Admissions. Good luck with your applications! | And that's it! Create your account, complete your profile, find your program, and apply, all with Colaraz Admissions. Good luck! | -13% length | Trimmed closing to free time. |

Not added (not visible on the live KSU demo account, so not filmable without breaking safety rules): program priority order (in the Start Application wizard), the shortlist's 'Start Application' button (shortlist is empty), scholarship Re-run AI Matching (no scholarships published for KSU).

## 1b. Student tutorial in three parts (tutorial_part1-3.json)

The full tutorial (~4.6 min) is also cut into three videos under 2 minutes each, for faster production and review.
They reuse the tutorial's scene lines, scene file and recordings unchanged; each part has its own voice folder,
timeline and title/up-next cards. Only the opener and closer lines below are new and need script approval.

| Part | Video | Scenes | Plan length |
|---|---|---|---|
| 1 | tutorial_part1 | intro, signup, login, outro | 1:23 |
| 2 | tutorial_part2 | intro, dashboard, profile, outro | 1:51 |
| 3 | tutorial_part3 | intro, interests, programs, tracking, support, outro | 1:57 |

| id | Part | Narration | Cue |
|---|---|---|---|
| i1 | 1 | (unchanged from the full tutorial) | [Title card] |
| i2 | 1 | In this first part, we'll create your account and log in. Let's get started. | [Title card chips] |
| o2 | 1 | That's your account set up! In part two, we'll explore your dashboard and build your profile. | [Up-next card] |
| j1 | 2 | Part two: let's explore your dashboard and build your profile. | [Title card chips] |
| o3 | 2 | Your profile is set! Next up, part three: finding your program. | [Up-next card] |
| k1 | 3 | Part three: find your program, track applications, and get help. | [Title card chips] |
| o1 | 3 | (unchanged from the full tutorial) | [End card] |

## 2. Client onboarding (scripts/onboarding.json)

Audience: admissions directors, IT and marketing leads. Sources: the client's release notes and QA flow summary, a masked crawl of the live portal. No statistics, prices or customer names; King Saud University appears only as the demo tenant.

### hook

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob1 | What if every applicant arrived with a complete profile, the right program in mind, and a clear view of what happens next? | [/dashboard full view, sidebar collapsed; slow push-in on the Profile Completion card] | 8.5 |
| ob2 | Colaraz Admissions gives your institute its own branded student portal, built to make that happen. | [/dashboard: expand sidebar via the chevron so 'KSU / King Saud University / Powered by Colaraz' shows; brand/colaraz-admissions-logo.png lower third] | 5.8 |

### problem

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob3 | Admissions teams know the pattern: students hunting across scattered pages, missing deadlines, and submitting applications with gaps. | [/dashboard: Upcoming Deadlines card, then the weekly calendar row (prev/next week arrows)] | 6.5 |
| ob4 | Colaraz brings the whole journey into one place, from first sign-up to final decision. | [/login: login page, cursor hovers 'Sign Up' link, cut to the signup form (no submit)] | 5.4 |

### portal

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob5 | The portal carries your institute's name, Powered by Colaraz. Here it is running for King Saud University. | [/dashboard: zoom on expanded sidebar header 'King Saud University / Powered by Colaraz', then hover the sidebar items Dashboard to Scholarships] | 6.5 |
| ob6 | Students sign up with email, phone, Google or Facebook, and land on a dashboard showing profile completion, active applications and upcoming deadlines. | [/signup: hover Google / Facebook buttons; cut to /dashboard: Profile Completion card, Active Applications card, Upcoming Deadlines card] | 8.5 |

### profile

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob7 | A guided, six-tab profile collects personal details, education, skills, experience, documents and test scores, and financial aid. | [/profile: click through the tab bar Personal Details, Education, Skills and Extra Curricular, Experience, Documents and Tests, Financial Aid (?tab=preferences); no Save] | 6.5 |
| ob8 | A completion tracker shows students exactly what's left, helping more applications reach you complete. | [/profile: zoom 'Profile Completion 40%' badge; cut to /dashboard Profile Completion card '4 items left to complete' + hover Complete Now] | 5.4 |

### matching

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob9 | Students set their degree level and up to three fields of interest, and your program catalog opens already filtered for them. | [/interests: Study Goals degree chips + 'Choose up to 3' field chips (no Save); cut to /programs showing the ACTIVE FILTERS chip] | 8.1 |
| ob10 | They can search, filter, and open program pages with fees, deadlines and admission requirements. | [/programs: type in search, hover a program card (Tuition Fee, Deadline); click View Program -> /programs/<id> Program Overview: Tuition Fee, Application Fee, Application Deadline, scroll to Admission Requirements] | 5.4 |
| ob11 | AI recommendations rank programs and scholarships against each student's profile and goals, and students can re-run matching at any time. | [/recommendations: header 'Programs picked for your goals' and 'AI-ranked picks built around your career goals, profile and filters'; then sidebar hover Scholarships. Do not linger on the 'Complete your profile' lock card] | 7.7 |

### applications

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob12 | Once they apply, every application is tracked across six stages: Submitted, Documents, Entry Test, Interview, Offer, and Accepted. | [/applications: In Progress / Accepted / Rejected summary cards; animated 6-step stage overlay (Submitted > Documents > Entry Test > Interview > Offer > Accepted), since the demo account has no live applications] | 6.9 |
| ob13 | A deadlines calendar keeps key dates in front of every applicant. | [/dashboard: weekly calendar, click Upcoming Deadlines 'View all' -> /deadlines All Deadlines page] | 4.2 |

### support

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob14 | And when students get stuck, a built-in Support Agent points them to the right section, or opens a support ticket. | [/dashboard: click chat bubble bottom right, Support Agent panel 'Online' with 'create a support ticket' hint; type a question, never send] | 7.7 |

### cta

| id | Narration | On screen (route + element) | Est. s |
|---|---|---|---|
| ob15 | Colaraz Admissions: a branded portal, guided profiles, AI matching and clear tracking, all in one place. | [End card: Colaraz Admissions logo, four benefit chips (Branded portal / Guided profiles / AI matching / 6-stage tracking)] | 6.2 |
| ob16 | Launch your branded admissions portal with Colaraz. | [End card CTA: 'Launch your branded admissions portal with Colaraz', lime #9CC145 on charcoal #2E2728] | 2.7 |

**Onboarding: 16 lines, 265 words, estimated narration 1:41.9 (102 s).** Target 90 to 120 s.

Filming notes: hover only on Save / Select / Apply Now / Sign Up / chat send; the 6-stage stepper (ob12) is an overlay because the demo account has no submitted applications; keep the Sarah Ahmed privacy mask on.
