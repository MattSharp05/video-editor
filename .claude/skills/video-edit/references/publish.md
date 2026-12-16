# Hand off for posting

This skill never posts, schedules or uploads to a social platform, in a browser or otherwise. Posting and scheduling
happen only in Broadcast: its dashboard and its scheduler (Broadcast's rule: sessions never post). Nothing leaves the
session without Matthew asking (CLAUDE.md).

When he asks to publish or schedule:
- Check the latest approved export first: intended crop, full length, sound, cover frame, caption, credits.
- Hand it to Broadcast: he adds it with the dashboard's **Add content**, or asks you to queue it through the content
  API (`node scripts/broadcast-upload.mjs` in the broadcast repo; `docs/content-api.md`). Queueing is not posting: the
  time slot, the account and the post itself are set in Broadcast.
- Report what was handed over (file, caption, accounts) and that Broadcast posts it, not this session.
