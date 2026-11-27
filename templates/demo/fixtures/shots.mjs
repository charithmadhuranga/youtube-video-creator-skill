// One async function per section id in demo.json. `demo` is the recorder API:
// goto, move, hover, click, type, press, drag, scroll, wait, caption,
// spotlight, mark. Captions/spotlights are timed to the moment you call them.

export async function overview(demo) {
  demo.caption("Every light at a glance", { sub: "Cards show live state from the device" });
  await demo.wait(1.2);
  await demo.spotlight("#lamp1", { label: "Light card" });
  await demo.click("#lamp1 button");
  demo.caption("Tap to switch", { sub: "The glow follows the real output" });
  await demo.click("#lamp2 button");
  await demo.drag("#lamp2 input", { dx: 120 });
  await demo.wait(1.5);
}

export async function settings(demo) {
  await demo.click("nav a[data-p=settings]");
  demo.caption("Rename the controller");
  await demo.type("#name", "living-room");
  await demo.click("#save");
  await demo.spotlight("#saved", { pad: 8 });
  await demo.wait(2);
}
