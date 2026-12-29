# Tests

A made-up Instagram (all people and pictures are invented) that behaves like the real page, and scripts that use the interface on it like a finger would.

Nothing from a real account belongs in this repo: no names, handles, messages, captions, post numbers, or pictures and recordings from the phone. Invent them.

Needs Python with `playwright` and `Pillow`, and Chrome at `/usr/bin/google-chrome`. Run them from this folder, for example `python3 pull.py`. They print what happened; nothing fails loudly, so read the output.

| File | What it checks |
| --- | --- |
| `mock.py` → `mock2.py` → `mock3.py` → `mock4.py` → `mock5.py` → `mock6.py` | The fake Instagram. Each one adds to the one before: feed and stories, search and lists, chats, everything from 0.6, a group chat, a Home whose first posts can come late or fail |
| `crawl.py [screen …]` | Taps every kind of button on every screen and lists the ones that do nothing, are covered or tiny |
| `nxtest.py` | Basics: feed, likes, comments, profile, story, tabs |
| `nxtest3.py` | Video autoplay, preloading, Low Power Mode |
| `ahead.py [other script]` | Loading ahead: order of the pictures, messages and profile ready before the tap, nothing opened by it. With a second script file: the same for that one, to compare |
| `nxtest4.py` | Does the right video play at 94 scroll positions, is scrolling smooth |
| `nxtest5.py` | Tapping through stories very fast |
| `nxtest8.py` | Chats: every message type, reactions, replies, voice, reels, live updates |
| `clip.py [c e s r p]` | A reel from a chat: comments, sharing and likes leave nothing behind over the chat, also when closed very early; the same reel again and again; swiping far on short posts |
| `nxtest9.py`, `nxtest10.py [p l s i]` | Home and story features; profiles, lists, search, inbox |
| `seen.py` | Rings of watched stories: closed at once, tapped fast, late answers, new stories, tapping right after closing |
| `title.py [other script]` | The top line of a highlight: its title and the profile's picture from the first moment, also while it still loads and when opened by a link. With a second script file: the same for that one, to compare |
| `through.py [other script]` | Real touches in a story: the last one must not open the post underneath, the next picture's names and links must not open by themselves. With a second script file: the same for that one, to compare |
| `dbl.py` | Double tap on every kind of message |
| `pull.py`, `icon.py`, `strip.py` | Pulling at the top, the refresh ring, Safari's app banner (imitated) |
| `group.py` | Hearts on every kind of message in a group, with and without message numbers |
| `fast.py [part of a name] [other script]` | The chat tapped quickly with real touches, 60 to 700 ms apart, with a quick, a slow and a stale old page: twice on a chat, out and into the next, reels left early, hearts, menus, sending. `wild` (or `wild 0` to `wild 3`, to run side by side) taps around at random. All of it takes about 15 minutes, so pick a part. With a second script file: the same for that one, to compare |
| `hollow.py [other script]` | Messages and quotes keep their content when Instagram sends them again without it. With a second script file: the same for that one, to compare |
| `liked.py [other script]` | Likes on your messages in the list of chats: preview, time, order, unread mark, live and after loading, read again. With a second script file: the same for that one, to compare |
| `side.py [other script]` | Swiping back with real touches from anywhere: chat, reel from a chat, comments, full screen, profile, post. One step each time, and none when scrolling, on a video's line, between pictures, too short, or when Safari takes the finger |
| `number.py [other script]` | The number on the Messages button while Instagram's own bar is missing: read, new, back on the home screen. With a second script file: the same for that one, to compare |
| `home.py [part of a name] [0/4] [other script]` | Back to Home from chats, reels, photos and profiles, tapping and swiping, also on a page loaded anew in a chat: is the feed there, does the hidden page come along, do more posts come. Also when the first posts come late or fail, and after random tapping. All of it takes about an hour, so pick a part or run quarters side by side (`0/4` to `3/4`). With a second script file: the same for that one, to compare |
| `several.py [other script] [picture.png]` | Several new messages in one chat count one by one, on the Messages button and in the list. With a second script file: the same for that one, to compare |
| `under.py` | Lower edge of a chat, loading older messages |
| `keys.py` | Text field, header and held messages with the keyboard open (imitated), the "Unsend" question |
| `sheet.py` | Comments: dragging down to close, pictures at the name, end of the list |
| `calm.py [other script]` | Opening and closing comments, frame by frame: the page underneath never moves, also when swiping on the dark area, on a short list or right after closing; they slide out together with the text field; a tap while they leave still counts. With a second script file: the same for that one, to compare |
| `longtalk.py [other script]` | Replies, Reply and Like on long comments, which the old page cuts off, on comments without words and on the same words twice. Without the framework's numbers, "no words" and "same words, second" are known to fail. With a second script file: the same for that one, to compare |
| `talkvid.py [f b p c w] [other script]` | Opening and closing comments over a video in the feed, a single post and a reel from a chat: it stops, keeps its last frame instead of its cover, and goes on from the same spot. Letters pick parts, to run side by side. With a second script file: the same for that one, to compare |
| `sound.py [other script]` | The speaker's choice is kept for the next visit: feed, full screen, story, and when the very first tap is on the speaker itself. With a second script file: the same for that one, to compare |
| `inbox.py [other script]` | The list of chats when Instagram's answer is late, never comes, or says that there are none. With a second script file: the same for that one, to compare |
| `full.py` | Videos in full screen: tapping, sound, jumping, closing, swiping back, also from a chat |
| `long.py` | Safari's large address bar (imitated): the page scrolls, then the box takes over without a jump, also when a finger comes while the page still rolls. When does the button bar come back |
| `edge.py` | Is the shadow of the button bar cut off |
| `last.py` | Opening the app anew goes back to the last tab, also with slow buttons; links to posts and reloads stay where they are; from there every other tab works |
| `weblink.py` | Does every address keep the ending `#weblink`, which stops Safari's app popup |
| `follow.py` | Following and unfollowing with a slow server: at once, cancelled, refused, and the same on profile, lists and notifications |
| `mutual.py [other script]` | "Followed by ..." on profiles: every form the data may have, sent again without it, late, or only on the old page; "3 more" opens the list. With a second script file: the same for that one, to compare |
| `notes.py` | Notifications: a list in several parts, headings, Follow back only where it belongs and on the right person, a part that never comes |
| `late.py [other script] [part of a name]` | Every button of a post when the old page builds posts or buttons late, or already counts the post as liked. With a second script file: the same for that one, to compare |
| `lost.py [other script]` | Taps that get lost or come too late: a like the old page doesn't hear, a chat tapped while the messages are closing, Home tapped while a chat is still being looked for, a profile opened from the middle of a chat and back, by its link or loaded anew. About two minutes |
| `names.py` | Posts by several accounts: each name opens its own profile, "2 others" shows the list |
| `clear.py` | Recent searches: clear all, a single one, cancelled, refused by the server; the same word searched twice |
| `recent.py [other script]` | Recent searches right after opening the search, when Instagram's field comes late or doesn't react yet. With a second script file: the same for that one, to compare |
| `ban.py` | Is the banner request removed from the page |

Known harmless reports of `crawl.py`: in a chat the button bar is hidden on purpose, the area behind a sheet is covered by the sheet, and tagged names only show after tapping the tag button.

## On a simulated iPhone

The scripts above use Chrome. The folder `ios` does the same with **Safari on Apple's iPhone simulator** (iPhone 17 Pro, iOS 26, 402 × 874). It runs on a Mac that GitHub lends out, because the simulator only exists for macOS. The made-up Instagram is served there under Instagram's own address, but only that one machine sees it.

**Start a run:** change `ios/run.txt` and push. Ordinary pushes don't start one. It takes about 4 minutes; GitHub's normal Macs are free for public repos, but slow, so use it for things Chrome can't show.
**See the result:** `python3 ios/fetch.py` takes `log.txt`, pictures and films of the newest run out of its log.

| File | What it does |
| --- | --- |
| `ios/run.txt` | Which scripts to run. Changing it starts the run |
| `ios/look.py` | A round: home, scrolling, pull to refresh, comments, chat with keyboard, profile, story |
| `ios/early.py` | Loading ahead: next pictures there without scrolling, messages and profile ready before the tap |
| `ios/film.py` | Videos in full screen, swiping back, keyboard in a chat |
| `ios/talk.py` | The same as `talkvid.py` in Safari, with the keyboard open too. With `old` behind it, first the script that is in main, to compare |
| `ios/sound.py` | The same as `sound.py` in Safari, which allows sound only after a touch: do the videos go on playing when it comes |
| `ios/calm.py` | The same as `calm.py` in Safari: does its bar stay small when the comments are pulled down and the next swipe follows at once. With `old` behind it, first the script of 0.7.16, to compare |
| `ios/fast.py` | Quick and double taps in a chat in Safari, and several steps back right after one another, at three speeds |
| `ios/side.py` | Swiping back in Safari, from the very edge (where Safari has its own swipe) to the middle: always exactly one step. With the keyboard open, full screen, posts of a profile |
| `ios/place.py` | A chat keeps its place in Safari when a profile was loaded anew: says whether Safari loaded the chat again or kept it |
| `ios/home.py` | Back to Home in Safari: from a page loaded anew in a chat when the first posts fail, and from a chat Safari brings back from its memory after a reel's own page. With `old` behind it, first the script that is in main, to compare |
| `ios/banner.py` | Safari's "Open in the … app" popup: opening, flinging to the top, every button, going back, reloading |
| `ios/standin/` | A tiny app that claims instagram.com on the test machine, like the real one does. Without it Safari shows no popup |
| `ios/bar.py`, `ios/small.py` | What makes Safari's address bar small; does it stay small everywhere, with quick swipes, at the top, with the keyboard in chats and comments. Names behind the script pick parts of it, e.g. `small.py quick top` |
| `ios/phone.py` | For own scripts: `tap`, `swipe`, `type`, `shot`, `record`, `size`. Lines with `!!` in the log are problems |
| `ios/server.py`, `ios/cert.sh` | The made-up Instagram as a real website |
| `../.github/workflows/iphone.yml` | Sets everything up on the Mac |

**Real there:** Safari's engine, its buttons and how they shrink while scrolling, the keyboard and how it pushes the page, touches.
**Not there:** the Instagram app itself (a stand-in takes its place, so the popup is real), Low Power Mode, the speed of a real phone, the Userscripts extension (the page loads the interface itself), the real Instagram. Never sign in to anything there.
