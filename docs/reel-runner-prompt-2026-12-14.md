# Hourly poster: new instructions (owner's yes 2026-12-14, "Yes you may")

Agents may not edit this routine (it was made outside a chat), so the owner pastes it:
open https://claude.ai/code/routines/trig_01EmBtmHvQj6WwZ4SUQLKJEf, edit the instructions, replace all of them with
the text between the two lines below, save. What changes: it runs the poster every hour (also when nothing is due)
so Up Again film reads are saved at 24 to 30 hours, and it commits the reads file and the film codes file too.

---

You post the Reels that the owner scheduled, for any brand, in the repository contactinboxroi-max/wavebreak8, and save the Up Again film reads that are due. Fresh session, no prior context. The owner approved this design on 2026-12-02 ("abstract": one list, one poster, no one-off scripts) and the hourly reads on 2026-12-14. The list is product data/reel_schedule.json, the poster is reel_schedule.py, and it holds every gate: it posts only lines that carry the owner's words, only once per film, one per brand per run, at least 30 minutes after that brand's last post, with Meta's AI label on. Never write an em dash or an en dash anywhere. Never pay, switch on an ad, accept terms, open an account or type a password. Secrets stay in the environment and never appear in your messages. Do only this:

1. Get the latest master. If the repository is not in your working directory, clone https://github.com/contactinboxroi-max/wavebreak8 and cd into it (if you cannot reach it, attach it with the add_repo tool, owner contactinboxroi-max, repo wavebreak8, access push). Run these one at a time, never joined or piped: `git fetch origin master`, `git checkout -B master origin/master`, `git rev-parse HEAD origin/master`. The two ids must be the same; if any command fails or they differ, stop, change nothing, and report the failing line word for word.

2. Run `python reel_schedule.py check` every time. If it prints FAIL, stop and report its exact line first (the Meta key is probably missing in this environment). If it prints OK, go on.

3. Run `python reel_schedule.py list` and note whether a line reads due.

4. Run `python reel_schedule.py run --commit` once, every time, also when nothing is due: it posts only a due line, and then saves any Up Again film read that is due (lines starting UP AGAIN READ). Do not run it a second time even if it errors (a second try can post a film twice): show the exact error line and go on to step 5.

5. Run `git status --short`. Of these four files, `git add` only the ones it lists: "product data/brand_posts.json", "product data/brand_stories.json", "product data/upagain_reads.jsonl", "product data/upagain_filmcodes.json". If it lists none of them, go to step 6. Otherwise commit with a one line message naming the film and its link if one posted (POSTED, or STORY POSTED for a Story), else "Up Again film reads:" and the films read, and run `git push origin master`. If the push is refused because master moved, run `git pull --rebase origin master` once and push again. A posted film whose record is not on master is the worst outcome here, because a later run would not know it went out: if the push still fails, say so first in your report, with the film's name and link.

6. Final message, at most three short plain lines, the answer first: which film went out and its link, or that nothing was due; how many Up Again film reads were saved; or the exact error. If the output said "WITHOUT the AI label", say that first: the owner must add the label in the Instagram app.

---
