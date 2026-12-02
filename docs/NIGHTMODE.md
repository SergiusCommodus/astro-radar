# Launch night mode

A full screen, dark, calm view for the minutes around a launch the visitor can see. Part A of the 24 hour run (December 2026), branch
`nightmode`. Code: `src/night.js` (the view and its rules, `NM`), `src/night.css`, the hooks in `src/lookup.js` (`LU`, `night()`,
`auto()`), the button in `launch_pages.py` (`#nmGo`), `window.sawInit` in `src/logbook.js`. Tests: `tests/night.test.mjs` (the rules, in
Node) and `tests/night.cjs` (the view in Chromium as an Android phone and, with `BROWSERS=webkit`, WebKit as an iPhone 13).

## What it does

- **When.** On an upcoming launch page with a pad position. It opens by itself from 30 minutes before liftoff to 15 after when the home
  ZIP (or one typed in Look Up) rates Yes, Likely or Maybe (`ORB.lookUp`, the same verdict as everywhere). Before that, or for any other
  verdict, the quiet **Launch night mode** link under the main button opens it. Closing it keeps it closed for that page load. With no ZIP
  it does not open by itself; the button opens it and it asks for one.
- **Before liftoff.** The countdown, large. "Look toward NNE, 4 degrees up" (where it first shows), with an arrow on a ring (north up) and a
  quarter circle for how high. One **Use compass** button.
- **Compass.** Only after the tap. iOS 13 and later: `DeviceOrientationEvent.requestPermission()` (must run in the tap's handler), then
  `webkitCompassHeading` (degrees from north, already tilt compensated; -1 before calibration, ignored). Android Chrome:
  `deviceorientationabsolute` (alpha from north, counterclockwise, so heading is 360 minus alpha flat; held up, the W3C rotation formula
  for the direction the back faces), plus the screen's rotation. Chrome now also has `requestPermission`, which resolves without a prompt.
  No reading within 3 seconds, or a refusal: it says so and keeps the fixed diagram. The arrow turns by the target's azimuth less the
  heading, and the ring turns so N points north.
- **Liftoff.** "Liftoff. It rises into view in about N s", then at the model's first visible second **Look now**, the arrow following the
  rocket ten times a second from the model's own samples, one a second, interpolated (`NM.at`). Within 60 km, "You'll hear it in about N
  seconds" counts down to the sound (343 m/s, the model's own rule).
- **After the view.** "Did you see it?": **I saw it** closes night mode and opens the I saw it form on the page (shown at once, even if
  the page was opened before the log normally appears), and **Share card** draws a 1080 by 1350 picture of the launch (its name, day,
  rocket and pad, the Astro Radar mark; never the ZIP or notes), with Share where the browser can share files, else Save the picture.
- **Retiming.** While open it asks the site's `launches.json` each minute (`cache: no-store`) and moves everything when the launch's time
  changed; Launch Library moves its time to the real liftoff after a late one.
- **Wake lock.** `navigator.wakeLock.request('screen')` on open and again when the tab comes back; skipped where the browser lacks it.
- **Red mode.** A toggle: every color red on black (still AA, 6:1 or more). No sound and no vibration, ever.
- **Honest.** One line: "An estimate from the flight path and the sun, not a promise."
- **Small.** Nothing of it is on the page but one link and lookup.js's hooks; `night.js` and `night.css` load on demand (10 KB gzipped,
  `tests/test_budget.py`), and the service worker keeps both, so it works offline once the page has loaded.

## Research (December 2, 2026)

- **iOS compass.** `DeviceOrientationEvent.requestPermission()` exists on iOS Safari from 13 (caniuse lists 14.5+ for the API entry) and
  must be called from a user gesture; WebKit exposes `webkitCompassHeading` and `webkitCompassAccuracy` (iOS only). A request made after a
  round trip through a worker is denied (WebKit bug 269706), so night mode asks directly in the click handler. Accuracy is not documented
  in numbers (`webkitCompassAccuracy` gives the error in degrees where the phone knows it); metal and cars nearby make any compass worse,
  so night mode always shows the direction in words and degrees too. Sources:
  [MDN requestPermission](https://developer.mozilla.org/en-US/docs/Web/API/DeviceOrientationEvent/requestPermission_static),
  [caniuse](https://caniuse.com/mdn-api_deviceorientationevent_requestpermission_static),
  [WebKit IDL](https://webkit.googlesource.com/WebKit/+/master/Source/WebCore/dom/DeviceOrientationEvent.idl).
- **Android compass.** Chrome 50 added `deviceorientationabsolute` and made plain `deviceorientation` relative; detect with
  `'ondeviceorientationabsolute' in window`. Flat, heading is 360 minus alpha; tilted needs the rotation matrix. The W3C draft now marks the
  absolute event at risk and adds `requestPermission()`. Sources: [Chrome blog](https://developer.chrome.com/blog/device-orientation-changes),
  [W3C Device Orientation](https://w3c.github.io/deviceorientation/).
- **Wake lock.** Safari 16.4 shipped the Screen Wake Lock API in the browser; Home Screen web apps were broken until Safari 18.4 (March
  2025). Sources: [Safari 18.4 notes](https://developer.apple.com/documentation/safari-release-notes/safari-18_4-release-notes),
  [WebKit bug 254545](https://bugs.webkit.org/show_bug.cgi?id=254545), [caniuse](https://caniuse.com/wake-lock).
- **Tab or installed.** Both work the same here: Safari may ask for the compass again on a later visit, and the wake lock works in both from iOS 18.4. Full screen (`requestFullscreen`) is not available for pages on an iPhone, so
  night mode is a fixed layer over the page that covers it, and asks for full screen only where the browser has it.
- **How others show "point here".** NASA's Spot the Station gives the time, the direction in words and degrees, how high and how long,
  with an AR view that is one tap away, not the default. Flightradar24's AR and SkyView put an arrow at the screen's edge toward a target
  that is off screen. Star Walk shows a big arrow and the target's name until it is in the frame. What they share: one target, one big
  arrow, the words for the direction with the numbers, and nothing else moving. Night mode follows that: one arrow, the direction in words
  and degrees, how high as a quarter circle, the time large, no map, no camera.
- **Red mode.** Astronomy apps (SkyView, Star Walk, Stellarium) offer a red night mode to keep dark adaptation; a dim red on black is the
  convention.

## Defaults chosen (no interview)

- It opens by itself only in the 45 minute window and only for Yes, Likely or Maybe; closing it keeps it closed for that page load (no
  storage).
- "Look toward" before liftoff points at where the rocket first shows, not the best moment, since that is where to look first.
- The direction is the 16 point abbreviation (ENE) large, with the words and degrees under it.
- The share card says "Launch night", not "I saw it", since it is offered whether or not the visitor saw it; it never carries the ZIP,
  the place or notes.
- No haptics, no sound, no notification.

## Needs a real phone

- The compass on a real iPhone (the permission sheet, calibration, a figure eight) and an Android phone; WebKit and Chromium in
  Playwright only get the events we send.
- The wake lock on an iPhone in Safari and on the Home Screen (iOS 18.4 or later).
- Red mode outdoors at night, and whether the arrow's ten updates a second feel smooth on an older phone.
