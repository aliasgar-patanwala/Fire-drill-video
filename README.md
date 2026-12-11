# Fire Safety & Evacuation: "Why we drill"

A 4-minute educational video for students in Years 3–13. It explains why fire drills matter and answers the questions students ask, such as why they can't take their bag, run, or use the lift.

**Download the video** (stored with Git LFS):

* [`video/Fire_Drill_Video.mp4`](video/Fire_Drill_Video.mp4): full quality, 1080p, for projectors and archiving.
* [`video/Fire_Drill_Video_small.mp4`](video/Fire_Drill_Video_small.mp4): a smaller copy for sharing.

On GitHub, open the file and click **Download raw file**.

* **Handoff notes, status and next steps:** [HANDOFF.md](HANDOFF.md)
* **Voiceover script, timed to each slide:** [Voiceover_Script.md](Voiceover_Script.md)

## Build

```bash
npm install
```

```bash
npx playwright install chromium
```

```bash
pip install numpy scipy
```

```bash
./build.sh
```

`./build.sh` downloads the stock clips, renders every frame, synthesises the audio and writes `Fire_Drill_Video.mp4`. It needs ffmpeg.

## Licence

The code and original graphics are under the [MIT License](LICENSE). Third-party fonts, icons and footage keep their own licences; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
