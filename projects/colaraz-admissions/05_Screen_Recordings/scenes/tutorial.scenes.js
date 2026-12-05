// Colaraz Admissions: student tutorial scenes (pilot project). Run: node recorder/rec-scenes.js tutorial [scene ...]
// signup / login are PUBLIC pages in a fresh headless Chrome with demo persona data: NEVER submits (no Signup, no Login,
// no Send Reset Link). The other scenes run in the user's signed-in tab and are READ-ONLY: never click Save / Select /
// Apply / Verify / Delete / Logout (r.click refuses them anyway).
module.exports = ({ go, btn, project, mask, TEST_DATA_SOURCE }) => {
  const B = project.url;
  const P = mask.persona; const PW = P.demo_password || 'DemoPass@2026';

  const APP = {
    async dashboard(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      await r.say('d1', async () => { await r.wait(2500); await r.click(btn(p, 'Expand sidebar')); });
      await r.say('d2', async () => { for (const n of ['Profile Setup', 'My Interests', 'Personal Preferences', 'AI Recommendations', 'Applications', 'Scholarships']) { await r.moveTo(p.locator('#sidebar button', { hasText: n }).first()); await r.wait(250); } });
      await r.say('d3', async () => { await r.click(p.locator('#sidebar [data-sidebar-toggle]')); await r.moveTo(p.getByText('PROFILE COMPLETION').first()); await r.wait(900); await r.moveTo(btn(p, 'Complete Now')); });
      await r.say('d4', async () => { await r.moveTo(p.getByText('ACTIVE APPLICATIONS').first()); await r.wait(1200); await r.moveTo(p.getByText('Submitted').first()); });
      await r.say('d5', async () => { await r.moveTo(p.getByText('Recent Applications').first()); await r.wait(1500); await r.moveTo(p.getByText('Upcoming Deadlines').first()); await r.wait(1200); await r.moveTo(p.getByRole('button', { name: /^Mon,/ }).first()); await r.wait(500); await r.moveTo(p.getByRole('button', { name: /^Sun,/ }).first()); });
      // d7: Upcoming Deadlines 'View all' is navigation only -> /deadlines. Return to the dashboard off-camera.
      await r.say('d7', async () => { await r.moveTo(p.getByText(/^View all/).first()); await r.wait(500); await r.click(p.getByText(/^View all/).first()); await p.getByText('All Deadlines').first().waitFor({ timeout: 15000 }); await r.moveTo(p.getByText('All Deadlines').first()); });
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      await r.say('d6', async () => { await r.wait(300); await r.click(p.getByRole('button', { name: /^Shortlisted programs/ }).first()); await r.wait(1600); await p.keyboard.press('Escape'); await r.wait(300); if (await p.getByText('My Shortlist').first().isVisible().catch(() => false)) { await p.mouse.click(700, 1040); await r.wait(500); } await r.moveTo(btn(p, 'Selected universities')); });
      await p.keyboard.press('Escape');
    },
    async profile(r, p) {
      await go(r, '/profile', 'Personal Details');
      await r.say('p1', async () => { await r.wait(600); for (const t of ['Education', 'Skills and Extra Curricular', 'Experience', 'Documents and Tests', 'Financial Aid']) { await r.moveTo(btn(p, t)); await r.wait(100); } });
      // Hover only: 'Save Personal Details' is never clicked.
      await r.say('p2', async () => { await r.moveTo(p.getByText('Date of Birth').first()); await r.wait(1200); await r.scroll(420); await r.moveTo(p.getByText('Address Line 1').first()); await r.wait(1000); await r.scroll(500); await r.moveTo(btn(p, 'Save Personal Details')); });
      await r.say('p3', async () => { await r.scroll(-1500, 10, 250); await r.click(btn(p, 'Education')); await r.wait(1200); await r.moveTo(p.getByText('Level of Education').first()); await r.wait(900); await r.moveTo(p.getByText(/Grade \/ CGPA/).first()); });
      await r.say('p4', async () => { await r.scroll(-1500, 10, 250); await r.click(btn(p, 'Skills and Extra Curricular')); await r.wait(1000); await r.moveTo(p.getByText('YOUR SKILLS').first()); await r.wait(700); await r.moveTo(p.getByText('LANGUAGES').first()); await r.wait(700); await r.moveTo(p.getByText('EXTRA CURRICULAR ACTIVITIES').first()); });
      await r.say('p5', async () => { await r.scroll(-1500, 10, 250); await r.click(btn(p, 'Experience')); await r.wait(900); await r.moveTo(p.getByText('Job Title').first()); });
      await r.say('p6', async () => { await r.scroll(-1500, 10, 250); await r.click(btn(p, 'Documents and Tests')); await r.wait(1000); await r.moveTo(p.getByText(/O level Certificate/).first()); await r.wait(1200); await r.moveTo(p.getByText('Standardized Tests').first()); });
      await r.say('p7', async () => { await r.scroll(-1500, 10, 250); await r.click(btn(p, 'Financial Aid')); await r.wait(1000); await r.moveTo(p.getByText('Do you need financial aid?').first()); });
    },
    async interests(r, p) {
      await go(r, '/interests', 'Which degree level');
      await r.say('n1', async () => { await r.wait(1200); await r.moveTo(p.getByText('Study Goals').first()); });
      await r.say('n2', async () => { await r.moveTo(btn(p, 'Master’s')); await r.wait(300); await r.moveTo(btn(p, 'Bachelor’s')); });
      // Toggling chips is local UI state only; we never press Save, and reload discards it.
      await r.say('n3', async () => { await r.click(btn(p, 'Information Technology')); await r.click(btn(p, 'Business & Management')); await r.wait(600); await r.moveTo(btn(p, /Save interests/i, false)); });
    },
    async programs(r, p) {
      await go(r, '/programs', 'All Programs');
      await r.say('g1', async () => { await r.wait(1500); await r.moveTo(p.getByText('All Programs').first()); });
      await r.say('g2', async () => { await r.type('input[placeholder^="Search programs"]', 'Computer', 70, true); await r.pause(); await p.getByText(/^Loading/).first().waitFor({ state: 'hidden', timeout: 15000 }).catch(() => {}); await r.wait(1200); await r.resume(); await r.wait(1500); await r.pause(); await p.fill('input[placeholder^="Search programs"]', ''); await p.getByText('BS IT&S').first().waitFor({ timeout: 15000 }).catch(() => {}); await r.wait(1500); await r.resume(); await r.moveTo(btn(p, /^Filters/, false)); });
      await r.say('g3', async () => { const card = p.getByText('Tuition Fee').first(); await r.moveTo(card); await r.wait(900); await r.moveTo(p.getByText(/Deadline /).first()); await r.wait(700); await r.moveTo(p.getByText(/semesters/).first()); });
      // Shortlist heart: hover only.
      await r.say('g4', async () => { await r.moveTo(p.locator('button[class*="h-[30px] w-[30px]"]').first()); });
      await r.say('g5', async () => { await r.click(btn(p, 'View Program'), 150); await r.pause(); await p.getByText('APPLICATION FEE').first().waitFor({ timeout: 20000 }); await r.wait(1200); await r.resume(); });
      await r.say('g6', async () => { await r.wait(600); await r.moveTo(p.getByText('APPLICATION FEE').first()); await r.wait(1500); await r.moveTo(p.getByText('APPLICATION DEADLINE').first()); await r.wait(900); await r.scroll(520); await r.moveTo(p.getByText('Admission Requirements').first()); });
      // Select / Apply Now: hover only.
      await r.say('g7', async () => { await r.scroll(-520); await r.moveTo(btn(p, 'Select')); await r.wait(1600); await r.moveTo(btn(p, 'Apply Now')); });
    },
    async tracking(r, p) {
      await go(r, '/recommendations', 'AI Recommendations');
      await r.say('a1', async () => { await r.wait(800); await r.moveTo(p.getByText(/Programs picked for your goals/).first()); await r.wait(2500); await r.moveTo(p.getByText(/AI-ranked picks/).first()); });
      await go(r, '/applications', 'IN PROGRESS');
      await r.say('a2', async () => { await r.moveTo(p.getByText('IN PROGRESS').first()); await r.wait(700); await r.moveTo(p.getByText('ACCEPTED').first()); await r.wait(700); await r.moveTo(p.getByText('REJECTED').first()); await r.wait(700); await r.moveTo(p.getByText('Your Applications').first()); });
      // a3: film /scholarships only if no error banner and no test-data records are in the viewport; else hover the sidebar item on Applications.
      let clean = false;
      for (let i = 0; i < 3 && !clean; i++) {
        await go(r, '/scholarships', 'Scholarships & Financial Aid', { stay: true }); await r.wait(2500);
        clean = await p.evaluate(src => { const bad = new RegExp('Network Error|Retry|' + src, 'i'); const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
          for (let n; (n = w.nextNode());) { if (!bad.test(n.nodeValue)) continue; const e = n.parentElement; const b = e.getBoundingClientRect(); const cs = getComputedStyle(e); if (b.width && b.top < innerHeight && b.bottom > 0 && cs.visibility !== 'hidden' && !e.closest('[data-hid]')) return false; } return true; }, TEST_DATA_SOURCE);
        console.log('  scholarships clean?', clean);
      }
      if (clean) { await r.resume(); await r.wait(600); await r.say('a3', async () => { await r.moveTo(p.getByText(/Discover funding opportunities/).first()); await r.wait(2000); await r.moveTo(p.getByText(/TOTAL SCHOLARSHIPS/).first()); }); }
      else { await go(r, '/applications', 'IN PROGRESS'); await r.say('a3', async () => { await r.click(btn(p, 'Expand sidebar')); await r.wait(600); await r.moveTo(p.locator('#sidebar button', { hasText: 'Scholarships' }).first()); }); await r.pause(); await p.locator('#sidebar [data-sidebar-toggle]').first().click().catch(() => {}); }
    },
    async support(r, p) {
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      // Type the question but NEVER send it (no Enter, no send button).
      await r.pause();
      await btn(p, 'Open Support Agent').click().catch(() => {}); await r.wait(800);
      await go(r, '/dashboard', 'PROFILE COMPLETION');
      await r.say('h1', async () => { await r.wait(1500); await r.click(btn(p, 'Open Support Agent')); });
      await r.say('h2', async () => { await r.type('textarea[placeholder^="Ask where"]', 'Where do I upload my documents?', 60); });
      await r.say('h3', async () => { await r.moveTo(p.getByText('Press Enter to send').first()); }, 1500);
      await r.pause(); await p.fill('textarea[placeholder^="Ask where"]', ''); await p.keyboard.press('Escape');
    },
  };
  const ORDER = { dashboard: '04', profile: '05', interests: '06', programs: '07', tracking: '08', support: '09' };

  return { scenes: {
    signup: { name: '02_signup', live: false, async run(r, p) {
    await r.pause(); await p.goto(B + '/login', { waitUntil: 'load' });
    await p.getByText('Welcome! Please login').waitFor(); await r.wait(1500); await r.resume();
    await r.say('s1', async () => { await r.wait(2500); await r.click('a[href="/signup"]'); await p.getByText('Create your account').waitFor(); });
    await r.say('s2', async () => { await r.type('input[name=firstName]', P.first_name); await r.type('input[name=lastName]', P.last_name); });
    await r.say('s3', async () => { await r.click(`button:has-text("${project.signup_country_code || '+1'}")`, 250, 400); await r.wait(900); await p.keyboard.press('Escape'); await r.type('input[name=phone]', P.phone, 40, true); });
    await r.say('s4', async () => { await r.type('input[name=email]', P.email, 45, true); });
    await r.say('s5', async () => { await r.moveTo('input[name=noEmail]'); });
    await r.say('s6', async () => {
      await r.type('input[name=password]', PW, 55, true); await r.type('input[name=confirmPassword]', PW, 55, true);
      const eye = p.locator('input[name=password]').locator('xpath=following::button[1]'); await r.click(eye);
    });
    // Hover only: the captcha and the Signup submit button are never clicked.
    await r.say('s7', async () => { await r.moveTo(p.locator('iframe[title*="reCAPTCHA"]').first(), 400); await r.wait(500); await r.moveTo('button[type=submit]', 400); });
    await r.say('s8', async () => { await r.moveTo('a:has-text("Google")'); await r.wait(1200); await r.moveTo('a:has-text("Facebook")'); });
    } },
    login: { name: '03_login', live: false, async run(r, p) {
    await r.pause(); await p.goto(B + '/login', { waitUntil: 'load' });
    await p.getByText('Welcome! Please login').waitFor(); await r.wait(1200); await r.resume(); await r.wait(800);
    await r.say('l1', async () => { await r.type('input[name=email]', P.email, 40, true); await r.type('input[name=password]', PW, 55, true); });
    await r.say('l2', async () => { await r.click('input[name=rememberMe]'); });
    // Forgot Password: hover 'Send Reset Link', never click it.
    await r.say('l3', async () => { await r.click('a[href="/forgot-password"]'); await p.getByText('Reset your password').waitFor(); await r.wait(600); await r.moveTo(p.locator('input[name=email]')); await r.wait(500); await r.moveTo(p.getByRole('button', { name: 'Send Reset Link' })); });
    await r.wait(600);
    } },
    ...Object.fromEntries(Object.entries(APP).map(([k, run]) => [k, { name: `${ORDER[k]}_${k}`, live: true, run }])),
  } };
};
