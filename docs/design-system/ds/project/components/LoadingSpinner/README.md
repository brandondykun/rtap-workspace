# LoadingSpinner and Reveal

- LoadingSpinner: the platform's small native spinner in `text-muted`, centred in a block with 40 pt above and below, or filling its parent. It stays hidden for the first 200 ms, so a fast load never flashes it. It has no text; its label is for screen readers ("Loading missions", "Opening the mission"). In a design, draw the platform spinner, not a custom one.
- Reveal: how a section opens and closes in place (a search row, account details). Opening waits 150 ms, then grows the height over 300 ms (cubic-bezier 0.32, 0.72, 0, 1); the content fades in over 150 ms from 180 ms into the growth, as it settles. Closing fades out first, then collapses. With Reduce Motion, both are instant.

Source: `map/src/components/ui/LoadingSpinner.tsx`, `map/src/components/ui/Reveal.tsx`.
