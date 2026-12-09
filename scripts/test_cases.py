"""Test case definitions for the Steal This Vault manual test suite.

Execution results are NOT stored here. They live in data/execution_log.json and are
merged in by build_workbook.py, so the design and the results stay separate.
"""

URL = "https://steal-this-vault.vercel.app"

C = []


def case(id, module, type_, title, pre, steps, data, expected):
    C.append(
        dict(id=id, module=module, type=type_, title=title, pre=pre, steps="\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)), data=data, expected=expected)
    )


# ------------------------------------------------------------------ Functional (18)
F = "Functional"
case("FUN-01", "Home / Loader", F, "Home page loads with loader, hero and published key",
     "Chrome on Windows 11. Cache cleared (Ctrl+Shift+Delete) or Incognito window.",
     [f"Open {URL}/", "Watch the loading screen", "Wait until the loader disappears", "Look at the first screen (hero)"],
     URL + "/",
     "Loader counts up to 100% and disappears within ~5 s. Hero shows the title, the full 64-hex-character private key (grouped in 4s) and a 'Copy the key' button. No error message.")
case("FUN-02", "Home / Live data", F, "Live status pill shows the current block and updates",
     "FUN-01 passed.",
     ["Look at the pill in the header (middle)", "Note the block number", "Wait 20 seconds without touching the page", "Note the block number again"],
     "—",
     "Pill reads 'Live · block N' with a green dot. After 20 s the block number is higher than before.")
case("FUN-03", "Home / Live data", F, "Vault balance and refused count are shown from the chain",
     "FUN-01 passed.",
     ["On the hero, read the 'QOR inside' amount and the refused-attempts count", "Scroll to the moving band below the hero and read its numbers",
      "Open the menu and read 'In the vault'"],
     "—",
     "The same QOR balance appears in the hero, the moving band and the menu (no 'reading' placeholder left after 10 s). The refused count is a number, not blank.")
case("FUN-04", "Home / Copy key", F, "'Copy the key' copies the exact published key",
     "FUN-01 passed. Notepad open.",
     ["Click 'Copy the key'", "Watch the button label", "Paste (Ctrl+V) into Notepad", "Compare the pasted text with the key shown on the page"],
     "Published key shown on the page",
     "Button changes to 'Copied' with a tick for ~1.5 s, then back. Pasted text starts with 0x, is 66 characters long and matches the page exactly.")
case("FUN-05", "Navigation / Menu", F, "Menu opens and lists all 9 sections",
     "Home page loaded.",
     ["Click 'Menu' (top right)", "Read the list of sections", "Read the right-hand side panel"],
     "—",
     "Full-screen menu opens. Sections 01–09 are listed in order (The key … Technical). Side panel shows status pill, vault balance, 'Connect QoreX', and two external links.")
case("FUN-06", "Navigation / Menu", F, "Menu closes with the Close button and with Escape",
     "Menu open (FUN-05).",
     ["Click 'Close' (same spot as Menu)", "Open the menu again", "Press Esc"],
     "—",
     "Both times the menu closes, the page behind is visible and scrollable again, and no section changed.")
case("FUN-07", "Navigation / Menu", F, "Menu link opens the Attack lab view",
     "Home page loaded.",
     ["Open the menu", "Click '07 Attack lab'", "Look at the address bar and the header"],
     "—",
     "Menu closes. URL ends with #lab. The Attack lab page shows at the top ('Your turn, thief.'). Header shows '/ 07 Attack lab'.")
case("FUN-08", "Navigation / Deep link", F, "A direct link to a story section opens at that section",
     "New tab.",
     [f"Paste {URL}/#drill into the address bar and press Enter", "Wait for the loader to finish"],
     URL + "/#drill",
     "The home page opens already scrolled to section 05 'Q-Day came early.' (not the top).")
case("FUN-09", "Navigation / Next link", F, "'Next' link at the foot of each page goes to the next page in order",
     "Home page loaded.",
     ["Scroll to the bottom of the home page and click the big '[07] // NEXT  Attack lab' link",
      "At the bottom of the lab, click '[08] // NEXT  Intruders'", "At the bottom of Intruders, click '[09] // NEXT  Technical'",
      "Scroll to the bottom of Technical"],
     "—",
     "Each click opens the named page at its top (URL #lab, #intruders, #technical). Technical has no 'Next' link (last page).")
case("FUN-10", "Attack lab", F, "Single attack: 'Try it' runs one real attempt and shows the result",
     "On #lab. Internet connected.",
     ["Under 'Take the money directly', find 'Send the owner's coins to my wallet'", "Click 'Try it'", "Wait for it to finish (up to ~20 s)",
      "Click 'Details' under the result"],
     "Attack: Send the owner's coins to my wallet",
     "Button shows 'Trying' with a progress bar, then a stamp appears (e.g. refused/held) with a plain-English explanation. Button changes to 'Again'. Details show 'What was sent', the chain's answer word for word, and 'Time taken' in seconds.")
case("FUN-11", "Attack lab", F, "'Run all 18' runs every attack and shows a scorecard",
     "On #lab, page freshly loaded.",
     ["Click 'Run all 18'", "Watch the button text during the run", "Wait until the run ends (~2 min)", "Read the scorecard"],
     "—",
     "Button shows 'Stop after this one (n/18)' counting up. At the end every row has a stamp. Scorecard shows '17 of 17 attacks on the vault refused', 0 QOR lost, 0 got in, and a comparison line for the one-lock twin.")
case("FUN-12", "Attack lab", F, "'Stop after this one' stops a running batch cleanly",
     "On #lab, no run in progress.",
     ["Click 'Run all 18' (or 'Run all again')", "When the counter shows 2/18 or 3/18, click 'Stop after this one'", "Wait 20 s"],
     "—",
     "The current attack finishes, no further attacks start, the main button returns to 'Run all…', and the scorecard says how many were tried (e.g. '3 tried').")
case("FUN-13", "Attack lab", F, "'Write my attempts into the public record' switch toggles and explains itself",
     "On #lab, no run in progress.",
     ["Read the small text under the switch", "Click the switch to change it", "Read the small text again", "Click it back"],
     "—",
     "The switch flips each click. Its note explains what happens (room left in the record, or that attempts are checked live without being written). If the side door is shut, the switch is greyed out and the note says why.")
case("FUN-14", "Attack lab", F, "Other buttons are disabled while an attack runs (no double submit)",
     "On #lab.",
     ["Click 'Try it' on any attack", "While it says 'Trying', try clicking another 'Try it' and the record switch"],
     "—",
     "While one attack runs, all other 'Try it' buttons and the record switch are disabled and do nothing. They become active again when it finishes.")
case("FUN-15", "Home / Q-Day drill", F, "Today / Q-Day switch swaps the two columns",
     "Home page, scrolled to section 05.",
     ["Read the 'ONE-LOCK WALLETS' and 'THIS VAULT' columns", "Click 'Q-Day'", "Read both columns again", "Click 'Today'"],
     "—",
     "Clicking Q-Day changes the text in both columns (one-lock wallets are emptied; this vault still holds). The 'QOR inside, either way' amount stays the same. Today restores the first text.")
case("FUN-16", "Intruders", F, "Intruders page lists wallets with explorer links",
     "Internet connected.",
     ["Open the menu → '08 Intruders'", "Wait for 'Reading every attempt…' to finish (first visit can take a while)", "Read the summary line and the first card",
      "Reload the page (F5) and time how long the list takes to appear"],
     "—",
     "Summary reads 'N wallets came for the money. M were strangers.' with a Stranger/Known legend. Cards show addresses as explorer links. After reload the list appears faster (cached in the browser).")
case("FUN-17", "Links", F, "External links open in a new tab and reach the right page",
     "Home page loaded.",
     ["Scroll to the footer", "Click 'Source code, MIT licence'", "Come back to the site tab and click 'Two-lock vault'"],
     "—",
     "Each link opens a NEW tab (site tab stays). Source code opens github.com/MariaSherlin-A/steal-this-vault. Two-lock vault opens the explorer page for 0x877B…c483.")
case("FUN-18", "Wallet / Errors", F, "'Connect QoreX' without the wallet extension shows a clear error",
     "QoreX extension NOT installed in this browser.",
     ["Go to #lab and scroll to the 'raise the stakes' section below the attacks", "Click 'Connect QoreX'"],
     "—",
     "A plain message says QoreX is not installed and how to get it (links to QoreX for Chrome/Firefox and the faucet). The page does not freeze or go blank.")

# ------------------------------------------------------------------ UI (8)
U = "UI"
case("UI-01", "Layout", U, "No horizontal scroll or overlap at 1920×1080 and 1366×768",
     "Chrome, browser window maximised. DevTools device toolbar (Ctrl+Shift+M) for 1366×768.",
     ["At full screen, scroll the whole home page top to bottom", "Set the responsive size to 1366×768 and scroll again", "Repeat on #lab"],
     "1920×1080, 1366×768",
     "No horizontal scrollbar. No text or images overlap or are cut off at either size.")
case("UI-02", "Header", U, "Header stays readable over light, dark and violet sections",
     "Home page loaded.",
     ["Scroll slowly from the top to the bottom of the home page", "Watch the header text and Menu button as each coloured section passes under it"],
     "—",
     "Header background and text change with the section below; the wordmark, live pill and Menu button stay clearly readable at all times.")
case("UI-03", "Bands", U, "Moving bands show live numbers, not placeholders",
     "Home page loaded, chain live (FUN-02 passed).",
     ["Look at the moving yellow band under the hero", "Look at the violet band after the scoreboard"],
     "—",
     "Bands scroll smoothly and show real figures: 'N QOR inside', 'N thefts refused', 'N times and counting'. No 'Reading the vault' left after 10 s.")
case("UI-04", "Controls", U, "Buttons and links show hover and pressed states",
     "Home and #lab pages.",
     ["Hover the mouse over 'Menu', 'Copy the key', 'Run all 18' and a 'Try it' button", "Press and hold the mouse on one of them"],
     "—",
     "Pointer cursor on each. Each shows a visible hover change (colour/underline/movement) and a pressed state. No layout jump.")
case("UI-05", "Locks animation", U, "Two-locks animation plays and 'Play again' replays it",
     "Home page; OS 'Animation effects' ON.",
     ["Scroll to section 02 'Two locks'", "Watch the animation", "Click 'Play again'"],
     "—",
     "The key opens lock 01, then fails on lock 02; step text highlights in order; RESULT appears. 'Play again' restarts it from the beginning.")
case("UI-06", "Attack lab", U, "Result stamps are colour- and icon-coded consistently",
     "FUN-11 run completed (all 18 stamped).",
     ["Look at the stamps on every row", "Compare stamps of the vault attacks with the one-lock twin row"],
     "—",
     "Refused/held results use the same colour and a tick icon; a result that got in uses a different colour and a cross; skipped uses an info icon. Meaning does not rely on colour alone (icon + word).")
case("UI-07", "Branding", U, "Tab title and favicon are shown",
     "Any page.",
     ["Look at the browser tab", "Bookmark the page (Ctrl+D) and look at the bookmark"],
     "—",
     "Tab shows the vault logo favicon and the title 'Steal This Vault'.")
case("UI-08", "Typography", U, "Fonts load and long strings wrap without overflow",
     "Home page and #technical.",
     ["Look at headings and the key on the hero", "Open #technical and look at addresses and code blocks", "Resize the window narrower (about half the screen)"],
     "—",
     "Display font (wide, bold) loads for headings, not a fallback serif. The 64-character key wraps in groups of four. Addresses/code do not spill outside their boxes.")

# ------------------------------------------------------------------ Cross-browser (6)
X = "Cross-browser"
case("CB-01", "Home", X, "Home page renders and goes live in Microsoft Edge",
     "Microsoft Edge on Windows 11, InPrivate window.",
     [f"Open {URL}/", "Wait for the loader", "Check the hero, the live pill and scroll the whole page"],
     URL + "/",
     "Same as Chrome: loader finishes, key and balance shown, pill shows 'Live · block N', all sections render and animate.")
case("CB-02", "Home", X, "Home page renders and goes live in Mozilla Firefox",
     "Firefox on Windows 11, Private window.",
     [f"Open {URL}/", "Wait for the loader", "Check the hero, the live pill and scroll the whole page"],
     URL + "/",
     "Same as Chrome: loader finishes, key and balance shown, pill shows 'Live · block N', fonts and layout match.")
case("CB-03", "Navigation / Menu", X, "Menu open, navigate, Escape in Firefox",
     "Firefox, home page loaded.",
     ["Click Menu", "Click '08 Intruders'", "Open Menu again and press Esc"],
     "—",
     "Menu animates open, Intruders page opens with URL #intruders, Esc closes the menu.")
case("CB-04", "Attack lab", X, "Single attack runs in Microsoft Edge",
     "Edge, #lab.",
     ["Click 'Try it' on 'Hand it a fake second signature' (group 'Fool the vault')", "Wait for the result and open Details"],
     "Attack: Hand it a fake second signature",
     "Result stamp and plain explanation appear, the same as in Chrome. Details show the chain's answer and time taken.")
case("CB-05", "Attack lab", X, "Single attack runs in Mozilla Firefox",
     "Firefox, #lab.",
     ["Click 'Try it' on 'Hand it a fake second signature'", "Wait for the result and open Details"],
     "Attack: Hand it a fake second signature",
     "Result stamp and plain explanation appear, the same as in Chrome. No 'tools did not load' error.")
case("CB-06", "Navigation / History", X, "Browser Back and Forward move between views (Edge and Firefox)",
     "Edge, then Firefox.",
     ["Open the home page, then Menu → Attack lab, then Menu → Intruders", "Press the browser Back button twice", "Press Forward once"],
     "—",
     "Back goes Intruders → Lab → Home; Forward returns to Lab. Each view renders correctly. Same in both browsers.")

# ------------------------------------------------------------------ Android (8)
A = "Mobile (Android)"
case("AND-01", "Home", A, "Home page loads on Android Chrome without horizontal scroll",
     "Real Android phone, Chrome, Incognito tab, Wi-Fi or mobile data.",
     [f"Open {URL}/", "Wait for the loader", "Scroll the whole home page with your finger, and try to swipe sideways"],
     URL + "/",
     "Loader finishes; hero, key and balance fit the screen width. Page scrolls smoothly vertically; nothing scrolls or is cut off sideways.")
case("AND-02", "Navigation / Menu", A, "Menu opens, scrolls and navigates by touch",
     "AND-01 passed.",
     ["Tap 'Menu'", "Scroll the menu list if needed", "Tap '07 Attack lab'"],
     "—",
     "Menu fills the screen; all 9 items reachable; tap targets are big enough to hit first time; Attack lab opens and the menu closes.")
case("AND-03", "Attack lab", A, "Tap 'Try it' runs an attack on the phone",
     "On #lab on the phone.",
     ["Tap 'Try it' on 'Send the owner's coins to my wallet'", "Wait for the result", "Tap 'Details'"],
     "Attack: Send the owner's coins to my wallet",
     "Result stamp and explanation appear (as on desktop); Details expand; time taken is shown.")
case("AND-04", "Home / Copy key", A, "Copy the key by tap and paste it in another app",
     "Phone, home page.",
     ["Tap 'Copy the key'", "Open Google Keep / Notes / Messages draft and paste", "Compare with the key on the page"],
     "Published key",
     "Button shows 'Copied'. Pasted text is the full 0x key and matches the page.")
case("AND-05", "Orientation", A, "Rotate portrait → landscape → portrait keeps layout and state",
     "Phone auto-rotate ON. On #lab after one attack has a result.",
     ["Rotate the phone to landscape", "Scroll the lab page", "Rotate back to portrait"],
     "—",
     "Layout re-flows to the new width with no cut-off text or horizontal scroll. The earlier attack result is still shown (page did not reload).")
case("AND-06", "Small screen / Large text", A, "Largest system font size: text does not clip or overlap",
     "Phone Settings → Display → Font size set to the largest (note the original to restore it).",
     ["Open the home page", "Read the hero, the menu, and one attack row on #lab"],
     "Font size: largest",
     "Text grows; nothing overlaps or is cut off; buttons still readable and tappable. (Restore font size afterwards.)")
case("AND-07", "Network throttling", A, "Page is usable on a slow mobile connection",
     "Phone on mobile data with Settings → Network → Preferred network type set to 3G (or 2G if 3G is not offered). Incognito tab.",
     [f"Open {URL}/ and start a stopwatch", "Stop it when the hero (key + balance) is visible", "Open the menu → Attack lab and tap one 'Try it'"],
     "Network: 3G / 2G",
     "Hero visible within 10 s on 3G; page works (menu, one attack) even if slower; no blank screen.")
case("AND-08", "Network loss", A, "Losing the network mid-visit shows a clear status and recovers",
     "Phone, home page loaded and showing 'Live · block N'.",
     ["Turn on Airplane mode", "Wait 30 s and look at the header pill", "Turn Airplane mode off", "Wait 30 s and look again"],
     "—",
     "Offline: pill changes to 'Chain unreachable · last reading' and the last numbers stay on screen (no crash/blank). Online again: pill returns to 'Live · block N'.")

# ------------------------------------------------------------------ Accessibility (10)
Y = "Accessibility"
case("A11Y-01", "Keyboard", Y, "Whole site is usable with the keyboard only (incl. skip link)",
     "Chrome, home page freshly loaded, mouse not used.",
     ["Press Tab once and read what appears", "Press Enter on it", "Keep pressing Tab / Shift+Tab through the page",
      "Open the menu with Enter, choose 'Attack lab' with Tab + Enter", "Run one attack with Enter, toggle the record switch with Space"],
     "Keys: Tab, Shift+Tab, Enter, Space, Esc",
     "First Tab shows 'Skip to the attack lab'; Enter takes you to the lab. Every link/button is reachable in a logical order, nothing traps focus, and every action works by keyboard (WCAG 2.1.1, 2.1.2, 2.4.1).")
case("A11Y-02", "Focus", Y, "Focus indicator is clearly visible on every control",
     "Chrome, keyboard only.",
     ["Tab through the header, hero, Q-Day switch, lab buttons, footer links", "At each stop, check you can see where focus is"],
     "—",
     "Every focused element has a clearly visible outline/indicator on light, dark and violet backgrounds (WCAG 2.4.7).")
case("A11Y-03", "Focus", Y, "Focus moves into the menu and returns to the Menu button when it closes",
     "Chrome, keyboard only, home page.",
     ["Tab to 'Menu' and press Enter", "Note where focus is", "Press Tab several times — check focus stays inside the menu", "Press Esc", "Note where focus is now"],
     "—",
     "On open, focus is on the first menu link; Tab stays inside the open menu; after Esc focus returns to the Menu button (WCAG 2.4.3).")
case("A11Y-04", "Screen reader (NVDA)", Y, "NVDA: page title, headings and landmarks make sense",
     "NVDA running with Chrome. Home page, then #lab.",
     ["Press NVDA+T to hear the title", "Press NVDA+F7, choose Headings, read the list", "Switch to Landmarks in the same dialog", "Repeat on #lab"],
     "—",
     "Title announced. Each page has one level-1 heading and headings follow a logical order; main, navigation (in the menu) and footer landmarks are listed (WCAG 1.3.1, 2.4.2, 2.4.6).")
case("A11Y-05", "Screen reader (NVDA)", Y, "NVDA: attack buttons have clear names and results are announced",
     "NVDA + Chrome on #lab.",
     ["Press NVDA+F7 → Buttons and read the button names", "Close the list, move to 'Send the owner's coins to my wallet' and press its 'Try it'", "Listen while it runs and when it finishes"],
     "—",
     "Each button's purpose is clear from its name or context; NVDA announces the outcome when the attack finishes without the user hunting for it (WCAG 2.4.6, 4.1.3).")
case("A11Y-06", "Non-text content", Y, "Images and graphics have text alternatives; decorative icons are hidden",
     "NVDA + Chrome, home page.",
     ["Press G repeatedly to jump between graphics", "Listen to what NVDA says for each", "In section 02, check the two-locks picture"],
     "—",
     "Meaningful graphics (two-locks picture) are announced with a useful description; decorative icons/logos are skipped, not read as 'graphic' or file names (WCAG 1.1.1).")
case("A11Y-07", "Labels & roles", Y, "Form controls announce name, role and state",
     "NVDA + Chrome.",
     ["On home section 05, Tab to the Today/Q-Day switch and use arrow keys", "On #lab, Tab to the record switch", "Listen to the announcements"],
     "—",
     "Today/Q-Day announced as radio buttons in a group 'Show the world' with checked state; record switch announced as a checkbox with its label 'Write my attempts into the public record' and checked/not checked (WCAG 1.3.1, 4.1.2).")
case("A11Y-08", "Colour contrast", Y, "Text colour contrast meets 4.5:1 (3:1 for large text)",
     "Chrome DevTools (F12) → Inspect, or WebAIM contrast checker.",
     ["Inspect the red 'Stranger' tag on #intruders and read the contrast ratio in the colour picker",
      "Inspect '[08] // NEXT' small text on the violet link at the bottom of #lab", "Inspect the dimmed step text in section 02 after the animation ends"],
     "Thresholds: 4.5:1 normal text, 3:1 large text",
     "All checked text meets 4.5:1 (normal) or 3:1 (large) (WCAG 1.4.3).")
case("A11Y-09", "Zoom & reflow", Y, "200% browser zoom: content reflows, nothing lost",
     "Chrome at 1366×768 or larger, zoom 100%.",
     ["Press Ctrl and + until zoom shows 200%", "Scroll the home page and #lab", "Open the menu and run one attack"],
     "Zoom 200%",
     "All text is readable, no content or function is lost or overlapping, no two-way scrolling needed (WCAG 1.4.4, 1.4.10).")
case("A11Y-10", "Reduced motion", Y, "'Reduce motion' setting turns off the big animations",
     "Windows Settings → Accessibility → Visual effects → Animation effects OFF. Restart Chrome.",
     ["Open the home page", "Scroll through sections 02 and 05", "Open and close the menu", "Turn Animation effects back ON afterwards"],
     "Animation effects: Off",
     "The two-locks animation, menu wipe and smooth-scroll effects are skipped or reduced; content appears directly and stays usable (WCAG 2.3.3 best practice, 2.2.2).")

# ------------------------------------------------------------------ API (3, automated, Postman-style)
P = "API"
case("API-01", "Hosting", P, "GET / returns 200 HTML with security headers in < 2 s",
     "automation/api-checks.mjs (Node 20 fetch).",
     ["Send GET https://steal-this-vault.vercel.app/ five times", "Check status, content-type, title, headers", "Take the median response time"],
     "GET /",
     "200, text/html, <title>Steal This Vault</title>, X-Content-Type-Options: nosniff, Referrer-Policy: strict-origin-when-cross-origin, median ≤ 2000 ms.")
case("API-02", "Chain proxy", P, "GET /lcd/…/blocks/latest returns the latest block as JSON in < 3 s",
     "automation/api-checks.mjs.",
     ["Send GET /lcd/cosmos/base/tendermint/v1beta1/blocks/latest five times", "Parse the JSON", "Take the median response time"],
     "GET /lcd/cosmos/base/tendermint/v1beta1/blocks/latest",
     "200, application/json, block.header.height > 0, chain_id = qorechain-diana, median ≤ 3000 ms.")
case("API-03", "Routing", P, "Unknown path falls back to the app shell (SPA rewrite)",
     "automation/api-checks.mjs.",
     ["Send GET /this-page-does-not-exist five times", "Check status and body"],
     "GET /this-page-does-not-exist",
     "200 and the body contains the app root <div id=\"root\">, median ≤ 2000 ms.")

CASES = C
MANUAL = [c for c in C if c["type"] != "API"]
assert len(MANUAL) == 50, len(MANUAL)
