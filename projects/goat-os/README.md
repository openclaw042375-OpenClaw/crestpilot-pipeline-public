# goat-OS (Wireframe v0)

## Modules
- ops
- brain
- laboratory

## What is built now
- MacOS-style shell (top bar + floating dock)
- Static draggable tab strip (tabs cannot be closed)
- OPS dashboard + Mission Control panel
- Mission Control data sources:
  - `openclaw status`
  - `openclaw sessions list`
  - `openclaw cron list`

## Run
```bash
cd /Users/openclaw/.openclaw/workspace/projects/goat-os
npm install
npm start
# open http://localhost:4180
```

## Notes
- This is wireframe-first.
- Brain/Laboratory modules are scaffolded and ready for feature build-out.
