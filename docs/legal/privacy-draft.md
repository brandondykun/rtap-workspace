# Privacy Policy: draft of the next version

Draft for review. Replaces the 2026-11-11 version, which says RTAP has no accounts and no cloud sync. Once agreed,
this text is published as a new version (server, website and the app's bundled copy), dated the day it's published.
Items in **[brackets]** are open questions or depend on a code change; see the notes at the end.

---

RTAP is built local-first. What you plot stays on your device unless you choose to share it or sync it. This page
explains what leaves your device, who handles it, and how long it's kept.

RTAP is operated by Eratas Software LLC ("we").

## The short version

- Without an account, RTAP works entirely on your device, as before.
- With an account, we store your account details and, only for missions you share or sync, the mission itself.
- Your teammates see your callsign, rank and name on missions you share with them, and your position while you
  share it. They never see your email.
- No advertising, no ad tracking, no selling your data, and no analytics.

## What stays only on your device

- Missions you don't share or sync, with everything in them: units, points, lines, polygons, overlays and notes.
  The app labels these "Only on this device".
- Your settings.
- Your location, unless you share it with a team (see "Team locations").

On a device used by more than one account, each account's missions are kept in their own file. The device also keeps a
short list of the accounts that have signed in on it (email, callsign and public ID) so you can switch between them, and
each account's sign-in keys in the device's secure storage.

## Your account

An account is optional. You need one to share missions with a team or sync them across your devices. When you create
one, we store:

- **Your email address,** to sign in, confirm it's yours and reset your password. We never show it to other users.
- **Your password,** stored only as a secure one-way hash. We can't read it.
- **Your callsign, and your first name, last name and rank** if you add them.
- **Your public ID** (like `ABCD-1234`), which teammates use to invite you. Anyone who has your public ID can see the
  callsign that goes with it.
- **A record of each sign-in:** a device description (for example "iPhone (iOS 18.2)"), when it started and when it was
  last used, so you can see where you're signed in and so a sign-in can be ended.
- **Which version of these terms and this policy you agreed to,** and when.
- **Your plan:** what you bought or were given, and when it starts and ends (see "Purchases").

## Emails

We send three kinds of email, all about your account: a code to confirm your email, a code to reset your password, and
a notice when your account is scheduled for deletion. No marketing email. Emails are sent through Resend, our email
provider.

## Shared and synced missions

When you share a mission with a team, or sync one to your other devices, the mission is stored on our servers so
everyone on it (or each of your devices) gets the same copy. That includes everything in the mission: its name, units,
points, lines, polygons, overlays and notes, who created or last changed each item, and a log of recent changes (who
changed what, kept for 30 days).

**Who sees it.** Everyone on a mission sees its contents and, for each member, their callsign, first and last name,
rank, mission callsign and rank, role and public ID. People who ask to join a mission show the same details to whoever
approves requests. Your email is never shown.

**Each member keeps a copy.** Members' devices keep their own copies of a shared mission, including after it ends or
they leave. Deleting a mission removes it from our servers and from members' devices when they next connect, but we
can't remove a copy someone has exported or recorded in other ways.

**Syncing** (copying a mission to your other devices) is something you turn on for each mission. Missions you don't
sync stay only on your device.

Missions are stored with DigitalOcean (our hosting provider) and synced to devices through PowerSync (our sync
provider), both in the United States.

## Team locations

On a shared mission that's running, RTAP can share your position with the mission's team so you appear on their map.

- **What's sent:** your position, heading, how accurate the position is, when it was taken, and whether the app was open
  or in the background.
- **Who sees it:** members of that mission, only while it's running.
- **In the background:** if you allow location "Always", RTAP keeps sharing while the app isn't on screen, so your team
  can still see you with your screen locked. Your device shows that your location is in use. With "While Using", sharing
  stops when you leave the app.
- **How long it's kept:** we keep only your latest position, and only for up to 24 hours. It's removed when you stop
  sharing, leave the mission, the mission ends, or you sign out. We don't keep a history of where you've been.
- **Turning it off:** "Your location" on the Team screen turns sharing off for that mission. Leaving the mission,
  opening another one, signing out or closing the app also stops it. The mission's owner can stop everyone's sharing.

## Purchases

Plans and Op Passes are bought through the App Store or Google Play, which handle payment. We never see your payment
details. RevenueCat, our purchases provider, tells us what you bought so we can turn your plan on. RevenueCat knows you
by your public ID: we don't give it your email or name. We keep the purchase records RevenueCat sends us
**[for as long as we need them for accounting and refunds: see note 3]**.

## Error reports

To find and fix bugs, the app and our servers send error reports to Sentry, our error monitoring provider, and the app
also sends a sample of performance data. Reports describe what went wrong: an error message, the code involved, your
device model and app version, and for server errors, the kind of device and app that made the request. They're set up
to leave out anything that identifies you or says where you are: no account, name or email is attached, and grids,
coordinates, emails and sign-in keys are removed before reports are sent.

## Server logs and security

Like most online services, our servers record basic details of each request, such as the time, the address it came
from (IP address) and what was asked for, to keep the service running and protect it from abuse. We use IP addresses to
limit repeated sign-in attempts. We don't use them to track you, and they aren't stored with your account. Our hosting
provider keeps these logs for a limited time **[see note 4]**.

## Maps

Map imagery and terrain are loaded from Mapbox. When the map loads tiles, your device requests them from Mapbox, which
handles those requests under [Mapbox's privacy policy](https://www.mapbox.com/legal/privacy). The Mapbox map software in
the app may also send Mapbox anonymous usage data, which can include your device's location, to help Mapbox improve its
maps.

## App updates

The app checks Expo's update service for small updates to the app itself. These checks don't include your data.

## Who handles your data

We use these providers only to run RTAP, under their own privacy terms:

| Provider | What for |
|---|---|
| DigitalOcean | Hosting our servers and databases (United States) |
| PowerSync | Syncing shared and synced missions to devices (United States) |
| Resend | Sending account emails |
| RevenueCat | Processing purchases |
| Apple and Google | App distribution and payment |
| Sentry | Error reports |
| Mapbox | Map imagery and terrain |
| Expo | App updates |

## How long we keep it

- **Your account:** until you delete it (see below).
- **Shared and synced missions:** until they're deleted. A mission no one's plan covers any more is deleted from our
  servers 30 days after its cover ends; members keep their own copies.
- **Change logs on missions:** 30 days.
- **Team locations:** your latest position only, up to 24 hours.
- **Sign-in records:** until you sign out or the sign-in goes unused for 180 days **[then deleted: see note 2]**.
- **Email codes:** they work for 15 minutes **[and are deleted after that: see note 2]**.

## Deleting your account

You can delete your account in the app (Account > Delete account). It's scheduled for deletion 30 days later; signing
in before then lets you restore it. After 30 days:

- Your account details, sign-in records, plan and memberships are deleted.
- Missions you own are deleted from our servers. If others are on them, their devices keep the copies they have.
- On missions you joined but didn't own, the items you added stay part of that mission for its other members, marked
  with your public ID.
- Your public ID is kept on its own so it's never given to someone else.
- Purchase records RevenueCat sent us **[see note 3]**, and anything Apple, Google or RevenueCat keep under their own
  policies, aren't removed by deleting your account.

Missions on your device stay there until you delete the app.

**[You can also ask us to delete your account by emailing support@eratas.dev from the address you signed up with: see
note 5.]**

## Your choices and rights

- Use RTAP without an account, and keep any mission only on your device.
- Edit your callsign, name and rank in the app at any time.
- Turn team location sharing off, per mission, or never allow location "Always".
- Delete your account.
- Ask us for a copy of your account data, or to correct or delete it, at support@eratas.dev. Depending on where you
  live, you may have further rights over your data; contact us to use them.

## Children

**[RTAP isn't intended for children under 13, and we don't knowingly collect data from them: see note 1.]**

## Changes

We may update this policy. The date above shows when it last changed. When we make a change that matters, the app asks
you to agree to the new version before you continue.

## Contact

Questions about privacy: [support@eratas.dev](mailto:support@eratas.dev). RTAP is operated by Eratas Software LLC.

---

## Notes for review (not part of the policy)

1. **Minimum age.** Nothing in the app sets one. App Store and Play both ask. 13 is the usual floor (US COPPA); 16 is
   safer if you expect users in the EU. Which do you want?
2. **Old sign-ins and email codes are never cleaned up.** Ended sign-ins (with their device description) and used email
   codes stay until the account is deleted. Proposed code change: the daily job deletes sign-ins ended or unused for
   180 days and email codes a day after they expire. Then the policy can say they're deleted.
3. **Purchase records.** The webhook's records (public ID plus RevenueCat's full message) are never deleted, even after
   the account is. Keeping them for a while is reasonable (refunds, tax). Proposed: delete them 2 years after they
   arrive, or decide a different period. Two other server tables keep rejected or set-aside mission edits forever
   (for diagnosing sync problems); proposed to delete them after 90 days. The policy doesn't need to name those if they're
   pruned.
4. **Server logs.** The servers log each request with its IP address to DigitalOcean's app logs. DigitalOcean keeps
   them for a limited time (to confirm the period before publishing). Alternative: turn the request logs off.
5. **Deletion by email.** Google Play requires a web page or other way to request account deletion outside the app.
   Options: this email line plus a short `rtap.app/delete-account` page that explains both ways (in the app, or by
   email). Play's form needs a URL, so the page is probably needed either way.
6. **App performance data.** The app sends performance data for 20% of sessions (the old policy already said "a sample
   of performance data"). Keep, or turn it off and drop that phrase?
7. **"Deactivated" wording.** The Delete account screen says the account is "deactivated" during the 30 days; it's
   actually scheduled for deletion and hidden from lookups. Worth matching the app's words to this policy.
8. **The Terms also need a new version at the same time.** They say "It is stored on your device" under "Your
   content", and say nothing about accounts, shared missions, plans and Op Passes (renewal and cancellation through the
   store), or what's not allowed on shared missions. I can draft that next.
9. **Not legal advice.** This is written to match what the code does. Have a lawyer look before publishing if you can,
   especially the rights and children sections.
