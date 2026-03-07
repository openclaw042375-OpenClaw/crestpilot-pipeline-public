# goat-os-design

Purpose: enforce a consistent visual system for goat-OS across Ops, Brain, and Laboratory modules.

## Core rules
- No emoji in UI. Lucide icons only.
- No fake operational metrics except explicit planned placeholders approved by Carlos.
- Keep information density clean; visual style should not reduce readability.

## Theme map
- Ops: amber + neon accent (matrix terminal vibe, restrained)
- Brain: sky-blue accent
- Laboratory: matrix green accent

## Dock behavior
- Hover highlight must stay inside icon container.
- No outer growth/pulse that exceeds container bounds.

## Tabs
- Tabs are static (non-closeable).
- Tabs are reorderable by drag.
- Active tab glow follows module accent color.

## Mission Control guidance
- Show model, sessions, cron status from live data.
- Multi-model panel may show planned providers as OFFLINE until configured.
- Clearly label planned/offline items as "Not Configured".

## Apply checklist
1. Confirm active module (ops/brain/lab).
2. Apply module accent colors to title, tab active state, icon glow.
3. Validate dock hover uses inset highlight only.
4. Validate readability (contrast + spacing).
5. Validate no emoji and no unmarked fake data.
