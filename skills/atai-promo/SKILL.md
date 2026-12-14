---
name: atai-promo
description: Turn an original idea or a longer video into a captioned vertical All Things AI promo, cover and posting copy for Instagram Reels, Facebook Reels and TikTok. Use for teaser edits and phone framing, not a full narrative film.
---

# Cut a promo for a phone

Check the current contest brief and event details. The draft promo category calls for a 10–20 second vertical video including its closing card. Keep the original footage separate.

1. Listen once with the screen hidden. Mark a self-contained line and its payoff. Then scrub with sound off. Pick the first frame that makes a viewer curious. If starting from scratch, film a simple before and after, such as a presenter frozen at a blank terminal and a neighbor sliding over a sticky note with the missing command.
2. For a 15-second edit, try 0–2 seconds for the surprise, 2–8 for the setup, 8–12 for the payoff and 12–15 for the poster. A two-second poster opening can work in a longer cut. Skip it when it delays the short version’s first laugh.
3. Set the canvas to 1080 × 1920. Reframe each shot around the speaker. Where both hands, faces or props matter, fit the whole shot over a quiet background. Keep essential type away from the right edge and bottom controls. Check the platform preview before posting.
4. Burn in short, high-contrast captions with natural line breaks, up to two lines at once. Match the spoken wording. Let the last caption clear before the poster. Use the confirmed event name, location, date and one action. Keep separate events on separate cards.
5. Export an H.264 MP4 with AAC audio. Preserve the source cadence. Make a matching 9:16 cover and keep the title readable in a centered square crop. Watch the file on a phone with and without audio. Listen for clipped consonants at cuts. Check that playback loops cleanly.

## Local shortcut

If the source is already portrait, edited and captioned, the bundled helper trims a continuous section and adds a three-second poster that stays visible through the final frame. It requires Python 3, FFmpeg and FFprobe. Run from the project root using the path to the installed script. This example assumes a repository checkout.

```sh
mkdir -p renders
python3 skills/atai-promo/scripts/teaser.py cut.mp4 poster.png renders/promo.mp4 --start 2 --seconds 12
```

The helper needs a 9:16 source with audio and a 9:16 poster. It leaves the closing card silent. Use an editor for reframing, captioning or scoring. Check the final words and poster in the rendered file.

Return the MP4, cover, a one-sentence post, an accessibility description and any unresolved checks. Never publish as part of an edit.
