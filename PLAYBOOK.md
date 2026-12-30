# Daily "What if" Shorts (runs 15:47, 18:47, 21:47 Europe/Athens)
Owner asked (2026-12-29) for 3 videos a day on YouTube and TikTok without being prompted. Each run makes ONE video and posts it to both.

## Steps
1. git pull. Read log.md; never repeat a topic. YouTube never gets the "Sun 10x bigger" video.
2. Voice (all videos): free Kokoro, voice am_michael, speed 0.9 (owner wants 15-20% slower than the 2026-12-29 videos), chosen by the owner. No ElevenLabs, and never put "elevenlabs.io" in titles or captions. Setup: pip install kokoro-onnx soundfile; download kokoro-v1.0.onnx and voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/ into /tmp/tts. If setup fails, tell the owner and post nothing.
3. Script: 105-115 words, factually checked (web search). Video at least 35 s (check with ffprobe; lengthen the script if short). Animation slightly calmer: a new visual every 3-4 s, motion about 18% slower than in kit/bh.py. 
4. Quality (views): first 1.5 s shows the most dramatic image plus a short question as the hook; new visual or zoom every 3-4 s; large word-by-word captions kept clear of the bottom and right edges; realistic visuals; soft sound effects; end with a viewer question, then "Follow for more videos like this". Always mix in sound effects (kit/sfxbh.py), including the rising-bells "follow" jingle on the final follow line.
5. Build with kit/: copy kit/*.py to a work folder. voice_bh.py makes the narration and word timings, bh.py draws (it reuses helpers from big.py), sfxbh.py adds sound; adapt them to the new topic. Preview frames and look at them before the full render.
6. Save as <topic>.mp4 in this repo, commit, push. Public URL: https://raw.githubusercontent.com/ermisgiakimcf-pixel/youtube-shorts/<commit>/<topic>.mp4
7. YouTube: Zapier upload_video (YouTubeV4CLIAPI, youtube_upload_video): connection_id 0218f86b-3cf2-88a0-a0d1-4f1ee12e771d (channel "Phinix Gamerz", chosen by the owner 2026-12-30; never post to Zclipz), public, made_for_kids false, category_id "28", tags; description with the question and #shorts #whatif + topic tags.
8. TikTok: Windsor tiktok_organic create_video_post, account _0001jCvF1zab9jtQmYwbUdxr0B-JNDQtG14, is_ai_generated true, caption with 4-5 hashtags.
9. Append date, time, topic, links, to log.md, commit, push.
10. If an upload hits a limit or needs approval, do not work around it; say so in one line. Mondays 15:47: check which videos got most views (YouTube/TikTok data) and favor those topics.
