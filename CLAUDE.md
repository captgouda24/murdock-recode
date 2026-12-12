# Instructions for Claude

## Data storage: MANDATORY

**Before downloading, generating, or processing any data, read
[`DATA_STORAGE.md`](DATA_STORAGE.md) and follow it.**

The short version:

- This machine is temporary. Anything not pushed to GitHub or uploaded to
  Hugging Face **will be deleted** when the session goes idle.
- Commit and push **right after** each download or processing step, not at the end.
- Files over 100 MB: upload to the Hugging Face dataset repo
  (this project: `captgouda24/murdock-recode`, which is **public**: public-domain or openly licensed material only; huggingface.co is already authenticated here).
  GitHub rejects them.
- Record every dataset in `data/MANIFEST.md` (source, date, size, checksum,
  location).
- Never finish a turn with unpushed data. End every data task by listing where
  each dataset permanently lives and which branch holds it.
- New sessions clone `main`. If data seems missing, check other branches
  (`git fetch origin && git log --all --oneline -- data/`) before re-downloading.

## Cross-session to-do list (owner's standing instruction)

The owner keeps one to-do list across all sessions and projects: the claude.ai artifact **"To-do"**,
slug `905544d3-c979-48e0-bbc1-4dfc8a85dde7` (https://claude.ai/artifact/Jpj7giEUipZdcvTYXRzH4J).
It stores items in its database (collection `items`; fields: title, project, kind = task | email |
decision, who, email, why, detail, done, doneAt, createdAt, addedBy, claudeMaySend, order).

- **Add** an item (db_write, addedBy "claude") whenever the owner needs to do, decide or email
  something. Never leave such asks only in chat.
- **Every item needs a `why`** (owner's rule): two or three sentences on why it matters and what it
  unblocks or risks, with concrete numbers where there are any (e.g. "opens 415 scans; raises
  societies with half their data covered from 479 to 674"). `detail` holds the how.
- The artifact is public (anyone with the link sees the page) but its database is readable only by
  the owner. Every db_write must pass shared_live "public".
- **At the start of a session**, read the list (db_list). For open email items, search the owner's
  sent Gmail for the recipient or topic; if the email went out, mark the item done (done: true,
  doneAt, note "Seen in sent mail <date>").
- **Instructions from the owner:** each item has a thread `replies` (list of {by: "me" | "claude", text, at}).
  At session start, find items whose last reply is by "me": treat that text as the owner's instruction on that
  item, act on it, then append a reply by "claude" saying what you did (db_write update with the whole list and
  ifVersion). "Yes, go ahead." on a decision item means approved.
- **Email items need an address** whenever one exists: put it in `email`, taken from an official web page
  (note the URL in `detail`) or from a full Gmail thread (get_thread). Leave it blank only if none can be found,
  and say so in `detail`.
- **Never delete** items; the owner deletes. Never mark an item done without evidence.
- **Sending email:** the owner allows Claude to send formulaic emails only for items whose
  `claudeMaySend` is true. Otherwise draft (Gmail create_draft) and say so. Copy addresses only from
  full threads (get_thread), never from search previews.

### The owner's email style (from their sent mail)
- Opening: "Dear Prof. X," / "Dear Mr. X," / "Dear <Organisation>," (acronym fine, e.g. "Dear KSHS,").
- First line of a cold email: "My name is Nicholas Decker, and I am an economist who is researching ..."
  (variant: "an independent researcher in Boston").
- One short paragraph: who they are, what they are building, the concrete ask, phrased as a direct question.
  No pleasantries, no bullet points, no "I hope this finds you well".
- Sign-off: "Sincerely,\nNicholas Decker" (occasionally "Warmly yours,"). Replies are one or two
  plain lines, often with just "Nicholas Decker" as the signature.
- Subjects: two or three plain words ("Historical Newspapers", "Global Prices").
