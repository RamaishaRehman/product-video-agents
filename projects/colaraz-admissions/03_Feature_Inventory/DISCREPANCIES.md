# Discrepancies: Colaraz Admissions (pilot)

> Docs vs live portal, visible bugs and capture notes found while producing the pilot videos (Nov 2026). Format reference for the product-explorer agent.

- **Support Agent:** sending a message returns an HTML-error reply from the chatbot upstream, even though the panel shows "Online". The videos type a question but never send it.
- **Program filters:** only Study Preference and Field of Study exist (the docs list more). An active field filter doesn't narrow results.
- **Catalog data:** duplicate programs with different fees and deadlines, test programs in production, and some "0 Semester" durations. Film only the first, clean cards.
- **Program detail inconsistencies:** intake and open dates in the past, and a mismatched specialization on at least one program. Some cards show Application Fee where others show Tuition Fee.
- **Locked or empty pages:** AI Recommendations is locked below a profile-completion threshold. Applications and Scholarships may be empty for the demo account, so the onboarding video overlays an animated 6-stage tracker.
- **Naming:** the catalog is the sidebar item "Personal Preferences". There is no Deadlines sidebar item; `/deadlines` is reached via "View all".
- **Profile saving:** only Personal Details has a save button; the other tabs use Add / Back / Continue.
- **Loading states:** the dashboard briefly shows skeletons and a generic default name before data loads. The recorder waits off-camera, and the mask maps the default name to the persona.
- **Tenant data:** the demo tenant's programs show a location, currency and phone defaults that don't match the tenant's branding. Avoid close-ups.
- **Typos:** "Arospace", "Architecure", "Whats App Number". Public-page marketing stats differ between login and forgot-password.
- **Account menu:** "Logout" appears twice, and Verify Email isn't in the menu.
