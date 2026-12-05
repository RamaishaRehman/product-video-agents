// Colaraz Admissions: client onboarding b-roll (pilot project), synced to the onboarding voice lines.
// Run: node recorder/rec-scenes.js onboarding [scene ...]
// READ-ONLY: never clicks Save / Select / Apply / Sign Up submit / chat send / Logout.
// Calm style: few cursor moves, long holds, slow scrolls. Extra b-roll after a line is marked 'broll_Oxx'.
// Live scenes attach to the signed-in tab over CDP; '*_login' and 'cta' are public pages filmed headless.
module.exports = ({ go: goBase, btn, project }) => {
  const TENANT = project.tenant_name;
  const B = project.url;
  const go = (r, urlPath, ready) => goBase(r, urlPath, ready, { settle: 1800 });
  const park = (r, x, y) => r.page.evaluate(([x, y]) => { window.__cur.style.left = x + 'px'; window.__cur.style.top = y + 'px'; }, [x, y]);
  const collapse = async (r, p) => { if (!(await btn(p, 'Expand sidebar').isVisible().catch(() => false))) await p.locator('#sidebar [data-sidebar-toggle]').first().click().catch(() => {}); };
  const broll = async (r, id, fn) => { r.mark(id); await fn(); };

  return { scenes: {
    hook: { name: 'ob_hook', live: true, async run(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION'); await r.pause(); await collapse(r, p); await r.wait(800); await r.resume();
      await r.say('ob1', async () => { await r.wait(2200); await r.moveTo(p.getByText('PROFILE COMPLETION').first()); });
      await r.say('ob2', async () => { await r.wait(600); await r.click(btn(p, 'Expand sidebar')); await r.wait(900); await r.moveTo(p.getByText(TENANT).first()); });
    } },
    problem: { name: 'ob_problem', live: true, async run(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION'); await r.pause(); await collapse(r, p); await r.wait(800); await r.resume();
      await r.say('ob3', async () => { await r.wait(800); await r.moveTo(p.getByText('Upcoming Deadlines').first()); await r.wait(2200); await r.moveTo(p.getByRole('button', { name: /^Mon,/ }).first()); await r.wait(1500); await r.moveTo(p.getByRole('button', { name: /^Sun,/ }).first()); });
      // ob4 is a login/signup line: a calm hold here; the matching footage is ob_problem_login (headless).
      await r.say('ob4', async () => { await r.wait(600); await r.moveTo(p.getByText('PROFILE COMPLETION').first()); });
    } },
    problem_login: { name: 'ob_problem_login', live: false, async run(r, p) {
      await r.pause(); await p.goto(B + '/login', { waitUntil: 'load' }); await p.getByText('Welcome! Please login').waitFor(); await r.wait(1500); await r.resume();
      await r.say('ob4', async () => { await r.wait(1500); await r.moveTo('a[href="/signup"]'); await r.wait(900); await r.click('a[href="/signup"]'); await p.getByText('Create your account').waitFor(); });
      await broll(r, 'broll_S07', async () => { await r.moveTo('a:has-text("Google")'); await r.wait(1500); await r.moveTo('a:has-text("Facebook")'); await r.wait(1500); });
    } },
    portal: { name: 'ob_portal', live: true, async run(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION'); await r.pause(); await collapse(r, p); await r.wait(800); await r.resume();
      await r.say('ob5', async () => { await r.wait(400); await r.click(btn(p, 'Expand sidebar')); await r.wait(500); await r.moveTo(p.getByText(TENANT).first()); await r.wait(1400); for (const n of ['Profile Setup', 'Personal Preferences', 'Applications']) { await r.moveTo(p.locator('#sidebar button', { hasText: n }).first()); await r.wait(300); } });
      await r.say('ob6', async () => { await r.moveTo(p.getByText('PROFILE COMPLETION').first()); await r.wait(2200); await r.moveTo(p.getByText('ACTIVE APPLICATIONS').first()); await r.wait(2200); await r.moveTo(p.getByText('Upcoming Deadlines').first()); });
      await r.pause(); await collapse(r, p); await r.wait(600);
    } },
    profile: { name: 'ob_profile', live: true, async run(r, p) {
      await go(r, '/profile', 'Personal Details');
      await r.say('ob7', async () => { await r.wait(700); for (const t of ['Education', 'Skills and Extra Curricular', 'Experience', 'Documents and Tests', 'Financial Aid']) { await r.click(btn(p, t)); await r.wait(250); } });
      await r.say('ob8', async () => { await r.moveTo(p.getByText(/Profile Completion/i).first()); });
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      await broll(r, 'broll_O05', async () => { await r.moveTo(p.getByText(/items left to complete/).first()); await r.wait(1500); await r.moveTo(btn(p, 'Complete Now')); await r.wait(2500); });
      await go(r, '/profile?tab=documents', 'Standardized');
      await broll(r, 'broll_O04', async () => { await r.moveTo(p.getByText(/O level Certificate/).first()); await r.wait(3500); });
    } },
    matching: { name: 'ob_matching', live: true, async run(r, p) {
      await go(r, '/interests', 'Which degree level');
      // Hover only; no chip toggles and no Save.
      await r.say('ob9', async () => { await r.wait(600); await r.moveTo(btn(p, 'Bachelor’s')); await r.wait(1800); await r.moveTo(btn(p, /Accounting, Finance/, false)); });
      await go(r, '/programs', 'All Programs');
      // Stay on the first (clean) cards.
      await r.say('ob10', async () => { await r.moveTo(p.getByText('Tuition Fee').first()); await r.wait(700); await r.click(btn(p, 'View Program'), 150); await r.pause(); await p.getByText('APPLICATION FEE').first().waitFor({ timeout: 20000 }); await r.wait(1200); await r.resume(); await r.moveTo(p.getByText('APPLICATION FEE').first()); });
      await broll(r, 'broll_O08', async () => { await r.wait(800); await r.moveTo(p.getByText('APPLICATION DEADLINE').first()); await r.wait(1500); await r.scroll(520, 70); await r.moveTo(p.getByText('Admission Requirements').first()); await r.wait(2000); await r.scroll(-520, 70); });
      await broll(r, 'broll_O09', async () => { await r.moveTo(btn(p, 'Apply Now')); await r.wait(3000); });
      await go(r, '/recommendations', 'AI Recommendations');
      await r.say('ob11', async () => { await r.wait(900); await r.moveTo(p.getByText(/Programs picked for your goals/).first()); await r.wait(2200); await r.moveTo(p.getByText(/AI-ranked picks/).first()); });
    } },
    applications: { name: 'ob_applications', live: true, async run(r, p) {
      await go(r, '/applications', 'IN PROGRESS');
      // ob12: clean hold; the editor overlays the 6-stage animation.
      await r.say('ob12', async () => { await r.wait(1200); await r.moveTo(p.getByText('IN PROGRESS').first()); await r.wait(1800); await r.moveTo(p.getByText(/Ready to Submit/).first()); await r.wait(2500); await park(r, 1840, 980); });
      await go(r, '/dashboard', 'PROFILE COMPLETION'); await r.pause(); await collapse(r, p); await r.wait(600); await r.resume();
      await r.say('ob13', async () => { await r.moveTo(p.getByText(/^View all/).first()); await r.wait(400); await r.click(p.getByText(/^View all/).first()); await p.getByText('All Deadlines').first().waitFor({ timeout: 15000 }); });
      await r.wait(1500);
    } },
    support: { name: 'ob_support', live: true, async run(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      await r.pause(); await collapse(r, p);
      await btn(p, 'Open Support Agent').click().catch(() => {}); await r.wait(800);
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      // Type only; NEVER press Enter or the send button.
      await r.say('ob14', async () => { await r.wait(500); await r.click(btn(p, 'Open Support Agent')); await r.wait(500); await r.type('textarea[placeholder^="Ask where"]', 'Where do I upload my documents?', 45); });
      await r.pause(); await p.fill('textarea[placeholder^="Ask where"]', ''); await p.keyboard.press('Escape');
    } },
    cta: { name: 'ob_cta', live: false, async run(r, p) {
      // End-card lines; clean hold of the login hero as a backdrop. Cursor hidden.
      await r.pause(); await p.goto(B + '/login', { waitUntil: 'load' }); await p.getByText('Welcome! Please login').waitFor(); await p.evaluate(() => { window.__cur.style.display = 'none'; }); await r.wait(1500); await r.resume();
      await r.say('ob15', async () => {});
      await r.say('ob16', async () => {});
    } },
  } };
};
