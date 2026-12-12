#!/bin/sh
cd "$1/project/components" || exit 1
for c in MapPanel:1330 Backdrop:1720 SheetActions:840 SheetChoices:840 MissionsScreen:1260 MapSymbols:760 MapHintBar:980 MissionsAccount:860 MissionsLandscape:900 SheetQr:860 Cover:960 MissionCard:520 PageChrome:860 ItemView:860 CardRows:420 MemberRow:420 PlanOption:420 PageForm:420; do
  n=${c%%:*}; w=${c##*:}
  grep -q "width=$w" "$n/preview.html" || sed -i '' "1s|-->| width=$w -->|" "$n/preview.html"
done
