// Scenes for one video of this project, recorded by: node recorder/rec-scenes.js <video> [scene ...]
// Written by the recorder agent from 04_Workflow_Documentation/SHOTLIST.md. One scene = one recording file in
// 05_Screen_Recordings/raw/<name>.mp4. Each r.say('<line id>', action) marks the line start, runs the on-screen action,
// then holds until the voice line (or, before the voice exists, the shots.json hold) is done.
//
// Helpers on r:  r.moveTo(target) hover · r.click(target) navigation/tab controls only (never-click labels are refused
// and stop the scene) · r.type(sel, text) into search/text fields, never submitted · r.scroll(dy) · r.wait(ms) ·
// r.pause()/r.resume() cut loading time out of the recording · r.snap(label) masked reference screenshot · r.mark(id)
// Targets: a CSS selector string or a Playwright locator (p.getByText('Dashboard').first(), btn(p, 'Filters')).
// go(r, '/path', 'text that proves the page loaded') navigates off-camera and resumes when the page is ready.
module.exports = ({ go, btn, project, mask }) => ({
  scenes: {
    // live: true = the owner's signed-in Chrome (read-only). live: false = fresh headless browser for public pages.
    overview: {
      name: '01_overview', live: true, async run(r, p) {
        await go(r, '/', 'Dashboard');
        await r.say('d1', async () => { await r.wait(1500); await r.moveTo(p.getByText('Dashboard').first()); });
        await r.snap('dashboard');
      },
    },
  },
});
