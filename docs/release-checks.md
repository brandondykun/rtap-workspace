# Release checks

Run these by hand on real phones before each release, from the release build (not a dev build). Whenever a feature
lands, add its checks here, and change a check whenever the behaviour or wording it describes changes.

Most of these should become end-to-end tests (Maestro or similar) over time. Each check is tagged with how it could be
automated:

- **E2E**: one phone, scriptable as it is (seed the account and data first).
- **E2E + API**: one phone, with a second account acting through the API from the test's setup (inviting, approving,
  removing, ending a subscription). Still scriptable.
- **Automated (mNN)**: covered by the Maestro test `map/.maestro/flows/mNN-*.yaml`, a merged flow whose sections are
  headed by the old flow numbers they came from. The tests run on Android (`cd map && scripts/e2e.sh` with an Android
  device plugged in) and on the iOS Simulator (`PLATFORM=ios scripts/e2e.sh`). A release needs the full suite passing
  on both. Skip a check on Android when its test passed on this build; still check it on a real iPhone by hand (the
  Simulator is not the release build on a device). `QUICK=1` runs only the flows tagged
  `ios-quick`, for routine iOS runs, not releases. Flows run the code built into the installed app; to check an
  over-the-air update before a new build, run `OTA=1 scripts/e2e.sh` (each flow restarts onto the update first).
  Flow m21 only takes screenshots (Maestro can't read the map's labels): run it through `scripts/e2e-map-labels.sh`,
  which reads them with the Mac's text recognition and fails if the callsign shows or hides at the wrong zoom.
- **Automated** (jest: `path`): covered by the component test named (in `map/`, `npx jest <path>`; no device needed).
  These are the details inside one screen (a form's rules, a sheet's copy, a menu's counts). A row that names an mNN
  as well says which on-device part that flow still checks. Jest draws no real map and no real keyboard, so a release
  still needs the Maestro journeys.
- **Hand**: needs two phones live, a camera, airplane mode mid-flow, judging motion and timing, judging how something
  looks (a test can't read what the map draws, such as labels, zoom or tilt), or store purchases (the preview build has
  none). Keep it manual, or automate it later with more tooling.

Platforms: both iPhone and Android unless a check says otherwise.

## Before you start

- Two phones, ideally one iPhone and one Android, with two accounts that have different callsigns: A, the host, with a
  subscription (a free grant from the admin is fine), and B, with none (members join free). Some sections need a third
  account (C) or B signed in on a second phone (B2).
- The API is deployed with its migrations run, and PowerSync has been restarted after any change to its rules.
- Each phone runs the build you're releasing. Look for a change you know is new.
- Sign in, Accounts, Map and Quick plot need only one phone. Run them in portrait and landscape.

## Sign in and the welcome screen

| Check | Expected | Automate |
|---|---|---|
| First launch | A fresh install opens the welcome screen ("Locate. Communicate. Dominate.") → GET STARTED → Sign in, with a back arrow to the welcome. Signing in from there lands on Missions. | **Automated** (m01) |
| Continue without an account | "Continue without an account" goes to Missions. Making missions and using the map all work signed out. | **Automated** (m01) |
| Sign in | Email and password sign in. From the menu, you return to where you were. | **Automated** (m11) |
| Empty fields | "Enter your email." / "Enter your password." | **Automated** (m01) |
| Wrong details | "Wrong email or password." | **Automated** (m01) |
| Offline | With Wi-Fi and data off: "No connection. Try again when you have signal." | **Automated** (m07) |
| Too many tries | Repeated wrong passwords: "Too many tries. Wait N s." | **Automated** (m01) |
| Forgot password | Forgot? → email → Send code: "If that email has an account, we sent a code." (the same for an unknown email). Code + New password → Reset password signs you in. A wrong code: "That code didn't work." Resend counts down 60 s. "Remembered it? Sign in" goes back. | **Automated** (m35) |
| Forgot password, back (Android) | On the code step, the back button returns to the email step. | **Automated** (m35) |
| Keyboard and autofill (iPhone) | On sign in, create account and change password, the keyboard doesn't blink when a password field is focused with the Passwords bar showing. Autofill offers saved passwords, and suggests a strong one on Create account. | Hand |
| Fields stay above the keyboard | On every account screen, portrait and landscape, the focused field and its button stay visible. | Hand |
| Reinstall (iPhone) | Delete and reinstall the app: it opens signed out, not on the old account. | Hand |

## Accounts

| Check | Expected | Automate |
|---|---|---|
| Create account | Sign in → Create account. Email, Callsign (starts as the phone's) and Password, with the strength meter. Create stays disabled until "I agree to the Terms and Privacy Policy" is ticked; both links show their Updated dates. Success goes to Confirm email. | **Automated** (m01) |
| Create account, the links | The Terms and Privacy Policy links open the documents. | Hand |
| Password rules | Short, numbers-only and common passwords are refused with "At least 8 characters.", "Can't be only numbers.", "Too common."; one like the email with "Too close to your email." | **Automated** (jest: `src/features/account/password/strength.test.ts`, `src/features/account/RegisterScreen.test.tsx`) |
| Email already used | "That email already has an account." | **Automated** (m23) |
| Confirm email | The six-digit code pastes and verifies. A wrong code: "That code didn't work." Resend is already counting down 60 s when the screen opens (from Create account or Account's Confirm, both of which just sent a code). Change fixes the address and sends a new code. Later, Account shows Confirmed under the email (or "Not confirmed yet." with Confirm). | **Automated** (m01, m08) |
| Confirm email, autofill | The code autofills from the email or message suggestion above the keyboard. | Hand |
| Account screen | ACCOUNT across the top with the My code button at the right, over the faint terrain backdrop. PROFILE: the avatar (initials; red ! while the email isn't confirmed, amber star with a subscription, amber ticket with an Op Pass) with the callsign and its edit button, Name and rank, Public ID (Copy turns to a check), and the note "Your default callsign and rank…". SIGN-IN & PLAN: Email with "Confirmed" on its own line under it (a green check; never beside a long address, which keeps the row's width), or "Not confirmed yet." with a Confirm button on its own line under that, Plan ("Free", or the tier and members with when it ends; the row opens Plans), any Op Passes, Change password. Then Sign out, "Your maps stay on this device when you sign out." and Delete account, low on the page. Landscape: Profile on the left under the top bar, the rest on the right. Offline it shows the last copy. | **Automated** (m27) |
| Account screen, how it looks | The faint terrain backdrop; the avatar's marks (initials; red ! while the email isn't confirmed, amber star with a subscription, amber ticket with an Op Pass); "Not confirmed yet." with Confirm on its own line under it on an unconfirmed account, a long address on one line. | Hand |
| Edit callsign | Account → the callsign's pencil opens the Callsign sheet, like Name and rank's: a CALLSIGN label over the field (× empties it), the default line, Cancel and Save, ✕ in the corner. Save saves and closes, on the device and the account; Cancel or ✕ keeps the old callsign. Over 16 characters or other symbols shows the rule; it can't be emptied while signed in. | **Automated** (m11: Save, on the device and the account; jest: `src/features/account/CallsignSheet.test.tsx`) |
| Edit callsign, the rest | Typed text sits where the placeholder was; Done on the keyboard saves; swiping the sheet down keeps the old callsign. Edited offline, it's sent once back online. | Hand |
| Account fields don't jump | On Sign in, Create account, Forgot password and Change password, typed text sits where the placeholder was (iOS). | Hand |
| Callsign from the account | Signing in to an account with a different callsign shows "Callsign set to X from your account". | **Automated** (m13) |
| First-launch callsign sheet | Opens once from Missions; Not now closes it and it doesn't come back. | **Automated** (m11) |
| My code | The QR draws. | **Automated** (m11) |
| Change password | Step 1 current, step 2 new. A wrong current password goes back to step 1. Success: "Password changed. This device stays signed in; any other device signed in to this account was signed out." A second phone on the account is signed out. Android's back button acts like the back arrow. | **Automated** (m08) |
| Sign out | From Missions → Menu → Account: instant, back to Missions. Missions and callsign stay on the device. | **Automated** (m11) |
| Signed out elsewhere | Sign the account out from another phone (change password there). This phone shows "Your sign-in ended. Sign in again to use your account." on the map, or "You're signed out." on Account. | **Automated** (m38) |
| Delete account | DELETE ACCOUNT shows the 30-day timeline, asks for the password, and "Keep my account" backs out. Deleting shows "Account deleted. Sign in within 30 days to restore it." Maps stay on the phone. | **Automated** (m09) |
| Restore | Signing in to a deleted account within 30 days asks "Restore account?" with the date it was requested. Restore account brings everything back; Sign out leaves it deleted. | **Automated** (m09) |
| First sign-in with missions on the phone | Asks in a sheet (not a popup) "Add this device's missions to your account?", naming how many and the email, with Cancel beside amber Add and sign in and no ✕. Add and sign in keeps them under the account; Cancel leaves you signed out on the sign-in screen. | **Automated** (m13) |
| The same sheet elsewhere | The back button on that sheet leaves you signed out on the sign-in screen, like Cancel. | **Automated** (m13) |
| The same sheet elsewhere, swipe and Forgot password | A swipe down on that sheet does what Cancel does. The same sheet comes up from Forgot password. | **Automated** (m35) |
| The same sheet elsewhere, Restore | With missions only on the device (signed out, never an account's), restoring a deleted account brings up the same sheet. | Hand |
| A second account on the phone | Signing in as another account opens its own (maybe empty) missions on Missions, with its own callsign. Signing back in to the first brings its missions and callsign back. | **Automated** (m13) |
| Nothing carries over between accounts | Nothing from the other account's open map (selection, drafts, quick plot) carries over after switching accounts. | **Automated** (m37) |
| Accounts picker | Signed out with two or more accounts used on the phone, Missions shows the MISSIONS OF … picker; switching shows that account's missions. | **Automated** (m13) |

## Terms and Privacy agreement

The gate is a full-screen "Terms and Privacy" prompt over the whole app. Signed out it shows "Agree"; signed in it also
shows "Sign out" and "Delete account". Legal documents are published in the Django admin (Core > Legal documents), and
a version only counts once it is published.

| Check | Expected | Automate |
|---|---|---|
| Fresh install, no connection | With Wi-Fi and data off, a fresh install shows the "Terms and Privacy" gate from the text bundled in the build. Agree opens the app. | **Automated** (m07) |
| New version, signed out | Publish a new Privacy version in the admin. A signed-out device that's online shows the gate; Agree opens the app. | **Automated** (m12) |
| New version, signed in | With the same new version, a signed-in device shows the gate too, with Sign out and Delete account. Until it agrees, new requests (sharing, invites, a new sync pass) are refused by the server (`terms_needed`). After Agree they work again. | **Automated** (m12) |
| Sync pass and live connection while behind | With a new version published, a sync pass already given keeps working until it expires (`SYNC_TOKEN_MINUTES`, 5 minutes), and an open live connection closes with 4009 `terms_needed`. After Agree they work again. | **Automated** (m19; the pass: server test `test_a_sync_pass_given_before_a_new_version_lasts_its_five_minutes`) |
| Account behind while offline | Publish a new version; once the signed-in device shows the gate, turn Wi-Fi and data off (or force quit and reopen offline: the gate is still there). Agree opens the app, which stays usable offline. Back online with the app left open, the server records the agreement within seconds, without the gate asking again (not even after the app goes to the background and back). | **Automated** (m12) |
| Agreement recorded once | Agree records one agreement, still one later and after the app comes back to the foreground. | **Automated** (m10) |
| Live locations reconnect after Agree | On a running shared mission with the map open and live locations on, publish a new version: the live connection closes and teammates go. Agree on the gate: the map is still open under it (the gate closes only what is over the map), live locations connect again and teammates come back without reopening the map. | **Automated** (m19) |
| Stopping sharing while behind | The gate covers the app, so the mission's switch can't be reached before agreeing: instead, as the account falls behind (the gate comes up), the device's position disappears from teammates' maps right away, not after 24 hours. | **Automated** (m19) |
| Account made in the admin | An account with no Terms agreement gets the gate on its first sign-in, with Sign out and Delete account. | **Automated** (m10) |
| Sign out while behind | On the gate, Sign out signs the device out. The device itself hasn't agreed to the new version either, so the signed-out gate follows ("The Terms or Privacy Policy changed…", Agree only), then Missions. | **Automated** (m12) |
| Delete account while behind | On the gate over an open map, Delete account starts the deletion as on Account ("Account deleted. Sign in within 30 days to restore it."), and the map under it is still open. | **Automated** (m10) |

## Map

| Check | Expected | Automate |
|---|---|---|
| Open a mission | A new mission centres on your first GPS fix (the crosshair metres from ME). | **Automated** (m06) |
| Opens where you left it | Pan a mission's map, leave it and come back: the map and the CTR readout are where you left them. | **Automated** (m06) |
| Toolbar | Menu, Activity, LAYERS, UNIT, POINT, LINE, POLYGON, MEASURE, PLOT, AVG, LABELS, 3D, OP. Portrait: full width, scrolls sideways. Landscape: top right, narrowing beside an open panel. Rotate back and forth a few times: it never runs off the edge, and Android's width doesn't wobble. Show toolbar text switches labels and icons. | Hand |
| Add a unit | UNIT → "Tap map" → tap or CTR → Add unit. Name, affiliation, type, echelon, rings, notes, location (Center / Map). With no name, Add stays disabled. The unit shows on the map. The next new unit starts with the affiliation, type and echelon used last. | **Automated** (m03: tap or CTR, Center / Map, it shows on the map; jest: `src/features/map-items/menus/AddUnitMenu.test.tsx`, and `src/stores/draft.test.ts` for the choices used last) |
| Unit symbol sets | Add unit → Symbol set reads Land · Air · Dismounted in words; each lists its own unit types; Echelon shows for Land only. Air and dismounted units draw on the map and reopen with their set and type. | **Automated** (m03: a dismounted unit draws and reopens; jest: `src/features/map-items/menus/AddUnitMenu.test.tsx`, `src/features/map-items/menus/EditUnitMenu.test.tsx`) |
| Add a point | POINT, the same way. | **Automated** (m03) |
| New unit and point symbols | Land: Special forces, SOF, Air assault, Aviation, Drone unit, Military police, Signal, Civil affairs, CBRN, Supply, Maintenance, Transportation. Points: Contact point, Passage point, Traffic control post (TCP), Firing point (FP), Supply point, Ammunition supply point (ASP), Ambulance exchange point (AXP), Mine, Vital ground (VG, purple like Key terrain), Detainee collection point (DET), Medical evacuation point (MEP; found by "medevac"), Booby trap. Each shows its own symbol in the list and on the map. | Hand |
| New area types | Polygon type lists Area of operations (AO), Attack position (ATK), Assault position (ASLT), Landing zone (LZ), Pickup zone (PZ), Drop zone (DZ), Detainee holding area (DHA), Forward arming and refueling point (FARP), Brigade/Division/Corps support area (BSA/DSA/CSA), Base camp (BC), Blue/Purple kill box (BKB/PKB), Dead space area (DA). Searching a label (e.g. "farp") finds it; a saved area shows its label on the map. | Hand |
| New and corrected line types | Line type lists FEBA, LD/LC, Final coordination line (FCL), Probable line of deployment (PLD, dashed), Battle handover line (BHL), Release line (RL), Delay line (DLY), Bridgehead line (BL), Main supply route (MSR), Alternate supply route (ASR). Restrictive fire line is solid. A new route is named ROUTE-1, reads "ROUTE …" and has no arrowhead; an older route named RTE-1 still reads RTE-1. A new axis is named AXIS-1; renamed DAVID it reads DAVID, still with its arrow. | Hand |
| Line/polygon point tap haptic | While adding or editing a line or polygon, tapping one of its points on the map gives a light tap (the same as selecting a unit), on select and on unselect. Locked shapes give none. | Hand (device) |
| Opened line keeps its labels | Tap a saved line, then Edit it: its name chips stay past both ends, turned along the line, as before it was opened. None covers the last point, and the last point can still be tapped. Turn the map: the chips stay upright. | Hand (device) |
| Teammate role symbol on the map | Two devices in a running shared mission, both sharing location. On device A set a role (Medic) on Team → Edit in the You card. Device B shows A as a blue dismounted Medic symbol, centred on A's position, with A's callsign below it clear of the frame. Your own marker on each device is unchanged. | Hand (2 devices) |
| Teammate facing cone | Device A turns around: on device B the see-through cone under A's symbol turns with A and shows past the frame on its side. Note whether the cone is too long or too short. | Hand (2 devices) |
| Leader mark | Device A turns Team leader on: device B shows the leader mark above A's symbol, and the callsign and cone still sit right. Try Leader with role Unspecified too. | Hand (2 devices) |
| Stale teammate dimmed | Device A stops sharing or loses signal for over a minute: on device B its symbol dims, the cone goes, and the age shows under the callsign. | Hand (2 devices) |
| Team menu role row | On device B, Team menu: A's row shows A's symbol and `A · Medic, leader`; with no role, the callsign alone. VoiceOver/TalkBack reads `A, Medic, leader`. The background state still shows in the row's words. Rows line up. | Hand (device) |
| Callsign, rank and role screen | From Team, Edit in the You card opens a full page (✕ closes it). No keyboard on open. Type in Callsign, then tap blank space or drag the page: the keyboard goes. Open Role: roles A to Z (Unspecified first), the chosen one on an amber fill with a check, every role can be scrolled to and searched, and picking one closes the list. Compare with the design (Team-identity frames on the RTAP App canvas). Save goes back to Team. Portrait and landscape, both platforms. | Hand (device) |
| Role preview matches | The preview at the top of A's Callsign, rank and role screen (How your team sees you) matches the symbol device B draws for A, for a few roles with and without Leader. | Hand (2 devices) |
| Dropdown choices | In Add unit, tap Unit type, then Echelon (and Point, Line, Polygon type): the choices slide in from the right over the form, inside the panel, under a header with Back, the field's name and (for long lists) a search button. The sheet stays the same height and the map above doesn't change; in landscape the slide stays inside the drawer. The search button opens a search box with the keyboard up, which narrows the list; pressing it again closes and clears it. Picking one, Back, or Android's back button returns to the form where you left it. | Hand |
| Long press | Off on a fresh install. On: adds an enemy unit; while drawing, it adds a point. | **Automated** (m04) |
| Long press, the rest | While adding or editing a unit, it moves that unit. Never in OP or while measuring. | Hand |
| Draw a line | LINE → CTR adds a point at the crosshair, Undo takes it back; fewer than 2 points: "A line needs at least 2 points" and Save off; Save adds it. | **Automated** (m04: two CTR points and Save; jest: `src/features/map-items/menus/AddLineMenu.test.tsx`, and `src/features/map/controls/LineDrawBar.test.tsx` for Undo) |
| Draw a line, the rest | Tapping the map to add points, Move to CTR, Done. | Hand |
| Draw a polygon | POLYGON → points (3 make one), or a circle: Set center at CTR, Radius; 0 or over 500 km keeps Save off and says "Radius must be more than 0 and at most 500 km" under the field (nothing while it's empty). | **Automated** (m04: a 2 km circle saved; jest: `src/features/map-items/menus/AddPolygonMenu.test.tsx`) |
| Draw a polygon, the area | As a circle, the area on the Radius heading appearing (once a radius is typed) moves nothing: the field and everything under it stay put. | Hand |
| View and edit an item | Tap an item: read-only view with Center, Show/Hide, Delete ("Tap again" to confirm). Edit unlocks; Cancel locks, and Save keeps the change. | **Automated** (m03: Hide, Edit and Cancel; jest: `src/features/map-items/menus/view/ItemView.test.tsx`, `src/features/map-items/menus/EditUnitMenu.test.tsx`) |
| View and edit, lines and rings | Fit for lines and polygons, Ring, Lengths. Opening a saved line fits it on screen. | Hand |
| Notes | "No notes — tap to add" edits in place; Save keeps the note. On Android the keyboard opens, not just a cursor (by hand). | **Automated** (jest: `src/features/map-items/menus/EditUnitMenu.test.tsx`, `src/features/map-items/menus/view/NotesPreview.test.tsx`) + Hand (Android keyboard) |
| Copy a coordinate (iPhone) | Long-press an item's coordinate copies it. | E2E |
| Stray map tap | Tapping blank map never loses text typed in Quick plot. (Set manually, and clearing the selection: by hand.) | **Automated** (m04) |
| Layers | Units / Points / Lines / Polys tabs with counts. Unit chips: All plus each affiliation; an empty one is dimmed. Search, Show all / Hide all, rings on and off, hide per row (a hidden unit is gone from the map), tap a row to open it (Back returns to Layers). An empty tab: "No … yet". | **Automated** (m03: a hidden unit is gone from the map; jest: `src/features/map-items/menus/LayersMenu.test.tsx`) |
| Layers, long lists | Counts stop at 99+; the Back to top button after scrolling a long list goes back to the first row. | **Automated** (m28) |
| Overlays | Add overlay, rename, show/hide, delete through its sheet ("Delete overlay?"). A duplicate name: "There is already an overlay named …". In an item's view: Add to / Take out of / Move to Base, each at once, with the line under them saying where it is. | **Automated** (jest: `src/features/overlays/OverlaysUI.test.tsx`, `src/features/overlays/DeleteOverlaySheet.test.tsx`) |
| Delete overlay sheet, the look | A sheet, not a popup: "Delete overlay?" … "Its items are not deleted…", Cancel beside a red Delete, no ✕; compare with the "Delete overlay sheet" frame. | Hand |
| Labels and 3D | LABELS turns names on and off; 3D tilts the map. | Hand |
| OP | OP → tap or CTR to place, drag to look around, the eye-height slider, Exit. The ME row shows the OP. On iPhone, a two-finger tap doesn't zoom out and snap back. | Hand |
| Measure | Set start → Set end → tap a point to edit, Set at CTR, Stop measuring. Snaps to units and points. | Hand |
| Averaging | AVG shows AVERAGE MODE; walking pauses it ("you moved …") with Resume / Stop. With location off or not on GPS, the message says what to switch on. | Hand |
| Readouts | CTR: the crosshair's grid, distance and bearing from you. ME: your grid, ALT, ± accuracy; tapping it recentres and follows. Landscape is compact bottom right; Minimal grids in landscape shows just the grids. Show center grid off hides CTR. A menu pulled past halfway hides them. Text and icons have the 1 px outline, no dark backing. | Hand |
| Crosshair and CTR buttons | The crosshair sits in the middle of the visible map beside any open panel. CTR actions show the crosshair icon. | Hand |
| Zoom and north | Zoom +/− (Show zoom buttons) and North up work. | Hand |
| MGRS grid | Show MGRS grid, labels, 100 m lines, color and line strength all change the map. | Hand |
| Units of measure | Coordinates (MGRS · Lat/Lon), Angles (Degrees · Mils), Altitude (Meters · Feet) change every readout, a form's ALT and an item's view (a form's location fields stay MGRS, for typing a grid), and changing back changes them back. | **Automated** (m06: the readouts; jest: `src/features/map-items/menus/view/ItemView.test.tsx`, `src/features/map-items/menus/AddUnitMenu.test.tsx`) |
| Map settings | Basemap, symbol size, label size, terrain height, terrain in 2D, north reference, manual declination and panel background each take effect. | Hand |
| Location off | Deny location: the banner "Location is off, so your position and range are hidden…" with Settings and Dismiss; dismissed, it stays gone. | **Automated** (m04) |
| Location off, the rest | Settings shows "Location is off…" with Open Settings. Turning it on in system settings and coming back shows your position. | Hand |
| Team menu on shared missions only | The toolbar shows TEAM on a shared mission and not on a personal one. | **Automated** (m20) |
| Team menu statuses | Menu rows match the map markers, in fuller words: Active · map open, Active · in the background, Last seen 3 min ago · had the map open / Last seen 1 hr 20 min ago · was in the background when dimmed (the map label says "3 min ago"), Not sharing their location when there is no marker. Your row: Active · sharing your location / Not sharing your location. (Ages in hours: unit tests.) | **Automated** (m20) |
| Team menu statuses, the symbols | Each teammate's role symbol as the map draws it, dimmed when stale or not sharing. | Hand |
| Team menu tap centers | Tapping a member with a position centers the map on them; the menu stays open. | **Automated** (m20) |
| Team menu tap centers, the zoom | Centering on a member keeps the zoom. | Hand |
| Team menu untappable rows | Not sharing members and the You row do nothing when tapped. | **Automated** (m20) |
| Team menu search | The search button (Open search / Close search) opens a field that filters everyone by callsign, rank or name; your own row ("… (you)") stays only while it matches too; with no match it reads "No members match "<search>"." | **Automated** (jest: `src/features/team/menus/TeamMenu.test.tsx`) |
| Team menu, your card | Your card is first, with your callsign and a YOU pill; screen readers read "<callsign> (you)" and your status. | **Automated** (m20) |
| Team menu, your card, the look | Your card is on a darker rounded card, with your blue arrow marker. | Hand |
| Team menu header | The header reads TEAM alone (no member count); Search and Manage team sit side by side on the right. | **Automated** (m20) |
| Requests waiting indicators | A hosts Op Iron; B asks to join with its code. Within a couple of seconds, without pulling down: A's Missions card for Op Iron shows a pill read as "1 request waiting", and tapping it opens Team for it (Requests, read as "Requests, 1 request waiting"); on Op Iron's map, TEAM has a dot (read as "TEAM, requests waiting"), and the main menu's Manage team row shows the count. A approves: every indicator goes. | **Automated** (m22) |
| Requests waiting, the look | The pill is amber on the map picture's top right corner (person-and-clock icon and the count, ringed in the screen's colour; compare with the "Mission card · join requests" design frame), not clipped, also on the last-opened card; tapping the rest of the card opens the map. The Team menu's Manage team button shows the count at its top right, and so does Manage team on Op Iron's ⋯ sheet in Missions. A request on another mission doesn't dot this map's TEAM. A member sees them only while Members can add people is on (turning it on or off updates them within seconds). Portrait and landscape; the count doesn't clip on the small header button. VoiceOver reads them as on Android. | Hand |
| Team menu status words | Status lines are words only, no icon beside them; Active is green on active rows. Use Developer menu → Team preview to see every state. | Hand |
| Team menu, mission not running | A mission that isn't running (tested: gone idle): the menu shows "Locations show while the mission is running." and every member, you included, reads Not sharing. | **Automated** (m20) |
| Team menu, mission ended or not started | The same on an ended mission and on one not started yet. | Hand |
| Team menu, Manage team | The Manage team button in the header opens the Team screen. | **Automated** (m20) |
| Team menu closes when sharing stops | With the menu open, losing the mission (removed, or the host deletes it): the menu closes for the sheet, and TEAM goes. (Ending sharing keeps TEAM: the menu then says locations show while the mission is running.) | **Automated** (m20) |
| Team menu layouts | Portrait shows a sheet and landscape a drawer; both scroll with a long member list. | **Automated** (m20) |
| Manual position | Use my position from Manual → Set: type a grid; the ME row uses it, marked MANUAL. | **Automated** (m06) |
| Manual position on the map | Choose on map, and Adjust on map for one already set. | Hand |
| Allow Once (iPhone) | After an Allow Once grant expires, choosing GPS asks again. | Hand |
| Activity dots | Amber while changes wait to upload (offline), going once they upload; blue for unseen changes from others (a teammate's new point, also in Activity and Layers). | **Automated** (m25) |
| Activity dot red | Red when a change needs fixing. | **Automated** (m16) |

## Quick plot

| Check | Expected | Automate |
|---|---|---|
| Open | PLOT → the card under the toolbar with zone, square, easting, northing. Zone and square come from the crosshair. | **Automated** (m02) |
| Open, the keyboard | Easting has the keyboard up on opening (on Android too, not just a cursor). | Hand |
| Typing | Each field moves on to the next once full, so a grid types straight through. Backspace in an empty field goes back one, so a whole grid erases in one go. | **Automated** (m02) |
| Pasting a grid | Pasting a full grid into the first field spreads it across all four. | Hand |
| Validation | "Valid · … from you" for a good grid; "Easting and northing need the same number of digits". Plot stays disabled until valid. | **Automated** (m02: the Valid line; jest: `src/features/quick-plot/QuickPlotEntry.test.tsx`) |
| Validation, pasted text | Pasting letters into easting or northing: "Easting and northing are digits only"; a pasted reference that isn't one: "Not an MGRS reference". | Hand |
| Plot | The map moves to the TEMP POINT; the card shows its grid and ALT. | **Automated** (m02) |
| Plot, first tap and the line | Plot works on the first tap with the keyboard up (iPhone). A dashed line runs from you to the TEMP POINT. | Hand |
| Clear and save | Clear removes it. Save → Unit / Point opens Add with the location filled in. | **Automated** (m02) |
| Stays open | Tapping the map doesn't close the card; Cancel does. Opening another menu ends quick plot. | **Automated** (jest: `src/features/map/MapScreen.test.tsx`) |
| Landscape keyboard (Android) | Cancel and Plot stay above the keyboard. | Hand |

## Sync and the shared mark

| Check | Expected | Automate |
|---|---|---|
| Who hosts, on the card | Once B joins, A's card says "You host · 2/N members" and B's "Host <A's callsign> · 2/N members". A mission only on this device says neither (ON DEVICE). | **Automated** (m24) |
| Groups and filters | With a mission hosted, one joined and one only on this device: HOSTING, JOINED and PERSONAL, each with its count, and the pills All / Hosting / Joined / Personal with theirs. A filter lists only its group, and stays picked after the app restarts. (How it all looks: Missions grouped by kind.) | **Automated** (m24: the groups and filters; m06: kept after a restart; jest: `src/features/missions/MissionsScreen.roles.test.tsx`) |
| Live edits | Units, points, lines and areas added, moved, renamed or deleted on one phone appear on the other within seconds. | Hand |
| Offline edits catch up | Put B in airplane mode, add, move and delete a few items, turn airplane mode off. A shows exactly those changes: nothing lost or duplicated. | Hand |

## Team screen

| Check | Expected | Automate |
|---|---|---|
| Opens as a modal with ✕ | Map menu → Manage team (the cog icon, as on the Team menu's Manage team button; the toolbar's TEAM opens the Team menu instead). iPhone: slides up as a card. Android: full screen. ✕ closes it, and the map menu has closed by the time you return. | **Automated** (m12) |
| Opens without a delay | Tapping Team or Settings in the map menu starts the slide straight away. | Hand |
| Owner layout | On A, top to bottom: the mission's name, the status line (run tag, OWNER, 2/9 members), the sharing control, requests, You, Mission settings (Members can add people; Stop everyone's location sharing and Learn more while sharing), then Teammates with + Invite and pending invites at its top. Compare with the Team screen (redesign) frames A–O on the RTAP App canvas. | Hand |
| Member view | On B: the status line with "Hosted by RAVEN", You with Leave mission at the bottom, Teammates with RAVEN (OWNER), the QR button; no Mission settings, + Invite or ⋯. B's mission code says "Anyone who scans or types this code asks to join. RAVEN approves requests." | **Automated** (m14) |
| The right ⋯ actions | On A, each teammate's ⋯ shows Remove and Force remove; each asks first in a sheet (Remove says they keep a copy). Members have no ⋯. | **Automated** (m14, m23) |
| ⋯ menu near the bottom | With enough teammates to scroll, scroll to the bottom and open the last teammate's ⋯: the menu opens above the button, all of it on screen, clear of the navigation bar. Rows higher up still open it below. Both platforms, portrait and landscape. | Hand |
| Status pills | LIVE (or ENDED / STOPPED / NOT STARTED), OWNER and "2/9 members" sit on one centred line, the pills the same height. | Hand |
| End sharing confirm | Its red End sharing has the dark disc behind the stop mark, like the button on Team. | Hand |
| Every sharing state | The host's card: Not shared yet (Start), Live · 1/9 members, Sharing ended (By you), Stopped by itself (By itself); B's line for Live (Hosted by), ended and stopped. | **Automated** (m30: not shared, the host's Live, a member's Live; jest: `src/features/sharing/TeamScreen.test.tsx` for ended and stopped); full and Op Pass card m32; too many members m29 |
| Every sharing state, the rest | The dev wrench's steps. (Plan ran out: flow m34.) | Hand |
| You card | Role symbol as the team sees you; second line follows rank, role and leader (Add rank and role with neither opens Edit); a numbered or kept callsign shows its note. Your location lines: shared / map open / no permission (Open Settings) / Not shared, and while not running "Turned on · shared once sharing starts" or "paused while sharing is ended / stopped". | Hand |
| Landscape | Rotate: the same single scrolling column, nothing side by side. | **Automated** (m26) |
| Invites and requests arrive on their own | Two devices, both on Wi-Fi with the app open. A invites B: B's Invites section (and the map's Back to missions badge, with B on a map) shows it within a couple of seconds, without pulling down. B declines: A's Team (open) drops the pending invite within a couple of seconds. C scans A's code: A's Team shows the request at once; A declines: C's My requests says declined. Cancelling an invite or a request clears it on the other device the same way. | **Automated** (m14, m22, m15, m28) |
| Invites and requests, no polling | Nothing on either device asks the server every 15 s any more (server logs: no repeated /invites/ or /join-requests/ GETs while idle). | Hand |
| Pull to refresh (Android, approvers) | As the owner, or a member while Members can add people is on, pulling down reloads requests and pending invites (a request that moved no inbox stamp, from test-setup, shows only after the pull). A member without the switch has none. iPhone has none; it updates every 15 s. | **Automated** (m26) |
| Untouched Team keeps taking taps (iPhone) | Open Team, touch nothing for 40 s, then tap. Everything still responds. | E2E |
| Personal mission | On A, a mission never started shows "Only on this device. Start sharing to bring your team in." and Start sharing. No QR button. | **Automated** (m12) |

## Inviting someone

| Check | Expected | Automate |
|---|---|---|
| Invite by scanning their code | B: Account → My code. A: Team → + Invite → Scan their code, scan B's screen. B gets an invite. | Hand |
| Invite by typing their ID | A: Team → + Invite → Enter ID, type B's public ID (on B's Account). B gets an invite. | **Automated** (m23) |
| Invite card and badge | B's Missions shows "Invited by RAVEN" with rank, name and member count. Back to missions in the map menu shows a badge with the count. | **Automated** (m14) |
| Accept | The mission appears on B and starts syncing. | **Automated** (m14) |
| Decline | The card goes from B, and the pending invite from A's Team. | **Automated** (m14) |
| Owner cancels an invite | A cancels a pending invite on Team; the card disappears from B by itself. | **Automated** (m14) |
| Wrong kind of code | Scanning a person's code on Missions, a mission code on Scan their code, or a QR code not from RTAP each says what the code is and what to scan instead. | Hand |

## Asking to join with the mission code

| Check | Expected | Automate |
|---|---|---|
| Mission code draws | A: Team → QR button. The code draws, not a blank square, with the code to type under it (like K7MQ-4XRT: 8 letters and numbers, never 0, O, 1, I, L or U). | **Automated** (m22) |
| Tall sheets scroll | In landscape (iPhone and Android), a shared mission's ⋯ sheet and the Missions menu (☰) reach their last row (Leave, About), scrolling under their title where they don't fit; the title and ✕ stay put. (On a Pixel 7a both fit.) | **Automated** (m15) |
| Tall sheets scroll, Start with… | In landscape, Start with… scrolls the same way. | Hand |
| Code on the ⋯ sheet | A member's ⋯ sheet on a running shared mission shows MISSION CODE with the code and Copy / Share, above its rows; Manage team opens Team. A mission only on this device has none, and no Manage team row (Rename, Delete and Start sharing). | **Automated** (m15: the member's sheet; jest: `src/features/missions/MissionActionsSheet.test.tsx` for the mission only on this device) |
| Code on the ⋯ sheet, host and stopped | The same on the host's sheet and on a stopped mission; Manage team has the cog icon (as on the map menu). | Hand |
| Copy and Share | Copy puts K7MQ-4XRT on the clipboard. | **Automated** (m15) |
| Copy, the button | The Copy button itself turns to a green check (Copied) for two seconds; no toast. | Hand |
| Share | Share opens the share sheet with "Join "<mission>" in RTAP: on Missions, tap Join a mission, then Enter code, and type K7MQ-4XRT." | Hand |
| Mission code works offline | With A in airplane mode, the mission code sheet still shows the code. | **Automated** (m15) |
| Request to join | C: Missions → scan A's mission code. The request shows under JOINED on C as a dashed amber card on a faint amber fill, short dashes the same thickness on every side and corners like the mission cards above (amber clock tile, the mission's name, "Waiting for approval" in amber; compare with the "Pending request · A" design frame; a declined one keeps the plain grey dashed look), with Cancel (with no missions yet, the list shows instead of the empty screen), and on A's Team with C's name and rank. | Hand |
| Join sheet | Signed in, Join a mission opens a sheet with Scan QR code and Enter code, not the camera; Enter code opens in the sheet's place. Signed out it says joining needs an account. | **Automated** (m15) |
| Join sheet, Scan QR code | Scan QR code opens the scanner in the sheet's place. | Hand |
| Code boxes | Enter code shows eight boxes with a dash between the fours. Typing fills them left to right in capitals; the dash is never typed. Pasting "k7mq-4xrt" or "K7MQ 4XRT" fills all eight. Backspace clears from the end. Portrait and landscape: all eight boxes on screen. | **Automated** (m15: capitals and landscape; jest: `src/components/ui/CodeInput.test.tsx` for pasting and Backspace) |
| Code boxes, the look | The next box ringed amber; the boxes fit the sheet on iPhone too. | Hand |
| Type the code | C: Join a mission → Enter code → type A's code in lower case, with or without the dash → Request to join. It closes, "Request sent to <mission>" shows, and the request is under JOINED. A wrong-shaped, wrong or reset code says "Invalid code. Double check the code and try again." | **Automated** (m15) |
| Type the code, from the scanner | The scanner's Enter code leads to the same form, and closing it from there closes the scanner too. | Hand |
| Cancel asks first | On C, Cancel on the request opens a sheet (not a popup), "Cancel request?", with Keep waiting beside a red Cancel request and no ✕. Offline, Cancel request says so in the sheet, which stays. | **Automated** (m15) |
| Approve | When A approves, the mission appears on C and the request disappears by itself, without pulling to refresh. | **Automated** (m15) |
| Decline | C's request shows as declined, and Dismiss removes it. | **Automated** (m15) |
| Reset code | A: mission code → Reset code: the sheet turns into "Reset code"; Cancel goes back to the same code. Reset → back on a new code, marked new, and it draws; the old code is refused ("isn't valid any more") and the new one asks to join. | **Automated** (m22) |
| Reset code, the rest | The green hint "Code reset. The old code no longer works." until the sheet closes. An open mission code on B switches by itself; the old code is refused (flow m22). A request sent before the reset still waits on A's Team, and A can approve it. | **Automated** (m22) |
| Reset code, scanning the old code | Scanning the old code says it doesn't work. | Hand |
| Reset code, the look | The confirm step's look (Cancel beside a red Reset, no ✕, no popup); VoiceOver/TalkBack says "Code reset". | Hand |

## Members can add people

| Check | Expected | Automate |
|---|---|---|
| Switch on | B sees + Invite, can invite, and can see and approve requests. B's mission code says requests show on Team for B to approve. | **Automated** (m18) |
| Switch off | B's controls disappear. An invite B sent earlier still works. | **Automated** (m18) |

## Leaving, removing, deleting

| Check | Expected | Automate |
|---|---|---|
| Leave, keeping a copy | B: Team → Leave mission (bottom of the You card) → Keep a copy. B keeps a local copy, A's Team no longer lists B, A's Activity shows "HAWK left the mission". | **Automated** (m16) |
| Leave without a copy | The mission goes from B entirely. | **Automated** (m16) |
| Leave while offline | With Wi-Fi and data off: "Couldn't reach the server, so leaving … was unsuccessful. Make sure you're online, then try again." Nothing changes. | **Automated** (m16) |
| Owner removes a member | B's mission becomes a local copy, with "You were removed from … Your copy is kept on this phone." A's Activity shows "RAVEN removed HAWK". | **Automated** (m16) |
| Owner force removes a member | The mission disappears from B with "… was removed from this phone by its owner." Activity shows "RAVEN force removed HAWK from the mission". | **Automated** (m16) |
| Owner deletes the mission | A taps ⋯ on the mission → Delete → Delete. B gets a notice that the owner deleted it, and keeps a copy. | **Automated** (m16) |
| Removed while on the map | With B on the mission's map, A removes B. The map explains the mission went and offers what to do next. | **Automated** (m16) |
| Notices stay dismissed | Each notice dismisses and stays gone after closing and reopening the app. | **Automated** (m16) |

## One account on two phones

| Check | Expected | Automate |
|---|---|---|
| Gone while open | B has the map open when A removes B (or deletes the mission): a sheet over the map (not a popup), "Removed from mission" / "Mission deleted", never naming who (a deletion says "was deleted by its host", and with a copy "A copy of this mission has been saved to your device. Open your copy to continue working."). With a copy: Go to Missions beside amber Open my copy, which opens the copy; without: Go to Missions alone. No ✕; swiping it down isn't possible on iOS, and the back button goes to Missions. The notice doesn't show again on Missions. | **Automated** (m16, m20) |
| Leave on one phone | Without a subscription, B leaves keeping a copy while B2 has the map open: B2 goes back to Missions with no popup, no notice and no copy (the copy is B's alone). | **Automated** (m16) |
| Leave on one phone, a synced copy | With a subscription, B leaves keeping a copy: the copy shows SYNCED on B and appears on B2's Missions list, one copy, not two; B2 makes none of its own. At the cloud mission limit the copy stays on B only. Needs two real devices (or a device and the simulator), as the API can't make the leaving device's copy. | Hand |
| Queued edits on the other phone | B2 in airplane mode edits the mission; B leaves; B2 back online: B2's map stays open on a copy of its own holding its edits. | **Automated** (m16) |

## Starting and ending a mission (host pays)

Run on A (the host, subscribed) and B (no subscription). Dev builds: Team's wrench on the status line has Make idle and
Fill seats; Missions' wrench steps the test subscription through the tiers and adds a test Op Pass.

| Check | Expected | Automate |
|---|---|---|
| Personal missions stay on the phone | Sign A in with a few missions on the phone. Nothing uploads: B (or the admin) sees none of them. Each mission's Activity says "This mission stays on this device. Start sharing to bring your team in." | **Automated** (m12) |
| Start shares and starts | On A, with two missions only on the device, Team → Start sharing on one: "Live · 1/9 members", End sharing, and the Show mission code button appears. Only that mission reaches the server. | **Automated** (m30) |
| Starting… while it starts | Start sharing reads "Starting…" until the server answers (too brief for a test to catch). | Hand |
| A free member joins | B scans A's code (or accepts an invite) with no subscription, and joins. Live locations and edits work both ways. | Hand |
| Invites to a stopped mission wait | A ends the mission, invites C. C's Accept says "That mission isn't being shared right now, so you couldn't join. Ask its host to start sharing it, then tap Accept again." and the invite stays. A starts it; C's Accept works. | **Automated** (m14) |
| Seats | On Squad (9), fill seats to 9 with the dev wrench: the host's Team reads "9/9 members" in red, and approving a tenth person's request says "This mission is full (9 of 9 members), so they weren't added…". Fill to 10 and End sharing: Team shows "Too many members to share it: 10, and your plan allows 9…" with See plans, and no Start sharing. | **Automated** (m29) |
| Seats, the joiner's side | With the mission full, a tenth person's Accept on an invite says "That mission is full (9 of 9 members), so you couldn't join…", and the invite stays; once there's room, Accept works. | **Automated** (m29) |
| One running mission | Start sharing a second mission while one is shared: ""<first>" is already being shared, and you can share one mission at a time. End sharing it, then tap Start sharing again." | **Automated** (m24) |
| No plan | On an account with no subscription and no Op Pass, Team → Start sharing opens "Sharing needs a plan or pass" (what a subscription and an Op Pass give, and that the mission starts once you have one) with See plans and Not now. Not now goes back, and nothing reaches the server. | **Automated** (m30) |
| Op Pass | With only a test Op Pass, Start uses it: Account then lists it used on that mission, running out 72 h after the first start. A second mission can't start with it. | **Automated** (m18) |
| End | B's map turns view only (add tools greyed) with a toast saying it isn't running any more, when A ends sharing; B's live location leaves the server. | **Automated** (m18, m16) |
| End, the host's side | A: End sharing asks first, then the card reads "Ended. Start it again to pick up where you left off." | Hand |
| Start again picks up | A starts it again: B's items are still there, B can edit again and B's live location comes back. | **Automated** (m16) |
| Start again picks up, members and history | The same members and history after starting again. | Hand |
| Idle end | A shared mission unused for 24 hours (staging's dev endpoint, or the dev wrench → Make idle) stops by itself. The host's Team reads "Stopped by itself after 24 hours unused. Start sharing again…" with By itself and Start sharing, and the card STOPPED. A member's open map turns view only at once, with a toast. | **Automated** (m24) |
| Member's side of End and Start | With B on the map, A ends the mission: B sees "This mission isn't being shared any more…" and the add tools grey out at once. B's Missions card locks (ENDED) or unlocks within a few seconds of the host's End or Start, without leaving the screen, and with B's device making no requests for it. | **Automated** (m18) |
| Paused on Missions | While A's mission isn't running, B's card shows its ENDED / STOPPED tag. A tap opens a sheet (not a popup), "<Mission> isn't live", with ✕, Make a copy (plain) and Open (amber): Open opens the map view only (the add tools greyed out), Make a copy opens the copy, ✕ closes it. Compare with the "Mission isn't live sheet" frame on the RTAP App canvas. Both platforms. | **Automated** (m18) |
| Edits made while stopped | B in airplane mode; A ends the mission; B edits it; airplane mode off. The edits go into "<name> (copy)" on B's phone only, and a sync problem says "Changed while the mission wasn't running." | **Automated** (m16) |
| Lapse | End A's subscription while the mission runs: A's Team turns to a red card, "Stopped: your subscription or Op Pass has ended. Get a subscription or an Op Pass in Plans, then start sharing again." with See plans only (Team asks the server for A's plan again, so no Start the server would refuse). Renewed while it's stopped this way, the mission is Live again by itself. B (a member, map open): the map turns view only within seconds and Team reads the member's stopped line. | **Automated** (m34) |
| Lapse, the rest | B's live location stops within a minute (as B's device shows it); with only an unused Op Pass, Start sharing appears beside See plans, the same height. | Hand |
| Background | Put A in the background for a minute, edit nothing; bring it back. Sync reconnects and anything queued uploads. | Hand |

## Activity

| Check | Expected | Automate |
|---|---|---|
| Member events | Joined, left, removed and force removed rows appear. | **Automated** (m23) |
| Account deleted row | Once a deleted account is purged, the host's Activity shows "<callsign> deleted their account and left the mission". | **Automated** (m23) |
| Blue dot for unseen changes | Changes by others show a blue dot until you've opened Activity. | **Automated** (m23) |
| Callsign at the time | Each row shows the callsign the person had then, even after they change it (joined under the old one; the change and later rows under the new one). | **Automated** (m25) |

## Name and rank (account)

| Check | Expected | Automate |
|---|---|---|
| Edit name and rank | Account → Name and rank: Rank, First name and Last name, in portrait and landscape. In landscape, the fields fit on one row and ✕ closes the sheet. | **Automated** (m11, m38) |
| Name and rank, the rest | Each label sits over its field. On Android in landscape the keyboard doesn't cover the fields. With larger text the sheet scrolls to Cancel and Save. | Hand |
| Sheets close the keyboard | In the Callsign and Name and rank sheets (and New mission), tapping the sheet away from a field or button (its title, a note) closes the keyboard, in portrait and landscape. | Hand |
| Shown to the team | Under the callsign on Team on both phones, on invite cards, and on join requests. | **Automated** (m14, m23) |
| Hidden from outsiders | Someone not in the mission never sees them: their join request shows only the mission and its count (an invite shows only its sender's). Once in, Team shows them. | **Automated** (m39) |

## Mission rank and callsign

| Check | Expected | Automate |
|---|---|---|
| The card on Team | Team's YOU card shows your callsign, your rank and role (or Add rank and role in amber), and Edit. | **Automated** (m17) |
| The screen | Edit opens "Callsign, rank and role" For <mission>, with How your team sees you at the top. Empty fields show the account's callsign and rank; Rank shows Optional while empty. ✕ closes it on both platforms. | **Automated** (m17: opens it to Save; jest: `src/features/sharing/MissionIdentityScreen.test.tsx`) |
| Set a mission callsign and rank | Save: the You card shows them on this device and the teammate's Team on the other, and Activity shows the old callsign crossed out next to the new one. | **Automated** (m17) |
| Clear back to the account values | Empty both fields and Save. Team shows the account callsign and rank again. | **Automated** (m17) |
| Taken callsign refused | Type another member's callsign: "The callsign … is already taken in this mission. Callsigns within a mission must be unique. Choose another." Only the callsign field turns red, and the screen stays open. | **Automated** (m17) |
| Numbered on joining | C's account has the same callsign as someone in the mission; C joins and becomes "<callsign> 2", with a one-time Missions notice ("… is already taken in <mission>, so you're … 2 there…") and a note on the You card ("… is already taken in this mission, so you're … 2 here. Tap Edit to change it."). Activity's joined row shows "<callsign> 2" (a new member gets no separate callsign row). | **Automated** (m17) |
| Changing the account callsign | Missions where you didn't set one follow the new callsign; one where you set one keeps it; where the new one is taken, you keep the old one, with a notice and a note on the card. | **Automated** (m17, m39) |
| Saving only a rank keeps the number | As "<callsign> 2", change only the rank. You stay numbered, and the You card keeps its "… is already taken…" note. | **Automated** (m17) |
| About explains it | About → Callsign and rank reads correctly. | **Automated** (m06: About opens; jest: `src/features/about/AboutScreen.test.tsx`) |

## Live locations

| Check | Expected | Automate |
|---|---|---|
| Teammate appears and moves | With both phones on the shared mission's map, B's marker appears on A within seconds and follows B as B moves. It looks like your own position icon, a little smaller and with no arrow in the disc: a blue disc with a white ring, a translucent blue facing cone behind it, and B's callsign. | Hand |
| Heading cone | The cone turns around B's disc as B turns, pointing the way B faces, also when A rotates the map. With no heading there's no cone. | Hand |
| Still, never dims | Both phones on the map, set down still (or indoors without GPS) for 5 min or more, while you pan around. Neither marker dims on the other phone. | Hand |
| Labels hide zoomed out | Zoom A out past the level where point labels disappear: B's callsign disappears with them, and B's disc and cone stay. Zoom back in: the callsign returns. | **Automated** (m21, via `scripts/e2e-map-labels.sh`, which reads the screenshots with the Mac's text recognition) |
| Closing the app dims | B goes silent (closing the app; the flow stops B's updates through the API): after 60 s A's Team menu says "Last seen 1 min ago · had the map open" (or "· was in the background"). | **Automated** (m20) |
| Closing the app dims, a real close | B really closes the app (swiped away or backgrounded without background sharing): A's Team menu says Last seen after a minute. | Hand |
| Closing the app dims, the marker | On A the marker dims after 60 s, its cone disappears, and it shows the age: "<N> s ago", then "<N> min ago", then "<N> h ago". | Hand |
| Gone after 24 h | With B still closed, B's marker stays on A, dimmed, with its age in hours ("3 h ago"), and disappears 24 h after B's last update. (The 24 h cut-off itself is covered by the server tests; a hand check only needs the marker still there after an hour or more.) | Hand |
| Share off hides you | B turns off Your location on the mission's Team screen with B's map open: B's position is gone from the server at once. (A's side, B sharing with the map open then turning off, is flow m26: A's Team menu lists B in the same states the markers show.) | **Automated** (m19) |
| Share off hides you, map closed | The same with B's map closed (sharing from the background): B vanishes from A at once. | Hand |
| Share off while offline | With B in airplane mode, turn Your location off on Team, then turn airplane mode off. B vanishes from A once B is back online. | **Automated** (m19) |
| Switch hidden | Signed out, a shared mission's Team has no Your location row (signed in, it has). | **Automated** (m19) |
| Switch hidden, live locations off | With live locations off on the server, Team has no Your location row. | Hand |
| One marker for one account | B and B2 are on the same account and both have the map open. A sees one marker for B, not two. | Hand |
| Hand over | B's phone switches Your location off, closes the map or signs out: B2's marker shows on A at once. If B's phone just goes silent, B2 takes over 60 s after it stops. There's never a gap or a second marker. | Hand |
| Removed, left or stopped | When B is removed from the mission, leaves it, or the mission ends, B's marker vanishes from A's map (checked on A's Team menu, which lists the states the markers show). | **Automated** (m26) |
| Removed, left or stopped, the rest | B's marker also vanishes when the mission goes idle (A's Team menu says locations show while the mission is running, everyone Not sharing) or it's deleted (B's map shows Mission deleted). | **Automated** (m20) |
| Removed, left or stopped, plan lapse | B's marker vanishes when A's plan lapses (automated with batch 4's staging addition). | Hand |
| Your location on by default | A fresh join of a mission shows Your location already on in its Team screen. | **Automated** (m19) |
| Your marker without touching it | After that fresh join, B's marker appears for teammates without B touching anything. | Hand |
| Locked-device walk (iPhone and Android) | Both on a running shared mission with Always allowed; B opens the map, locks the device and walks. On A, B's marker turns hollow and keeps moving. iPhone shows the location indicator; Android shows "Sharing your location" / "With <Mission>. Turn it off on the mission's Team screen." Unlock and open the map: the marker is solid again. | Hand |
| Keepalive while still | B locked and standing still for 5 min or more: B's marker on A doesn't dim or show an age. | Hand |
| Denied and While Using | Location denied: Your location says "Not shared. Allow location for RTAP in Settings to share it." with Open Settings, and no prompt repeats on later opens. With only While Using: "Shared while the map is open. Allow Always in Settings to share in the background."; the marker shows while the map is open and the app doesn't ask again. The one-time "Share in the background" sheet shows once before the system's Always prompt; Not now doesn't ask again. | Hand |
| Android 12 and later start | With the map open and Always allowed, background sharing starts with the map open: the notification appears while the map is open. | Hand |
| Owner stop, locked device | A taps Stop everyone's location sharing in Mission settings (confirm; toast "Everyone's location sharing is off."), only shown while the mission is sharing (not before it starts, nor once ended or stopped); Learn more under it opens the short explanation sheet. B's locked device stops sharing (notification or indicator goes) and B's marker vanishes on A. | Hand |
| Owner stop, offline device | B in airplane mode when A stops everyone, then back online: Your location is off on B. On next open, B sees once "The mission owner stopped location sharing for everyone." with "To share yours again, turn on Your location on this mission's Team screen." Not shown again. B turns it on and it stays on. | **Automated** (m19) |
| Owner stop, notice after unlock | B shares from the background with the device locked when A stops everyone. B's sharing stops (notification or indicator goes) and no toast flashes by unseen. B unlocks and opens RTAP: the notice "The mission owner stopped location sharing for everyone." / "To share yours again, turn on Your location on this mission's Team screen." shows once, and not again on the next open. Also with RTAP swiped away before unlocking: shown once on the next open. | Hand |
| Joined after an owner stop | A stops everyone, then C joins the mission. C's Your location stays on and C sees no notice. A stopping everyone again while C's map is open: the notice, and C's switch off. | **Automated** (m19) |
| Joined after an owner stop, the marker | In that case C's marker appears on A (C's positions are accepted). | **Automated** (m19) |
| Rename while locked (Android) | B shares from the background with the device locked; A renames the mission. B keeps sharing (B's hollow marker keeps moving on A, the notification stays). B unlocks with the map open: the notification shows the new name, and sharing carries on. Also when B's role changes while locked. | Hand |
| Swipe-away stops | B shares from the background, then swipes RTAP away from the app switcher: sharing stops, B's marker dims and goes after a minute, and the notification or indicator goes. | Hand |
| No resume after a system relaunch | After the system relaunches the app on its own (Android: kill it from developer options; or after a restart), nothing shares until B opens a mission's map again. | Hand |
| Off in one mission only | B on two shared missions turns Your location off in one: B's marker disappears there and stays in the other. | **Automated** (m26) |
| Markers: live, background, stale | A sees B as B's role symbol. With the map open the cone shows facing; from the background it shows direction of travel (none when still), and the symbol looks the same (only B's Team menu row says "in the background"). After a minute without updates B is dimmed with its age ("<N> min ago") and no cone. | Hand |
| Back in front, standing still | B locks their device for a minute without moving (A's Team menu says B is in the background), then opens the app again: within 15 s A's Team menu says map open and B's symbol is not dimmed. Both platforms. | Hand |
| Background doesn't keep a mission running | A mission nobody opens or edits for 24 h stops by itself even while B shares from the background. (The cut-off is covered by server tests; hand check: it still stops.) | Hand |
| About: Team locations | About → Team locations (contents row and section 06) reads correctly: who sees you, the markers, background sharing, stopping, the owner's stop. | Hand |
| Manual position | B switches its position to Manual: B's marker disappears for A. Switching back to GPS brings it back. | **Automated** (m26) |
| Two teammates close together | With B and C close together, both labels are readable on satellite and on a light basemap, in light and dark themes. | Hand |

Older development and preview builds (from before background sharing) can't acknowledge an owner stop: after A stops everyone, such a build's positions keep being refused even with Your location turned back on. Run the owner-stop checks on current builds only.

## Purchases

Development builds buy through RevenueCat's Test Store (`docs/store-purchases-setup.md`, stage 1); store builds through App Store sandbox (TestFlight) and Play license testers (stage 2).

| Check | Expected | Automate |
|---|---|---|
| Plans shows the store's prices | Account → Plan row: the plan pill (FREE PLAN or the plan in use); Subscription lists four tiers with members and prices, Monthly / Annual switch them and the terms under the button; Op Pass lists three passes with the 72-hour card and "One-time purchase". Picking a tier changes the button ("Subscribe · Platoon $9.99/mo"). Restore purchases, Terms and Privacy under it. Portrait and landscape, iPhone and Android. | Hand |
| Buy a plan | Pick Squad and press Subscribe: the store's sheet, then "Squad is active" shows on Plans, which stays open with the pill on SQUAD PLAN and Squad marked CURRENT. Account shows Squad Monthly · 9 members. Start on a personal mission works. | Hand |
| CURRENT follows the period | With Squad monthly, Plans opens on Monthly with Squad CURRENT; on Annual, Squad isn't CURRENT and the button says Switch. With Squad annual, it opens on Annual. | Hand |
| Switch tier | With Squad, Switch to Platoon: Account shows Platoon · 30 members; on Android only one subscription remains in Google Play. | Hand |
| Buy an Op Pass | Op Pass → Squad → Buy: "Op Pass added"; Plans' Op Pass card shows 1 unused Op Pass; starting a mission uses it (72 h). | Hand |
| Op Passes on Account | After getting a pass, Account has an Op Passes row: "Squad Op Pass, Not used yet. Bought …". Once a mission starts with it: "In use on <mission>. Expires …". No row without passes. | **Automated** (m18; jest: `src/features/account/AccountScreen.test.tsx`) |
| Op Passes on Account, used up | Used-up passes drop off the row (none left: no row). | **Automated** (m32) |
| Start with… | With Squad and a Platoon pass, Team → Start opens Start with: Squad (picked) and Platoon Op Pass; in landscape its Start sharing is reachable. Start with the pass: 1/30, and Account shows the pass in use. With only a subscription that fits, Start starts at once; whenever a pass fits, even just one and no subscription, Start with opens. Two unused passes of a tier are listed once ("2 unused"). | **Automated** (m18, m40; jest: `src/features/sharing/CoverSheet.test.tsx` for "2 unused") |
| Start with…, store periods | With a store plan (Squad Monthly), the option reads "Squad Monthly". | Hand |
| First run: empty Missions | No missions: "No missions yet", one line on what a mission is, Create mission, Join a mission, and How RTAP works (opens Help). Create mission stays on Missions. Signed out, Join a mission opens a sheet saying an account is needed; its Sign in opens Sign in. Portrait and landscape (all three reachable). | **Automated** (m06; jest: `src/features/onboarding/onboarding.test.tsx` for the join sheet's Sign in) |
| Empty Hosting and Joined | With a mission on the device and none hosted or joined, Hosting's dashed card says the next step: signed out "Sign in" (opens Sign in); no plan or pass "See plans"; able to share "Start sharing" naming that mission (it shares); no mission of your own "Create". Joined's card says "Join a mission"; signed out it opens the sheet saying an account is needed. While searching, the dashed cards are hidden. | **Automated** (m31: needs a plan, Start sharing; jest: `src/features/missions/MissionsScreen.roles.test.tsx` for the rest) |
| Empty Hosting and Joined, the rest | PERSONAL first, then HOSTING · 0 and JOINED · 0. Signed in, Join a mission opens the scanner. The Hosting and Joined filters show the same cards when empty; with missions joined, + Join sits on the JOINED heading; no Scan button in the header, no "Tap ⋯" hint; Help shows WAYS TO USE RTAP and the four steps. | Hand |
| Buy then share | Free account, Start sharing on Team or a card's ⋯: "Sharing needs a plan or pass" with Not now and See plans. The empty Hosting card's See plans opens Plans saying "To start sharing, pick a plan or an Op Pass". | **Automated** (m12, m30; jest: `src/features/purchases/PlansScreen.test.tsx` for what Plans says) |
| Buy then share, buying | Buying a plan goes straight back and the mission starts sharing; buying an Op Pass goes back to Start with to pick it. | Hand |
| Plan chip | Missions' account panel shows FREE, or SQUAD · 9 and any unused passes; tapping opens Plans. | **Automated** (m31: a plan and pass; jest: `src/features/missions/list/PlanChip.test.tsx`, `src/features/missions/list/MissionsAccountPanel.test.tsx`) |
| Loading spinners | On a slow device (or a big account): Missions, a mission's map while it opens, Activity, Layers and Callsign and rank show a muted spinner if loading takes more than a moment; a quick load shows none. Already there: Team's Sharing card, an item's panel, a card's ⋯ sheet, the mission code and Plans. | Hand |
| No flash of a wrong state | Force-quit with a stopped mission (and a running one) in the list, reopen: each card shows its real state from the first frame; a stopped one never shows as running first. Same coming back from the background after 20+ minutes. Also on the map: hide an item, reopen the mission (it never shows for a moment); open an item (Hide/Show, Ring, its overlays and its sync line are right the moment it opens, never changing after); Layers, Activity (no initials or new marks changing), the Menu's Team line, Mission code, Callsign and rank, a card's ⋯ title, and Account's Op Passes all open complete. | Hand |
| Hosted missions limit | With the limit at 2 (staging's test setup), host two missions (running or stopped), then Start sharing a third: "Max missions in the cloud reached. Delete an old mission, then try again."; nothing is shared. Delete one of the two, Start sharing again: it shares. The limit goes back to 100. | **Automated** (m27) |
| Avatar badge | The account avatar shows a red ! while the email is not confirmed; else a star with a subscription, a ticket with an Op Pass and no subscription; no badge with neither. | **Automated** (m27, m31: a plan and pass; jest: `src/features/missions/list/Avatar.test.tsx`, `src/features/missions/list/MissionsAccountPanel.test.tsx`) |
| Avatar badge, the look and ending | The badge is amber (red for !) on the portrait header, landscape column, rail and folded chip; the folded chip shows a plain dot in the same colour. The badge goes once a plan or pass ends. | Hand |
| Same Start / End on Team | Team's Start sharing and End sharing are the same buttons as on the ⋯ sheet: amber with a play mark, darker red with a white stop mark; Starting… / Ending… while they work. | Hand |
| A mission's ⋯, the actions | A long press opens the sheet too. Rename edits the name in the sheet (Cancel goes back unchanged; Save renames and the sheet slides away); Delete asks in it (Cancel back to the rows; Delete removes it); a member's Leave asks in it, and Cancel changes nothing. | **Automated** (jest: `src/features/missions/MissionActionsSheet.test.tsx`, `src/features/missions/list/cards.test.tsx`) |
| A mission's ⋯ | Each card ends in ⋯ (long press too). The sheet shows the mission's picture and name, with its run tag and "You host · 4/300" (a mission only on this device says so). A shared mission's MISSION CODE with Copy and Share; Manage team (cog icon), Rename and Delete (Delete red, "Delete this mission"; a member: Manage team and Leave, Leave red); then the host's main button: Start sharing (amber, "Your team sees this map live once you start", or "Sharing stopped…" after it stopped), or End sharing (red, a stop mark) with "● Live for 1 h 12 m · your team sees updates as they happen" (the time moves on). Landscape: the button and code on the left, the rows on the right. Rename edits the name in the sheet itself, and End sharing, Delete and Leave ask in it (Cancel goes back); once done the sheet slides away. VoiceOver: the card's More action. | Hand |
| How RTAP works | App menu → How RTAP works, and the empty screen's link: Ways to use RTAP, the steps, joining, plans and Op Passes, when sharing ends, personal missions. | **Automated** (m06: the link opens Help; jest: `src/features/onboarding/onboarding.test.tsx`, `src/features/app-menu/AppMenuScreen.test.tsx`) |
| Start sharing wording | Team says Start sharing / End sharing (confirm "End sharing?"), Start with's button is Start sharing; no "Start mission" or "End mission" anywhere. | Hand |
| No sync mark on a local mission | Signed in with a plan, a mission only on this device (never shared): its card, the map's Activity button and each item's view show no Synced / Waiting mark, and the server gets nothing (no upload). Start sharing it: marks appear (Waiting, then Synced). | Hand |
| Missions sort and filter kept | The sort button toggles Recent / Oldest (by when each was opened); the chosen filter and sort stay after the app is closed and opened again. | **Automated** (m06) |
| Missions grouped by kind | With missions of each kind: HOSTING, JOINED and PERSONAL groups, each with its count and line; pills All / Hosting / Joined / Personal, on one line in portrait (iPhone 15: all fit; larger text or a narrow device: they scroll sideways, never wrap), filter them (kept after a restart), the sort button at the row's end toggles Recent / Oldest. The pills always show, a group with none at 0; its filter shows the heading at 0 with how to get one (Start mission on Team, scan a code or accept an invite, or tap New), and no swipe hint. Cards: no grid zone, no Shared mark; shared ones say "You host · 6/9 members" or "Host VIPER 1 · 9/9 members" (amber when full; on a member's phone too), the run tag with when (LIVE 39 min ago, ENDED By you · 7 h ago, STOPPED in red By itself · 1 d ago), Synced shown only when not synced; a Personal card carries SYNCED or ON DEVICE and says when it was opened. A stopped joined card isn't dimmed; tapping it still offers Open / Make a copy. Portrait and landscape. | Hand |
| Sync to cloud, this device | With no subscription (an Op Pass alone too), ⋯ → Sync to cloud turns the sheet into "Sync needs a subscription"; Not now goes back to the rows, See plans opens Plans. With a subscription: "<mission> is syncing to the cloud.", the card says SYNCED, and the server has it. | **Automated** (m33: an Op Pass alone, the upload; jest: `src/features/missions/MissionActionsSheet.test.tsx` for no plan and See plans) |
| Sync to cloud on two devices | Signed in with a subscription, device A: a mission only on this device shows ON DEVICE in Personal. ⋯ → Sync to cloud: "Uploading…", then "<mission> is syncing to the cloud." and the card says SYNCED. Device B (same account) shows it as SYNCED within a minute; edits on either reach the other. With no subscription (an Op Pass alone too), Sync to cloud turns the sheet into "Sync needs a subscription" (three points: still works here, what syncing gives, Op Pass covers sharing only); Not now goes back to the rows, See plans opens Plans. Signed out, it first asks to sign in. At 100 missions on the server it refuses with the cap message. | Hand |
| Personal grouping | Personal holds device-only (ON DEVICE) and synced (SYNCED) missions. Start sharing a SYNCED one: it moves to Hosting and never goes back to Personal, even after End sharing. | **Automated** (m33) |
| Personal grouping, the rest | A mission uploaded for sharing but never started shows SYNCED under Personal. | Hand |
| Lapse freeze and warning | A synced personal mission and a hosted one, then end the subscription: an edit is set aside at once ("<mission> wasn't saved to the cloud: you're not subscribed." / "Your changes are in <mission> (copy), on this device only. See plans to sync again."); <mission> (copy) holds the edit. Once the sweep has stamped them, each one's ⋯ sheet shows its warning with the removal date; resubscribed, the warnings go without waiting for the sweep. | **Automated** (m34) |
| Lapse freeze and warning, the rest | The copy keeps the edit after the next sync puts the original back; edits save again after resubscribing; with only an unused Op Pass, edits save but the warning still shows. | Hand |
| Dev sweep: every device copies | This device: the sweep takes the synced personal mission off, this device keeps its own copy (ON DEVICE) and says "… is no longer in the cloud because you're not subscribed. This device kept its own copy, as does any other device you're signed in on. See plans to sync again." Other devices (B, a member's C): by hand. | **Automated** (m34) + Hand (other devices) |
| Offline on sweep day | Offline during the sweep: back online, the device still makes its own copy and shows the notice. | **Automated** (m34) |
| Keep on this device only | This device: ⋯ → Keep on this device only asks first ("Keep on this device only?"); Keep on device: ON DEVICE, under Personal, no notice, and off the server. B's copy and notice, and the "was shared with your team" answer: by hand. | **Automated** (m33) + Hand (B, the shared answer) |
| Sync a departure copy to the cloud | After Keep on this device only (or the sweep), A and B each have their own copy, edited differently. On A: ⋯ → Sync to cloud on the copy. A's copy is now SYNCED; B still shows its own copy, with B's edits, and also gets A's synced one as a separate mission. | Hand |
| Confirm sheets as points | On a device, open each: Keep on this device only, Delete (personal, synced, hosted), End sharing (⋯ and Team), Leave (⋯ and Team), Force remove (Team), Sync / Start sharing signed out and with no plan, Join a mission signed out. Each is a bottom sheet (none a centred dialog) listing points (icon tile + line, key words bold; green check for what's kept, red for can't be undone), with a large sentence-case title that doesn't wrap on an iPhone 15 and no ✕ (Cancel / Not now closes it); the choice is wider than Cancel / Not now, with its icon or an arrow. Team's End sharing ends it and the card says Sharing ended; Leave closes Team for Missions (and opens the copy if kept). Text wraps cleanly at the largest text size, portrait and landscape. | Hand |
| Delete from all devices | Delete on a synced personal mission asks "Delete <mission>?"; after Delete it is off the server. | **Automated** (m33) |
| Delete from all devices, the rest | The confirm's lines ("Deleted from this device and the cloud, and from any other device you're signed in on." and, in red, "This can't be undone."), and the mission going from B within a minute. | Hand |
| Pass end on Team | Started with a pass and nothing else covering it: under Live, "Sharing stops <date>, when your Platoon Op Pass ends". With a subscription that fits the members: "Platoon Op Pass until <date>. Your subscription covers the mission after that". Filling past the subscription's seats switches it to the first line. | **Automated** (m32) |
| Pass end on Team, members | A member reads "Sharing stops <date>, when its Platoon Op Pass ends"; members never see the "until" line. | Hand |
| Full mission | Live at n / n: "mission full" is read out with the count, "No seats left…" under it, See plans opens Plans; with a bigger unused pass, Use an Op Pass opens its sheet and Use pass gives the new seats at once ("Platoon Op Pass in use…"). | **Automated** (m29, m32) |
| Full mission, the look | The count is red when full. | Hand |
| Over the seats | Squad plan, start with a Platoon pass, fill past 9, let the pass run out: the mission stops for everyone. Team says "Too many members to share it: 12, and your plan allows 9. Remove 3 members below…", no Start, See plans; the card reads STOPPED, "Op Pass ran out". | **Automated** (m32) |
| Over the seats, the rest | Removing members down to 9 brings Start back, and it starts. | Hand |
| Cancel a purchase | Cancel in the store's sheet: nothing changes, no message. | Hand |
| Renewal reaches the server | Test Store / sandbox monthly renews within minutes: the running mission keeps running past the first period's end, without opening Plans. | Hand |
| Restore | On a second account on the same store account, Restore purchases moves the plan there (the first account loses it). With nothing bought: "Nothing to restore". Either toast shows on Plans. | Hand |
| No plan on Team | A host with no plan or pass: Start opens the "Sharing needs a plan or pass" sheet; its See plans opens Plans. | **Automated** (m12) |
| Run tag on Missions | A host's card shows LIVE, ENDED (By you) or STOPPED (By itself); a member's card follows the host's End and Start through sync (ENDED, By its host; LIVE again), without a refresh. | **Automated** (m24, m31) |
| Run tag on Missions, the rest | NOT STARTED (a shared mission never started; one device can't reach it), and the tag colours. ("Op Pass ran out": flow m32.) | Hand |
| Refund ends access | Refund an Op Pass or plan (sandbox / Play test card): its mission stops and Account no longer shows it. | Hand |

## Screens and Android

| Check | Expected | Automate |
|---|---|---|
| Settings layout | Modal with ✕. Portrait: Units, then Location, then the rest. Landscape: Units alone on the left. No callsign field. | **Automated** (m38: landscape; jest: `src/features/settings/SettingsScreen.test.tsx`) |
| MGRS grid options | The grid's other settings appear only while Show MGRS grid is on. | **Automated** (jest: `src/features/settings/SettingsScreen.test.tsx`) |
| Smooth menu opening | The main menu and Activity open in one move, with no map jumping. | Hand |
| Last-opened mission card | In Missions, the mission you opened last has a LAST tag after its name. Open another mission and come back: the LAST tag moves to it. | **Automated** (jest: `src/features/missions/list/cards.test.tsx`, `src/features/missions/MissionsScreen.test.tsx`) |
| Last-opened mission card, the look | The LAST tag is an amber dot and text on an amber tag, and the card otherwise looks like every other: same thin grey border, same background, grey ⋯ (grey arrow on a card without ⋯). | Hand |
| QR sheets draw | My code, the mission code, and the code after a reset all draw. | **Automated** (m11, m22) |
| Keyboard in sheets | In every sheet, portrait and landscape, the keyboard never traps you: Cancel or ✕ stays reachable. | Hand |
| Sheet swipe and ✕ (Android) | Swiping down on a sheet's top closes it; the ✕ beside the title still takes taps. | Hand |
