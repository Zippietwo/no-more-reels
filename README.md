# No More Reels

A userscript that gives instagram.com on the iPhone its own app-like interface, without Reels, ads or suggested posts.

![Home, messages, chat and notifications (made-up people)](preview.png)

## Install

1. Install the free [Userscripts](https://apps.apple.com/app/userscripts/id1463298887) extension and turn it on in Safari for `instagram.com`.
2. Put `no-more-reels.user.js` into the Userscripts folder in the Files app.
3. Open instagram.com in Safari and sign in as usual.

To update, replace the file and reload the page. Keep only one copy in the folder: up to 0.7.21 the file was called `insta-new-ui.user.js`, and with both there, the old one may be the one that runs.

## How it works

The real website keeps running, hidden behind the new interface.

- **Data:** the script reads what the page loads for itself. The only thing it loads by itself is a sharper picture for a shared post when the one in the message is tiny.
- **Actions:** a tap in the new interface presses the matching button on the hidden page. Nothing is liked, sent or opened without a tap.
- **Loading ahead:** the next posts come first. Once they are there and you stop scrolling, it gets the first stories, your messages and your profile ready. For the last two it touches the hidden button without letting go, which makes the website load them itself. No chat is opened, so nothing is marked as read.
- **Typing:** in chats and comments you type into Instagram's own text field, which stays visible at the bottom. Its windows for sending a post, stickers and unsending are shown as they are.

## Screens

New: home, stories, highlights, posts, profiles, followers and following, comments with replies, search, notifications, messages.

- **Going back:** swipe to the right from anywhere on the screen, not only from the edge. The page follows your finger; let go once the arrow is blue, or just swipe quickly. In a post with several pictures the swipe first goes to the picture before, unless you start at the left edge. On Home only Safari's own swipe from the edge goes back.
- **Start:** opens on the tab you used last: Home, Search, Messages or your profile.
- **Home:** tap the title to switch between For you, Following and Favorites. `+` creates a post or story.
- **Posts:** like, comment, repost, send, save, see who liked it, see who is tagged, tap hashtags and mentions. On a post by several accounts each name opens its own profile. `⋯` opens Instagram's own menu.
- **Videos:** tap one to see it in full screen, tap again to pause. Tap twice for a heart, drag the line at the bottom to jump, and close it by dragging down, swiping back or with x. Sound: tap the speaker once and it stays on, also the next time you open the app, from your first tap on. iPhone's volume buttons can't unmute, Safari doesn't tell websites about them. It pauses while you read or write comments and then goes on where it stopped.
- **Stories:** reply, like or send from the line at the bottom. A highlight shows its title at the top. Tap right for the next picture; after the last one of a highlight you are back on the profile. Links, mentions and shared posts in a story can be tapped, and so can the name.
- **Profiles:** posts, reposts, tagged and saved posts, all links, the story behind the picture, who you follow that also follows them ("Followed by ...", tap "more" for the whole list), and Instagram's menus for following, muting or blocking.
- **Notifications:** everything the website receives, older ones load while you scroll. It seems to get fewer kinds than Instagram's app, for example no poll results.
- **Lists:** search, follow, unfollow and remove people.
- **Search:** ✕ removes one recent search, "Clear all" removes them all. They leave the list only once Instagram has deleted them. The last known list is kept on the phone, so it shows at once.
- **Comments:** sort them, like them, reply, show replies, however long the comment is. Drag them down to close them; you can scroll on right away.
- **Messages:** the list shows new messages and likes on your messages as unread. Every new message counts, so four reels in one chat are a 4, there and on the button. Hold a message to react, reply, copy, pin or unsend it, or tap it twice for a heart (also on photos, reels and posts). A shared reel opens on its own, without the endless Reels player around it; Instagram doesn't say there who liked it. Search finds your chats and everyone else. `⋯` has message requests and group chats. You can tap quickly: a double tap doesn't open what appears underneath, and you can go back before a chat or reel has loaded. Open somebody's profile from a chat and go back, and you are where you were.

Still the old page: the steps after choosing a photo for a post or story, settings, archive, hashtag pages, message requests, new group chats, and photos you can only view once. "New view" at the bottom left brings you back.

`⋯` on the home screen switches back to the old page. `instagram.com/#classic` turns the script off, `instagram.com/#new` turns it back on.

## Working on it

`project-notes.md` explains the design, the history and everything learned so far. `tests` has a made-up Instagram and the scripts that try every button on it.

## Good to know

Instagram changes its website often, and a change can break parts of this. If the feed doesn't load, the script shows the old page instead.

Safari's address bar is large after loading. The first swipe down makes it small, and it stays that way until the page loads again or you tap the bar. If you swipe again while the feed is still rolling from that first swipe, a dark strip can show beside the bar until everything rests.

If the Instagram app is installed, Safari shows an "Open in the Instagram app" popup above the page. Instagram leaves addresses ending in `#weblink` out of that, so the script keeps this ending on every address. A page opened without it can show the popup for a moment. To avoid even that, save `https://www.instagram.com/#weblink` as your bookmark. Pull down at the top to refresh.

Not affiliated with Instagram or Meta.
