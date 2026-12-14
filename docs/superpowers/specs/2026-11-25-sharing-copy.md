# Sharing copy for sign-off

## The words for a mission's sharing (decided 2026-12-02)

Use these and only these, everywhere (tags, buttons, lines, toasts, Help). A test in `map/src/features/sharing/messages.test.ts` pins them.

| State | Tag | Line after the tag | Host's button | Busy |
| --- | --- | --- | --- | --- |
| Never shared | NOT STARTED | when it was last opened | Start sharing | Starting… |
| Sharing now | LIVE (green) | "Live for 1 h 12 m"; Team: the LIVE tag, then "2/9 members" | End sharing (red; asks "End sharing?") | Ending… |
| Someone ended it | ENDED | "By you · 2 h ago" / "By its host · 2 h ago" | Start sharing | |
| It stopped by itself (unused 24 h, plan or Op Pass ran out) | STOPPED (red) | "By itself · 2 h ago", or the reason when known ("Op Pass ran out · 2 h ago") | Start sharing | |

"Stop" is only ever for stopping by itself; what a host does is "End". "Running" is a code word only, never shown. People in a mission are always "members", never "players" ("2/9 members"). Every red button uses `danger-strong`.

Every user-facing sharing string, and where it shows. Almost all of them live in
`map/src/features/sharing/messages.ts`. Strings marked **exact** are fixed by global-constraints.md and were not
changed. `<again>` stands for the retry step for the action the user was taking (see the table at the end).

## Shared mark (mission cards: Missions list and the Current mission card in the main menu)

| String | Where |
| --- | --- |
| `Shared · <n>` (team icon in front) | Mark under the mission name; `<n>` = active members, you included. Only when someone else is in it (`<n>` ≥ 2): a mission only you are in (uploaded or not) has no mark |
| `Owner` / `Member` | Same mark, after a divider |
| `Shared mission, <n> members, you're the owner` / `... you're a member` | Screen reader label of the mark and the card's hint (after `Last opened`) |

## Missions filter (added 2026-11-28)

| String | Where |
| --- | --- |
| `All <n>` · `Shared <n>` · `Personal <n>` (pills, the chosen one in amber) | Above the sort row on Missions, only once any mission is shared; until then every mission is listed. Shared = someone else is in it, or you're leaving it (locked ones included); Personal = the rest, including one uploaded with nobody else in it yet. The choice is remembered; search and sort work within it |
| `All, <n> missions` / `Shared, <n> missions` / `Personal, <n> missions` | Screen reader labels of the pills |
| `No shared missions. Tap All to see every mission.` / `No personal missions. Every mission here is shared. Tap All to see them.` | The list when the chosen filter has nothing in it |

## Server refusals and connection failures (`sharingMessage`)

Shown as a toast (Team actions, Accept/Decline/Cancel on Missions), under the field (typed-ID invite), in the
scanner panel, or in the confirm dialog (Reset code, Force remove).

| Code | String |
| --- | --- |
| offline (sending) | `You're offline, so nothing was sent. Connect to the internet, then <again>.` |
| offline (loading Team) | `You're offline. Connect to the internet, then tap Try again.` |
| unavailable | `Sharing isn't available in this version of RTAP. Update the app to share missions.` |
| unknown (server error) | `Something went wrong on the server, so it didn't go through. Wait a moment, then <again>.` (loading Team: `Something went wrong on the server. Wait a moment, then tap Try again.`) |
| rate_limited | `Too many tries in a short time. Wait <30 seconds / 1 second / 5 minutes / a minute>, then <again>.` |
| subscription_required | `Sharing needs an active subscription, and this account doesn't have one. Your missions still work on this phone; once you've subscribed, <again>.` |
| subscription_required (the Join a mission scanner) | `Sharing needs an active subscription, and this account doesn't have one. Once you've subscribed, scan the code again to join this mission.` |
| sharing_disabled | `Sharing is switched off for now, so it didn't go through. Your missions still work on this phone; <again> later.` |
| not_authenticated / session_revoked / token_invalid | `Your sign-in has ended on this phone. Sign in again, then <again>.` |
| account_disabled | `This account has been disabled, so it can't share. Contact support if you think that's a mistake.` |
| account_pending_deletion | `This account is set to be deleted, so it can't share. Sign in again and keep the account, then <again>.` |
| email_not_confirmed | `Your email isn't confirmed yet, so you can't share. Enter the code we emailed you, then <again>.` |
| callsign_required (**exact**) | `Set a callsign so your team can see who you are` |
| not_allowed_to_invite | `Only the owner can invite or approve people in this mission right now. Ask the owner, or ask them to turn on Members can add people.` |
| not_mission_owner | `Only the mission's owner can do that. Ask the owner to do it.` |
| not_mission_owner (cancel invite) | `Only the person who sent this invite or the mission's owner can cancel it. Ask one of them to.` |
| user_not_found | `No account has that ID. Check it with your teammate, then <again>.` |
| cannot_invite_self | `That's your own ID. Scan or type your teammate's ID instead.` |
| already_invited | `They already have an invite to this mission. Ask them to accept it on their Missions list.` |
| already_requested | `You've already asked to join that mission. Wait for an answer; your request is under My requests on Missions.` |
| join_code_invalid | `That code doesn't work any more; the owner may have reset it. Ask for the mission's current code and scan that.` |
| owner_cannot_leave | `You own this mission, so you can't leave it. Delete it from your Missions list instead.` |
| already_member (invite) | `They're already in this mission, so there's nothing to send.` |
| already_member (approve) | `They're already in this mission, so there's nothing to approve.` |
| already_member (scan to join, accept) | `You're already in that mission. It shows on your Missions list once it syncs.` |
| already_member (other) | `They're already in this mission, so there's nothing else to do.` |
| mission_full (invite) | `This mission has no free seats, so the invite wasn't sent. Someone has to leave or be removed first, then send the invite again.` |
| mission_full (approve) | `This mission has no free seats, so they weren't added. Someone has to leave or be removed first, then tap Approve again.` |
| mission_full (scan to join) | `That mission has no free seats, so your request wasn't sent. Ask its owner to make room, then scan the code again.` |
| mission_full (accept) | `That mission has no free seats, so you couldn't join. Ask its owner to make room, then tap Accept again.` |
| mission_full (other) | `This mission has no free seats. Someone has to leave or be removed first, then <again>.` |
| not_found (accept / decline invite) | `That invite is no longer open: it was cancelled or already answered. The list is up to date now.` |
| not_found (cancel / dismiss my request) | `That request is already gone. The list is up to date now.` |
| not_found (approve / decline request) | `That request is no longer waiting: it was withdrawn or already answered. The list is up to date now.` |
| not_found (cancel invite) | `That invite is already gone: it was answered or cancelled. The list is up to date now.` |
| not_found (remove member) | `They're no longer in this mission. There's nothing else to do.` |
| not_found (other) | `This mission isn't shared with you any more: it was deleted, or you're no longer in it. Your Missions list catches up when it syncs.` |
| any other code (`invalid`, `permission_denied`, new ones) | `RTAP couldn't do that. Update the app, then <again>.` |

`<again>` by action: invite `send the invite again`; scan to join `scan the code again`; Accept `tap Accept again`;
Decline (invite or request) `tap Decline again`; Approve `tap Approve again`; Cancel invite `tap Cancel again`;
Reset code `tap Reset again`; Members can add people `change the switch again`; loading Team `tap Try again`;
Leave `tap Leave again`; cancel my request, remove member, other `try again`.

## Team screen

| String | Where |
| --- | --- |
| `Couldn't load join requests and invites. <reason>` + **Try again** button | A red card under the sharing control (the problems slot) when requests or invites fail (moved 2026-12-13) |
| `The mission code hasn't reached this phone yet. Connect to the internet; it shows here once it arrives.` | Mission code sheet, with a crossed-out QR icon, while the synced code hasn't arrived (no Try again: it shows on its own) |
| `Mission code not on this phone yet` | Screen reader label of the crossed-out code box |
| `Show mission code` | Screen reader label of the QR button at the right of Team's top bar, which opens the mission code sheet |
| `Scan in RTAP to request to join` / `Turn your screen brightness up if it won't scan.` | Mission code sheet, under the mission's name (the hint gives way to the not-on-this-phone line until the code has synced) |
| `Code shared with the wrong people? Reset it — the old one stops working.` + **Reset code** | Mission code sheet, owner only |
| `New code` (green, with a check, under the code) · `Code reset. The old code no longer works.` (green, in place of the hint) · read out `Code reset` (added 2026-12-13, **NEW WORDING**) | Mission code sheet after a reset, until it closes |
| `Anyone who scans this asks to join. RAVEN approves requests.` | Mission code sheet, a member while Members can add people is off (the owner's callsign) |
| `Anyone who scans this asks to join. Requests show on Team, where you can approve them.` | Mission code sheet, a member while Members can add people is on |
| `Members can add people` / `Invite people and approve requests to join.` | Team, Mission settings: the owner's switch (others don't see it) |
| `OWNER` | Tag beside the owner's callsign in Teammates (a member's view), and beside the run tag in the owner's status line. `YOU` is gone (2026-12-13): you're in the You card, not the list |
| `You` / `Mission settings` / `Teammates · <n>` / `Requests · <n>` (2026-12-13, from the design) | Team's section titles; Teammates counts everyone but you |
| `Hosted by <OWNER>` (2026-12-13, from the design) | Team, under a member's status line |
| `Live` (green) + ` · your team sees updates as they happen` | Team, under the host's End sharing (no running time, decided 2026-12-13) |
| `By you · <ago>` / `By itself · <ago>` / `Op Pass ran out · <ago>` | Team, under Start sharing on an ended / stopped mission (host) |
| `+ Invite` → sheet `Invite someone`: `Their QR code or public ID sends them an invite; they accept it on their Missions list. Joining is free.`, then `Scan their code` / `Point your camera at the QR code on their device.` and `Enter ID` / `Type the public ID from their Account screen.` (changed 2026-12-13, **NEW WORDING**, after Join a mission) | Team, Teammates title (approvers); the sheet replaces the Invite someone section |
| `Pending invites · <n>` + **Cancel**, then `Updating pending invites…` | Team, muted rows at the top of Teammates (moved 2026-12-13) |
| `Stop everyone's location sharing` + `Learn more` | Team, Mission settings (owner, once started, live locations on) |
| Learn more sheet: title `Stop everyone's location sharing`; points `**Turns location sharing off for everyone** in this mission, you included. No one sees where anyone else is until they turn theirs back on.` / `Members see a notice and can turn theirs back on. **Sharing doesn't end**: your team still sees changes to the map.` / red `Avoid it during a live mission, when your team relies on seeing where everyone is.` (changed 2026-12-13, **NEW WORDING**) | Sheet over Team |
| `Remove?` · points: `<callsign> leaves <name> at once.` / ✓ `They keep a copy of <name> on their device.` · `Cancel` / `Remove` (added 2026-12-13, **NEW WORDING**) | Remove confirm: a sheet over Team, from a teammate's ⋯ |
| `Leave mission` (red, logout icon) | Team, the bottom row of a member's You card (moved 2026-12-13 from the ⋯ on your own row) |
| `This mission hasn't uploaded yet, so it can't be shared. Stay connected; sharing starts once it has uploaded.` | Team on a mission not uploaded yet |
| `This mission isn't shared. Subscribe to share it with your team.` | Team on a mission not shared yet, on an account whose subscription has ended (its file still syncs, but nothing uploads; added 2026-11-28) |
| `You're no longer in this mission, so there's no team to show. Go back to Missions; a notice there says what happened.` | Team on a departing mission |
| `Invite by ID` + Cancel / **Send invite** | Invite by ID form sheet (Enter ID on Team) |
| `Ask them for it — it's on their Account screen, under Public ID.` | Under the field; a refusal takes its place |
| `That isn't a public ID. Check it and type it again; it looks like ABCD-2345.` | Under the typed-ID field |
| `Invite sent to <callsign or ID>` | Toast after an invite (typed or scanned), shown on Team |
| `Updating pending invites…` + spinner | Under Pending invites while they're fetched again: back from the scanner, or after a typed invite |
| `Reset the code? The old code stops working.` (**exact**) | Reset code confirm: the mission code sheet's own step since 2026-12-13 (title `Reset code`, Cancel / red Reset), was a popup |
| `They're no longer in this mission. There's nothing else to do.` | Toast when Force remove finds them already gone (the confirm closes) |
| `This mission is in another account's missions on this phone, so it stays on this device. Sign in to that account to sync and share it.` | Team (and Activity) on another account's missions while signed in and subscribed |
| `Force remove?` · points: `<callsign> leaves <name> at once.` / `<name> is deleted from their device, with no copy kept.` / red `This can't be undone.` · `Cancel` / `Force remove` | Force remove confirm: a sheet over Team |

## Scanner

| String | Where |
| --- | --- |
| `JOIN A MISSION` / `INVITE A TEAMMATE` | Scanner title |
| `Point at a mission's QR code` / `It scans on its own. The mission owner gets your request to join.` | Scanner prompt, Scan to join |
| `Point at a teammate's QR code` / `It scans on its own. They find their code on their Account screen, and get an invite to this mission.` | Scanner prompt, Invite |
| `LOOKING FOR A CODE` + amber dot | Scanner status while it looks |
| `SENDING THE INVITE…` / `SENDING YOUR REQUEST TO JOIN…` + spinner | Scanner status while a scanned code's invite or request is sent |
| `That's a mission code. Scan a person's code to invite them.` (**exact**) | Wrong kind |
| `That's a person's code. Scan a mission's code to request to join.` (**exact**) | Wrong kind |
| `That isn't an RTAP code. Scan a code shown in the RTAP app.` (**exact**) | Unknown QR |
| `There's no mission to invite them to. Open the scanner from a mission's Team screen to invite someone.` | Person code with no mission |
| `Request sent to <name>` (**exact**) | Toast after a join request |
| `Camera access is off, so codes can't be scanned. Tap Open Settings, turn on Camera, then come back.` | Camera denied for good (button `Open Settings`) |
| `Camera access is off, so codes can't be scanned. Tap Allow camera to turn it on.` | Camera denied, can ask again (button `Allow camera`) |

## My code (Account)

Opened from the QR button at the top right of Account, as the mission code is on Team, in the same sheet (code, whose
it is, what scanning does, ✕).

| String | Where |
| --- | --- |
| `My code` + your public ID | Sheet title, and the line under the code |
| `Your QR code` / `A teammate scans it in RTAP to invite you to their mission, or types the ID above. Turn your screen brightness up if it won't scan.` | Under the code |
| `Show my code` | Screen reader label of the QR button on Account |

## Name and rank (Account)

Opened from the Edit button on the Name and rank row of Account's details card, as a form sheet like New mission. All three fields are optional; each person's line shows as `rank first last`, blanks skipped.

| String | Where |
| --- | --- |
| `Name and rank` / `Add your name and rank` (muted, when none is set) | Row label on Account / its empty value |
| `Name and rank` | Sheet title |
| `Rank`, `First name`, `Last name` | The sheet's fields |
| `Only people on your missions see these, and anyone you invite or ask to join.` | Hint under the fields |
| `Rank can be up to 24 characters.` / `First name can be up to 40 characters.` / `Last name can be up to 40 characters.` | Over-length |

## Invites and requests on Missions

| String | Where |
| --- | --- |
| `Invited by <callsign> · <n> member(s)` | Invite card |
| `You joined <name>. It shows on your Missions list once it syncs.` | Toast after Accept (new) |
| `Waiting for approval` / `Declined` (**exact**) | My requests card (buttons `Cancel` / `Dismiss`) |
| `Cancel request?` · `You'll stop waiting to join <mission>. To ask again, scan its code.` (buttons `Keep waiting` / `Cancel request`) | Confirm sheet since 2026-12-13 (was a popup), Keep waiting beside the red Cancel request, no ✕; after `Cancel` on a waiting request (`Dismiss` on a declined one doesn't ask). An approved request leaves the list on its own once the mission arrives. |

## Leave (Team: the ⋯ on your own member row; and a member's mission card)

| String | Where |
| --- | --- |
| `Leave <name>?` / `You won't see your team's changes any more.` / `Keep a copy` · `Leave without a copy` · `Cancel` (**exact**) | Confirm |
| `That mission isn't on this phone any more, so there's nothing to leave.` | Mission gone (or hidden after a departure) |
| `You're signed out, so you're still in <name>.[ Your copy is kept on this phone.] Sign in, then tap Leave again.` | Signed out / session ended |
| `Couldn't reach the server, so leaving <name> was unsuccessful. Make sure you're online, then try again.` | Offline (checked first) |
| `Couldn't reach the server, so you're still in <name>. Try Leave again in a moment.` | Server not reachable (server error on the check) |
| `You're still in <name>. <reason and next step>` | The check refused (account disabled, set to be deleted, email not confirmed, rate limited): the refusal copy above with `tap Leave again` |
| `Couldn't make the copy on this phone, so you're still in <name>. Try Leave again.` | Copy failed |
| `Leaving <name> didn't work, so you're still in the shared mission.[ Your copy is kept on this phone.] <reason and next step>` | Refused; the reason is the refusal copy above with `tap Leave again` (callsign: `Set a callsign so your team can see who you are, then tap Leave again.`; a code without app copy: `RTAP couldn't do that. Update the app, then tap Leave again.`) |
| `The connection dropped while leaving <name>, so it may not have gone through.[ Your copy is kept on this phone.] If <name> is still on your Missions list, tap Leave again.` | No answer (offline) |
| `RTAP's server had a problem, so we can't tell whether you left <name>.[ Your copy is kept on this phone.] If <name> is still on your Missions list, wait a moment, then tap Leave again.` | Server error (5xx) answering the leave |
| `You're no longer in <name>, so there was nothing to leave: an earlier Leave may have gone through, or you left or were removed on another phone.[ Your copy is kept on this phone.] <name> is off your Missions list now; there's nothing else to do.` | Already not a member: a toast; the dialog closes (Team goes to Missions) |
| `Something went wrong while leaving <name>, so it may not have finished. If <name> is still on your Missions list, tap Leave again.` | Unexpected error |

## Departure notices (top of Missions, **exact**)

- `You were removed from <name>. Your copy is kept on this phone.`
- `<name> was deleted by its owner. Your copy is kept on this phone.`
- `You were removed from <name>.` / `<name> was deleted by its owner.` (the mission had already gone from this phone, so no copy was made here; new 2026-11-28)
- ~~`You left <name> on another phone and kept a copy.`~~ / ~~`…without keeping a copy.`~~ Not shown since 2026-11-28: the person left, so they know (kept dismissed, so it isn't added again).
- `You left <name>. Your copy is kept on this phone.` / `You left <name>.` (this phone's leave whose answer it never heard; not marked exact in code, new 2026-11-26)
- `<name> was removed from this phone by its owner.`
- `<name> is no longer on this phone.`

A departure from before this account's file was first checked on the phone gets no notice: that phone never had the mission (new 2026-11-28). Dismissing is per phone.

## Map sheet when the open mission goes (never says who)

A sheet over the map since 2026-12-14 (was a popup); no ✕ or Cancel, and closing it any other way goes to Missions. `<next>` is `Your copy is kept on this device: open it to keep working, or go to Missions.` with a copy, else `Go to Missions to open another mission.` Buttons: **Go to Missions** (plain) beside **Open my copy** (amber), only with a copy; without one, Go to Missions alone (amber).

| Title | Message | When |
| --- | --- | --- |
| `Removed from mission` | `You've been removed from <name>. <next>` | Removed or force removed |
| `Mission deleted` | `<Name> was deleted by its host. A copy of this mission has been saved to your device. Open your copy to continue working.` (with a copy; without: `<Name> was deleted by its host. Go to Missions to open another mission.`) (**exact**, 2026-12-14) | The host deleted it |
| ~~`You left this mission`~~ | ~~`You left <name> on another phone. <next>`~~ | Not shown since 2026-11-28: left on the account's other phone, the map goes quietly to the copy (waiting up to 15 s for it to sync), else to Missions |
| `Mission no longer available` | `<Name> is no longer on this phone. <next>` | Reason not known |

## Personal missions and Sync to cloud (added 2026-12-02)

Strings live in `map/src/features/sharing/messages.ts` (and `notices.ts`, `problem-messages.ts`); the Missions group is **Personal** (was "On this device").

| String | Where |
| --- | --- |
| `Personal` (heading, pill, filter) · `Just for you, not shared yet. Start one to bring your team in.` | The group of missions only you are in. A mission that has been shared moves to Hosting for good |
| `SYNCED` / `ON DEVICE` | Tag on a Personal card: on the server, only yours, on all your devices / only on this device |
| `Sync to cloud` · `Back it up and use it on other devices` · `Uploading…` | ⋯ sheet row of a device-only mission. Needs a subscription (an Op Pass alone isn't enough); counts toward the 100-mission cap |
| `<mission> is syncing to the cloud.` | Toast once it has started |
| `Sharing needs a plan or pass` · points: `A subscription shares any of your missions.` / `An Op Pass shares one mission for 72 hours.` / ✓ `<mission> starts sharing as soon as you have one.` · `Not now` / `See plans →` | Start sharing with no subscription or Op Pass: the ⋯ sheet turns into this step; from Team or Missions, a sheet of its own |
| `Sync needs a subscription` · points: ✓ `Still works on this device, with nothing lost while it isn't syncing.` / `Syncing backs it up and keeps it the same on any device you sign in on.` / `An Op Pass covers sharing, not syncing.` · `Not now` / `See plans →` | Sync to cloud signed in with no subscription: the ⋯ sheet turns into this step |
| `Sign in to sync` · points: `Syncing <mission> to the cloud needs an account.` / `No account yet? Create one, free, from Sign in.` / `Syncing then needs a subscription.` · `Not now` / `Sign in →` | Sync to cloud signed out (`Sign in to share` is the same for Start sharing: `…with your team needs an account.` / … / `Sharing then needs a plan or an Op Pass.`) |
| `Keep on this device only` · `Stop syncing it` | ⋯ sheet row of a synced personal mission |
| `Keep on this device only?` · points: `Stops syncing. It stays on this device.` / `If you're signed in on other devices, each keeps its own copy, and changes no longer reach each other.` · `Cancel` / `Keep on device` | ⋯ sheet of a synced personal mission |
| `Delete <mission>?` · points: synced: `Deleted from this device and the cloud, and from any other device you're signed in on.`; hosted: `Deleted from the cloud. Everyone on your team keeps their own copy.` / red `This can't be undone.` · `Cancel` / `Delete` | Delete in the ⋯ sheet |
| `Your subscription ended, so changes here no longer sync. On <date>, <mission> leaves the cloud and this device keeps its own copy, as does any other device you're signed in on. Subscribe again before then to keep syncing.` | Warning in the ⋯ sheet, synced personal mission with nothing paying (hidden while a subscription holds) |
| `Your plan or Op Pass for <mission> ended, so changes no longer reach your team. On <date>, it leaves the cloud and each device keeps its own copy. Renew before then to keep everything, team included.` | Same warning, a hosted mission |
| `<name> wasn't saved to the cloud: you're not subscribed.` · `Your changes are in <name> (copy), on this device only. See plans to sync again.` | Sync problem: the owner's edit set aside (`not_covered`); the edits are kept in `<name> (copy)`, one per lapse |
| `<name> is no longer in the cloud because you're not subscribed. This device kept its own copy, as does any other device you're signed in on. See plans to sync again.` | Notice on every device of the owner after the removal |
| `<name> is no longer shared by its host. Your copy is kept on this device.` | Notice for a member after the removal |
| `<name> is no longer synced. This device kept its own copy.` | Notice on the owner's other devices after Keep on this device only |
| `<name> was shared with your team, so it stays in the cloud as a hosted mission. Nothing changed on this device.` (no name: `It was shared with your team, …`) | Keep on this device only refused (`mission_shared`): the mission was shared or started. Server's own detail: `This mission has been shared, so it stays in the cloud.` |

Dev menu (dev builds): `Remove unpaid missions now` runs the removal for the signed-in account at once.

## Lapsed subscription

| String | Where |
| --- | --- |
| `Stopped: your subscription or Op Pass has ended. Get a subscription or an Op Pass in Plans, then start sharing again.` (changed 2026-12-13, was "…no longer covers it…") + **See plans**, and **Start sharing** only once something covers it again | Team, the host's red card when the plan or Op Pass ran out |
| `Stopped: its host's subscription or Op Pass has ended. You can look but not change it until they start sharing again.` (changed 2026-12-13) | Team, a member's card in the same case |
| Sheet (was a popup, changed 2026-12-13): title `<name> isn't live`, ✕ · `This mission isn't being shared right now, so you can view the map, but you cannot make changes until the host starts sharing again. Make a copy to keep working on your own.` · **Make a copy** (plain) / **Open** (amber) | A member taps a joined mission that isn't live on Missions |
| ~~`Your subscription has ended. This shared mission is view-only.` + `Make a copy`~~ | Banner on the map, removed 2026-11-28: a lapsed member's shared mission is locked instead (below) |
| `Locked: your subscription has ended` (lock icon; the card dimmed, a lock in place of the chevron) | Missions card of a member's shared mission once their subscription ends |
| Title `<name> is locked` · `Your subscription has ended, so this shared mission no longer updates. Make a copy to keep using what this phone has, from its last sync.` · `Make a copy` / `Cancel` | Popup on tapping a locked card, and on Missions when the subscription ends while its map is open (the map goes back to Missions) |
| `Couldn't make a copy on this phone. Tap Make a copy again.` | Make a copy failed |
| `Changed while your subscription had ended.` / `Your changes are in <name> (copy); shared missions can't be changed without a subscription.` (**exact**) | Sync problem, `map/src/lib/sync/problem-messages.ts` |

## Members in Activity

Each row starts with who did it, in mono (their callsign when it happened). Seen by everyone still in the mission; the
person who left or was removed doesn't see their own row. Invites and join requests aren't listed.

| String | Where |
| --- | --- |
| `HAWK joined the mission` | Accepted an invite, or their request to join was approved |
| `HAWK left the mission` | Left the mission |
| `RAVEN removed HAWK` | Removed; HAWK keeps a read-only copy |
| `RAVEN force removed HAWK from the mission` | Force removed (also gone from HAWK's phone) |
| `HAWK deleted their account and left the mission` | An active member's account deleted |
| `VIPER changed callsign from ~~HAWK~~ to VIPER` | Callsign changed: logged in each mission they're active in, the old callsign struck through |

## Callsign and rank per mission

The account callsign and rank are the defaults; a mission can have its own (Team, Edit in the You card). Exact
strings; `<CALLSIGN>`, `<ACCOUNT>`, `<SHOWN>`, `<OLD>`, `<NEW>` and `<mission>` are filled in.

| String | Where |
| --- | --- |
| `Callsign, rank and role` (changed 2026-12-13, **NEW WORDING**) | Title of the screen (a page over Team since 2026-12-13, was a sheet); `TEAM` in its top bar, `For <mission>` under the title, ✕ closes it |
| `Callsign & rank`, `Role` (added 2026-12-13, **NEW WORDING**) | The screen's two section titles; the fields are labelled `CALLSIGN` and `RANK` |
| `Only changes how you appear in <mission>. Your account callsign and rank stay the same.` (2026-12-13, from the design, **NEW WORDING**) | Screen, the note under the fields (replaces the old sheet note) |
| `Loading your callsign, rank and role` (changed 2026-12-13) | Screen, while it loads (screen readers) |
| You card: your role symbol, your callsign, then `<RANK> · <role words>` (`SPC · Medic`, `SPC · No role`, `Medic`, `SPC · Medic, leader`, `SPC · Leader`), or amber `Add rank and role` (opens Edit) with neither; a pencil **Edit** (label `Edit your callsign, rank and role in this mission`) (changed 2026-12-13, from the design) | Team, the You card; Edit opens the screen |
| `Role` (a list of the dismounted individual roles, each with its symbol; starts at `Unspecified`) (added 2026-12-13, **NEW WORDING**) | Screen, Role group |
| `Team leader` / `Shows you as leader to your team` (a switch) (added 2026-12-13, **NEW WORDING**) | Screen, Role card, below Role |
| `HOW YOUR TEAM SEES YOU` beside the symbol, over `<RANK> <CALLSIGN>` and a `LEAD` tag with the leader mark, then `In <mission> only` (added 2026-12-13, **NEW WORDING**) | Screen, the preview card at the top |
| `Set a different callsign and rank for <mission>. This will not affect your account callsign and rank. Leave empty to use <CALLSIGN> · <RANK>.` | Sheet note (no ` · <RANK>` when the account has no rank) |
| `Optional` | Inside the empty Rank field of the sheet (screen readers: hint `Optional`) |
| `The callsign <CALLSIGN> is already taken in this mission. Callsigns within a mission must be unique. Choose another.` (changed 2026-11-29) | Sheet: the callsign is taken |
| `<ACCOUNT> is already taken in this mission, so you're <SHOWN> here. Tap Edit to change it.` | Team, You card, third line: numbered |
| `<ACCOUNT> is already taken in this mission, so you're still <SHOWN> here. Tap Edit to change it.` | Team, You card, third line: kept |
| (gone 2026-12-13) `Set a different callsign and rank for this mission.` / `Set for this mission. Tap Edit to change it.` | The You card shows only the numbered / kept note |
| `<ACCOUNT> is already taken in <mission>, so you're <SHOWN> there. Change it on its Team screen.` | Missions notice: numbered |
| `<ACCOUNT> is already taken in <mission>, so you're still <SHOWN> there. Change it on its Team screen.` | Missions notice: kept |
| `Your default. You can set a different callsign and rank in each mission on its Team screen.` | Name and rank sheet |
| `Your default callsign and rank. Each mission can have its own, set on its Team screen. Teammates add you with your public ID or QR code.` | Account, under Profile |
| `<OLD> is now <NEW> here: the callsign <OLD> was already taken` | Activity: another member was numbered automatically (actor `<OLD>`) |
| `You are now <NEW> here: the callsign <OLD> was already taken` | Activity: the phone's own numbered row |

A `kept` change logs nothing in Activity (the shown callsign doesn't change); the Missions notice and the Team note
explain it.

About, section **Callsign, rank and role** (`Your defaults, and a different callsign, rank or role in each mission`) (renamed 2026-12-13, **NEW WORDING**):

| Entry | Text |
| --- | --- |
| `Your defaults` | `Your account callsign and rank are used in every mission, and in invites and requests to join.` |
| `Per mission` (changed 2026-12-13, **NEW WORDING**) | `A mission can have its own: tap Edit beside your callsign under You on its Team screen. Only that mission's team sees them, and your role sets the symbol they see you as. Leave callsign and rank empty to use your defaults.` |
| `Unique in a mission` | `No two members of a mission share a callsign. If yours is taken when you join, you get a number (HAWK 2) and a notice saying so. Change it any time.` |
| `In Activity` | `Activity shows each person by the callsign they had in that mission at the time, and notes when it changes.` |

## Live locations (added 2026-11-29)

| Entry | Text |
| --- | --- |
| Settings, Location: switch label | (gone 2026-12-09: the switch moved to each mission's Team screen, see Background location sharing below) |
| Settings, Location, Team: line | `Location sharing is set for each mission, on its Team screen.` |
| Age label, under a minute | `<N> s ago` |
| Age label, under an hour | `<N> min ago` |
| Age label, an hour or more | `<N> h ago` |


## Team menu (added 2026-12-10)

| Entry | Text |
| --- | --- |
| Toolbar button label (shown on shared missions only) | `TEAM` |
| Toolbar help line, **NEW WORDING** | `See who is on the team and whether each can be seen, as their map markers show. Tap one to center the map on them.` |
| Member row title with their role (added 2026-12-13), **NEW WORDING** | `<CALLSIGN> · <Role>`, e.g. `HAWK · Medic`; with the leader mark `HAWK · Medic, leader`; leader with no role `HAWK · Leader`; no role, no leader: the callsign alone. Screen readers hear `HAWK, Medic, leader`. A role the app doesn't know reads as none. |
| Member row status: map open, **NEW WORDING** | `Active · map open` (`Active` in green, the rest muted) |
| Member row status: from the background, **NEW WORDING** | `Active · in the background` |
| Member row status: last seen, **NEW WORDING** | `Last seen <N> min ago` under an hour, then `Last seen <H> hr <M> min ago` (`Last seen <H> hr ago` on the hour), then where the last update came from: ` · had the map open` or ` · was in the background`. The map's label under the marker stays short (`3 min ago`). |
| Member row status: no position, **NEW WORDING** | `Not sharing their location` |
| Your row: sharing / not sharing, **NEW WORDING** | `Active · sharing your location` / `Not sharing your location` |
| Your card's title, **NEW WORDING** | your callsign with a `YOU` pill; screen readers hear your callsign then `(you)`, e.g. `VIPER 1 (you)` |
| Header title and count, **NEW WORDING** | `TEAM 5` (everyone, you included); screen readers hear `Team, 5 members` (`1 member`) |
| Header button (screen-reader name) | `Manage team` |
| Mission not running, line at the top, **NEW WORDING** | `Locations show while the mission is running.` |
| Search field placeholder | `Search members` |
| Search, nobody matches, **NEW WORDING** | `No members match "<search>".` |
| Button that opens the Team screen | `Manage team` |
| Search button, accessibility label (closed / open) | `Open search` / `Close search` |

## Background location sharing (added 2026-12-09)

Rows marked **NEW WORDING** were the controller's own and have not been reviewed by the owner yet.

| Entry | Text |
| --- | --- |
| Team, Your location row: label | `Your location` |
| Your location status: shared in the background (Always allowed) | `Shared, also in the background` |
| Your location status: shared with the map open only (While Using) | `Shared while the map is open. Allow Always in Settings to share in the background.` |
| Your location status: switch off | `Not shared` |
| Your location status: no location permission, **NEW WORDING** | `Not shared. Allow location for RTAP in Settings to share it.` |
| Your location row: button that opens the system settings | `Open Settings` |
| Your location status: on, mission not started yet (decided 2026-12-13) | `Turned on · shared once sharing starts` |
| Your location status: on, sharing ended / stopped (2026-12-13, from the design) | `Turned on · paused while sharing is ended` / `Turned on · paused while sharing is stopped` |
| Explanation sheet, over the map, once, before the system asks for Always: title | `Share in the background` |
| Explanation sheet: message | `RTAP keeps sharing your location with your team when the app isn't in use, so they can still see you when your screen is locked.` (changed 2026-12-09: no "pocket") |
| Explanation sheet: second point, iOS | `Next, choose Change to Always Allow. If Settings opens instead, tap Location, then Always.` (the system prompt's button; iOS shows that prompt once per install, so when it doesn't appear RTAP's page in Settings opens) |
| Explanation sheet: second point, Android | `On the next screen, choose Allow all the time.` (Continue opens the app's Location permission page, which has that option) |
| iOS Always purpose string (system prompt) | `RTAP shares your location with your mission's team even when the app isn't in use, so they can still see you when your screen is locked.` |
| Explanation sheet: buttons | `Continue` / `Not now` |
| Android notification: title (while sharing from the background) | `Sharing your location` |
| Android notification: body, **NEW WORDING** (on Android 12 and later it also shows while the map is open; replaces "Open RTAP to stop.", untrue while the map is open) | `With <Mission>. Turn it off on the mission's Team screen.` |
| Team, owner only, once the mission has been started: button | `Stop everyone's location sharing` |
| Owner's confirm sheet: title | `Stop everyone's location sharing?` |
| Owner's confirm sheet: point | `Everyone's location sharing in <Mission> will turn off. They can turn it back on themselves.` |
| Owner's confirm sheet: button | `Stop sharing` |
| Toast after the owner stops it, **NEW WORDING** | `Everyone's location sharing is off.` |
| Member's notice after the owner's stop (shown once, on next open) | `The mission owner stopped location sharing for everyone.` |
| Member's notice: detail | `To share yours again, turn on Your location on this mission's Team screen.` |
| Settings, Location, Team: line | `Location sharing is set for each mission, on its Team screen.` |
| About, contents row | `Team locations` / `Who can see you, background sharing and the markers` |
| About, section | Who sees you, The markers, Sharing in the background, Stopping it, The owner's stop (see `about-help.ts`, `LOCATIONS_HELP`). |
| About, The markers (changed 2026-12-13), **NEW WORDING** | `Each teammate shows as the symbol for their role, with the leader mark if they lead. The cone shows the direction they face, or the direction they are moving when they share from the background (no cone when they are still); the Team menu says which. A marker with no update for over a minute is dimmed, shows its age and has no cone.` |

## Confirm sheets

Short sheets list what a choice does as points, not a paragraph; Team's End sharing, Leave and Force remove are sheets too (no centred dialogs). Sheet titles are sentence case, large and bold. A ✕ shows only where no button closes the sheet (the ⋯ rows, the menu, the mission code, Join a mission, and forms whose Cancel the keyboard can cover). Points: each an icon in a small tile and a line with its key words bold (`SheetPoints`). Green tile with a check: what's kept or still works. Red tile and red line: what can't be undone. Offers (sign in, plans) dismiss with `Not now`; confirms with `Cancel`. The choice's button is wider than Cancel, with an icon for what it does (Keep on device: device; Delete: bin; End sharing: stop; Keep a copy: copy) or an arrow when it opens a screen. End sharing: `Your team can look but not change anything.` / `Live locations turn off for everyone.` / ✓ `Everything is kept. Start sharing again to pick up where you left off.` Leave: `You won't see your team's changes any more.` / `Keep a copy to have it on this device, yours to change.` / `Without a copy, it goes from this device.` Join a mission (signed out): `Joining a mission needs an account.` / `No account yet? Create one, free, from Sign in.` / ✓ `Joining is free. The mission's host pays for sharing.`

## Requests waiting (2026-12-14)

| Text | Where |
| --- | --- |
| `<n>` (count only, with a person-and-clock icon) | Amber pill on a mission card's picture while join requests wait for you to answer (design 2026-12-14; was a `<n> REQUESTS` tag); opens Team |
| `<n> request waiting` / `<n> requests waiting` | Read after Manage team (Team menu button, main menu row, a mission's ⋯ sheet) and as the card pill's spoken label |
| `TEAM, requests waiting` | Spoken for TEAM while its amber dot shows |
| `REQUESTS` + amber count circle | Team screen's Requests heading (was `REQUESTS · <n>`), the same circle as on the Team menu's Manage team; read `Requests, <n> requests waiting` |
| Team menu header: `TEAM` alone | The member count after the title was removed (owner, 2026-12-14) |

