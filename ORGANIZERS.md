# Before opening entries

The contest brief and rubric are proposals. The conference dates do not set the submission window.

- [ ] Confirm category names, eligibility, age and location limits, team and entry limits, AI contribution and file requirements.
- [ ] Set opening, closing and results dates with a time zone. Decide how to handle late or inaccessible entries, corrections and ties.
- [ ] Confirm awards, if any, and who can approve announcements.
- [ ] Approve the official rules and the permissions needed to judge, screen or repost entries. Decide how contact details, releases and media will be collected and deleted.
- [ ] Select a private intake channel and contact for questions. Test one entry in each format from submission to playback.
- [ ] Recruit judges, record conflicts and rehearse the scorecard with a sample entry.
- [ ] Document any additional uses the organizers can authorize for logos, audio, event photos, storyboards, posters, likenesses and soundtracks. Participants should use original or separately cleared media for their entries.
- [ ] Update the README, rules and entry sheet together. Open entries only after the approved information and working intake link are in place.

## Maintain the download

From the full Git checkout, stage new files under `assets/`, `templates/` or `skills/` before building. The ZIP includes tracked files from those folders plus the rules, this checklist and the kit introduction from `tools/kit-intro.md.in`. Review the file list before committing.

```sh
python3 tools/build_kit.py
python3 tools/build_kit.py --check
python3 -B -m unittest discover -s tests
```
