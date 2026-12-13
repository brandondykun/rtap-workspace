# Team screen redesign

Map only. Builds on `feature/teammate-roles` (role symbols). Design: the RTAP App canvas, "Team screen (redesign)" and
frames A–O (portrait only; landscape is the same single scrolling column).

## Why

Order the screen by how often it's needed: the mission's state first, then anything to fix, then you, then the owner's
settings, then the teammates last so a long list never buries anything.

## Decisions (with the owner, 2026-12-13)

- Wording stays as settled in `messages.ts` / `live/messages.ts`. Nothing new except where listed below.
- Live caption: "Live · your team sees updates as they happen" (no running time).
- "+ Invite" in the Teammates heading opens a small sheet in the app's current words: title "Invite someone", choices
  "Scan their code" (qrcode-scan) and "Enter ID" (keyboard). No sublines.
- The plan-ran-out red card has no title: the settled lapsed line, See plans, Start sharing.
- Your location before the first share, switch on: "Turned on · shared once sharing starts". While ended / stopped:
  "Turned on · paused while sharing is ended" / "… is stopped".
- Teammates and the You card lead with the role symbol others see (teammateSidc). Requests and invites keep initials.
- Learn more (under Stop everyone's location sharing) opens a sheet. Its text was rewritten to make sense for the owner
  reading it on Team (it turns the owner's own switch off too, and sharing itself carries on):
  - Title: "Stop everyone's location sharing"
  - Body: "Turns Your location off for everyone in this mission, you included. Sharing doesn't end: your team still sees
    changes to the map. Members see a notice and can turn theirs back on."
- The confirm sheet keeps its existing point text.

## Layout (top to bottom)

1. Title, then the status line: run tag (LIVE / ENDED / STOPPED / NOT STARTED; personal: ON DEVICE), OWNER tag for the
   owner, "2/9 members" (host; red when full or over) or "2 members"; members also see "Hosted by CALLSIGN".
2. Status panel:
   - Host, live: amber card when full (hint, Use an Op Pass when there is a bigger pass, See plans), End sharing, the
     live caption, then the Op Pass info card when one is on it.
   - Host, not live: red card for lapsed (line, See plans + Start) and for over seats (line, See plans, no Start);
     otherwise a plain card: the not-running line, Start sharing, and "By you · 20 min ago" / "By itself · 3 h ago".
   - Member: live shows nothing but the Op Pass card; otherwise a plain card with the member line.
3. Problems: "Couldn't load…" red card with Try again. Requests ("Requests · N", Decline / Approve under each person).
4. You: role symbol, callsign, second line (rank · role / No role / leader variants / amber "Add rank and role" that
   opens Edit), third muted line only for a numbered or kept callsign, pencil "Edit". Your location row (only while live
   locations are on for the account). Members: red "Leave mission" row at the bottom.
5. Mission settings (owner): Members can add people; Stop everyone's location sharing + Learn more (only once started,
   live locations on).
6. Teammates · N (everyone but you), "+ Invite" for approvers. Pending invites as muted rows at the top under a
   "Pending invites · N" label, the updating line under them, then teammates (OWNER tag on the owner for members;
   ⋯ with Remove / Force remove for the owner).

Offline / departed notes and the loading spinner sit in the status slot.

## Left to the builder

Component split, test ids, exact spacing within the RTAP tokens.
