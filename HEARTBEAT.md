# HEARTBEAT.md

Check pipeline.log tail (last 20 lines) for new X posts since heartbeat-state.json lastPipelinePost.

If new post found (grep -i 'x_post' or 'tweet.*https'), parse URL, send to Telegram topic -1003546116013-75: 'New OpenClaw video posted: [URL]'

Update heartbeat-state.json lastPipelinePost = now (unix timestamp)

Other checks: emails/calendar if >4h since last.

Rotate daily.