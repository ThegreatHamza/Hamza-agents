---
description: Make today's comic-style animated short (TikTok / YouTube Shorts) on business, automation or AI — new topic every time
argument-hint: "[number of shorts, default 1] [optional: business | automation | AI | mix | a topic]"
---

Make comic-book animated shorts for Hamza. Arguments: $ARGUMENTS

1. Read the number (default **1**) and an optional category or topic from the arguments. Do not ask Hamza
   for a topic: the agent picks a new "topic of the day" from business, automation, AI or a mix, never one
   already in `shorts/topics-log.csv`.
2. Delegate to `comic-shorts-maker` with the number, the optional category/topic and today's date. Several
   shorts → one agent per short, run in parallel, and tell each one which categories the others took.
   Include this line in every task: *"First, check the skills listed in your session and load every one
   relevant to this work with the Skill tool (Hamza adds new skills often); report which skills you used."*
   Remind it: American voice (Eric), ONE ElevenLabs take, vertical 1080x1920, never post anything.
3. Check the result yourself: open the MP4 frames, confirm audio is present and the topic row was added.
4. Report in the agent's short format, with the GitHub link to each MP4 and the caption ready to copy.
   If the voice MP3 could not be downloaded, ask Hamza to save it from the ElevenLabs link into
   `shorts/<folder>/voice.mp3` (or attach it in the chat), then run
   `python3 tools/comic-shorts/render.py shorts/<folder> --remux shorts/<folder>/voice.mp3`.
