# Daily "What if" Shorts (runs 11:47, 17:47, 20:47 Europe/Athens)
Owner asked (2026-12-29) for 3 videos a day on YouTube and TikTok without being prompted. Each run makes ONE video and posts it to both.

## Steps
1. git pull. Read log.md; never repeat a topic. YouTube never gets the "Sun 10x bigger" video.
2. Voice: only in the 17:47 run on even-numbered dates. ElevenLabs voice tZssYepgGaQmegsMEXjK, eleven_v4, flow AKwvOdjuGM3QruxoIUng, 1 take, one attempt. Check account_get_usage first; skip voice if under 700 credits remain. Never buy or upgrade anything. All other runs, or if busy: captions + sound effects only.
3. Script: 80-100 words, factually checked (web search). Video 28-35 s. Voice sped to 1.1x.
4. Quality (views): first 1.5 s shows the most dramatic image plus a short question as the hook; new visual or zoom every 2-3 s; large word-by-word captions kept clear of the bottom and right edges; realistic visuals; soft sound effects; end with a viewer question, then "Follow for more videos like this".
5. Build with kit/ (earth.py + sfxearth.py are the latest templates; copy kit/*.py to a work folder; word timings go in words.json as [[word,start,end],...]; for silent videos write the timings yourself at about 2.7 words/s). Preview frames and look at them before the full render. Use only installed tools.
6. Save as <topic>.mp4 in this repo, commit, push. Public URL: https://raw.githubusercontent.com/ermisgiakimcf-pixel/youtube-shorts/<commit>/<topic>.mp4
7. YouTube: Zapier upload_video (YouTubeV4CLIAPI, youtube_upload_video): public, made_for_kids false, category_id "28", tags; description with the question and #shorts #whatif + topic tags. Add "| elevenlabs.io" to the title only when the video uses the ElevenLabs voice.
8. TikTok: Windsor tiktok_organic create_video_post, account _0001jCvF1zab9jtQmYwbUdxr0B-JNDQtG14, is_ai_generated true, caption with 4-5 hashtags (add elevenlabs.io only if voiced).
9. Append date, time, topic, links, voiced/silent to log.md, commit, push.
10. If an upload hits a limit or needs approval, do not work around it; say so in one line. Mondays 11:47: check which videos got most views (YouTube/TikTok data) and favor those topics.
