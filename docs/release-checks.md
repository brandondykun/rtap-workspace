# Release checks

Run these by hand on real phones before each release, from the release build (not a dev build). Whenever a feature
lands, add its checks here, and change a check whenever the behaviour or wording it describes changes.

Most of these should become end-to-end tests (Maestro or similar) over time. Each check is tagged with how it could be
automated:

- **E2E**: one phone, scriptable as it is (seed the account and data first).
- **E2E + API**: one phone, with a second account acting through the API from the test's setup (inviting, approving,
  removing, ending a subscription). Still scriptable.
- **Hand**: needs two phones live, a camera, airplane mode mid-flow, or judging motion and timing. Keep it manual, or
  automate it later with more tooling.

Platforms: both iPhone and Android unless a check says otherwise.

## Before you start

- Two phones, ideally one iPhone and one Android, with two subscribed accounts that have different callsigns (A, the
  owner, and B). Some sections need a third account (C) or B signed in on a second phone (B2).
- The API is deployed with its migrations run, and PowerSync has been restarted after any change to its rules.
- Each phone runs the build you're releasing. Look for a change you know is new.

## Sync and the shared mark

| Check | Expected | Automate |
|---|---|---|
| Shared mark and role | After B joins, the mission shows Shared · 2, with Owner on A and Member on B. A mission on only one phone shows no mark. | E2E + API |
| All, Shared and Personal filter | Once a mission is shared, Missions shows All, Shared and Personal pills with counts above the sort row. Shared lists only missions someone else is in; Personal the rest (including one uploaded that nobody has joined). The choice survives closing and reopening the app. An account with nothing shared shows no pills. | E2E + API |
| Live edits | Units, points, lines and areas added, moved, renamed or deleted on one phone appear on the other within seconds. | Hand |
| Offline edits catch up | Put B in airplane mode, add, move and delete a few items, turn airplane mode off. A shows exactly those changes: nothing lost or duplicated. | Hand |

## Team screen

| Check | Expected | Automate |
|---|---|---|
| Opens as a modal with ✕ | Map menu → Team. iPhone: slides up as a card. Android: full screen. ✕ closes it, and the map menu has closed by the time you return. | E2E |
| Opens without a delay | Tapping Team or Settings in the map menu starts the slide straight away. | Hand |
| Owner controls | On A: the QR button, Invite someone (Scan their code / Enter ID), the Members can add people switch, requests, pending invites, then members. | E2E + API |
| Member view | On B: the member list and the QR button, none of the owner controls. B's mission code says "Anyone who scans this asks to join. RAVEN approves requests." | E2E + API |
| The right ⋯ actions | On A, each member's ⋯ shows Remove and Force remove. On B, your own row's ⋯ shows only Leave mission. The owner's own row has no ⋯. | E2E + API |
| Pull to refresh (Android, approvers) | As the owner, or a member while Members can add people is on, pulling down reloads requests and pending invites. A member without the switch has none. iPhone has none; it updates every 15 s. | E2E + API |
| Untouched Team keeps taking taps (iPhone) | Open Team, touch nothing for 40 s, then tap. Everything still responds. | E2E |
| Not shared, subscription ended | On an account whose subscription has ended, a mission that isn't shared shows a card with a lock: "This mission isn't shared. Subscribe to share it with your team." | E2E + API |

## Inviting someone

| Check | Expected | Automate |
|---|---|---|
| Invite by scanning their code | B: Account → My code. A: Team → Invite someone → Scan their code, scan B's screen. B gets an invite. | Hand |
| Invite by typing their ID | A: Team → Enter ID, type B's public ID (on B's Account). B gets an invite. | E2E + API |
| Invite card and badge | B's Missions shows "Invited by RAVEN" with rank, name and member count. Back to missions in the map menu shows a badge with the count. | E2E + API |
| Accept | The mission appears on B and starts syncing. | E2E + API |
| Decline | The card goes from B, and the pending invite from A's Team. | E2E + API |
| Owner cancels an invite | A cancels a pending invite on Team; the card disappears from B by itself. | E2E + API |
| Wrong kind of code | Scanning a person's code on Missions, a mission code on Scan their code, or a QR code not from RTAP each says what the code is and what to scan instead. | Hand |

## Asking to join with the mission code

| Check | Expected | Automate |
|---|---|---|
| Mission code draws | A: Team → QR button. The code draws, not a blank square. | E2E |
| Mission code works offline | With A in airplane mode, the mission code sheet still shows the code. | Hand |
| Request to join | C: Missions → scan A's mission code. The request shows under MY REQUESTS on C, and on A's Team with C's name and rank. | Hand |
| Cancel asks first | On C, Cancel on the request asks "Cancel request?" with Keep waiting / Cancel request. | E2E + API |
| Approve | When A approves, the mission appears on C and the request disappears by itself, without pulling to refresh. | E2E + API |
| Decline | C's request shows as declined, and Dismiss removes it. | E2E + API |
| Reset code | A: mission code → Reset → confirm. The new code shows straight away; an open mission code on B switches by itself; scanning the old code says it doesn't work any more. | Hand |

## Members can add people

| Check | Expected | Automate |
|---|---|---|
| Switch on | B sees Invite someone, can invite, and can see and approve requests. B's mission code says requests show on Team for B to approve. | E2E + API |
| Switch off | B's controls disappear. An invite B sent earlier still works. | E2E + API |

## Leaving, removing, deleting

| Check | Expected | Automate |
|---|---|---|
| Leave, keeping a copy | B: Team → ⋯ on your row → Leave mission → Keep a copy. B keeps a local copy, A's Team no longer lists B, A's Activity shows "HAWK left the mission". | E2E + API |
| Leave without a copy | The mission goes from B entirely. | E2E + API |
| Leave while offline | With Wi-Fi and data off: "Couldn't reach the server, so leaving … was unsuccessful. Make sure you're online, then try again." Nothing changes. | Hand |
| Owner removes a member | B's mission becomes a local copy, with "You were removed from … Your copy is kept on this phone." A's Activity shows "RAVEN removed HAWK". | E2E + API |
| Owner force removes a member | The mission disappears from B with "… was removed from this phone by its owner." Activity shows "RAVEN force removed HAWK from the mission". | E2E + API |
| Owner deletes the mission | A swipes the mission → Delete. B gets a notice that the owner deleted it, and keeps a copy. | E2E + API |
| Removed while on the map | With B on the mission's map, A removes B. The map explains the mission went and offers what to do next. | E2E + API |
| Notices stay dismissed | Each notice dismisses and stays gone after closing and reopening the app. | E2E + API |

## One account on two phones

| Check | Expected | Automate |
|---|---|---|
| Leave on one phone | B leaves keeping a copy. B2 shows no notice. If B2 had the map open, it switches to the copy with no popup (without a copy: back to Missions). One copy, not two. | Hand |
| Queued edits on the other phone | B2 in airplane mode edits the mission; B leaves keeping a copy; B2 back online. B2's edits land in its copy. | Hand |

## Lapsed subscription

End a subscription in Django admin (B's subscription → end date in the past), then reopen the app or pull to refresh on
Missions.

| Check | Expected | Automate |
|---|---|---|
| Locked on Missions | The shared mission's card is dimmed, says "Locked: your subscription has ended", and ends in a lock. Tapping it shows "<name> is locked. Your subscription has ended, so this shared mission no longer updates. Make a copy to keep using what this phone has, from its last sync." Cancel closes it. Swipe still offers Leave. B's own missions open and edit as usual. | E2E + API |
| Make a copy | From the popup, Make a copy creates "<name> (copy)" and opens it; B can edit it. | E2E + API |
| Ends while the map is open | With the shared map open, end the subscription and bring the app to the front. The map goes back to Missions and shows the locked popup. | E2E + API |
| Edits made while lapsed | B in airplane mode; end the subscription; edit the shared mission; airplane mode off. The edits go into "<name> (copy)", with a sync problem message saying why. | Hand |

## Activity

| Check | Expected | Automate |
|---|---|---|
| Member events | Joined, left, removed and force removed rows appear. Deleting an account shows "deleted their account and left the mission". | E2E + API |
| Blue dot for unseen changes | Changes by others show a blue dot until you've opened Activity. | E2E + API |
| Callsign at the time | Each row shows the callsign the person had then, even after they change it. | E2E + API |

## Name and rank (account)

| Check | Expected | Automate |
|---|---|---|
| Edit name and rank | Account → Name and rank. In landscape, the fields fit on one row and ✕ closes the sheet (iPhone and Android). On Android in landscape the keyboard doesn't cover the fields. | E2E |
| Shown to the team | Under the callsign on Team on both phones, on invite cards, and on join requests. | E2E + API |
| Hidden from outsiders | Someone not in the mission never sees them. | E2E + API |

## Mission rank and callsign

| Check | Expected | Automate |
|---|---|---|
| The card on Team | A Mission rank and callsign card above Members shows your callsign · rank, "Set a different callsign and rank for this mission.", and Edit. | E2E + API |
| The sheet | The helper text names the mission and your account callsign and rank. Rank shows Optional while empty. ✕ closes it on both platforms. | E2E + API |
| Set a mission callsign and rank | Team updates on both phones, the card says "Set for this mission…", and Activity shows the old callsign crossed out next to the new one. | E2E + API |
| Clear back to the account values | Empty both fields and Save. Team shows the account callsign and rank again. | E2E + API |
| Taken callsign refused | Type another member's callsign: "The callsign … is already taken in this mission. Callsigns within a mission must be unique. Choose another." Only the callsign field turns red, and the sheet stays open. | E2E + API |
| Numbered on joining | C's account has the same callsign as someone in the mission; C joins and becomes "<callsign> 2", with a one-time Missions notice ("… is already taken in <mission>, so you're … 2 there…") and the same note on the Team card. Activity shows "… is now … 2 here: the callsign … was already taken". | E2E + API |
| Changing the account callsign | Missions where you didn't set one follow the new callsign; one where you set one keeps it; where the new one is taken, you keep the old one, with a notice and a note on the card. | E2E + API |
| Saving only a rank keeps the number | As "<callsign> 2", change only the rank. You stay numbered, and the card keeps its "… is already taken…" note. | E2E + API |
| About explains it | About → Callsign and rank reads correctly. | E2E |

## Screens and Android

| Check | Expected | Automate |
|---|---|---|
| Settings layout | Modal with ✕. Portrait: Units, then Location, then the rest. Landscape: Units alone on the left. No callsign field. | E2E |
| MGRS grid options | The grid's other settings appear only while Show MGRS grid is on. | E2E |
| Smooth menu opening | The main menu and Activity open in one move, with no map jumping. | Hand |
| QR sheets draw | My code, the mission code, and the code after a reset all draw. | E2E |
| Keyboard in sheets | In every sheet, portrait and landscape, the keyboard never traps you: Cancel or ✕ stays reachable. | Hand |
| Sheet swipe and ✕ (Android) | Swiping down on a sheet's top closes it; the ✕ beside the title still takes taps. | Hand |
