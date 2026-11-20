# Sound effects used in Reels, and their licence

Eight short effects for the Reel machine (`brand/reels/machine.py`, `SFX`: a file's name here is its name in a
recipe), downloaded 2026-11-15 from Mixkit (mixkit.co, Envato). Each is the file Mixkit plays on its own page.

| File | Mixkit's title | From | Length | Where the tool lays it |
|---|---|---|---|---|
| whoosh.mp3 | Fast whoosh transition | https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3 | 1.76 s | on a cut, in a film that asks for it |
| pop.mp3 | Hard pop click | .../sfx/2364/2364-preview.mp3 | 1.17 s | when a second line of words lands |
| boom.mp3 | Quick zoom impact | .../sfx/772/772-preview.mp3 | 1.22 s | on a punch (the picture jumps closer) or a freeze |
| scratch.mp3 | Record player vinyl scratch | .../sfx/702/702-preview.mp3 | 1.11 s | only where a recipe names it |
| shutter.mp3 | Camera shutter click | .../sfx/1133/1133-preview.mp3 | 0.35 s | only where a recipe names it |
| ding.mp3 | Attention bell ding | .../sfx/586/586-preview.mp3 | 1.52 s | only where a recipe names it |
| rimshot.mp3 | Drum joke accent | .../sfx/579/579-preview.mp3 | 2.48 s | only where a recipe names it |
| trombone.mp3 | Trombone disappoint | .../sfx/744/744-preview.mp3 | 2.65 s | only where a recipe names it |
| tritone.mp3 | iPhone "Tri-tone" text alert (Apple's sms-received1.caf, listed as "Tri-Tone" by theapplewiki.com, UISounds) | the Internet Archive item "IOS 4.2.1 Sounds Rip", https://archive.org/download/sms-received2/sms-received1.caf, downloaded 2026-11-20 (38,528 bytes), converted to mp3 | 0.78 s | only where a recipe names it (`gta-skip`'s chat) |
| bleep.mp3 | none: made here | a 1,000 Hz tone, 0.55 s, drawn by ffmpeg's own sine generator on 2026-11-20 | 0.55 s | only where a recipe names it (`wait-bleep`) |

The owner asked for the real iPhone notification sound (2026-11-20: "change it to the iphone notification sound", "just download it online"). This is Apple's own recording, ripped from iOS by someone else; Apple holds its rights and the owner chose to use it. ElevenLabs' imitation, used for an hour before it, is gone.

Nobody chose these by ear: Claude cannot hear. They were picked by Mixkit's own titles, and each file's start and
loudest moment were measured so the tool can land the loud part on the picture's moment (`LEAD` in the tool).

Licence: the Mixkit Sound Effects Free License, read on https://mixkit.co/license/ on 2026-11-15. Allowed: YouTube
videos, social media video posts, online marketing ads, educational purposes, music videos, commercial projects,
filmmaking, video games, TV and radio broadcasts, CDs and DVDs; free for commercial and non-commercial projects.
Not allowed: passing an effect on by itself, as stock, in a tool or template, or with source files; claiming it as
our own; registering it with any rights management service. This repository is private, so keeping the files here
passes them to nobody.
