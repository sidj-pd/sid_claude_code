# Posting an episode (Instagram + YouTube)

The proven method since Dec 2026. Do it this way every time; the creator should never have to explain it again.

## 0. What the creator sends
- The final edited episode (MP4, usually HEVC from CapCut on Android) and the thumbnail (1440x2560 JPG from Gemini).
- The release time (normally Thursday 6 PM IST; bonus episodes 7 AM).

## 1. Prepare the files
- Convert the video to H.264, since vidIQ / Instagram are happier with it:
  `ffmpeg -i in.mp4 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Typist_Ramanna_EpNN_Title_Words.mp4`
- Save the thumbnail as JPG at quality 92 (YouTube's custom-thumbnail limit is 2 MB).
- File names: `Typist_Ramanna_EpNN_<Title_Words>.mp4`, `Typist_Ramanna_EpNN_thumbnail.jpg`.

## 2. Host them publicly (GitHub `media` branch)
- Repo: `sidj-pd/sid_claude_code`, branch `media` (videos only, large). Attach it with **push** access (add_repo, access "push").
- Clone just that branch (`git clone --branch media --single-branch --depth 1 ...`), copy the two files in, commit (end the message with the session's attribution lines), push. If the push is rejected, `git pull --rebase origin media` then push again.
- Wait until `https://raw.githubusercontent.com/sidj-pd/sid_claude_code/media/<file>` answers HTTP 200 with the right content-length (poll every ~10 s).
- Never ask the creator to upload through the vidIQ picker or Google Drive (the Drive connector caps at 10 MB).

## 3. Import into vidIQ (all free)
- `vidiq_social_account_list` (canPublishOnly) → Instagram `29099389559684477` (@kathajunction.official), YouTube `UC9mN3WI44uqitoyl45acTNg` (Katha Junction).
- `vidiq_video_upload` with `url` = the raw GitHub URL → `uploadId` + signed `videoUrl`.
- `vidiq_upload_image` with the raw thumbnail URL → `imageId`.

## 4. YouTube: draft → creator approves → publish
- `vidiq_social_post_draft_create` with media = the video uploadId and one YOUTUBE destination:
  title (see post-kit.md), text = description, tags (≤30), `categoryId: 23` (Comedy), `privacyStatus: "public"`, `publishAt` = release time with `+05:30`, `thumbnailImageId`.
- Show the creator the title, description summary, tags, and the Instagram caption in a code block, in ONE message. Ask them to approve both.
- vidIQ offers paid caption / pause-trim add-ons: skip them (episodes already have captions) and say so in one line.
- On "Approved": `vidiq_social_post_publish(postId, revision)`, then `vidiq_social_post_status` until `completed`; share the watch URL.
- The video stays private until publishAt. The free vidIQ plan allows 3 YouTube uploads a day; mention how many are left.
- Remind the creator to switch on **"altered or synthetic content"** in YouTube Studio (vidIQ can't set it).
- Editing a live YouTube video through vidIQ costs 5 credits (`vidiq_update_video`); the free tier is 150 credits/month and is usually nearly spent, so ask the creator to make small description edits in Studio instead.

## 5. Instagram: published live with the AI label
- A scheduled vidIQ post can't carry Instagram's AI-generated label, so the Reel is published **live** at release time with `vidiq_instagram_publish_reel` (`isAiGenerated: true`, regular Reel, no trialParams, exact approved caption).
- Schedule it with `send_later` (this session, `initiation: human_request`) 5 minutes before release (e.g. 17:55 Asia/Kolkata). The reminder message must be self-contained: account id, uploadId and raw URL, "wait until 6:00 PM", the caption verbatim, and the post-publish to-dos. Tell the creator the reminder may ask for their approval when it runs.
- If the caption has to change before release (e.g. a poll number moved), update that reminder's prompt with `update_trigger` — never create a second one.
- After it publishes: send the permalink with SendUserMessage, plus the to-dos below.

## 6. After it is live: creator's to-dos (always list them)
1. Instagram cover: Reel → ⋯ → Edit → Edit cover → Add from camera roll → the thumbnail. (No tool can set the cover with the AI label on.)
2. Post and pin the pinned comment.
3. Post the launch story with the link sticker (see stories.md).
4. YouTube Studio: switch on "altered or synthetic content".
5. Reply to the first 15–20 comments in the first hour (reply bank, see post-kit.md).

## Comments
- Manifold can only read comments; it can't reply.
- vidIQ can reply on YouTube only (1 credit per reply, after approval); on Instagram it can only read (5 credits / ~15 comments). Replying by hand from the reply bank is free and faster.
