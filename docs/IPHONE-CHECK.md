# iPhone check

Ten minutes, once a month (the steps add up to about ten), on a real iPhone (not a simulator, not desktop Safari). Computers and Playwright's WebKit cannot show what an iPhone does with the compass, Low Power Mode, memory limits, push or touch scrolling, so this is the one place a person has to look. Do it after any release that touches the main page, Look Up, night mode, alerts or the service worker.

Use the live site, https://astroradar.io. Write the date and the iOS version at the bottom, and a line for anything odd. If a step fails, open an issue on the repository with the step number, the iOS version and a screenshot.

Have a ZIP code to type (your own). Leave Safari's settings as they are, so the check sees what a visitor sees.

## 1. Home Screen install (2 min)

1. Open the site in Safari. The first screen should show the next launch, its countdown and the Look Up line, with no sideways scroll and nothing under the notch or the home bar.
2. Share, Add to Home Screen. The icon should be the Astro mark on a dark tile, the name Astro Radar.
3. Open it from the Home Screen. It should open full screen with the countdown running, no Safari bars.
4. Swipe between Next and Launches in the bottom bar and open More. Every tap should answer at once.

## 2. Look Up (2 min)

1. In Next, type your ZIP code. The verdict word, one sentence and "Estimate from <ZIP>" should appear. Tap Why? and Where to look should open; tap Change and the ZIP box should open.
2. Open a launch from Launches. The launch page should show the countdown and Look Up with the same verdict.
3. Tap Forget. The page should ask for a ZIP again and show no old one.

## 3. Night mode and the compass (2 min)

1. On an upcoming launch page tap Launch night mode. The countdown should be large and the screen dark.
2. Tap Use compass and allow the motion prompt. Turn slowly: the arrow should follow your heading and point toward the launch direction. Deny it once on another try: the page should say so and keep working without it.
3. Turn on Red mode. Check the text is still readable. Close night mode with the close button.
4. Optional, at a real launch: leave the phone on the page with the screen on (wake lock needs iOS 18.4 or later) and check it does not sleep.

## 4. Alerts (only when alerts are turned on) (1 min)

1. In Safari (not the Home Screen app), tap Get alerts on a launch page. The sheet should explain Add to Home Screen in three steps and ask nothing.
2. In the Home Screen app, tap Get alerts. Under the choices, one line should say what you get (for example "You get alerts for this launch: an hour before, 10 minutes before and a scrub, slip or hold.") with an Example alert under it; tick Quiet at night and the line should add "Quiet from 22:00 to 7:00."
3. Tap Turn on notifications. The permission prompt should appear from your tap. Send a test, check it fits the lock screen without being cut mid word, then Turn off all alerts.

If alerts are not yet turned on in the build, there is no bell: skip this section and write "alerts off" below.

## 5. Offline (1 min)

1. With the Home Screen app open on the main page, turn on Airplane Mode and open the app again.
2. The page should open, say "Offline, showing last update", and never show old data as live. A launch page you visited should also open.
3. Open a page you have not visited. It should say "Couldn't load this page" with Try again, never a blank screen.
4. Turn Airplane Mode off and tap Try again.

## 6. Spanish (1 min)

1. Open More and tap Español (the last item). The page should be in Spanish, with the countdown, the Look Up line and the bottom bar in Spanish (Despegues, Espacio).
2. Open a launch page in Spanish. Times should be in your own zone with its label.
3. Switch back to English from More.

## 7. Phase 18 pages (1 min)

1. Live: the Moon now card should show the Moon's shape, its phase and the share lit; with your ZIP saved, the next rise and set in your time.
2. More, Sky events, then any eclipse or meteor shower: the page should open with the time in your zone; a solar eclipse lists NASA's eye safety rules.
3. Academy, Learning paths: three paths with a ring each. Open a course: the Final check sits under the syllabus, and the certificate waits until it is passed.

## 8. Feel (1 min)

1. Scroll the Launches list fast. It should not stutter or show blank rows. In Low Power Mode, repeat.
2. Turn the phone sideways and back. Nothing should overlap or cut off.

## Log

Newest at the bottom. Date, iPhone model, iOS version, result (pass, or the failing step and what happened).

| Date | iPhone and iOS | Result |
|---|---|---|
| | | |
