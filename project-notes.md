# No More Reels: project notes

State: version 0.7.38, 29 December 2026. Written by Claude from the chat in which the app was built. Only the parts about this app are in here.

## What it is

A free userscript for Safari on the iPhone. It hides Instagram's website and draws a new, app-like interface on top, without Reels, ads or suggested posts. The old page keeps running underneath as the engine.

- Repo: `Zippietwo/no-more-reels` (public, started with 0.7.22 from clean files). Older history: `Zippietwo/insta-new-ui` (private). The app is one file: `no-more-reels.user.js`
- Runs in the free Userscripts extension for Safari
- Phone: iPhone with a 402 × 874 screen, iOS 26 design, often in Low Power Mode

## How it got here

1. The wish was to turn off Reels in Instagram, like Shorts on YouTube.
2. A real app was the first idea, a wrapper around the website. There is no Mac, and installing it on the iPhone wasn't practical, so it became a userscript in Safari.
3. The first script only hid parts of the website. The feed kept jumping and the bars were buggy.
4. So everything was rewritten: a complete new interface that only uses the website as its engine. This solved the jumping and is still the design today.

## How it works

1. **Data:** reads what the page receives anyway (hooks `JSON.parse` and `Response.json`, plus the data embedded in the page).
2. **Engine:** the hidden old page (`[id^="mount_"]`). A tap in the new interface presses the real button there. No own requests to Instagram's private interfaces. The only exception is a sharper picture for shared posts whose preview is tiny.
3. **UI:** drawn in a shadow root (`#nx`). The address decides which screen is shown, so "back" keeps working.
4. **Typing:** Instagram's own text field stays visible, in chats, comments and story replies. While the keyboard is open, the script moves the field above it (`--nx-dy`) and fits the chat into the part of the screen that is left (`seat`).
5. Instagram's own menus and windows are shown on top when needed ("lent"): post menu, sharing, follow menu, story menu, stickers, chat info. Small ones are moved to the middle, because in the hidden page they hang on a button that is somewhere else.

6. **Scrolling:** the screens scroll inside `#app`, a chat inside `#thread`. The page itself rests one pixel below its top. The exception: while Safari's address bar is large, the page itself is long and scrolls (`win.long`), because only that makes the bar small. When the bar is small, the page may roll to a stop by itself; then the box takes over at the same spot (`fit`). Only when the next finger comes while the page still rolls does the box take over at once: the page rolls on unseen, the box sticks to the screen (`roll`), and the script moves it with that finger and lets it glide (`own`, `glide`). Its place is not what Safari tells the page but a little further (`ahead`). When everything rests, the page goes back to its place (`land`). `win` in the code stands for whatever scrolls right now.
7. **Finding a message:** by its number. React keeps it on the elements of the old page (`engine.idOf`), and it is the same number as in the data. Text and sender are only the fallback. Comments are found the same way (`engine.noteOf`).

8. **Steps back:** what opens without an address of its own (full screen, a reel from a chat and its comments) gets its own step in the history (`steps`). The old page never hears of these steps.
9. **Full screen:** the shared player moves from the post into the layer on top (`reel.open`, `film`, `controls`) and back again, so it goes on where it was.
10. **Loading ahead** (`soon`): pictures of the next posts one after another, at most four at a time, nearest first. Only when those are there and nothing has scrolled for a second: pictures of the first stories, then messages, then the own profile. `engine.hint` touches the hidden button and cancels (pointerdown, then pointercancel); Instagram's own links then load their data without opening. Messages again when the unread number changes, at most once a minute.
11. **Last tab** (`first`): the tab is kept in `nx-tab`. Opened anew at the plain address, Instagram's home page loads first and its own button then opens the tab, so Home is one step back and all tabs open without loading the page. Loading `/direct/inbox/` directly would be the wrong way: there is no button bar, every other tab would need a new page. Not after a reload, not for links to posts or profiles. A chat counts as Messages. Notifications are left out, because opening them marks them as seen. The button and the way back were checked on the real page (27 December 2026), the whole thing only on the copy.
12. **Swiping back** (`side`): Safari's own swipe starts only at the very edge, and a page can't widen that. So ours starts anywhere, except on Home, in stories, on a video's line and in a row of pictures that can still go back itself (the left 44 points always count). It decides after 8 points (1 on a row), then calls `goBack` like the arrow. Sheets close downwards as always. Its `touchmove` listener makes scrolling wait for it, so it is only there on screens that can go back.

Icons and design are our own, not copied from Instagram.

## What it can do

- **Home:** For you, Following, Favorites; stories; + for a new post or story; pull down to refresh; videos start by themselves; the next 20 posts are loaded ahead; the button bar hides while scrolling down and comes back after 60 points of scrolling up
- **Posts:** like, list of likes, comment, repost, send, save, tagged people, hashtags, menu
- **Comments:** sort, like, reply, show replies; drag down to close
- **Videos:** full screen with a tap, then a tap pauses; line to jump, sound (the speaker's last choice is kept), heart with two taps; pauses behind the comments and goes on where it stopped
- **Stories:** reply, like, send, links, mentions, shared posts, menu, highlights; tapping the name opens the profile
- **Profiles:** posts, reposts, tagged, saved; links; story behind the picture; follow menu; follower lists with search and buttons
- **Search, notifications, messages:** all message types, reactions (hold or double tap), reply, unsend, pinned messages, voice messages, single reels without the endless player, search for anyone, chat info

**Still opens the old page:** the steps after choosing a photo for a post or story, settings, archive, hashtag pages, message requests, new group chats, view-once photos.
**Not in the app:** Reels tab, "Similar accounts", translation of comments.

## Versions

| Version | What changed |
| --- | --- |
| 0.3.0 | All screens in the new design; fix for stories that got stuck when tapping very fast |
| 0.4.0 | Message reactions; story name opens the profile |
| 0.5.0 | Chats rebuilt: every message type, live updates, single reels, sharp previews, send button |
| 0.6.0 | Every button of Instagram compared and added: feed switch, repost, likes, story replies, profile tabs, follow buttons, pinned messages, comment sorting |
| 0.6.1 | Button bar stays in place while Safari's app banner shows |
| 0.6.2 | Double tap works on every message; the banner is kept out of view; own pull to refresh |
| 0.6.3 | Shadow of the button bar no longer cut off; the bar fades instead of sliding |
| 0.6.4 | Refresh ring rebuilt: the page moves down with the finger and the ring stays in the gap |
| 0.6.5 | Hearts work in group chats; screens scroll inside the page, so the button bar and the lower edge stay still and the banner leaves at once; text field and header stay in place with the keyboard open; no more dark stuck screen after "Unsend"; comments close by dragging down |
| 0.6.6 | A tap on a video opens it in full screen, the next tap pauses; the banner jumps away in one go; swiping back closes a reel or full screen instead of leaving the chat; chats open without reloading the page |
| 0.7.0 | Loads ahead: next posts in order of distance, then stories, messages and the own profile. Safari's "Open in the Instagram app" popup no longer appears: every address ends in `#weblink`. Watched stories keep their seen ring, also after tapping fast or closing at once |
| 0.7.1 | Safari's address bar gets small with the first swipe and stays small; comments of posts further down have their list and text field again; the text field stays above the keyboard when it goes away and comes back; no scroll bars, they were cut off by the headers |
| 0.7.2 | Notifications: older ones load while scrolling down; "Follow back" only for people who aren't followed yet, and it works; pictures of posts are back; a tap on a login alert opens it; own heading for new ones |
| 0.7.3 | The address bar stays small after the very first swipe, also when the next swipes follow quickly; short lists like Messages make it small too; no jump any more when the feed reaches its top |
| 0.7.4 | Like, save, repost, comment, send, list of likes and menu wait until Instagram has built the post in the hidden page; on posts by two accounts each name opens its own profile, "and 2 others" opens a list |
| 0.7.5 | After unfollowing, the button changes at once instead of after a reload, and is the same on the profile, in lists and in notifications |
| 0.7.6 | Going back from a shared reel to the chat no longer leaves Instagram's comments window lying over it, also not its windows for sending or its menu; the like count of a shared reel no longer reposts it; comments of a shared reel end above the text field |
| 0.7.7 | Clearing recent searches really deletes them: own question, and the list only empties once Instagram has confirmed; ✕ removes a single one; searching for the same word again no longer spins forever |
| 0.7.8 | Opening a shared reel again no longer hangs for 8 seconds: Instagram's comments window now really closes (0.7.6 only hid it at best); a reel or post opens at its top, with the name visible; the page can't be scrolled into an empty screen any more |
| 0.7.9 | The tap that ends a story or highlight no longer also opens the post underneath; the tap to the next picture no longer opens a name, link or post that appears under the finger there |
| 0.7.10 | Recent searches are there as soon as the search opens (the last known list, then refreshed) and no longer wait for a second tap; a loading circle instead of "Find people" while they load |
| 0.7.12 | Opened anew, the app goes back to the tab that was open last (Home, Search, Messages or the own profile). 0.7.11 was never released |
| 0.7.13 | Opening the comments no longer makes a video look as if it started again: it plays on behind them. Behind other windows it stops, but keeps its last frame instead of going back to its cover |
| 0.7.14 | A video pauses while comments are open instead of playing on. It stops there, keeps its last frame and goes on from exactly that spot |
| 0.7.15 | Replies, Reply and Like work on long comments too, and on comments without words; the same words twice no longer reach the wrong comment |
| 0.7.16 | No jump any more while Safari's bar shrinks, and the feed shows behind the small bar right away. The button bar at the bottom comes back only after scrolling up a bit further |
| 0.7.17 | Swiping on right after closing the comments no longer moves the whole page and makes Safari's bar large; the comments follow the finger more smoothly; ✕ slides them out instead of making them vanish |
| 0.7.18 | Messages in a chat no longer turn into "No longer available" when Instagram sends them again without their content; what is already known stays, quotes too |
| 0.7.19 | "Followed by ..." on other people's profiles: more forms of the data are read, a later copy without it no longer removes it, and otherwise the line of the hidden page is shown |
| 0.7.20 | Chats can be tapped quickly: a second tap no longer opens what appears under the finger, going out and into the next chat no longer reloads the page, a reel can be left before it has opened, ⋯ no longer shows the old page, menus no longer vanish by themselves |
| 0.7.21 | A reel from a chat that loads slowly no longer reloads the page; it is waited for up to 15 seconds, and going back still works meanwhile |
| 0.7.22 | New name: No More Reels (before: Insta New UI). The file is now `no-more-reels.user.js`, the old one has to be deleted. Settings stay, they are kept under `nx-…` for instagram.com, not under the name |
| 0.7.23 | Messages: a like on one of your messages shows in the list with its time and the unread mark, like in Instagram's app. Chats marked as unread and chats read on another device are right too |
| 0.7.24 | "5 more" in the line "Followed by ..." opens the list of mutual followers |
| 0.7.25 | Highlights show their title and the profile's picture right after the tap, no longer `highlight:` and a number while they load |
| 0.7.26 | The speaker's last choice is kept: once sound is on, it is on again the next time the app is opened, from the first tap on, until it is switched off. In posts, full screen and stories |
| 0.7.27 | The video in a post goes on after closing the list of likes instead of staying paused |
| 0.7.28 | Tapping a chat twice no longer makes Safari zoom in, and no longer opens a reel or photo in the chat while the phone is busy |
| 0.7.29 | Tapping back or a button of the bar twice no longer makes Safari zoom in either |
| 0.7.30 | The number on the Messages button goes down as soon as a chat has been read, and up with new messages, instead of staying the same until you leave the messages |
| 0.7.31 | Home no longer stays empty when its posts didn't arrive after a chat: after 7 seconds it loads itself anew. After a reel that had to open as a page of its own, the hidden page goes along again when you leave the chat |
| 0.7.32 | Several new messages in one chat, like four reels, count one by one: on the Messages button, and as a number at the chat in the list |
| 0.7.33 | Swiping back starts anywhere on the screen, not only at the edge; the page follows the finger and an arrow shows when to let go |
| 0.7.34 | A like on one of your messages is also recognised in the first, shorter copy of the list that Instagram sends |
| 0.7.35 | A page left with the new swipe is never still moved aside when Safari brings it back from its memory |
| 0.7.36 | A tap that comes late can't pull you out of Home into a chat any more (Home then loaded no more posts). Visiting a profile from a chat keeps your place in it. A like or save the old page didn't hear is pressed once more |
| 0.7.37 | Messages no longer say "No messages yet" when Instagram's answer is only slow: after 8 seconds they say that they haven't loaded, with "Try again", and the chats show up as soon as they arrive |
| 0.7.38 | A chat keeps its place even when the profile or reel opened from it had to be loaded as a page of its own |

## Learned the hard way

**Safari on the iPhone**
- The "Open in the Instagram app" popup belongs to Safari and appears because the Instagram app claims all addresses of instagram.com. Its public list (`instagram.com/.well-known/apple-app-site-association`) leaves out addresses that end in `#weblink`. So every address gets that ending (section 0 of the code), and Safari has no reason to show it. Safari looks again whenever the address is set. On a page loaded without the ending the popup comes about 60 ms after loading, and an ending set before that is ignored, so it is set a few more times. If the popup ever comes back, look at that list first.
- Should the popup show all the same, it pushes everything fixed down by 49 points. The page therefore rests one pixel below its top. While it shows, Safari counts from the popup's upper edge: `scrollTo(0, 1)` moves it by a single point, so it crept away over ten seconds. `scrollTo(0, 50)` sent it off in one go. That jump was taken out in 0.7.3: it also ran whenever the page reached 0 without a popup, and moved the feed.
- Everything fixed is cut off at the lower edge of the visible area, 12 points below the button bar. Shadows and movements must stay within that.
- Below the fixed area, behind Safari's own buttons, the normal page shows through. So the page needs content or the right color down there, never something fixed.
- `position: fixed` and the address bar: the bar uses `100dvh`.
- The address bar only gets small when a finger scrolls a page that is much longer than the screen. No script can do it, not even during a tap, and 130 points of page are too few, 200 are enough. Once small it stays small: scrolling in a box, a new address in the same page, and the keyboard don't change it. Loading a page (also pull to refresh) and tapping the bar make it large again. Measured with `tests/ios/bar.py`.
- A page that still rolls after a swipe can't be stopped by a script: `scrollTo` is overruled, and the next finger moves the page again (and makes the address bar large), even with another scroll box on top. `overflow: hidden` on `html` helps: it rolls on, but the next finger gets the box. It takes effect after about a tenth of a second. The next finger has to be kept from Safari from its `touchstart` on (`preventDefault`), or a swipe up makes the bar large again.
- `position: sticky` fills the screen only down to Safari's small bar, like `fixed`; the edge beside the bar stays empty. An absolute box fills it. Changing from one to the other can leave the text blank for a moment: up to 0.13 seconds while the list moves, 0 to 0.05 at rest (simulator). It happens when a script moves the page a long way (`scrollTo(0, 1)`): the pieces already painted are thrown away and drawn anew. Moving the page and changing the box one after the other, or giving every post a layer of its own, didn't help or made it worse (25 films, `tests/ios`).
- What the phone shows is ahead of `scrollY`: about 25 ms, on a fast swipe 58 points. Whoever takes over a moving page has to add that, otherwise the picture jumps back (0.7.3 to 0.7.14).
- In Claude's own browser with its window hidden, the real page stands still between two screens, because it waits for `requestAnimationFrame`. Replace that with a `setTimeout` in the tab, or chats never open there.
- `requestAnimationFrame`, scroll events and `innerHeight` keep running while the page rolls, but the page's own speed can't be read well from them. `win.steps` averages the last 80 ms.
- When the keyboard goes away and comes back, `getBoundingClientRect` counts from the visible part, but fixed things still hang on the page. The difference is where a fixed thing with `top: 0` is measured (`#tall`).
- A text field with letters under 16px makes Safari zoom in.
- The keyboard makes `visualViewport` smaller, and for a moment `innerHeight` too, and Safari may push the whole page up (seen in the simulator: `tests/ios/film.py` writes down every step).
- The phone's volume buttons can't be read by a website: `volume` stays fixed on the iPhone and no `volumechange` comes when they are pressed (code of WebKit and its bug 163698, 27 December 2026). So "volume up unmutes", like in Instagram's app, isn't possible. Instead the speaker's last choice is kept in `nx-sound`. Sound is only allowed after a touch: until the first tap (`reel.free`) videos are silent and the sign says so (`silent`, `speaker`). If that first tap is on the speaker itself, it must not switch the sound off again (`flipSound`).
- In Low Power Mode videos only start after a tap. The first tap anywhere unlocks them.
- A stopped video in a post is only visible with the class `held` or `still`, otherwise its cover shows. Until 0.7.12 opening the comments stopped it and showed the cover, which looked like a restart; its position was never lost, neither in Chrome nor in Safari in the simulator (27 December 2026). On the real page, comments of a feed post only change the address to `/p/…/comments/` and back: no reload, no new feed data.
- Whatever lies on top without being able to scroll passes a swipe on to the page underneath, which then moves up to its end (91 points), and at its end Safari makes the bar large. Until 0.7.16 the comments' dark layer stayed for up to 0.4 seconds after they had left the screen, unseen (seen in a recording, 27 December 2026). Now a layer that leaves takes no touches (`shutDown`), and what can't scroll stops the swipe (`stuck`). A tap in that moment is kept and done as soon as they are gone (`late`).
- Something that changes with every step of a finger belongs on the element itself, not as a CSS variable on `html`: from there it is passed on to every element of the old page. Likewise nothing should be measured at every step.
- What closes a window has to wake the video itself (`reel.soon` in `closeSheet`). Closing the comments changes the address and with it everything is looked at again; the list of likes changes no address, so the video in the post stayed paused until the next scroll.
- After a CSS `rotate` a `transform: translate` moves in a circle. Turn only the inner picture.

**Instagram's page**
- Posts can arrive before the address changes. The chosen feed is therefore remembered when it is tapped.
- It asks only once for each feed, tab and comment order. Whatever has been loaded must be kept.
- The first picture of a story opened from a profile has no number in its address.
- Its emoji row only opens for a message that is on screen in the hidden list. That's why hearts on older messages failed until 0.6.2.
- Every row in the list of chats carries the chat's number too (`threadKeyForSelection`). Finding it by its title failed for some groups and reloaded the whole page.
- Its message list is upside down and only keeps the 3 to 8 messages that are on screen. In groups there are more parts per message (name, picture, "replied to"), so counting neighbours went wrong there.
- The page of a chat is itself `position: fixed`. Moving the page around it doesn't move the text field.
- Its windows (like "Unsend message?") lie in the normal page below everything else. On the real page the button was at 1197 of 754 points. They need `position: fixed` to be seen.
- Its small menus close with a tap beside them. An extra Escape also closes the story behind them.
- It reports a story as watched only once a picture has stayed for about 0.8 seconds, and reports at most about once a second (seen on the real page). Whoever taps fast and closes at once was never counted. So after closing, the old viewer stays open unseen until the last picture is reported (at most 2.6 s, a tap ends it), and the script keeps its own list of watched stories for two days.
- After a jump in the hidden feed it needs 0.4 to 0.8 seconds, sometimes more than 1.3, to build the posts there (measured on the real page, 27 December 2026). Until 0.7.3 the search moved on after 0.07 seconds and ran past 4 of 12 posts: "That didn't go through". Now it waits, and the posts it sees tell how far to go (`engine.reveal`, `engine.ready`). A post and its buttons always came together there, and a like changes the label within 10 ms.
- The follow button only changes once the server has answered: about 0.8 s after "Unfollow" or "Follow" (seen on the real page). Reading it once right after the menu closed was too early.
- After a repost there are two buttons with the repost sign: the real one in the row, and a bubble on the picture.
- The comments of a reel in a chat are two dialogs in one another, outside the hidden page, without a close button. Escape, a tap on the hidden page and a tap on the window's dark area sent to its element all do nothing (each tried on its own on the real page, 27 December 2026; 0.7.6 relied on Escape because an earlier tap had closed the window with a delay). What works is the page's own `onClose`, found through React (`closers`), in 0.2 to 0.9 seconds. Try each way on a fresh page before trusting it.
- If the player is closed while its comments are still open, the window stays for good: nothing closes it any more, and windows opened later can't be closed either until the page is loaded again. So the comments are closed first. A window that doesn't go is taken away (`data-nx-dead`) and never tried again.
- Instagram's windows are as tall as the screen and lie in the flow of `body`. A leftover one made our page a screen longer, and it could be scrolled into nothing. So they are all `position: fixed`.
- In the player of a reel from a chat the like count is plain text, there is no list of likes. The next bare number that is a button belongs to the reposts, and pressing it reposts the reel at once.
- Taps on the new interface must not reach the old page, or it closes its windows.

- It cuts long comments off after about 120 letters, with "... more" behind them (seen on the real page, 27 December 2026). Until 0.7.14 comments were found by their full text, so "Show replies", Reply and Like failed on every long one. The number is in the framework's notes on each button (`commentFragment.pk`, `parentCommentQueryRef.pk`).

- Its links load their data on pointerdown and only the code on hover (seen on the real page, 27 December 2026). When the page is then opened it asks again, so what was loaded early is shown at once and refreshed after about half a second.
- Opening notifications sends no separate "seen" request, so loading them early might already mark them as seen. That's why they are left out. Search would load 670 KB of suggested posts, so it is left out too.
- When the messages open, it loads the first chats itself.
- Notifications come in parts (`next_max_id`, `is_last_page`). Only the first part has headings (`partition`), and those count only `old_stories`, not `new_stories`. The next part is loaded when the end of the list gets on screen, and suggested people lie below it, so jumping to the end of the page skips it.
- `inline_follow` in a notification only holds number and name. Whether somebody is followed is in `users[].friendship_status`. The picture of a post is `media[].image.url`.
- In a notification only the picture (or the name) is a button, the row itself is not (`data-pressable-container`). "Following" there unfollows without asking.
- The website gets fewer kinds of notifications than Instagram's app (compared side by side). Our app shows everything the website receives. Poll results and "accepted your follow request" were never seen in the website's data.

- Recent searches (seen on the real page, 27 December 2026): "Clear all" opens a window "Clear search history?", a tap beside it closes it without deleting. The answers are `xig_clear_search_history` and, for a single ✕, `xdt_fbsearch_hide_search_entities`, each with `success`. The buttons only exist while Instagram's field is empty.
- The recent searches only load once its search field has been tapped. That field comes about 0.24 s after the address changes. Before that the only `input`s on the page are three hidden ones for choosing photos (seen on the real page, 27 December 2026). Until 0.7.9 the app took the first `input` after 0.1 s, so it tapped one of those and the list never loaded. `engine.type` now looks only for text and search fields and repeats the tap until the address is `/explore/search/`.
- It asks for each search word only once. Searched again, no request goes out and no data comes in; then the results are read from the hidden page (`engine.hits`).

- **Unread chats** (read in the real page's code and data, 27 December 2026). Its rule: `marked_as_unread`, or `last_activity_timestamp_ms` later than my own entry in `slide_read_receipts`. The last message doesn't matter. A like on my message moves that time but is no message: it comes as a log (`SlideMessageAdminText` with `is_reaction_action_log`, wording in `igd_snippet`), in `reactions` of the liked message (`reaction_timestamp_ms`, `log_message_id`), and live as `SlideUQPPCreateReaction` with `reacted_to_message_sender_fbid`. Likes on other people's messages, also on their own, change nothing in my list. Until 0.7.22 the app dropped the log and looked only at the last message, so the button bar showed a 1 and the list nothing.
- The list of chats comes twice (seen on the real page, 28 December 2026): first with 5 messages per chat, right after with up to 20. In the first copy the contents are only named (`content: {__typename}`), so a like's log has no `is_reaction_action_log`, only `content_type: REACTION_LOG_XMAT` and its wording in `igd_snippet`. The second has the flag but no wording.
- Instagram's number on the Messages button counts chats, not messages (its page and app alike). Since 0.7.32 ours counts messages (`fresh`): everything from others after my last read time and my own last message. Notes don't count, a like alone counts as one. Chats Instagram counts but we don't know yet count as one each.
- On the phone page the button bar, and with it the number of unread chats, is missing in the messages. Until 0.7.29 the last number therefore stayed there. `reckon` counts on from it with the chats' own unread marks until the bar is back.
- Reading a chat comes back live as `SlideUQPPMarkRead` (`read_timestamp_ms`), not as a read receipt, plus the answer `xig_direct_item_seen_mutation_with_slide_messaging_response`, which doesn't name the chat.

**Our own code**
- "Nothing there" may only be said when Instagram's answer says so, never because of a timer. Until 0.7.36 an empty list of chats after 7 seconds became "No messages yet" (seen in the simulator on a slow Mac, 29 December 2026). `db.gotInbox` is now set by the data (`threads_by_folder`), the timer only sets `db.slowInbox`.
- **Home without posts** (0.7.31). Only a page loaded at `/` brings posts along. One loaded in a chat (Safari had thrown the tab away, or a reel had to open by its address and you went back) gets them once Home opens. If that failed, nothing asked again: `ahead` only loads more once a first part is there, and the net that shows the old page looked just once, 14 seconds after loading, wherever you were then. Now it looks all the time, counts only the time spent on Home, and loads the page anew after 7 seconds if it wasn't loaded at `/` (`born`), so this can't go round in circles. Offline it waits.
- A step of our own (`steps`) stays at its address. If the address has changed, going back was a real step and the old page must hear of it (`steps.at`). Otherwise a step left over from before swallowed it, and the old page stayed in the chat while ours showed the list.
- The list of chats sends the newest messages of every chat too, but for anything except text only the kind (`content: {__typename}`), nothing of what is in it. The whole content only comes with the chat itself (seen on the real page, 27 December 2026).
- The same message arrives several times, and a later copy can be emptier than the first. Until 0.7.17 the last copy always won, so whole messages became "No longer available" (seen on the phone, 27 December 2026). Now an empty copy never replaces known content (`hollow`), and "No longer available" only shows when Instagram explicitly sends `xma: null`.
- Never show something as done just because Instagram's window has closed: it also closes when nothing happened. Until 0.7.6 the list of recent searches was emptied that way. Wait for Instagram's answer.
- Two functions or CSS classes with the same name broke things twice (all likes; the refresh icon). Check for clashes after adding something.
- What closes or changes on `pointerup` is gone before the click of the same tap arrives, and that click then hits whatever lies underneath. `swallow` drops it (0.7.9). A mouse click in a test doesn't show this, only `touchscreen.tap` does: a mouse click needs the same target for press and release.
- **Fast taps in chats** (0.7.20). The old page is slower than the finger: a chat needs about 0.6 s until its messages are there (address at once, then empty), and after going back it still holds the old chat for about 0.7 s (seen on the real page, 27 December 2026). So everything that presses something in a chat first waits for `engine.chatThere`, and `engine.thread` waits for the row instead of loading the page. "Not there yet" is never a reason to load the page or show the old one.
- Everything that presses buttons in the old chat goes through `engine.alone`, one job after the other. Whoever wants Instagram's windows unseen counts `hushed` up and down; a plain on/off was switched off by the job before.
- Steps back go through `goBack`: a second tap before the first has worked is no second step, a step of our own that is still being taken out (`steps.skip`) goes first, and a heart that is on its way gets up to 1.2 s.
- `shift` and `tapped` in `initReact`: a second tap at the same spot within 0.4 s after the screen has changed doesn't count, nor does a tap on a chat or on a reel from it within 0.25 s after it appeared. The back button always works.
- Never close "the sheet" after a wait, only the one that was opened (`wanted` in `lend`): by then it can be another one.
- Test old messages and scrolled positions too, not only the newest ones.

## Open points

- Swiping back (0.7.33, 0.7.35) was tested with `tests/side.py` in Chrome and `tests/ios/side.py` in Safari in the simulator: started 1, 8, 16, 24, 40, 100 and 200 points from the edge it goes back exactly one step, so it doesn't add to Safari's own swipe. Once in five runs a swipe from 8 points did nothing (0.7.35); 15 more near the edge in the next run, 5 of them from 8 points, all worked, so the cause is unknown. The gesture itself was not tried on the real page or an iPhone.
- Buttons on the real page (29 December 2026, phone size, test profile, as copies of the app's steps, not the whole app): like, save, comments, sharing, post menu, search, profile, unfollow, notifications, highlight open and closed, chat, reel from a chat, heart, sending and unsending all worked and were undone. Back to Home from the list, a chat and a reel had posts at once and loaded more, also after loading anew in a chat. One like, the first press after loading, had no effect; four seconds after another load it took 34 ms. The app would take it back and say so. Not checked there: repost, pinning, feed switch, new post, stories with video, the kept sound choice.
- Late taps (0.7.36, `tests/lost.py`): with a slow old page a chat could be tapped while the address was already Home's. `engine.thread` then didn't find it and loaded its page anew, out of Home. Everything that ends in `loadPage` after waiting now first checks that you are still where you tapped and tapped nothing else since.
- Links in chats (0.7.36): the pictures next to the messages link to `/name` without a slash at the end, the head of the chat to `/name/`. `engine.link` takes both. Both open without loading the page anew on the real page, and so does going back (29 December 2026, the steps copied, not the whole app). Where the chat has no link to that person, for example somebody in a group who hasn't written, the page is still loaded anew.
- Place in a chat (0.7.38, `tests/lost.py`, `tests/ios/place.py`): when a page is loaded out of a chat, `pagehide` notes the first message on the screen (`nx-place` in `sessionStorage`, only its number, never its text). Loaded again by going back, the chat gets older messages until that one is there and jumps to it: about 1.5 s for 60 messages on the made-up Instagram. Not after a reload, not when the chat is opened in another way, not after half an hour, and it stops as soon as you touch the screen. In Safari in the simulator (29 December 2026) the chat was loaded again each time and came back to the same point in 4 of 4 rounds. In a fifth, the first tap after starting didn't open the chat within 15 s; that didn't happen again in the next run (0 s, three times), so the cause is unknown. Not tried on the real page.
- A lost press (0.7.36): once on the real page the first like right after loading did nothing. It didn't happen again, so the cause is unknown. `engine.toggle` presses a second time if the sign is still the old one after 1.2 s; normally it changes within 45 ms. Only tested on the made-up Instagram.
- Home without posts (0.7.31): both causes were found and fixed on the made-up Instagram in Chrome, with the failure and Safari's kept page imitated (`tests/home.py`). In Safari in the simulator (`tests/ios/home.py`) 0.7.31 had posts after 8 seconds where the script in 0.7.30 fell back to the old page. There Safari loaded the chat anew after a reel's own page instead of bringing it back from its memory, so the leftover step was only seen in the imitation in Chrome. That this is what happened on the phone is likely, not proven. The real page was not reachable; what it shows when that request fails is unknown.
- Kept sound (0.7.26): checked in Safari in the simulator (0.7.37, 29 December 2026) for the feed, full screen, the very first tap and a story video after opening the app anew. If Safari refuses the sound, the story goes on silently.
- Three checks in Safari in the simulator with 0.7.37 (29 December 2026), all fine: the sound above, Home after a failed first request and after a reel's own page (`ios/home.py`), and the address bar (`ios/small.py`; its films of quick swipes with 0.7.35: no strip and no jump). On a very slow Mac the feed was blank for up to about half a second when it came to rest, otherwise under 0.1 s.
- Quick taps in chats (0.7.20) were tested with `tests/fast.py` on the made-up Instagram in Chrome, and as a copy of the steps on the real page (27 December 2026), not with the whole app there. Seen there: a second click on a row 60 ms later adds no second step to the history; going back out of a reel, also 0.1 s after tapping it, takes its player away by itself; a heart is through as soon as the emoji row has closed (about 10 ms), leaving the chat right then doesn't lose it; a reel's player first shows only its closing button (0.3 s), the reel comes at 0.8 s. `tests/ios/fast.py` does the same in Safari in the simulator (0.7.28): steps back in quick succession, photos and reels were fine there. Only Safari zooms in when a chat is tapped twice, and only now and then, so the script does that twelve times over. Safari mostly doesn't tell the page about that second tap, so no `preventDefault` can stop it. It zooms until the thing under the finger is as wide as the screen (at most 1.6 times), so `#cover`, an invisible strip that is that wide already, lies there for 0.45 s after the screen has changed. With it, 14 of 14 double taps on a chat didn't zoom (0.7.28); back and Messages still could, because these buttons are narrow and the screen changes a moment later. There it lies from the tap on (0.7.29). In the simulator none of the 24 double taps on Messages, a chat and back zoomed then. Now and then (twice in all runs, once with 0.7.29) Safari reports the finger but no click at all for a double tap, so nothing happens; the next tap works. Not worked around: making the click ourselves could go back twice if Safari's comes late.
- Random tapping (`fast.py wild`) still sometimes ends with "The emoji row didn't open" on a slow page, when a chat is left and opened again while hearts are waiting. The heart is then taken back on screen, so nothing wrong is shown.
- "Followed by ..." (0.7.19): the cause was seen on the real page (27 December 2026). A profile's data has `mutual_followers_count`, `profile_context_facepile_users` with only a picture and a number, and `profile_context_links_with_user_ids` with the names. Until 0.7.18 the app looked for the names in the first list, where there are none. The reading and wording of 0.7.19 were run there as a copy of their steps and gave the same line as Instagram's own, not with the whole app; a profile with several mutual followers was not seen. The page's own line links to `/name/followers/mutualOnly`. On private profiles its links for followers and following have the address `#`.
- The list of mutual followers (0.7.24): seen on the real page (27 December 2026) with one mutual follower. The address is `/name/followers/mutualOnly` without a slash at the end, it opens without loading the page and also when loaded directly, the answer has `users` and `next_max_id`, and there is no search field, so ours has none there either. The app itself was only run on the copy; a list in several parts was not seen.
- Counting messages (0.7.32) and the number while the bar is missing (0.7.30): the facts were checked on the real phone page (28 December 2026, three unread reels in one chat), the whole app only on the made-up Instagram. There the bar said 1 and Instagram's own list "3 new messages"; the bar was missing in the messages; after reading the chat its number was right again within 0.1 s of going back to Home.
- Whether Instagram's number counts muted chats is unknown.
- Likes in the list of chats (0.7.23): on the real page a like came in live and again after loading, and the chat was then opened (27 December 2026). The data had the form the app expects, and a copy of its steps gave the same line order and unread mark as Instagram's own list. The whole app was only run on the made-up Instagram. A like in a group was not seen there live. If the reason for the news is not in the data, the chat is marked as unread but keeps its last message as preview.
- 0.7.18 itself was only run on the copy, not on the real page or an iPhone.
- Closing the comments (0.7.17) was checked in Chrome and in Safari in the simulator on the made-up Instagram, not on the real page: no browser was connected. That the comments follow the finger more smoothly on the real page is expected, not measured.
- Finding comments by number (0.7.15) was checked on the real page as a copy of its steps (15 comments, replies opened, one long comment liked and unliked), not with the whole app. Comments of a reel from a chat were only tested on the copy, by their text.
- The search for posts (0.7.4) was checked on the real page as a copy of its steps, with a real like and save, not with the whole app. The names on shared posts were only tested on the copy of Instagram.
- Loading ahead works in Safari in the simulator, but only with the made-up Instagram. That Instagram's own buttons also react to the early touch in Safari on the iPhone is not tested; if they don't, everything opens as before. Pictures of stories are only loaded early if Instagram sent them along, which could not be checked.
- Nothing can be run on a real iPhone during development. New versions are checked on a copy of Instagram in Chrome, what only Safari can show in the iPhone simulator (`tests/ios`), and important buttons on the real website. Screen recordings from the phone found most of the remaining bugs.
- Notifications in several parts and "Follow back" were only tested on the copy.
- Titles of highlights (seen in a recording and on the real page, 27 December 2026): a highlight's own data takes about a second after the tap, and until then its key (`highlight:` and a number) was shown as its name. Now `highOf` takes the title and the picture from the profile. Number and title of the profile's row and of the highlight's own data were the same on the real page; the whole app was only run on the made-up Instagram.
- A story reply has never been sent for real.
- The sticker button in a real chat is untested.
- Following or removing someone from a list was only tested on the copy.
- After loading, the address bar is large until the first swipe. Chats can't make it small. A second swipe within about a tenth of a second after the first may still make it large again (0.7 seconds is the quickest the simulator can do). Pulling to refresh loads the page, so it starts large too.
- The thin edge beside Safari's small bar is filled now, except after a second swipe that comes while the feed still rolls from the first: then it shows only the background until everything rests. That is preferred to a bar that grows and shrinks.
- When the feed rests after the first swipe, the screen can be partly blank for 1 to 3 frames in the simulator.
- That the app popup is gone was seen in the simulator with a stand-in app, not yet on the real iPhone with the real Instagram app.
- The keyboard and Safari's lower bar are only imitated in the Chrome tests; the simulator has the real ones.

- In the recording of the search bug Instagram's window closed about 0.3 s after it opened, while the keyboard was going away. Why is unknown (touches aren't visible there). 0.7.7 no longer needs that window to be tapped, but this wasn't tried on an iPhone. Recent hashtags aren't listed in our app; "Clear all" deletes them too.


## Testing

The folder `tests` in the repo has the made-up Instagram and all test scripts, with a list of what each one does.
