# All Things AI Creator Contest

**Raleigh, North Carolina · April 18–20, 2027**

> **Start creating now.** Pick a category below and make your first cut. Submissions haven’t opened yet. Keep your file and entry sheet private until we announce how to submit. The dates above are for the conference. The rules are provisional.

[**Download the creator kit (13 MB)**](https://raw.githubusercontent.com/mrhinkle/allthingsai-creator-contest/main/creator-kit.zip) · [**Watch the 10 promos**](examples/Teaser-Reel.mp4) · [**Browse all formats**](examples/README.md)

![All Things AI movie poster series including The Algorithm, Main Street, Live AI Society and All Things AI Club](examples/posters.jpg)

> **Practice only.** The supplied logos, cards, cues, artwork, photographs and recordings are references. Use original or separately cleared assets for a contest entry or public post.

## Start here

1. Choose a category and check the [draft rules](RULES.md).
2. Download the starter kit to study the logos, end cards and music cues. The templates and three AI assistant skills walk you through a film, promo or meme. The [ZIP file](creator-kit.zip) leaves out the campaign footage so you can skip the full repository download.
3. Use the [event and brand guide](assets/README.md), [production worksheet](templates/production.md) or [retro meme template](templates/retro-meme.md). Then prepare the [entry sheet](templates/entry.md).

Make someone laugh, teach them something or give them a reason to come to Raleigh. Start with a moment that actually happened to you while working with AI. Then take it one step too far.

[Read the proposed rules](RULES.md) · [Prepare an entry](templates/entry.md) · [See the scorecard](templates/scorecard.md)

| Category | Make | Try this |
| --- | --- | --- |
| Best Short Film | A 30–75 second story | A prompt engineer gets locked out of a smart office. The person who saves the day has a key. |
| Best Social Promo | A 10–20 second vertical invitation to All Things AI | Show the difference between the 47th browser tab and one conversation in a Raleigh hallway. |
| Best Retro Console Meme | One image or a silent GIF up to six seconds | Give a modern AI problem the constraints of an early home console. How much can you say with one button? |

The retro meme category takes inspiration from Atari-era games. All Things AI runs the contest independently. Use original graphics and leave out game logos, sprites and box art.

## Watch a working example

[Watch The Algorithm](examples/the-algorithm.mp4) · [View its phone cover](examples/the-algorithm.png)

The speaker offers a choice between returning to an inbox and coming to Raleigh. The camera holds both hands in view for the choice, then moves closer for the payoff. The poster comes last so the first spoken line gets the first frame. Try watching with sound off to see how much of the choice comes through.

[Compare the 30 cuts](examples/README.md) · [See the conference photos](examples/photos/README.md) · [Watch the poster openings](examples/Openings-Preview.mp4)

Each film has a short teaser, a full portrait cut, a widescreen viewing copy, three poster sizes and matching dialogue files. Start with **Bytes** for visual timing, **Live AI Society** for ensemble staging or **The Most Interesting Man in AI** for deadpan narration. The **Main Street** example is a separate Executive Summit promotion.

The campaign files are production references, not contest entries or a library of cleared assets. Build your own characters, footage, art and soundtrack.

## Make your entry

Use any editor. If you work with a skill-enabled assistant, point it at one of the following files or copy that whole skill folder into its skills directory. In Codex, use a project’s `.agents/skills/` directory and open a new session.

| Skill | Example request |
| --- | --- |
| [Short film](skills/atai-video/SKILL.md) | “Use $atai-video to turn my demo disaster into a 45-second film. Give me a shot list, dialogue and a lip-sync check.” |
| [Vertical promo](skills/atai-promo/SKILL.md) | “Use $atai-promo to cut my footage into a 15-second Reel. Open on the laugh and close on the Raleigh details.” |
| [Meme](skills/atai-meme/SKILL.md) | “Use $atai-meme to give me three Atari-inspired jokes about running out of context. Make the strongest one readable on a phone.” |

### Try a local edit

With Python 3.9+, FFmpeg and FFprobe installed, run this from the repository root. It takes the first 14.75 seconds of the example and appends a three-second cover. The source stays intact. Pick a fresh output name for each run.

```sh
mkdir -p renders
python3 skills/atai-promo/scripts/teaser.py examples/the-algorithm.mp4 examples/the-algorithm.png renders/practice.mp4 --seconds 14.75
```

For your own project, use an upright 9:16 video with sound and captions already in place. Supply a matching PNG or JPEG. The helper adds a silent end card. It does not add captions or generate imagery.

[Organizer checklist](ORGANIZERS.md) · [Event site](https://events.allthingsai.org/)
