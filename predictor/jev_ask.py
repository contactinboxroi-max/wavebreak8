"""Ask Jev (TypeSafe system_one, $0.042 per million input tokens, owner "Yes", 2026-11-28) a few fixed questions
about each Reel's words: its caption and what is said. Writes footage/predictor/jev.json, {code: {question:
[choice, confidence]}}. Pictures are not sent (Jev's image feature is allowed only for buyer photos).

    python jev_ask.py [code ...]       default: every extracted Reel without an answer yet
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
REPO = Path(__file__).resolve().parents[1]
OUT = ROOT / "jev.json"
QUESTIONS = {
    "send": ("A short video's caption and spoken words are under 'reel'. Would a typical viewer think of one "
             "particular person (a friend, partner, sibling, coworker, group chat) and send this video to them?",
             {"yes": "Clearly sendable to a particular person.", "no": "Not something people send to someone."}),
    "broad": ("Who is this video for, judged from its caption and spoken words under 'reel'?",
              {"anyone": "Almost anyone would get it and care.", "niche": "Mainly people in one field or hobby."}),
    "payoff": ("Judged from the caption and spoken words under 'reel': does the video build to a clear payoff, "
               "punchline, reveal or result by its end?",
               {"yes": "There is a clear payoff.", "no": "No clear payoff, or it just stops."}),
    "feeling": ("Judged from the caption and spoken words under 'reel': what does a viewer mostly feel?",
                {"funny": "It is mainly funny.", "useful": "It is mainly useful or informative.",
                 "moved": "It is mainly touching, inspiring or awe-striking.", "other": "None of these."}),
}


def env():
    for line in open(REPO / ".env", encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


def main():
    env()
    from typesafe_sdk import Choice, TypeSafeClient
    client = TypeSafeClient()
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    codes = sys.argv[1:] or sorted(p.name for p in (ROOT / "blind").iterdir() if (p / "info.json").exists())
    for i, code in enumerate(codes):
        if code in done:
            continue
        info = json.loads((ROOT / "blind" / code / "info.json").read_text(encoding="utf-8"))
        said = " ".join(w.split("s ", 1)[-1] for w in info["words_said"])[:3000]
        reel = {"caption": info["caption"][:1500], "spoken_words": said or "(no clear speech)",
                "length_seconds": info["length_s"]}
        try:
            resp = client.system_one(state={"reel": reel},
                                     questions={q: Choice(instructions=t, criteria=c) for q, (t, c) in QUESTIONS.items()})
            done[code] = {q: [resp.answers[q].choice, resp.answers[q].confidence] for q in QUESTIONS}
        except Exception as e:
            print(code, "Jev failed:", str(e)[:150], flush=True)
            continue
        if i % 20 == 0 or len(codes) < 5:
            OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
            print(i, code, done[code], flush=True)
    OUT.write_text(json.dumps(done, indent=1), encoding="utf-8")
    print(len(done), "Reels answered")


if __name__ == "__main__":
    main()
