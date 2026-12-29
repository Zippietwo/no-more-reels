// ==UserScript==
// @name         No More Reels
// @description  A new interface on top of Instagram's website. The old page runs hidden underneath as the engine.
// @version      0.7.38
// @match        https://www.instagram.com/*
// @run-at       document-start
// @inject-into  auto
// @noframes
// @grant        none
// ==/UserScript==

/*
  How it works
  1. DATA    reads what the old page receives anyway (posts, stories, profiles, comments). No requests of its own.
  2. ENGINE  keeps the old page hidden, scrolls it and presses its real links and buttons when you tap something.
  3. UI      draws everything new. The address bar decides which screen is shown, so "back" keeps working.
  4. TYPING  in chats and comments the old page's own text field stays visible, so writing and sending is 100% Instagram's.
  Pages that have no new screen (creating posts, settings, message requests) show the old page.
*/

(function () {
  'use strict';

  function app(VERSION) {
    if (window.__nx) return;
    window.__nx = true;
    document.documentElement.dataset.nx = 'on';
    try {
      if (location.hash === '#new') { localStorage.removeItem('nx-off'); history.replaceState(history.state, '', location.pathname + location.search); }
      if (location.hash === '#classic') localStorage.setItem('nx-off', '1');
      if (localStorage.getItem('nx-off')) return;
    } catch (e) { /* no storage */ }

    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const FEED = 'xdt_api__v1__feed__timeline__connection';
    const TRAY = 'xdt_api__v1__feed__reels_tray';
    const REELS = 'xdt_api__v1__feed__reels_media__connection';
    const GRID = 'xdt_api__v1__feed__user_timeline_graphql_connection';
    const MARK = /feed__timeline__connection|threads_by_folder|feed__reels_tray|feed__reels_media|user_timeline_graphql|comments_connection|"follower_count"|shortcode__web_info|topsearch_connection|recent_searches|clear_search_history|hide_search_entities|xdt_activity_inbox|slide_messages|SlideMessage|direct_item_seen|slide_delta|SlideUQPP|clips__|xma_media|likers_connection|friendship_statuses|saved_media|repost_grid_items|usertags__user_id|inbox_tray_items|create_media_note|delete_repost|share_sheet_rank|child_comments_connection|"highlights"|mutual_followers_count|profile_context_|edge_mutual_followed_by/;

    // ==================================================================
    // 0. ADDRESS: no "Open in the Instagram app" popup
    // ==================================================================
    // Safari shows it for every address that Instagram's app claims for itself. The app's own list (/.well-known/apple-app-site-association)
    // leaves out addresses that end in #weblink, so every address gets that ending. Safari looks again whenever the address is set, even to
    // the same one. For a page that was loaded without the ending the popup comes a moment after loading, so there it is set a few more times.
    const STAY = '#weblink', setAddress = History.prototype.replaceState;
    const stay = {
      tagged(u) {
        const a = new URL(u === undefined || u === null ? location.href : u, location.href);
        return a.origin === location.origin && !a.hash ? a.pathname + a.search + STAY : u;
      },
      set() { if (!location.hash || location.hash === STAY) setAddress.call(history, history.state, '', location.pathname + location.search + STAY); },
      hold() { for (const t of [0, 100, 200, 350, 600, 1000, 2000, 4000]) setTimeout(() => stay.set(), t); }
    };
    for (const n of ['pushState', 'replaceState']) {
      const real = History.prototype[n];
      History.prototype[n] = function (state, title, u) { return real.call(this, state, title, stay.tagged(u)); };
    }
    stay.set(); stay.hold();
    addEventListener('pageshow', e => { if (e.persisted) stay.hold(); });
    setInterval(() => { if (!location.hash) stay.hold(); }, 700);
    // For pages that have to be loaded freshly
    const loadPage = to => {
      const a = new URL(to, location.href);
      if (a.pathname === location.pathname && a.search === location.search) location.reload(); else location.href = a.pathname + a.search + STAY;
    };

    // The tab that was open last (home, search, chat, me). Opened anew at the plain address, the app goes back to it, see first.go().
    // Not after a reload, on the way back, or from a page of Instagram itself: there "/" really means Home.
    const first = {
      had: '', want: '',
      read() {
        try { this.had = localStorage.getItem('nx-tab') || ''; } catch (e) { return; }
        const anew = !(performance.navigation && performance.navigation.type) && !document.referrer.startsWith(location.origin);
        if (anew && location.pathname === '/' && !/[?&]variant=/.test(location.search) && /^(search|chat|me)$/.test(this.had)) this.want = this.had;
      },
      keep(tab) { if (!tab || this.want || tab === this.had) return; this.had = tab; try { localStorage.setItem('nx-tab', tab); } catch (e) { /* no storage */ } }
    };
    first.read();

    // ==================================================================
    // 1. DATA
    // ==================================================================
    const db = {
      feed: [], media: new Map(), tray: [], reels: new Map(), users: new Map(), grids: new Map(), comments: new Map(),
      search: null, recent: [], notes: null, moreNotes: false, asks: 0, threads: new Map(), wiped: null, sought: '', lists: new Map(), high: new Map(), rel: new Map(), know: new Map(), likers: null, found: null, bubbles: [], reposted: { at: 0 },
      caughtUp: false, ended: false, batches: 0, chats: 0
    };
    const listeners = new Set();
    let pending = false;
    const changed = () => {
      if (pending) return;
      pending = true;
      setTimeout(() => { pending = false; listeners.forEach(f => { try { f(); } catch (e) { console.warn('[new ui]', e); } }); }, 30);
    };

    const pics = m => ((m && m.image_versions2 && m.image_versions2.candidates) || []).filter(c => c && c.url);
    function slide(m) {
      const c = pics(m);
      const v = (m.video_versions || []).filter(x => x && x.url);
      return {
        src: c[0] ? c[0].url : '',
        set: c.length > 1 && c.every(x => x.width) ? c.map(x => x.url + ' ' + x.width + 'w').join(', ') : '',
        video: v[0] ? v[0].url : '',
        w: m.original_width || (c[0] && c[0].width) || 4, h: m.original_height || (c[0] && c[0].height) || 5,
        alt: m.accessibility_caption || '',
        tags: ((m.usertags && m.usertags.in) || []).filter(t => t.user && t.position).map(t => ({ name: t.user.username, x: t.position[0], y: t.position[1] }))
      };
    }
    const flat = x => (x || '').replace(/\s+/g, ' ').trim();
    const plain = x => (x || '').replace(/\uFE0F/g, '').trim();         // an emoji without the invisible extra character
    const onlyEmoji = t => t.length < 16 && /^(\p{Extended_Pictographic}|\p{Emoji_Component}|\s)+$/u.test(t) && !/^[\d\s#*]+$/.test(t);
    const ONE = /^\p{Extended_Pictographic}(\p{Emoji_Modifier}|\u200D\p{Extended_Pictographic})*$/u;
    const whoIn = (o, d = 0) => !o || typeof o !== 'object' || d > 3 ? null : o.username ? o : Object.values(o).reduce((hit, x) => hit || whoIn(x, d + 1), null);
    const person = u => u && { name: u.username || '', full: u.full_name || '', pic: u.profile_pic_url || '', ok: !!u.is_verified, pk: String(u.pk || u.id || '') };

    function addMedia(m) {
      if (!m || !m.code || !m.user || !(pics(m).length || (m.video_versions || []).length)) return null;
      const before = db.media.get(m.code);
      const x = {
        code: m.code, pk: String(m.pk || ''), user: person(m.user),
        with: (m.coauthor_producers || []).map(person).filter(Boolean),
        slides: (m.carousel_media && m.carousel_media.length ? m.carousel_media : [m]).map(slide),
        text: (m.caption && m.caption.text) || '', at: m.taken_at || 0,
        likes: m.like_and_view_counts_disabled ? null : m.like_count, comments: m.comment_count,
        liked: !!m.has_liked, saved: !!m.has_viewer_saved,
        place: (m.location && m.location.name) || '', spot: String((m.location && m.location.pk) || ''), reposts: m.media_repost_count || 0, pinned: (m.timeline_pinned_user_ids || []).length > 0, clip: m.product_type === 'clips'
      };
      if (before) { x.reposted = before.reposted; if (!m.taken_at) return before; x.liked = before.liked; x.saved = before.saved; x.likes = before.likes; if (!x.user.pic) x.user = before.user; }
      db.media.set(x.code, x);
      return x;
    }

    const unwanted = n => !n.media && !!(n.ad || n.ad4ad_in_webfeed || n.explore_story || n.suggested_users || n.stories_netego || n.bloks_netego);

    function onFeed(list) {
      if (isHome() && soonKind() !== feedKind) swapFeed(soonKind());
      const had = list.edges.length, was = db.caughtUp;
      if (list.edges.some(e => e.node && e.node.end_of_feed_demarcator)) db.caughtUp = true;
      list.edges = list.edges.filter(e => !(e.node && unwanted(e.node)));      // the old page never builds them either
      let added = 0;
      for (const e of list.edges) {
        const m = e.node && addMedia(e.node.media);
        if (m && !db.feed.includes(m.code)) { db.feed.push(m.code); added++; }
      }
      if ((had && !added && was && !db.replay) || (list.page_info && list.page_info.has_next_page === false)) db.ended = true;
      db.batches++;
    }

    // Things in a story you can tap: links, people, posts, places, tags
    function spotsOf(i) {
      const at = (q, x) => ({ x: q.x, y: q.y, w: q.width, h: q.height, ...x }), out = [];
      for (const q of i.story_link_stickers || []) { const u = q.story_link && (q.story_link.url || q.story_link.display_url), a = u && real(u); if (a) out.push(at(q, { link: a.href, say: 'Open link' })); }
      for (const q of i.story_feed_media || []) if (q.media_code) out.push(at(q, { open: q.media_code, say: 'See post' }));
      for (const q of i.story_bloks_stickers || []) { const n = q.bloks_sticker && q.bloks_sticker.sticker_data && q.bloks_sticker.sticker_data.ig_mention; if (n && n.username) out.push(at(q, { user: n.username, say: '@' + n.username })); }
      for (const q of i.reel_mentions || []) if (q.user && q.user.username) out.push(at(q, { user: q.user.username, say: '@' + q.user.username }));
      for (const q of i.story_hashtags || []) if (q.hashtag && q.hashtag.name) out.push(at(q, { tag: q.hashtag.name, say: '#' + q.hashtag.name }));
      return out.filter(q => q.w > 0 && q.h > 0);
    }
    function onReel(r) {
      if (!r || !Array.isArray(r.items) || !r.items.length) return;
      const id = String(r.id || '');
      const key = id.startsWith('highlight:') ? id : r.user && r.user.username;
      if (!key) return;
      db.reels.set(key, {
        key, got: Date.now() / 1000, user: person(r.user), title: r.title || '', items: r.items.map(i => ({ ...slide(i), pk: String(i.pk || ''), at: i.taken_at || 0, spots: spotsOf(i) }))
      });
    }

    function onTray(t) {
      const list = (t.tray || []).filter(r => r && r.user && r.user.username);
      if (!list.length) return;
      const mine = saw.all();
      db.tray = list.map(r => { const last = r.latest_reel_media || 0, known = r.seen || 0, at = Math.max(known, mine[r.user.username] || 0); return { ...person(r.user), last, known, seen: !!at && at >= last, close: !!r.has_besties_media }; });
      list.forEach(onReel);
    }
    // Which stories you have watched: person -> time of the newest picture that was shown. Instagram's own list lags behind: it only hears of
    // a picture that stayed for a moment, and an answer that is already on its way still carries the old state. Kept for two days, per account.
    const saw = {
      key: () => 'nx-saw-' + ((document.cookie.match(/ds_user_id=(\d+)/) || [])[1] || ''),
      all() { try { return parse(localStorage.getItem(this.key())) || {}; } catch (e) { return {}; } },
      set(name, at) {
        const all = this.all(), old = Date.now() / 1000 - 172800;
        if (at <= (all[name] || 0)) return;
        all[name] = at;
        for (const n of Object.keys(all)) if (all[n] < old) delete all[n];
        try { localStorage.setItem(this.key(), JSON.stringify(all)); } catch (e) { /* full or blocked: then only for this visit */ }
        const t = db.tray.find(x => x.name === name);
        if (t && !t.seen && at >= t.last) { t.seen = true; changed(); }
      }
    };
    // The recent searches from last time, only kept on this phone: shown at once, until Instagram has sent the current ones
    const lately = {
      key: () => 'nx-recent-' + ((document.cookie.match(/ds_user_id=(\d+)/) || [])[1] || ''),
      load() { try { const l = parse(localStorage.getItem(this.key())); if (Array.isArray(l) && !db.gotRecent) db.recent = l.filter(u => u && u.name); } catch (e) { /* none kept */ } },
      save() { try { localStorage.setItem(this.key(), JSON.stringify(db.recent)); } catch (e) { /* full or blocked: then they come a moment later */ } }
    };
    // What the old page itself has reported as watched, by the number of the picture, and what it last searched for. Only listens, sends nothing.
    const told = new Set(), send0 = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.send = function (body) {
      try {
        if (typeof body === 'string' && body.includes('SeenMutation')) {
          told.add(String(parse(new URLSearchParams(body).get('variables')).reelMediaId));
        } else if (typeof body === 'string' && body.includes('SearchBox')) {
          db.sought = parse(new URLSearchParams(body).get('variables')).data.query;
        }
      } catch (e) { /* never disturb the page */ }
      return send0.apply(this, arguments);
    };

    // Which grid is on screen: posts, or "tagged", "reposts", "saved" of a profile
    const gridKey = tab => { const p = location.pathname.split('/').filter(Boolean); return !p[0] || FIXED.test(p[0]) ? '' : tab ? p[0] + '/' + tab : p[0]; };
    function onGrid(nodes, more, tab) {
      const first = nodes.find(n => n && n.user && n.user.username), early = !tab && soon.who;
      const mine = early && first && nodes.every(n => !n || !n.user || [n.user, ...(n.coauthor_producers || [])].some(u => u && u.username === early));     // loaded early, so the address belongs to something else
      const name = mine ? early : gridKey(tab) || (!tab && first && first.user.username);
      if (!name) return;
      const box = db.grids.get(name) || { codes: [], more: true };
      for (const n of nodes) { const m = addMedia(n); if (m && !box.codes.includes(m.code)) box.codes.push(m.code); }
      box.more = !!more;
      db.grids.set(name, box);
    }
    const nodesOf = v => v.edges.map(e => e.node), hasMore = v => !(v.page_info && v.page_info.has_next_page === false);

    const relOf = q => ({ on: !!q.following, asked: !!q.outgoing_request, me: !!q.followed_by });
    // Everybody in an answer, in order
    function peopleIn(o, out = [], d = 0) {
      if (!o || typeof o !== 'object' || d > 9) return out;
      if (o.username && o.profile_pic_url) { if (!out.some(x => x.name === o.username)) out.push(person(o)); return out; }
      for (const v of Object.values(o)) peopleIn(v, out, d + 1);
      return out;
    }
    const findText = (o, d = 0) => !o || typeof o !== 'object' || d > 4 ? '' : typeof o.text === 'string' && o.text ? o.text : Object.values(o).reduce((a, x) => a || findText(x, d + 1), '');

    function onComments(x) {
      const code = codeNow();
      if (!code) return;
      const box = db.comments.get(code) || { list: [], ids: new Set() };
      for (const e of x.comments_connection.edges) {
        const n = e.node;
        if (!n || !n.user || box.ids.has(n.pk)) continue;
        box.ids.add(n.pk);
        box.list = box.list.filter(c => !(c.draft && c.text === n.text));
        box.list.push(remark(n));
      }
      box.more = !!(x.comments_connection.page_info && x.comments_connection.page_info.has_next_page);
      db.comments.set(code, box);
    }

    const codeNow = () => engine.clip ? engine.clip.code : (location.pathname.match(/\/(?:p|reels?)\/([\w-]+)/) || [])[1];
    const remark = n => ({ id: n.pk, user: person(n.user), text: n.text || '', at: n.created_at || 0, likes: n.comment_like_count || 0, liked: !!n.has_liked_comment, replies: n.child_comment_count || 0, kids: [] });
    function onReplies(v) {
      const code = codeNow(), box = db.comments.get(code);
      if (!box) return;
      for (const e of v.edges) {
        const n = e.node, up = n && box.list.find(c => c.id === n.parent_comment_id);
        if (up && n.user && !up.kids.some(k => k.id === n.pk)) up.kids.push(remark(n));
      }
    }

    function onSearch(v) {
      db.search = {
        users: (v.users || []).map(e => e.user && { ...person(e.user), info: e.user.search_social_context || '' }).filter(Boolean),
        tags: (v.hashtags || []).map(e => e.hashtag && { name: e.hashtag.name, posts: e.hashtag.media_count }).filter(Boolean)
      };
    }

    // The page gets its notifications in parts. Only the first part comes with headings, the later ones are added to it
    const bucket = at => { const d = (Date.now() / 1000 - at) / 86400; return d < 1 ? 'Today' : d < 1.5 ? 'Yesterday' : d < 6.5 ? 'This week' : d < 31.5 ? 'This month' : 'Earlier'; };
    function onNotes(v) {
      const fresh = v.new_stories || [], old = v.old_stories || [], t = (v.partition && v.partition.time_bucket) || {}, later = !v.partition && !!db.notes;
      const list = later ? db.notes.slice() : [], known = new Set(list.map(n => n.key));
      [...fresh, ...old].forEach((n, i) => {
        const a = n.args || {}, m = (a.media || [])[0], at = a.timestamp || 0, key = (n.pk || a.rich_text || a.text || '') + ':' + at;
        if (known.has(key)) return;
        known.add(key);
        for (const u of a.users || []) if (u && u.friendship_status) db.rel.set(String(u.pk || u.id), relOf(u.friendship_status));
        const f = a.inline_follow && a.inline_follow.user_info, h = (t.indices || []).indexOf(i - fresh.length);   // the headings only count the old ones
        const last = list[list.length - 1];
        list.push({
          key, rich: a.rich_text || a.text || '', at, fresh: i < fresh.length,
          head: later ? (last && bucket(last.at) !== bucket(at) ? bucket(at) : '') : i < fresh.length ? (i ? '' : 'New') : h >= 0 ? (t.headers || [])[h] : '',
          name: a.profile_name || ((a.rich_text || '').match(/^\{([^|}]+)\|/) || [])[1] || '', pic: a.profile_image || a.icon_url || '', round: !!a.profile_image,
          media: m ? { id: String(m.id || '').split('_')[0], src: (m.image && m.image.url) || (typeof m.image === 'string' ? m.image : '') || m.image_url || '' } : null, to: a.destination || '',
          who: f && f.username ? { pk: String(f.pk || f.id || ''), name: f.username } : null
        });
      });
      db.notes = list;
      db.moreNotes = !!v.next_max_id && v.is_last_page === false;
    }
    // The number of a post and the code in its address are the same value, written differently
    const codeOf = id => { let n = BigInt(id || 0), c = ''; const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'; while (n > 0n) { c = A[Number(n % 64n)] + c; n /= 64n; } return c; };

    function onHighlights(v) {
      const list = v.edges.map(e => e.node).filter(n => n && n.id && n.title !== undefined && n.cover_media);
      const name = (list[0] && list[0].user && list[0].user.username) || profileName();
      if (list.length && name) db.high.set(name, list.map(n => ({ id: String(n.id).replace('highlight:', ''), title: n.title, pic: (n.cover_media.cropped_image_version || {}).url || '' })));
    }

    // Who of the people I follow also follows this one. It comes in several shapes, sometimes on its own, and a later copy of the same
    // person may lack it: what is known stays until Instagram says something else.
    const NOBODY = { names: [], count: 0 };
    function onKnow(x) {
      const old = x.edge_mutual_followed_by, face = x.profile_context_facepile_users, links = x.profile_context_links_with_user_ids;
      const said = typeof x.mutual_followers_count === 'number' ? x.mutual_followers_count : old && typeof old.count === 'number' ? old.count : null;
      if (said === null && !Array.isArray(face) && !Array.isArray(links) && !old) return;
      const names = [...new Set([...(face || []), ...(links || []), ...((old && old.edges) || []).map(e => e && e.node)].map(k => k && k.username).filter(n => n && n !== x.username))];
      const was = db.know.get(x.username) || NOBODY, now = names.length ? names : said === 0 ? [] : was.names;
      db.know.set(x.username, { names: now, count: Math.max(said === null ? was.count : said, now.length) });
    }

    function onList(users, more) {
      const key = location.pathname, box = db.lists.get(key) || { list: [], more: true };
      for (const u of users) if (u && u.username && !box.list.some(x => x.name === u.username)) box.list.push(person(u));
      box.more = !!more;
      db.lists.set(key, box);
    }

    // ---- messages ----
    const real = u => { try { const a = new URL(u); return /^l\.(instagram|facebook)\.com$/.test(a.hostname) && a.searchParams.get('u') ? new URL(a.searchParams.get('u')) : a; } catch (e) { return null; } };
    const file = a => a && { src: a.attachment_cdn_url || a.attachment_cdn_fallback_url || '', pre: a.preview_cdn_url || a.preview_cdn_fallback_url || '', w: a.preview_width || 3, h: a.preview_height || 4, clip: !!a.dash_manifest || a.attachment_type === 4 || /video/i.test(a.__typename || '') };
    // A post, reel, story, profile or link somebody sent
    function shared(c) {
      const x = c.xma, img = x.preview_image || x.xmaPreviewImage || {}, a = real(x.target_url || ''), here = a && /(^|\.)instagram\.com$/.test(a.hostname), path = here ? a.pathname : '';
      const code = (path.match(/\/(?:p|reels?|tv)\/(?!audio\/)([\w-]+)/) || [])[1] || '', story = /^\/stories\//.test(path), who = !code && !story && (path.match(/^\/([\w.]+)\/?$/) || path.match(/^\/_u\/([\w.]+)/) || [])[1];
      const reel = img.preview_image_decoration_type === 'REEL' || /\/reels?\//.test(path), head = x.header_title_text || x.xmaHeaderTitle || '';
      return {
        code, story, who: who || '', path, link: a && !here ? a.href : '', reel, head: typeof head === 'string' ? head : '', icon: (x.header_icon || {}).url || '',
        title: x.title_text || x.xmaTitle || '', sub: x.subtitle_text || x.header_subtitle_text || '', more: x.caption_body_text || '', eye: x.eyebrow_text || '',
        pic: img.url || img.fallback_url || '', w: img.width || 4, h: img.height || 5, name: story ? 'Story' : reel ? 'Reel' : code ? 'Post' : who ? 'Profile' : 'Link'
      };
    }
    // What a message is, in the words of the new interface
    function reading(m) {
      const c = m.content || {}, t = c.__typename || '', o = { kind: 'other', text: '', what: 'Message', files: [], share: null };
      const files = (list, clip) => { o.files = (list || []).map(file).filter(x => x && (x.src || x.pre)).map(x => ({ ...x, clip: clip === undefined ? x.clip : clip })); };
      if (t === 'SlideMessageAdminText') { o.kind = c.is_reaction_action_log ? 'hidden' : 'note'; o.text = (c.text_fragments || []).map(x => x.plaintext || '').join(''); if (!o.text) o.kind = 'hidden'; }
      else if (c.xma || /XMAContent$/.test(t) && !/Sticker|Music/.test(t)) { o.text = c.xma_text_body || ''; if (c.xma) { o.kind = 'share'; o.share = shared(c); o.what = o.share.name; } else if (o.text) o.kind = 'text'; else if (c.xma === null) { o.kind = 'gone'; o.what = 'No longer available'; } }
      else if (c.attachments) { files(c.attachments, false); o.kind = 'files'; o.what = o.files.length > 1 ? o.files.length + ' photos' : 'Photo'; }
      else if (c.videos) { files(c.videos, true); o.kind = 'files'; o.what = 'Video'; }
      else if (c.ordered_photo_video_attachments) { files(c.ordered_photo_video_attachments); o.kind = 'files'; o.what = o.files.length + ' photos and videos'; }
      else if (c.audio_attachments) { const a = c.audio_attachments[0] || {}; o.kind = 'voice'; o.what = 'Voice message'; o.sound = a.attachment_cdn_url || ''; o.long = (a.playable_duration_ms || 0) / 1000; }
      else if (c.animated_media) { const a = c.animated_media[0] || {}; o.kind = 'sticker'; o.what = a.is_sticker ? 'Sticker' : 'GIF'; o.files = [{ src: a.attachment_webp_url || a.preview_cdn_url || '', w: a.preview_width || 1, h: a.preview_height || 1 }]; }
      else if (/Raven/.test(t)) { files(c.attachment ? [c.attachment] : [], /Video/.test(t)); const keep = o.files.length && c.view_mode === 2; o.kind = keep ? 'files' : 'once'; o.what = /Video/.test(t) ? 'Video' : 'Photo'; if (!keep) { o.files = []; o.what += ' to view once'; } }
      else if (/Sticker/.test(t)) { o.kind = 'sticker'; o.what = /Music/.test(t) ? 'Song' : 'Sticker'; o.files = [{ src: c.preview_url || '', w: c.preview_width || 1, h: c.preview_height || 1 }]; if (c.audio_track) { o.kind = 'voice'; o.sound = c.audio_track.web_30s_preview_download_url || ''; o.long = 30; o.what = [c.audio_track.title, c.audio_track.display_artist].filter(Boolean).join(' · ') || 'Song'; } }
      else if (c.text_body || m.text_body) { o.kind = 'text'; o.text = c.text_body || m.text_body; }
      if ((o.kind === 'files' || o.kind === 'sticker') && !(o.files[0] && (o.files[0].src || o.files[0].pre))) o.kind = 'other';
      if (o.kind === 'voice' && !o.sound) o.kind = 'other';
      return o;
    }
    const brief = m => m.kind === 'share' ? m.share.name + (m.share.head && m.share.code ? ' by ' + m.share.head : m.share.title ? ': ' + m.share.title : '') : m.text || m.what;
    // Instagram sends the same message several times, sometimes without what is in it. Such a copy says nothing new about the content.
    const hollow = m => m.kind === 'gone' || m.kind === 'other' || (m.kind === 'share' && !m.share.pic && !m.share.path && !m.share.link && !m.share.title);
    // Likes and other reactions to my messages. They are no messages of their own, but in the list of chats they count as the latest news,
    // like in Instagram's own list. They come as a log, with the message they belong to, or live.
    function onLike(t, k) {
      if (!k.at || !k.from || k.from === t.me) return;
      const old = t.likes.find(l => (k.log && l.log === k.log) || (l.from === k.from && l.at === k.at));
      if (old) { for (const q in k) if (k[q]) old[q] = k[q]; } else t.likes.push(k);
    }
    const heart = e => /^\u2764\uFE0F?$/.test(e);
    function likeText(t, k) {
      if (!k.e) return k.text || 'New reaction';
      const u = t.users.length > 1 && t.users.find(x => x.id === k.from), say = heart(k.e) ? 'liked your message' : `reacted ${k.e} to your message`;
      return t.users.length > 1 ? (u ? u.name : 'Someone') + ' ' + say : say[0].toUpperCase() + say.slice(1);
    }
    // The latest news of a chat, for the list: a message or a reaction
    function latest(t) {
      const l = t.list[t.list.length - 1], k = t.likes.reduce((a, b) => !a || b.at > a.at ? b : a, null);
      return k && k.at > l.at ? { at: k.at, mine: false, text: likeText(t, k) } : { at: l.at, mine: l.mine, text: (l.mine && l.kind !== 'note' ? 'You: ' : '') + (l.kind === 'gone' ? 'Message' : brief(l)) };
    }
    const threadOf = id => [...db.threads.values()].find(x => x.fbid === String(id) || x.key === String(id));
    const inThread = id => [...db.threads.values()].map(t => ({ t, m: t.list.find(x => x.id === id) })).find(x => x.m);
    function react2(m, t) { m.love = m.said.map(q => q.e); m.own = (m.said.find(q => q.who === t.me) || {}).e || ''; }
    function onMessage(m, into) {
      const t = into || [...db.threads.values()].find(x => x.fbid && (x.fbid === String(m.thread_fbid) || x.key === String(m.thread_fbid)));
      if (!t) return;
      const id = String(m.message_id || m.id), old = t.list.find(x => x.id === id), body = reading(m), q = m.replied_to_message;
      // The list's first copy lacks the flag and has only the type, the next one has the flag but no wording
      if ((m.content || {}).is_reaction_action_log || /^REACTION_LOG/.test(m.content_type || '')) onLike(t, { log: id, msg: '', at: Number(m.timestamp_ms), from: String(m.sender_fbid), e: '', text: m.igd_snippet || body.text });
      if (body.kind === 'hidden') return;
      if (t.me && String(m.sender_fbid) === t.me) for (const l of m.reactions || []) if (l && l.reaction) onLike(t, { log: String(l.log_message_id || ''), msg: id, at: Number(l.reaction_timestamp_ms) || 0, from: String(l.sender_fbid || ''), e: l.reaction, text: '' });
      const x = { id, at: Number(m.timestamp_ms), from: String(m.sender_fbid), mine: !!t.me && String(m.sender_fbid) === t.me, ...(old && hollow(body) && !hollow(old) ? {} : body), draft: false, quote: old ? old.quote : null };
      if (q && (q.content || q.text_body)) { const b = reading(q); x.quote = old && old.quote && hollow(b) ? old.quote : { text: b.text || b.what, pic: b.share ? b.share.pic : b.files[0] ? b.files[0].pre || b.files[0].src : '', mine: String(q.sender_fbid) === t.me, from: String(q.sender_fbid) }; }
      const said = ([m.reactions, m.msg_reactions].find(l => Array.isArray(l) && l.length) || []).map(l => l && { who: String(l.sender_fbid || ''), e: l.reaction || l.emoji || '' }).filter(l => l && l.e);
      if (old) { Object.assign(old, x); if (Array.isArray(m.reactions) || Array.isArray(m.msg_reactions)) { old.said = said; react2(old, t); } return; }
      x.said = said; react2(x, t);
      const draft = t.list.findIndex(l => l.draft && l.mine === x.mine && flat(l.text) === flat(x.text));
      if (draft >= 0) { if (!said.length) { x.said = t.list[draft].said; react2(x, t); } t.list.splice(draft, 1); }
      t.list.push(x);
      t.list.sort((a, b) => a.at - b.at);
      if (x.at > t.at) t.at = x.at;
    }
    // News that arrive while a chat is open
    function onDelta(d) {
      const k = d.__typename || '', hit = d.message_id && inThread(String(d.message_id)), q = d.reaction, t = d.thread_fbid ? threadOf(d.thread_fbid) : hit && hit.t;
      if (t && q && /CreateReaction/.test(k) && t.me && String(d.reacted_to_message_sender_fbid || (hit && hit.m.from)) === t.me) {
        const at = Number(q.reaction_timestamp_ms) || 0;
        onLike(t, { log: String(q.log_message_id || ''), msg: String(d.message_id), at, from: String(q.sender_fbid), e: q.reaction, text: '' });
        if (String(q.sender_fbid) !== t.me && at > t.at) t.at = at;
      } else if (t && q && /DeleteReaction/.test(k)) {
        const gone = t.likes.filter(l => (q.log_message_id && l.log === String(q.log_message_id)) || (l.msg === String(d.message_id) && l.from === String(q.sender_fbid)));
        t.likes = t.likes.filter(l => !gone.includes(l));
        if (t.list.length && gone.some(l => l.at === t.at)) t.at = latest(t).at;      // it was the latest news: nothing new any more
      }
      if (t && /MarkThreadUnread/.test(k)) t.marked = !!d.marked_as_unread;
      if (t && /MarkRead$/.test(k)) { t.seen = Math.max(t.seen, Number(d.read_timestamp_ms) || 0); t.marked = false; }   // read here or on another device
      if (d.message && d.message.sender_fbid) onMessage(d.message);
      else if (hit && /CreateReaction/.test(k) && d.reaction) { const who = String(d.reaction.sender_fbid); if (who === hit.t.me && hit.m.wait > 1) return; hit.m.said = hit.m.said.filter(q => q.who !== who).concat({ who, e: d.reaction.reaction }); react2(hit.m, hit.t); }
      else if (hit && /DeleteReaction/.test(k)) { const who = String((d.reaction || {}).sender_fbid); if (who === hit.t.me && hit.m.wait > 1) return; hit.m.said = hit.m.said.filter(q => q.who !== who); react2(hit.m, hit.t); }
      else if (hit && /DeleteMessage/.test(k)) hit.t.list.splice(hit.t.list.indexOf(hit.m), 1);
      else if (hit && /EditMessage/.test(k) && d.text_body) hit.m.text = d.text_body;
      else if (/ReadReceipt/.test(k) && d.read_receipt && t) { receipt(t, d.read_receipt); if (String(d.read_receipt.participant_fbid) === t.me) t.marked = false; }
    }
    function receipt(t, q) { const who = String(q.participant_fbid), at = Number(q.watermark_timestamp_ms) || 0; if (who === t.me) t.seen = Math.max(t.seen, at); else t.saw[who] = Math.max(t.saw[who] || 0, at); }
    function onThread(x) {
      const key = String(x.thread_key || x.thread_fbid || x.id);
      db.chats++;
      let t = db.threads.get(key);
      if (!t) db.threads.set(key, t = { key, list: [], likes: [], at: 0, seen: 0, marked: false, saw: {}, users: [], folder: '' });
      t.fbid = String(x.thread_fbid || t.fbid || '');
      if (x.viewer && x.viewer.interop_messaging_user_fbid) t.me = String(x.viewer.interop_messaging_user_fbid);
      if ((x.users || []).length) t.users = x.users.map(u => ({ ...person(u), id: String(u.interop_messaging_user_fbid || '') }));
      t.title = x.thread_title || t.title || t.users.map(u => u.full || u.name).join(', ');
      if (x.system_folder || x.folder) t.folder = x.system_folder || x.folder;
      t.at = Math.max(t.at, Number(x.last_activity_timestamp_ms) || 0);
      for (const q of x.slide_read_receipts || []) receipt(t, q);
      if (typeof x.is_muted === 'boolean') t.mute = x.is_muted;
      if (typeof x.marked_as_unread === 'boolean') t.marked = x.marked_as_unread;
      if (x.slide_messages.edges.length) t.list = t.list.filter(m => !m.draft || m.at > Date.now() - 15000);   // the real data knows better than what was read off the page
      for (const e of x.slide_messages.edges) if (e && e.node && e.node.sender_fbid) onMessage(e.node, t);
      const p = x.slide_messages.page_info;
      if (p && (x.thread_title === undefined || /^\/direct\/t\//.test(location.pathname) || t.more === undefined)) t.more = p.has_next_page !== false && !!(p.end_cursor || p.has_next_page);
    }
    // Instagram's own rule: marked as unread, or something happened after I last read it. The last message alone isn't enough, a like has none.
    const unread = t => { if (!t.list.length) return false; const l = latest(t); return t.marked || (t.at > t.seen && !(l.mine && l.at >= t.at)); };
    // How many messages in it are new. A like, or a chat marked as unread, counts as one. `more`: all we know are new, there may be older ones
    function fresh(t) {
      let n = 0, i = t.list.length - 1;
      for (; i >= 0 && !t.list[i].mine && t.list[i].at > t.seen; i--) if (t.list[i].kind !== 'note') n++;
      return { n: Math.max(1, n), more: n > 1 && i < 0 && !!t.more };
    }
    // The old page has reported the open chat as read
    function onRead(v) { const t = /^\/direct\/t\//.test(location.pathname) && threadOf(location.pathname.split('/')[3]), at = Number(v.watermark_timestamp_ms) || 0; if (t && at && at >= t.at && String(v.participant_eimu_id) === t.me) { t.seen = Math.max(t.seen, at); t.marked = false; } }

    function absorb(o) {
      const stack = [o];
      while (stack.length) {
        const x = stack.pop();
        if (!x || typeof x !== 'object') continue;
        for (const k of Object.keys(x)) {
          const v = x[k];
          if (!v || typeof v !== 'object') continue;
          if (k === FEED && Array.isArray(v.edges)) onFeed(v);
          else if (k === TRAY) onTray(v);
          else if (k === REELS && Array.isArray(v.edges)) v.edges.forEach(e => onReel(e.node));
          else if (k === 'reels_media' && Array.isArray(v)) v.forEach(onReel);
          else if (k === GRID && Array.isArray(v.edges)) onGrid(nodesOf(v), hasMore(v));
          else if (k === 'xdt_api__v1__usertags__user_id__feed_connection' && Array.isArray(v.edges)) onGrid(nodesOf(v), hasMore(v), 'tagged');
          else if (k === 'saved_media' && Array.isArray(v.edges)) onGrid(nodesOf(v), hasMore(v), 'saved');
          else if (k === 'repost_grid_items' && Array.isArray(v)) onGrid(v.map(e => e && e.media), x.repost_more_available, 'reposts');
          else if (k === 'likers_connection' && Array.isArray(v.edges)) { db.likers = nodesOf(v).filter(Boolean).map(n => { if (n.friendship_status) db.rel.set(String(n.pk || n.id), relOf(n.friendship_status)); return person(n); }); }
          else if (k === 'friendship_statuses') { for (const id of Object.keys(v)) db.rel.set(id, relOf(v[id] || {})); }
          else if (k === 'xdt_create_media_note_v2' || k === 'xig_delete_repost') db.reposted = { on: k !== 'xig_delete_repost', at: Date.now() };
          else if (/^get_paginated.*share_sheet_rank/.test(k)) db.found = peopleIn(v);
          else if (k === 'xig_direct_item_seen_mutation_with_slide_messaging_response') onRead(v);
          else if (k === 'inbox_tray_items' && Array.isArray(v)) db.bubbles = v.map(n => ({ user: person(whoIn(n, -3) || {}), text: findText(n) })).filter(n => n.text && n.user.name);
          else if (k === 'xdt_injected_story_units' && v.ad_media_items) delete v.ad_media_items;
          else if (k === 'xdt_api__v1__fbsearch__topsearch_connection') onSearch(v);
          else if (k === 'recent_searches' && Array.isArray(v)) { db.recent = v.map(e => person(whoIn(e))).filter(u => u && u.name); db.gotRecent = true; lately.save(); }
          else if (k === 'xig_clear_search_history' || k === 'xdt_fbsearch_hide_search_entities') db.wiped = !!v.success;
          else if (k === 'xdt_activity_inbox') onNotes(v);
          else if (k === 'xdt_api__v1__friendships__pending') db.asks = (v.users || []).length;
          else {
            if (k === 'comments_connection' && Array.isArray(v.edges)) onComments(x);
            if (k === 'child_comments_connection' && Array.isArray(v.edges)) onReplies(v);
            if (k === 'highlights' && Array.isArray(v.edges)) onHighlights(v);
            if (k === 'threads_by_folder' && Array.isArray(v.edges)) db.gotInbox = true;      // only Instagram's answer says that there are no chats
            if (k === 'slide_messages' && Array.isArray(v.edges)) onThread(x);
            if (k === 'slide_delta_processor' && Array.isArray(v)) { v.forEach(d => d && onDelta(d)); continue; }
            if (k === 'replied_to_message') continue;      // only a quote, not a message of its own
            stack.push(v);
          }
        }
        if (x.username) onKnow(x);
        if (x.follower_count !== undefined && x.username) {
          db.users.set(x.username, {
            ...person(x), followers: x.follower_count, following: x.following_count, posts: x.media_count, bio: x.biography || '',
            link: x.external_url || '', links: (x.bio_links || []).map(l => ({ url: l.url || '', title: l.title || '' })).filter(l => /^https?:/.test(l.url)),
            kind: x.should_show_category && x.category || '', words: (x.pronouns || []).join('/'), pic: (x.hd_profile_pic_url_info && x.hd_profile_pic_url_info.url) || x.profile_pic_url || '',
            followed: !!(x.friendship_status && x.friendship_status.following), asked: !!(x.friendship_status && x.friendship_status.outgoing_request),
            followsMe: !!(x.friendship_status && x.friendship_status.followed_by), closed: !!x.is_private
          });
        }
        if (x.code && x.user && (x.image_versions2 || x.video_versions)) addMedia(x);
        if (x.sender_fbid && x.timestamp_ms && (x.message_id || x.id)) onMessage(x);
      }
      changed();
    }

    const LISTS = /^\/([\w.]+)\/(followers|following)\/(mutualOnly\/?)?$/;   // Instagram's address for the mutual ones has no slash at its end
    const seenText = new WeakSet();
    const parse = JSON.parse;
    JSON.parse = function (text) {
      const o = parse.apply(this, arguments);
      try {
        if (typeof text === 'string' && text.length > 40) {
          if (o && Array.isArray(o.users) && !o.data && LISTS.test(location.pathname)) { onList(o.users, o.has_more || o.next_max_id); changed(); }
          else if (MARK.test(text)) absorb(o);
        }
      } catch (e) { /* never disturb the page */ }
      return o;
    };
    const json = Response.prototype.json;
    Response.prototype.json = function () {
      return json.apply(this, arguments).then(o => { try { if (o && o.data) absorb(o); } catch (e) { /* same */ } return o; });
    };
    // Data that came with the page itself, if the script started after it was read
    function readEmbedded() {
      for (const s of document.querySelectorAll('script[type="application/json"]')) {
        if (seenText.has(s) || !MARK.test(s.textContent)) continue;
        seenText.add(s);
        db.replay = true;
        try { absorb(parse(s.textContent)); } catch (e) { /* not readable */ }
        db.replay = false;
      }
    }

    // ==================================================================
    // 2. ENGINE: the old page, hidden
    // ==================================================================
    const LABEL = {
      like: ['Like', 'Gefällt mir'], unlike: ['Unlike', 'Gefällt mir nicht mehr'], comment: ['Comment', 'Kommentieren', 'Kommentar'],
      save: ['Save', 'Speichern'], unsave: ['Remove', 'Entfernen', 'Unsave'], close: ['Close', 'Schließen'], send: ['Share', 'Teilen', 'Share Post', 'Beitrag teilen', 'Send', 'Senden', 'Direct', 'Share post'], compose: ['New message', 'Neue Nachricht'], back: ['Back', 'Zurück'], more: ['More options', 'Weitere Optionen', 'Mehr Optionen', 'More'], options: ['Options', 'Optionen'], repost: ['Repost', 'Reposten', 'Erneut posten'],
      info: ['Conversation information', 'Unterhaltungsinformationen', 'Informationen zur Unterhaltung', 'Thread details'], menu: ['Menu', 'Menü'], create: ['Create', 'Erstellen', 'New post', 'Neuer Beitrag']
    };
    const WORD = {
      follow: /^(follow|follow back|folgen|zurückfolgen|auch folgen)$/i, following: /^(following|requested|abonniert|gefolgt|angefragt)/i,
      on: /^(following|abonniert|gefolgt)|(following|abonniert|gefolgt)$/i, asked: /^(requested|angefragt)/i,
      unfollow: /^(unfollow|nicht mehr folgen|entfolgen|abo beenden)$/i, message: /^(message|nachricht|nachricht senden)$/i,
      replies: /^(view|see|show).*repl|antwort.*(anzeigen|ansehen)|(anzeigen|ansehen).*antwort/i, reply: /^(reply|antworten)$/i
    };
    const DEED = { react: /^(react|reagier|reaktion)|reagieren$/i, reply: /^(reply|antwort)|antworten$/i, more: /^(see more|more|mehr|weitere)/i };
    const el = {};
    // The screens scroll inside a box of their own. The page itself never moves: it rests one pixel below its top edge (see "Safari's strip").
    // The exception: while Safari's address bar is large, the page itself is as long as the screen's content and scrolls (`long`). Only a finger that
    // moves a long page makes Safari shrink its bar, no script can. As soon as it is small, the box takes over again, and then it stays small.
    const scrollNow = window.scrollTo.bind(window);
    const win = {
      long: false,
      box() { return view === 'classic' || !el.app ? document.documentElement : view === 'thread' ? el.thread : this.long ? document.documentElement : el.app; },
      y() { return this.box().scrollTop - (this.long ? 1 : 0); },
      to(x, y) { this.halt(); const b = this.box(), to = typeof x === 'object' ? { ...x } : { left: x, top: y }; if (this.long) to.top++; if (b === document.documentElement) scrollNow(to); else b.scrollTo(to); },
      change(long, at) {                                     // what is on the screen stays exactly where it is
        if (long === this.long || (long && this.rolling)) return;
        const y = at === undefined ? this.y() : at, high = document.documentElement.scrollHeight;
        this.halt(); this.trail = [];
        this.long = long;
        if (long) { el.app.classList.add('long'); scrollNow(0, y + 1); return; }
        // `at`: the page still rolls after a swipe, and Safari can't stop it. So it stays as long as it was and rolls on unseen, and the box sticks
        // to the screen in its place. When all is quiet, `land` puts the page back. Not earlier: with the list still moving, Safari showed it blank
        // for a moment. Until then the edge beside Safari's small bar stays empty.
        if (at !== undefined) { this.rolling = true; el.app.classList.add('roll'); el.app.parentNode.host.style.height = high + 'px'; } else this.pin(false);
        el.app.classList.remove('long');
        el.app.scrollTop = y;
        const over = Math.round(y - el.app.scrollTop);
        if (over > 2) this.spring(over);
        if (at === undefined) scrollNow(0, 1);
      },
      rolling: false, pinned: false,
      // As soon as the bar is small, the page still rolls to a stop the way Safari does it, but the next finger can't move it any more:
      // swiping up would make the bar large again. That finger is taken over by the script (`own` below) and gets the box.
      pin(on) { if (on === this.pinned) return; this.pinned = on; const s = document.documentElement.style; if (on) s.setProperty('overflow', 'hidden', 'important'); else s.removeProperty('overflow'); },
      land() {
        this.rolling = false; this.pin(false);
        const y = el.app.scrollTop;
        el.app.classList.remove('roll'); el.app.parentNode.host.style.height = '';
        if (el.app.scrollTop !== y) el.app.scrollTop = y;
        scrollNow(0, 1);
      },
      // What Safari shows is a little further than what it tells the page (seen in a recording: 58 points on a fast swipe)
      steps: [],
      step() { const s = this.steps; s.push([performance.now(), this.y()]); while (s.length > 2 && s.at(-1)[0] - s[0][0] > 80) s.shift(); },
      ahead() {
        const s = this.steps, a = s[0], z = s.at(-1), y = this.y();
        if (s.length < 2 || z[0] <= a[0] || performance.now() - z[0] > 60) return y;
        return Math.max(0, y + Math.max(-60, Math.min(60, (z[1] - a[1]) / (z[0] - a[0]) * 25)));
      },
      // The last points of a swipe, the way Safari does it: every millisecond 0.2 percent slower
      trail: [], going: 0,
      // How fast the finger was when it left, in points per millisecond (the page's own steps come too unevenly to tell)
      mark(e) { const t = this.trail, y = e.touches.length === 1 ? e.touches[0].clientY : NaN; if (e.type === 'touchstart' || !(y === y)) t.length = 0; if (y === y) t.push([e.timeStamp, y]); while (t.length > 2 && e.timeStamp - t[0][0] > 90) t.shift(); this.gone = 0; },
      gone: 0,
      speed() {
        const t = this.trail, a = t[0], z = t.at(-1);
        if (t.length < 2 || z[0] <= a[0] || !this.gone || this.gone - z[0] > 60) return 0;
        return Math.max(-6, Math.min(6, (a[1] - z[1]) / (z[0] - a[0]))) * Math.pow(.998, Math.max(0, performance.now() - this.gone));
      },
      glide(v) {
        let y = el.app.scrollTop, was = performance.now();
        const step = now => {
          const k = Math.pow(.998, Math.max(0, now - was)); was = Math.max(was, now);
          y += v * (1 - k) / .002; v *= k;
          el.app.scrollTop = y;
          this.going = Math.abs(v) > .02 && y > 0 && y < el.app.scrollHeight - el.app.clientHeight ? requestAnimationFrame(step) : 0;
        };
        this.going = requestAnimationFrame(step);
      },
      halt() { if (this.going) cancelAnimationFrame(this.going); this.going = 0; },
      // A short list was pushed further than it goes: it comes back
      spring(over) { for (const q of el[view] ? el[view].children : []) if (!q.classList.contains('top') || q.classList.contains('low')) q.animate([{ transform: `translateY(${-over}px)` }, { transform: 'none' }], { duration: 380, easing: 'cubic-bezier(.2,.8,.2,1)' }); },

      left() { const b = this.box(); return b.scrollHeight - b.scrollTop - b.clientHeight; }                                    // how much is still below
    };
    // The part of the screen you can see. With the keyboard open that is only a piece, and Safari may have moved it.
    const sight = { tall: 0, wide: 0, since: 0, keys: 0 };
    try { sight.keys = Number(localStorage.getItem('nx-keys')) || 0; } catch (e) { /* no storage */ }
    const writing = () => { const a = document.activeElement; return !!(engine.field && a && a !== document.body && engine.field.contains(a) && (a.isContentEditable || /^(INPUT|TEXTAREA)$/.test(a.nodeName))); };
    function visible() {
      const v = window.visualViewport, all = { top: 0, bottom: el.edge ? el.edge.getBoundingClientRect().bottom : innerHeight, keys: false };
      if (!v || v.scale > 1.05) return all;
      if (!writing()) { sight.tall = sight.wide === innerWidth ? Math.max(sight.tall, v.height) : v.height; sight.wide = innerWidth; return all; }
      const less = Math.round(sight.tall - v.height);
      if (less > 140) {
        if (Math.abs(less - sight.keys) > 1) { sight.keys = less; try { localStorage.setItem('nx-keys', less); } catch (e) { /* no storage */ } }
        // `by`: when Safari has moved the page for the keyboard, positions are counted from another edge than the one fixed things hang on
        return { top: v.offsetTop, bottom: v.offsetTop + v.height, by: el.tall ? el.tall.getBoundingClientRect().top : 0, keys: true };
      }
      // Just tapped, the keyboard is still coming: go where it will end up, then Safari has no reason to push the page around
      if (sight.keys && Date.now() - sight.since < 900 && matchMedia('(pointer: coarse)').matches) return { top: 0, bottom: all.bottom - sight.keys, keys: true };
      return all;
    }
    const engine = {
      on: false, y: 0, pass: false, root: null,

      // While something is being pressed for you, Instagram's own menus stay unseen. Several jobs can ask for that at once
      hushed: 0,
      get quiet() { return this.hushed > 0; },
      // Reactions, menus, replies and shared posts all press buttons in the same old chat: one after the other, or they close each other's menus
      jobs: Promise.resolve(),
      alone(job) { const p = this.jobs.then(job); this.jobs = p.catch(() => {}); return p; },
      // The address changes first, the old page builds the chat a moment later. Until then it is empty or still shows the chat before
      async chatThere(t, ms = 6000) {
        for (const end = Date.now() + ms; ; await sleep(60)) {
          if (!location.pathname.startsWith(`/direct/t/${t.key}`)) return false;
          const rows = this.rows(), ids = rows.map(r => this.idOf(r)).filter(Boolean);
          if (rows.length && (!ids.length || ids.some(id => t.list.some(m => m.id === id)))) return true;
          if (Date.now() > end) return rows.length > 0;
        }
      },

      find() {
        if (this.root && this.root.isConnected) return this.root;
        this.root = document.querySelector('[id^="mount_"]')
          || [...document.body.children].find(e => e.id !== 'nx' && e.querySelector && e.querySelector('main'));
        return this.root;
      },

      // true: hidden engine under the new screens. false: the old page is shown normally.
      hide(on) {
        const root = this.find();
        if (!root) return;
        this.on = on;
        document.documentElement.dataset.nxMode = on ? 'new' : 'classic';
        root.style.top = on ? -this.y + 'px' : '';
      },

      scroll(y) {
        const root = this.find();
        if (!root) return;
        this.y = Math.max(0, y);
        root.style.top = -this.y + 'px';
        this.pass = true;
        document.dispatchEvent(new Event('scroll', { bubbles: true }));
        this.pass = false;
      },
      end() {
        const main = this.find().querySelector('main');
        return Math.max(0, this.find().scrollHeight - innerHeight, main ? main.getBoundingClientRect().bottom + this.y - innerHeight : 0);
      },

      // After a jump the old page needs a while to build the posts there: 0.4 to 0.8 seconds on the real page, sometimes more. Until then the place is empty
      around() { return isHome() ? [...this.find().querySelectorAll('article')].filter(a => { const q = a.getBoundingClientRect(); return q.height && q.top < innerHeight && q.bottom > 0; }) : []; },
      async built(get) {
        await sleep(70);
        for (let i = 1; i < 100 && isHome() && !get() && !this.around().length && this.find().querySelector('article'); i++) {
          if (i % 30 === 0) this.scroll(this.y);             // tell it again
          await sleep(30);
        }
      },
      // Brings a post of the feed on screen in the old page. The posts that are there tell how far away it still is
      async reveal(code) {
        const want = db.feed.indexOf(code), get = () => this.post(code);
        if (get() || !this.on || !isHome() || want < 0) return this.seek(get, this.spot(code));
        this.scroll(this.spot(code) * this.end());
        for (let n = 0; n < 12; n++) {
          await this.built(get);
          if (get()) return get();
          const here = this.around().map(a => ({ q: a.getBoundingClientRect(), i: db.feed.findIndex(c => a.querySelector(`a[href*="/${c}/"]`)) })).filter(x => x.i >= 0);
          if (!here.length) break;
          const near = here.sort((a, b) => Math.abs(a.i - want) - Math.abs(b.i - want))[0], gap = want - near.i;
          const y = this.y + (gap > 0 ? near.q.bottom + (gap - 1) * near.q.height : near.q.top + gap * near.q.height);
          this.scroll(Math.min(Math.max(0, y), this.end()));
        }
        return this.seek(get, this.spot(code));
      },

      // Looks for something in the old page and scrolls it there if it isn't built yet
      async seek(get, guess = 0) {
        let hit = get();
        if (hit || !this.on) return hit || null;
        const step = innerHeight * 1.2, from = guess * this.end();
        for (let n = 0; n < 90; n++) {                     // from the likely spot outwards in both directions
          const y = from + Math.ceil(n / 2) * step * (n % 2 ? 1 : -1);
          if (y < -step && from + Math.ceil(n / 2) * step > this.end() + step) break;
          if (y < -step || y > this.end() + step) continue;
          this.scroll(Math.min(Math.max(0, y), this.end()));
          await this.built(get);
          hit = get();
          if (hit) return hit;
        }
        return null;
      },
      spot(code) { const i = db.feed.indexOf(code); return i < 1 ? 0 : i / db.feed.length; },

      post(code) {
        const root = this.find();
        if (this.clip ? this.clip.code === code : new RegExp('/reels/' + code).test(location.pathname)) {   // the endless player: only the one on screen
          const all = [...LABEL.like, ...LABEL.unlike].map(l => `svg[aria-label="${l}"]`).join(), hit = [...root.querySelectorAll(all)].find(e => { const q = e.getBoundingClientRect(); return q.width && q.top >= 0 && q.bottom <= innerHeight; });
          for (let e = hit; e; e = e.parentElement) if (this.icon(e, LABEL.comment)) return e;
          return null;
        }
        if (new RegExp('/(p|reel)/' + code).test(location.pathname)) return root.querySelector('main');
        const a = root.querySelector(`article a[href*="/${code}/"]`);
        return a && a.closest('article');
      },
      icon(box, names) {
        for (const n of names) {
          const svg = box && box.querySelector(`svg[aria-label="${n}"]`);
          const b = svg && svg.closest('button, [role="button"], a');
          if (b) return b;
        }
        return null;
      },

      // Something in a post. The old page often builds the post first and its buttons a moment later, or only once it is really on screen
      async ready(code, get) {
        for (let i = 0; i < 32; i++) {
          const box = await this.reveal(code), hit = get();
          if (hit || !box) return hit || null;
          if (this.on && box.nodeName === 'ARTICLE' && i % 8 === 3) {          // first its upper edge, then its lower one
            const q = box.getBoundingClientRect();
            this.scroll(Math.min(this.end(), this.y + (i % 16 === 3 ? q.top - innerHeight * .1 : q.bottom - innerHeight * .8)));
          }
          await sleep(80);
        }
        return null;
      },
      async press(code, names) {
        const b = await this.ready(code, () => this.icon(this.post(code), names));
        if (!b) return false;
        b.click();
        return true;
      },
      // Presses a toggle and checks that the old page really changed
      async toggle(code, from, to) {
        const find = names => this.icon(this.post(code), names);
        const b = await this.ready(code, () => find(from) || find(to));
        if (!b) return false;
        if (!find(from)) return true;                        // it already is the way it should be
        b.click();
        for (let i = 0; i < 25; i++) {
          await sleep(120);
          if (find(to)) return true;
          // Its sign changes at once when it hears a press. Right after loading a button can be there but still deaf: then it gets a second one
          if (i === 9) { const again = find(from); if (again) again.click(); }
        }
        return false;
      },

      // The pictures in a chat link to a profile without the last slash
      link(test) { return [...this.find().querySelectorAll('a[href]')].find(a => { const h = a.getAttribute('href'); return test(h) || (/^\/[\w.]+$/.test(h) && test(h + '/')); }); },
      async open(test, address, near) {                      // `near`: the post or the message it belongs to, or how far down it should be
        const turn = this.latest = {};
        this.heading = {};                                    // a chat that was tapped before must not open any more
        work(1);
        if (this.backing) { await this.backing; if (this.latest !== turn || location.pathname === address) { work(-1); return; } }   // the step back of the tap before
        let a = this.link(test), from = location.pathname;
        let there = false;                                    // the post is there: a link it doesn't have is nowhere else either
        if (!a && typeof near === 'string' && await this.reveal(near)) { there = true; a = this.link(test); }
        if (!a && near && near.id) { const t = near.of; if (await this.chatThere(t) && await this.reach(t, near.m)) a = this.link(test); near = 0; }
        if (!a && !there && this.on && this.link(h => h === '/explore/' || h === '/')) a = await this.seek(() => this.link(test), typeof near === 'string' ? this.spot(near) : near);
        if (!a && /^\/direct\//.test(location.pathname) && (/^\/(explore\/)?$/.test(address) || address === `/${myName()}/`)) { // messages have no button bar: step back to a page that has one
          let i = trail.length - 1;
          while (i >= 0 && (/^\/direct\//.test(trail[i]) || i === trail.length - 1)) i--;
          if (i >= 0) {
            const to = trail[i];
            history.go(i - trail.length + 1);
            await (this.backing = (async () => { for (let n = 0; n < 40 && location.pathname !== to; n++) await sleep(50); })());
            this.backing = null;
            for (let n = 0; n < 40 && !a && this.latest === turn; n++) { await sleep(50); a = this.link(test); }
            if (to === address || this.latest !== turn) { work(-1); return; }
            from = to;
          }
        }
        // Looking for it can take a while. If you tapped something else or went back meanwhile, it must not pull you away (a story just closes by itself)
        if (this.latest === turn && (location.pathname === from || from.startsWith('/stories/'))) { if (a) a.click(); else loadPage(address); }
        work(-1);
      },

      // The line "Followed by ..." of a profile as the old page shows it, for when the data didn't tell
      knownBy(name) {
        const root = this.find(), RE = /^(followed by|gefolgt von|abonniert von) \S/i;
        if (!root || profileName() !== name) return '';
        const a = this.link(h => h.toLowerCase().startsWith(`/${name.toLowerCase()}/followers/mutual`));
        const e = a || [...root.querySelectorAll('header a, header span, header div, main a')].filter(q => q.textContent.length < 200 && RE.test(flat(this.words2(q)))).pop();
        const text = e ? flat(this.words2(e)) : '';
        return text.length < 200 ? text : '';
      },

      // A button of the old page by its text
      words(re, box) { return [...(box || this.find()).querySelectorAll('button, [role="button"]')].find(b => re.test(b.textContent.trim()) && b.getBoundingClientRect().height); },
      // The part of the old page that scrolls by itself (comments, chats, lists)
      inner() {
        const list = [...this.stage().querySelectorAll('div')].filter(e => e.clientHeight > innerHeight * 0.3 && e.scrollHeight > e.clientHeight + 30 && /auto|scroll/.test(getComputedStyle(e).overflowY));
        return list.sort((a, b) => b.clientHeight - a.clientHeight)[0] || null;
      },
      // Scrolls it in small steps until `done` says there is something new
      async pull(done, up, box) {
        if (this.loading) return;
        this.loading = true;
        const path = location.pathname;
        if (up && box && !await this.chatThere(box)) { this.loading = false; changed(); return; }      // not built yet: that doesn't mean there is nothing more
        const view = this.inner();
        for (let i = 0; i < 16 && !done() && location.pathname === path; i++) {
          if (view) { const y = view.scrollTop; view.scrollTop += up ? -500 : 350; if (view.scrollTop === y) view.scrollTop += up ? 60 : -60; }
          else this.scroll(this.end() - (i % 2));
          await sleep(300);
        }
        // Instagram sometimes announces more although nothing comes. After two attempts that is the end.
        if (box && location.pathname === path) { box.miss = done() ? 0 : (box.miss || 0) + 1; if (box.miss > 1) box.more = false; }
        this.loading = false; changed();
      },

      async type(text) {
        const turn = this.typed = (this.typed || 0) + 1, get = () => this.find().querySelector('input[type="text"], input[type="search"], input:not([type])');
        // Right after opening, the page has only hidden inputs for choosing photos; the search field comes a moment later. It is touched until the page with the recent searches opens
        for (let i = 0; i < 160 && (location.pathname === '/explore/' || !get()); i++) {
          if (location.pathname === '/explore/' && i % 4 === 0 && get()) get().click();
          await sleep(50);
          if (this.typed !== turn || !location.pathname.startsWith('/explore/')) return;      // something newer was typed, or the search was left
          if (location.pathname !== '/explore/') await sleep(60);
        }
        const field = get();
        if (!field || this.typed !== turn) return;
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(field, text);
        field.dispatchEvent(new Event('input', { bubbles: true }));
      },

      // What the old page shows for a search. It asks only once for each word, later it takes the answer from memory and no new data comes in.
      hits() {
        const users = [], tags = [];
        for (const a of this.find().querySelectorAll('main a[href], a[href]')) {
          const h = (a.getAttribute('href') || '').split(/[?#]/)[0], tag = h.match(/^\/explore\/tags\/([^/]+)\/$/), who = h.match(/^\/([\w.]+)\/$/);
          if (tag) { const name = decodeURIComponent(tag[1]); if (!tags.some(t => t.name === name)) tags.push({ name, posts: 0 }); continue; }
          const says = [...a.querySelectorAll('span, div')].filter(e => !e.childElementCount).map(e => flat(e.textContent)).filter(Boolean);
          if (!who || !says.includes(who[1]) || !a.querySelector('img') || users.some(u => u.name === who[1])) continue;
          users.push({ name: who[1], full: says.filter(t => t !== who[1] && !/^(verified|verifiziert)$/i.test(t)).join(' '), pic: a.querySelector('img').src, ok: !!a.querySelector('svg[aria-label="Verified"], svg[aria-label="Verifiziert"]'), pk: '', info: '' });
        }
        return { users, tags };
      },
      // Removes one recent search or all of them with the old page's own buttons. Only true once Instagram has said that it is done.
      async forget(name) {
        const all = /^(clear all|alle löschen|alles löschen)$/i;
        const find = () => name ? [...this.find().querySelectorAll(`a[href="/${name}/"]`)].map(a => this.icon(a, LABEL.close)).find(Boolean) : this.words(all);
        const until = async (get, ms) => { let x = get(); for (let i = 0; i < ms / 60 && !x; i++) { await sleep(60); x = get(); } return x; };
        let b = find();
        if (!b) { await this.type(''); b = await until(find, 3000); }        // it only shows them while its field is empty
        if (!b) return false;
        const had = new Set(this.windows()), fresh = () => this.windows().filter(w => !had.has(w));
        db.wiped = null;
        b.click();
        if (!name) {
          const yes = await until(() => { for (const w of fresh()) { const y = this.words(all, w); if (y) return y; } return null; }, 3000);
          if (yes) yes.click();
        }
        await until(() => db.wiped !== null, 6000);
        for (const w of fresh()) await this.dismiss(w);
        return db.wiped === true;
      },

      async follow(name, on) {
        const main = () => this.find().querySelector('main');
        const b = this.words(on ? WORD.follow : WORD.following, main());
        if (!b) return false;
        b.click();
        if (!on) {
          for (let n = 0; n < 2; n++) {                      // private accounts ask a second time
            let u = null;
            for (let i = 0; i < 15 && !u && !this.words(WORD.follow, main()); i++) { await sleep(100); u = this.words(WORD.unfollow, document.body); }
            if (!u) break;
            u.click();
            await sleep(250);
          }
        }
        for (let i = 0; i < 20; i++) { await sleep(120); if (this.words(on ? WORD.following : WORD.follow, main())) return true; }
        return false;
      },

      // The number of the comment a button belongs to, kept by the page's framework like the numbers of messages
      noteOf(b) {
        const key = Object.keys(b).find(k => k.startsWith('__reactFiber'));
        for (let f = key && b[key], i = 0; f && i < 60; f = f.return, i++) {
          const p = f.memoizedProps;
          if (p && typeof p === 'object') for (const k in p) { const v = p[k]; if (/comment|^queryReference$/i.test(k) && v && typeof v === 'object' && v.pk) return String(v.pk); }
        }
        return '';
      },
      // One comment of the old page, found by its number. The text is only the fallback: the page cuts long comments off after about 120 letters
      comment(c) {
        const stage = this.stage(), root = stage.querySelector('main') || stage, likes = [...LABEL.like, ...LABEL.unlike].map(l => `svg[aria-label="${l}"]`).join();
        const answers = e => [...e.querySelectorAll('button, [role="button"]')].filter(b => WORD.reply.test(b.textContent.trim()));
        const mine = answers(root).find(b => this.noteOf(b) === String(c.id));
        for (let e = mine, i = 0; e && i < 11; e = e.parentElement, i++) if (e.querySelector(likes)) return e;
        if (!c.text.trim()) return null;
        const full = c.text.trim(), says = t => t === full || (t.length > 60 && full.startsWith(t.replace(/\s*(…|\.{3})$/, '')));
        for (const hit of root.querySelectorAll('span, div')) {
          if (!says(hit.textContent.trim()) || hit.querySelector('button, [role="button"], a[href^="/' + c.user.name + '"]')) continue;
          for (let e = hit, i = 0; e && i < 11 && answers(e).length < 2; e = e.parentElement, i++) if (e.querySelector(`a[href="/${c.user.name}/"]`) && this.words(WORD.reply, e) && e.querySelector(likes)) return e;   // two of them: that's already the neighbours
        }
        return null;
      },
      replies(c) {
        const own = e => [...e.querySelectorAll('button, [role="button"]')].filter(b => WORD.reply.test(b.textContent.trim())).length <= 1 + c.kids.length;
        for (let e = this.comment(c), i = 0; e && i < 8 && own(e); e = e.parentElement, i++) { const b = this.words(WORD.replies, e); if (b) { b.click(); return true; } }
        return false;
      },
      // A row of the old page by its words, for entries that have no link. In notifications the row itself isn't a button, only the picture in it is
      row(text) {
        const flat = x => x.replace(/\s+/g, ' ').trim(), want = flat(text).slice(0, 60);
        return want && [...this.find().querySelectorAll('[data-pressable-container], [role="button"], button, a')].find(e => { const h = e.getBoundingClientRect().height; return h > 30 && h < 160 && flat(e.textContent).startsWith(want); });
      },

      async thread(t) {
        const same = [...db.threads.values()].filter(x => x.title === t.title).sort((a, b) => b.at - a.at).indexOf(t);
        const from = location.pathname, turn = this.heading = this.latest = {}, old = () => this.find().querySelector('[data-pagelet="IGDMessagesList"]');
        if (!from.startsWith('/direct/')) return;            // already on the way out: the list was only still on the screen
        // Every row carries the number of its chat. Names are only the fallback: the page can write them a little differently than its data does
        const list = () => [...this.find().querySelectorAll('[role="button"], a[href^="/direct/t/"], [role="listitem"]')].filter(e => { const h = e.getBoundingClientRect().height; return h > 40 && h < 130 && e.querySelector('img'); });
        const pick = rows => {
          const ids = rows.map(e => this.keyOf(e));
          return rows[ids.findIndex(l => l.some(k => k === t.key || k === t.fbid))] || (ids.some(l => l.length) || old() ? undefined : rows.filter(e => flat(e.textContent).startsWith(flat(t.title)))[Math.max(0, same)]);
        };
        // Right after going back the old page still has to build its list, or still shows the chat before. Until 0.7.19 the whole page was loaded anew then
        let b = null;
        for (let i = 0, n = 0; !b && i < 75 && n < 25; i++) {
          if (this.heading !== turn || location.pathname !== from) return;       // another chat was tapped, or you went somewhere else
          const rows = old() && i < 20 ? [] : list();
          b = pick(rows);
          if (b) break;
          const box = rows.length && this.inner();
          if (box) { n++; box.scrollTop += 400; } else if (rows.length) n++;
          await sleep(80);
        }
        if (this.heading !== turn || location.pathname !== from) return;
        if (!b) { loadPage(`/direct/t/${t.key}/`); return; }
        this.entering = true;                                // from here on a second tap must not open anything else
        try {
          for (let k = 0; k < 2 && this.heading === turn && location.pathname === from; k++) {
            (k && pick(list()) || b).click();
            for (let i = 0; i < 75 && location.pathname === from; i++) await sleep(20);
          }
        } finally { this.entering = false; }
        looked();
      },

      // What lies under the list of messages, whatever it looks like at the moment (recording, picture preview, "you can't write here")
      strip() {
        for (let e = this.chat(), i = 0; e && i < 5; e = e.parentElement, i++) {
          const low = e.getBoundingClientRect().bottom, hit = [...(e.parentElement ? e.parentElement.children : [])].find(x => { const q = x.getBoundingClientRect(); return x !== e && q.height > 20 && q.height < innerHeight * 0.6 && q.top >= low - 8 && q.width > innerWidth * 0.8; });
          if (hit) return hit;
        }
        return null;
      },
      // Reels from a chat open in an endless player on top of it, without an address of their own. While it is open, `clip` says which one.
      clip: null,
      player() { return /^\/direct\/(t\/|inbox)/.test(location.pathname) && this.seen([...LABEL.like, ...LABEL.unlike]) && this.seen(LABEL.close); },
      seen(names) { return [...document.querySelectorAll(names.map(l => `svg[aria-label="${l}"]`).join())].find(e => { const q = e.getBoundingClientRect(); return !e.closest('#nx') && q.width && q.top >= -2 && q.bottom <= innerHeight + 2; }) || null; },
      talkBox() { return this.layers().find(d => d.querySelector('textarea') && d.getBoundingClientRect().width > innerWidth / 2) || null; },
      stage() { return (this.clip && this.clip.talk && this.talkBox()) || this.find(); },
      leave() {                                              // one step back out of the player
        const clip = this.clip;
        if (!clip) return;
        if (clip.talk) {
          const due = clip.due;
          clip.talk = clip.due = false;
          this.tidyUp(due);
        } else { this.clip = null; this.tidyUp(false, () => this.shut()); }
      },
      // Closes every window the old page still has open, one job after the other. `due`: one was asked for and may only be on its way.
      // Until that is done nothing of it is shown (`ending`), or it would lie over the chat.
      closing: Promise.resolve(), ending: 0,
      tidyUp(due, then) {
        this.ending++;
        const job = async () => {
          for (let i = 0; due && i < 40 && !this.windows().length; i++) await sleep(80);
          for (const w of this.windows().reverse()) if (w.isConnected && (w.matches('[role="dialog"], [role="menu"]') || w.querySelector('[role="dialog"], [role="menu"]'))) await this.dismiss(w);
          if (then) await then();
        };
        return this.closing = this.closing.then(job).catch(() => {}).then(() => { this.ending--; });
      },
      // A reel was tapped, but you went back before it opened. Its player may still come up
      async mop() {
        // The next reel waits for this (`closing`), but not for long
        for (let i = 0; i < (this.visiting ? 15 : 45) && !this.clip && /^\/direct\//.test(location.pathname); i++) {
          const x = this.player();
          if (x && x.getBoundingClientRect().top < 120) { await this.shut(); return; }
          await sleep(80);
        }
      },
      async shut() { for (let i = 0; i < 5; i++) { const x = this.player(); if (!x) return; this.poke(x.closest('[role="button"], button')); await sleep(400); } },
      // Shows a window of the old page (its list of people to send to) above everything
      raise(d, place) {
        const mount = this.find();
        if (d.parentElement === document.body) { for (const c of d.children) c.dataset.nxShow = '1'; d.dataset.nxTop = '1'; return; }
        if (mount.contains(d)) {
          d.dataset.nxShow = '1';
          if (!document.documentElement.hasAttribute('data-nx-type')) mount.dataset.nxTop = '1';
          if (!place) return;
          const q = d.getBoundingClientRect(), W = innerWidth, H = innerHeight;
          if (!q.height || (q.width > W * 0.9 && q.height > H * 0.85)) return;
          if (d.nxAt && q.left > 4 && q.right < W - 4 && q.top > 20 && q.bottom < H - 20) return;
          const at = d.nxAt || [0, 0];
          d.nxAt = [at[0] + (W - q.width) / 2 - q.left, at[1] + Math.max(24, (H - q.height) / 2) - q.top];
          d.style.setProperty('translate', d.nxAt.map(n => n.toFixed(0) + 'px').join(' '), 'important');
          return;
        }
        let e = d;
        while (e.parentElement !== document.body) e = e.parentElement;
        this.raise(e);
      },
      lower() { for (const e of document.querySelectorAll('[data-nx-top]')) { delete e.dataset.nxTop; if (e !== this.find()) for (const c of e.children) delete c.dataset.nxShow; } },
      // Every window of the old page that is open: layers of their own, or boxes inside the page
      windows() {
        const big = e => e.getClientRects().length && e.getBoundingClientRect().height > 0;
        const own = [...document.body.children].filter(e => e.nodeName === 'DIV' && e.id !== 'nx' && e.id.indexOf('mount_') !== 0 && [...e.querySelectorAll('button, [role="button"], a[href], input, textarea')].some(big));
        return own.concat(this.layers().filter(d => this.find().contains(d) && !d.querySelector('a[href*="/stories/highlights/"]')));
      },
      // Closes a window without touching anything in it: by its own button, or by a tap on the dark area around it
      async dismiss(w) {
        const b = [...w.querySelectorAll('button, [role="button"]')].find(x => /^(close|schließen)$/i.test((x.getAttribute('aria-label') || x.textContent).trim()) || (x.querySelector('svg') && LABEL.close.includes(x.querySelector('svg').getAttribute('aria-label'))));
        const around = w.matches('[role="presentation"]') ? w : w.querySelector('[role="presentation"]');
        const open = () => w.isConnected && this.windows().includes(w), wait = async n => { for (let i = 0; i < n && open(); i++) await sleep(80); };
        const apart = !this.find().contains(w);
        if (b) this.poke(b); else if (around) this.tap(around, innerWidth / 2, 12); else if (!apart) this.close();
        if (b || around || !apart) await wait(12);
        if (!apart) return;
        // The comments of a reel in a chat have no button and hear neither Escape nor a tap made by a script. What works is the function
        // that the old page itself calls to close them
        for (const f of open() ? this.closers(w) : []) { try { f(); } catch (e) { /* the next one */ } await wait(18); if (!open()) return; }
        if (open()) w.dataset.nxDead = '1';                  // can't be closed any more: out of the way, and never tried again
      },
      closers(w) {
        const e = [...w.querySelectorAll('[role="dialog"]')].pop() || w, key = Object.keys(e).find(k => k.startsWith('__reactFiber')), out = [];
        for (let f = key && e[key], i = 0; f && i < 90; f = f.return, i++) {
          const go = f.memoizedProps && f.memoizedProps.onClose, name = (f.type && (f.type.displayName || f.type.name)) || '';
          if (typeof go === 'function' && !out.includes(go)) { if (/sheet/i.test(name)) out.unshift(go); else out.push(go); }
        }
        return out.slice(0, 3);
      },
      // Presses something on the old page and shows the window that opens, until it is closed again
      async borrow(press, { find, seen, wait = 3500 } = {}) {
        if (this.lent) return false;
        const all = find || (() => this.windows()), had = new Set(all()), from = location.href, fresh = () => all().filter(w => !had.has(w));
        this.lent = true;
        const heard = e => { const b = e.target.closest && e.target.closest('button, [role="button"], a, [role="menuitem"]'); if (b && !b.closest('#nx') && seen) seen(flat(b.textContent), b); };
        document.addEventListener('click', heard, true);
        try {
          if (await press() === false) return false;
          document.removeEventListener('click', heard, true); document.addEventListener('click', heard, true);
          for (let i = 0; i < wait / 70 && !fresh().length; i++) { if (location.href !== from) return true; await sleep(70); }
          if (!fresh().length) return false;
          this.guests = fresh;
          if (this.onLent) this.onLent();
          for (let gone = 0; gone < 4;) { const now = fresh(); now.forEach(w => this.raise(w, true)); gone = now.length ? 0 : gone + 1; await sleep(110); }
          return true;
        } finally { document.removeEventListener('click', heard, true); this.lent = false; this.guests = null; this.lower(); }
      },
      // The button that sorts comments; its text says how they are sorted now
      sorter() { return [...this.stage().querySelectorAll('[role="button"], button')].find(b => /^(for you|most recent|meta verified|für dich|neueste|neueste zuerst)$/i.test(flat(this.words2(b))) && b.querySelector('svg') && !b.closest('[role="dialog"] [role="dialog"], [role="menu"]') && b.getBoundingClientRect().height) || null; },
      // The bar with the pinned message above a chat
      pinned() {
        const s = [...this.find().querySelectorAll('[role="button"] svg[aria-label]')].find(x => /pinned|angepinnt|angeheftet|fixiert/i.test(x.getAttribute('aria-label')));
        return s ? flat(this.words2(s.closest('[role="button"]'))) || 'Pinned message' : '';
      },
      // Repost: the button in the row under the picture. Once reposted, a bubble with the same sign lies on the picture
      reposts(code) {
        const box = this.post(code), row = box && this.icon(box, LABEL.comment);
        if (!row) return null;
        const all = [...box.querySelectorAll(LABEL.repost.map(l => `svg[aria-label="${l}"]`).join())].map(x => x.closest('button, [role="button"], a')).filter(Boolean), y = row.getBoundingClientRect().top;
        return { button: all.find(b => Math.abs(b.getBoundingClientRect().top - y) < 16) || all[all.length - 1], signs: all.length };
      },
      // The number next to the heart
      likesButton(code) {
        const box = this.post(code), like = box && (this.icon(box, LABEL.like) || this.icon(box, LABEL.unlike));
        if (!like) return null;
        // A bare number after another sign isn't the likes: in the player of a chat that one reposts the reel
        const signs = [...box.querySelectorAll('svg[aria-label]')].filter(x => !like.contains(x) && like.compareDocumentPosition(x) & 4), bare = b => /^[\d.,\s]+([KMB]|mio\.?|tsd\.?)?$/i.test(b.textContent.trim());
        return [...box.querySelectorAll('button, [role="button"], a')].find(b => !(bare(b) && signs.some(x => x.compareDocumentPosition(b) & 4)) && like.compareDocumentPosition(b) & 4 && /^[\d.,\s]+[KMB]?( likes?| mio\.?| tsd\.?)?$/i.test(b.textContent.trim()) && b.textContent.trim()) || null;
      },
      // Home feed: everything, only people you follow, or favourites
      async feed(kind) {
        const from = location.pathname, to = kind ? '/?variant=' + kind : '/', find = () => this.link(h => h === to || (!kind && h === '/?variant=home'));
        let a = kind ? find() : this.link(h => h === '/?variant=home') || find();
        const pick = () => [...this.find().querySelectorAll('[role="button"], button')].find(x => !x.closest('article') && x.querySelector('svg') && /^(for you|für dich)$/i.test(flat([...x.childNodes].map(n => n.nodeName === 'svg' ? '' : this.words2(n)).join(' '))));
        if (!a && kindNow()) { const home = this.link(h => h === '/?variant=home'); if (home) { home.click(); for (let i = 0; i < 30 && (kindNow() || !pick()); i++) await sleep(80); await sleep(400); } }
        if (!a) {
          const b = pick();
          if (b) { this.poke(b); for (let i = 0; i < 20 && !a; i++) { await sleep(70); a = [...document.querySelectorAll('a[href]')].find(x => x.getAttribute('href') === to); } }
        }
        chosen.kind = kind; chosen.until = Date.now() + 4000;
        if (a) a.click(); else if (location.pathname === from) loadPage(to);
      },
      words2(n) { return n.nodeType === 3 ? n.data : n.nodeName === 'svg' ? '' : [...n.childNodes].map(c => this.words2(c)).join(''); },
      // The picture of a profile, which opens the story
      async face(name) {
        const from = location.pathname;
        const root = this.find().querySelector('main') || this.find();
        const b = [...root.querySelectorAll('button, [role="button"], a, span[role="link"]')].find(x => { const i = x.querySelector('img'), q = x.getBoundingClientRect(); return i && q.width > 50 && q.width < 200 && !/highlights/.test(x.getAttribute('href') || '') && ((i.alt || '').includes(name) || x.querySelector('canvas')); });
        if (b) { this.poke(b); for (let i = 0; i < 25 && !isStory(); i++) await sleep(80); }
        if (!isStory() && location.pathname === from) loadPage(`/stories/${name}/`);
      },
      // Follow button in a list of people
      rowButton(name) {
        // Only within the row: one step further out are the buttons of other people
        for (const a of this.find().querySelectorAll(`a[href="/${name}/"]`)) for (let e = a, i = 0; e && i < 9 && e.getBoundingClientRect().height < 160; e = e.parentElement, i++) { const b = [...e.querySelectorAll('button, [role="button"]')].find(x => WORD.follow.test(x.textContent.trim()) || WORD.following.test(x.textContent.trim()) || /^(remove|entfernen)$/i.test(x.textContent.trim())); if (b) return b; }
        return null;
      },
      // The information page of a chat lies over it, without a window of its own
      panel() {
        const list = this.chat();
        if (!list) return [];
        for (let e = list, i = 0; e && i < 9; e = e.parentElement, i++) {
          const hit = [...(e.parentElement ? e.parentElement.children : [])].find(x => { const q = x.getBoundingClientRect(); return x !== e && !x.contains(list) && q.width > innerWidth * 0.95 && q.height > innerHeight * 0.9 && this.icon(x, LABEL.back); });
          if (hit) return [hit];
        }
        return [];
      },
      // Story: Instagram's own line for replying, liking and sending, shown at the bottom of the new viewer
      storyLine(on) {
        const html = document.documentElement, ta = on && [...this.find().querySelectorAll('textarea')].find(t => t.placeholder && t.getBoundingClientRect().width > 60);
        let box = null;
        for (let e = ta || (on && (this.seen(LABEL.like) || this.seen(LABEL.unlike))); e && e !== document.body; e = e.parentElement) { const h = e.getBoundingClientRect().height; if (h > 90) break; if (h) box = e; }
        if (this.told && this.told !== box) delete this.told.dataset.nxShow;
        this.told = box;
        html.toggleAttribute('data-nx-tale', !!box);
        if (box) box.dataset.nxShow = '1';
        return box ? box.getBoundingClientRect() : null;
      },
      async storyPrev() {
        const zone = [...this.find().querySelectorAll('[role="presentation"] div')].find(e => { if (e.childElementCount) return false; const q = e.getBoundingClientRect(); return q.height > innerHeight * 0.5 && q.left <= 30 && q.width > 20 && q.width < innerWidth * 0.6; });
        if (!zone) return;
        const q = zone.getBoundingClientRect(), pos = { bubbles: true, cancelable: true, composed: true, clientX: q.left + q.width / 2, clientY: q.top + q.height / 2, pointerId: 1, pointerType: 'touch', isPrimary: true, button: 0 };
        zone.dispatchEvent(new PointerEvent('pointerdown', { ...pos, buttons: 1 })); await sleep(40); zone.dispatchEvent(new PointerEvent('pointerup', { ...pos, buttons: 0 }));
      },
      // Types into one of the old page's search fields
      ask(text, field) {
        const f = field || this.find().querySelector('input[type="text"], input[type="search"], input:not([type])');
        if (!f) return false;
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(f, text);
        f.dispatchEvent(new Event('input', { bubbles: true }));
        return true;
      },

      // ---- reactions in chats ----
      chat() { return this.find().querySelector('[data-pagelet="IGDMessagesList"]') || this.inner(); },
      // What a text element says, with emojis that are drawn as pictures
      said(e) { let o = ''; for (const n of e.childNodes) o += n.nodeType === 3 ? n.data : n.nodeName === 'IMG' ? n.alt : n.nodeName === 'BR' ? '\n' : this.said(n); return o; },
      // The rows of the open chat, oldest first
      rows() { const box = this.chat(); return box ? [...box.querySelectorAll('[role="group"]')].filter(g => g.querySelector('[role="article"]') && !g.parentElement.closest('[role="group"]')) : []; },
      // The words you can see in a row. There are hidden ones for screen readers too, like "Double tap to like".
      shown(row) { return flat([...row.querySelectorAll('[role="article"] [dir="auto"]')].filter(e => !e.querySelector('[dir="auto"]')).map(e => this.said(e)).join(' ')); },
      // A row that is nothing but a text message. Captions of shared posts, names and quotes don't count.
      pure(row) {
        const art = row.querySelector('[role="article"]'), all = [...art.querySelectorAll('[dir="auto"]')].filter(e => !e.querySelector('[dir="auto"]') && !onlyEmoji(this.said(e).trim()) && this.said(e).trim());
        const box = all.length === 1 && all[0].closest('[role="presentation"]');
        if (!box || !art.contains(box) || box.querySelector('video, svg, a[role="link"] img') || flat(this.said(box)) !== flat(this.said(all[0]))) return null;
        const q = box.getBoundingClientRect(), b = this.chat().getBoundingClientRect();
        return { text: this.said(all[0]).trim(), mine: q.left - b.left > b.right - q.right };
      },
      // The id of the message a row shows. The page's own framework keeps it on every element it draws.
      idOf(row) {
        const key = Object.keys(row).find(k => k.startsWith('__reactFiber'));
        for (let f = key && row[key], i = 0; f && i < 60; f = f.return, i++) { const p = f.memoizedProps; if (p && typeof p.messageId === 'string') return p.messageId; }
        return '';
      },
      // The numbers of the chat a row in the list of chats belongs to
      keyOf(row) {
        const key = Object.keys(row).find(k => k.startsWith('__reactFiber'));
        for (let f = key && row[key], i = 0; f && i < 20; f = f.return, i++) { const p = f.memoizedProps; if (p && p.threadKeyForSelection) return [p.threadKeyForSelection, p.threadFbidForSelection].filter(Boolean).map(String); }
        return [];
      },
      // The row that belongs to a message. The old page only builds the rows near its screen, so it can be missing.
      line(t, m) {
        const rows = this.rows(), ids = rows.map(r => this.idOf(r)), hit = ids.indexOf(m.id);
        if (hit >= 0) return rows[hit];
        // Without an id (or for something sent a moment ago): by what the row and its neighbours say
        const taken = new Set(t.list.filter(x => x !== m).map(x => x.id)), free = rows.map((r, i) => !ids[i] || (m.draft && !taken.has(ids[i])));
        const list = t.list.filter(x => x.kind !== 'note'), at = list.indexOf(m);
        if (at < 0 || !free.includes(true)) return null;
        const says = rows.map(r => this.shown(r)), names = t.users.map(u => u.name).filter(Boolean).sort((a, b) => b.length - a.length);
        const by = rows.map(r => { const b = this.deed(r, DEED.react), l = b ? b.getAttribute('aria-label') : ''; return names.find(n => l.includes(n)) || ''; });   // "React to message from …"
        const fits = (x, i) => {
          const b = says[i], art = rows[i].querySelector('[role="article"]'), who = by[i] && !x.mine && (t.users.find(u => u.id === x.from) || {}).name;
          if (by[i] && (x.mine || (who && who !== by[i]))) return false;
          if (x.kind === 'text') { const a = flat(x.text), all = flat([...art.querySelectorAll('[dir="auto"]')].filter(e => !e.parentElement.closest('[dir="auto"]')).map(e => this.said(e)).join(' ')); return b === a || (!!a && (all === a || (b.startsWith(a) && onlyEmoji(b.slice(a.length).trim() || '\u2764')))); }
          if (x.kind === 'voice') return !!art.querySelector('[role="slider"], [role="timer"], audio');
          if (x.kind === 'share') return !x.share.head || b.includes(flat(x.share.head));
          if (x.kind === 'files') return !b && !!art.querySelector('img, video');
          return !art.querySelector('[role="slider"], [role="timer"]');
        };
        // The message itself has to fit. Of its neighbours one may look different than expected, but then no other place may be as good.
        const near = list.map((x, i) => i).sort((a, b) => Math.abs(a - at) - Math.abs(b - at) || a - b).slice(1, 7), base = rows.length - list.length;
        let best = null, tie = false;
        for (let n = 0; n <= list.length + rows.length; n++) {
          const go = base + (n % 2 ? -1 : 1) * Math.ceil(n / 2);
          if (at + go < 0 || at + go >= rows.length || !free[at + go] || !fits(m, at + go)) continue;
          const seen = near.filter(i => says[i + go] !== undefined), off = seen.filter(i => !fits(list[i], i + go)).length;
          if (!off) return rows[at + go];
          if (off > 1 || seen.length < 3) continue;
          tie = !!best; best = best || rows[at + go];
        }
        return tie ? null : best;
      },
      // A tap with everything that belongs to it, for buttons that listen to more than the click
      poke(e) {
        const q = e.getBoundingClientRect(), pos = { bubbles: true, cancelable: true, composed: true, clientX: q.x + q.width / 2, clientY: q.y + q.height / 2, button: 0, pointerId: 1, isPrimary: true, pointerType: 'touch' };
        e.dispatchEvent(new PointerEvent('pointerdown', { ...pos, buttons: 1 })); e.dispatchEvent(new MouseEvent('mousedown', pos));
        e.dispatchEvent(new PointerEvent('pointerup', pos)); e.dispatchEvent(new MouseEvent('mouseup', pos));
        e.click();
      },
      // A finger that touches a link but never lets go on it: the old page then loads what lies behind it and stays where it is
      async hint(a) {
        const q = a.getBoundingClientRect(), pos = { bubbles: true, cancelable: true, composed: true, clientX: q.x + q.width / 2, clientY: q.y + q.height / 2, button: 0, pointerId: 1, isPrimary: true, pointerType: 'mouse' };
        const P = (t, n) => a.dispatchEvent(new PointerEvent(t, { ...pos, buttons: n || 0 })), M = (t, n) => a.dispatchEvent(new MouseEvent(t, { ...pos, buttons: n || 0 }));
        P('pointerover'); M('mouseover'); P('pointerdown', 1); M('mousedown', 1);
        await sleep(50);
        P('pointercancel'); M('dragstart'); P('pointerout'); M('mouseout');
      },
      layers() { return [...document.querySelectorAll('[role="dialog"], [role="menu"]')].filter(d => !d.closest('#nx') && d.getClientRects().length && d.getBoundingClientRect().height > 20); },
      close() {
        const open = this.layers();
        if (!open.length) return;
        this.tap(document.body.querySelector('[id^="mount_"]') || document.body, 4, 90);
        setTimeout(() => {                                       // Escape only if that wasn't enough: it would close what lies underneath too
          if (this.layers().some(d => open.includes(d))) for (const t of ['keydown', 'keyup']) (document.activeElement || document.body).dispatchEvent(new KeyboardEvent(t, { key: 'Escape', code: 'Escape', keyCode: 27, bubbles: true }));
        }, 200);
      },
      tap(e, x, y) { const pos = { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: y, button: 0, pointerId: 1, isPrimary: true, pointerType: 'touch' }; for (const [k, K] of [['pointerdown', PointerEvent], ['mousedown', MouseEvent], ['pointerup', PointerEvent], ['mouseup', MouseEvent], ['click', MouseEvent]]) e.dispatchEvent(new K(k, pos)); },
      deed(row, re) { const a = [...row.querySelectorAll('[role="button"][aria-label], button[aria-label]')].find(e => re.test(e.getAttribute('aria-label'))); return a || null; },
      answer(t, m) {
        const row = this.line(t, m), b = row && this.deed(row, DEED.reply);
        if (!b) return false;
        this.poke(b);
        const f = this.field && this.field.querySelector('[contenteditable="true"]');
        if (f) f.focus();
        return true;
      },
      // Instagram's own menu for a message (forward, unsend, report) or its full emoji list, shown on top of the new chat
      async lend(t, m, kind, wanted) {
        if (!await this.chatThere(t) || !wanted()) return null;
        const row = await this.reach(t, m);
        if (!row) return null;
        row.scrollIntoView({ block: 'center' });
        this.hushed++;
        let box = null;
        try {
          const b = this.deed(row, kind === 'more' ? DEED.more : DEED.react);
          if (!b) return null;
          this.poke(b);
          for (let i = 0; i < 25 && !box; i++) { await sleep(80); box = this.layers().pop(); }
          if (!wanted()) { box = null; return null; }
          if (box && kind !== 'more') {
            const plus = [...box.querySelectorAll('[role="button"], button')].find(e => !ONE.test(plain(this.said(e))));
            if (!plus) return null;
            for (let i = 0; i < 40 && !box.querySelector('[role="grid"]'); i++) { if (i % 14 === 0) this.poke(plus); await sleep(100); box = this.layers().find(d => d.querySelector('[role="grid"]')) || box; }
            if (!box.querySelector('[role="grid"]') || !wanted()) { box = null; return null; }
          }
          if (box) this.raise(box);
          return box && { box, row };
        } finally { if (!box) this.close(); setTimeout(() => { this.hushed--; }, 200); }
      },
      // Opens a shared post: on top of the chat or on a page of its own. If neither happens, its address does it.
      async visit(t, m) {
        const x = m.share, turn = this.visiting = {};
        if (x.code) steps.add(() => { if (this.visiting) { this.visiting = null; goBack(); } else leaveClip(); });      // swiped back before it opened: out of the chat, as if nothing had been tapped
        const key = x.code || x.who || (x.path.match(/^\/stories\/([\w.]+)/) || [])[1], from = location.pathname, there = () => location.pathname !== from && location.pathname.includes(`/${key}`);
        const off = () => this.visiting !== turn || (location.pathname !== from && !there());
        let pressed = false;
        await this.alone(async () => {
          await this.closing;                                // the one before may still be on its way out
          if (off() || !await this.chatThere(t) || off()) return;
          const row = this.line(t, m) || await this.reach(t, m), art = row && row.querySelector('[role="article"]');
          const card = art && ([...art.querySelectorAll('[role="button"], a[role="link"]')].filter(b => { const i = b.querySelector('img'); return i && b.getBoundingClientRect().width > 90; }).pop() || art.querySelector('[role="button"]'));
          if (!card || off()) return;
          this.hushed++;
          try {
            this.poke(card); pressed = true;
            for (let i = 0; i < 250 && !there() && !off(); i++) {
              await sleep(60);
              const got = x.code && db.media.get(x.code);
              if (got && !off() && this.player()) {
                for (const s of got.slides) if (!s.src) s.src = x.pic;
                this.clip = { code: x.code, at: from, talk: false };
                return;
              }
              // Its player opens empty first, with nothing but the button that closes it. With a slow connection it stays like that for a while
              if (i >= 42 && !this.seen(LABEL.close) && !document.querySelector('[role="progressbar"]')) break;
            }
          } finally { this.hushed--; }
        });
        const gone = off();
        if (this.visiting === turn) this.visiting = null;
        if (this.clip) return;
        if (gone) { if (pressed) this.closing = this.closing.then(() => this.mop()).catch(() => {}); return; }
        if (!there()) location[x.code ? 'replace' : 'assign'](x.path);     // the step isn't needed then, so its place is taken
      },
      // Rows far away are only built when the old page is scrolled there. The ids of the rows that are built say which way to go.
      async reach(t, m) {
        const view = this.inner(), at = t.list.indexOf(m);
        const way = () => { const l = this.rows().map(r => this.idOf(r)).map(id => id ? t.list.findIndex(x => x.id === id) : -1).filter(i => i >= 0); return !l.length ? 0 : l.every(i => i < at) ? 1 : l.every(i => i > at) ? -1 : 0; };
        let row = this.line(t, m), step = 450, last = 0;
        for (let i = 0, max = 16; view && !row && i < max; i++) {
          const y = view.scrollTop, go = way() || last || -1;
          if (way()) max = 60;                                 // it knows where it is going, so it may take longer
          if (last && go !== last) step = Math.max(120, step / 2);
          last = go; view.scrollTop += go * step;
          if (view.scrollTop === y && i > 2) break;
          await sleep(110);
          row = this.line(t, m);
        }
        return row;
      },

      // Single emojis anywhere on the old page
      emojis() {
        const out = [];
        for (const e of document.body.querySelectorAll('img[alt], [aria-label], span, div, button')) {
          const x = plain(e.nodeName === 'IMG' ? e.alt : !e.childElementCount && e.textContent.length < 12 && e.textContent || e.getAttribute('aria-label'));
          if (x && ONE.test(x) && !out.some(o => o.e.contains(e))) out.push({ e, x });
        }
        return out;
      },
      async react(t, m, emoji) {
        const want = plain(emoji), view = this.inner(), y = view ? view.scrollTop : 0;
        let row = await this.reach(t, m);
        if (!row) { if (view) view.scrollTop = y; return 1; }
        if (view) {                                          // the emoji row only opens for a message that is on screen there
          const b = (this.deed(row, DEED.react) || row).getBoundingClientRect(), v = view.getBoundingClientRect();
          if (b.top < v.top + 70 || b.bottom > v.bottom - 20) {
            view.scrollTop += (b.top + b.bottom - v.top - v.bottom) / 2;
            await sleep(180);
            row = this.line(t, m) || row;
          }
        }
        const spot = row.querySelector('[role="article"] [role="presentation"]') || row.querySelector('[role="article"]');
        if (!spot) return 1;
        this.hushed++;                                       // what opens now stays invisible
        const at = spot.getBoundingClientRect(), pos = { bubbles: true, cancelable: true, composed: true, clientX: at.x + at.width / 2, clientY: at.y + at.height / 2, pointerId: 1, isPrimary: true };
        const send = (e, kind, Kind, more) => { try { e.dispatchEvent(new Kind(kind, { ...pos, ...more })); } catch (x) { /* unknown to this browser */ } };
        const hover = on => {
          for (const e of [row, ...row.querySelectorAll('*')].slice(0, 80)) {
            for (const k of on ? ['pointerenter', 'pointerover', 'pointermove'] : ['pointerout', 'pointerleave']) send(e, k, PointerEvent, { pointerType: 'mouse', bubbles: !/enter|leave/.test(k) });
            for (const k of on ? ['mouseenter', 'mouseover', 'mousemove'] : ['mouseout', 'mouseleave']) send(e, k, MouseEvent, { bubbles: !/enter|leave/.test(k) });
          }
        };
        const button = () => this.deed(row, DEED.react);
        const count = () => { const r2 = row.isConnected ? row : null; return r2 ? this.said(r2) + r2.querySelectorAll('img').length : ''; };
        let code = 2;
        try {
          const before = new Set(this.emojis().map(o => o.e)), fresh = () => this.emojis().filter(o => !before.has(o.e) && o.e.getClientRects().length);
          const open = async ms => { let o = []; for (let i = 0; i < ms / 60 && o.length < 3; i++) { await sleep(60); o = fresh(); } return o; };
          let offer = [], b = button();
          for (let i = 0; !b && i < 5; i++) { hover(true); await sleep(90); b = button(); }
          if (b) { code = 3; this.poke(b); offer = await open(2000); }
          if (offer.length < 3) {                            // the way it works with a finger: press and hold
            send(spot, 'pointerdown', PointerEvent, { pointerType: 'touch', buttons: 1 });
            try { const p = new Touch({ identifier: 1, target: spot, clientX: pos.clientX, clientY: pos.clientY }); spot.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, cancelable: true, composed: true, touches: [p], targetTouches: [p], changedTouches: [p] })); } catch (x) { /* no touch here */ }
            await sleep(650);
            offer = fresh();
            if (offer.length < 3) { send(spot, 'contextmenu', MouseEvent, { button: 2 }); offer = await open(700); }
            send(spot, 'pointerup', PointerEvent, { pointerType: 'touch' });
            try { const p = new Touch({ identifier: 1, target: spot, clientX: pos.clientX, clientY: pos.clientY }); spot.dispatchEvent(new TouchEvent('touchend', { bubbles: true, cancelable: true, composed: true, touches: [], targetTouches: [], changedTouches: [p] })); } catch (x) { /* no touch here */ }
          }
          if (offer.length < 3) {                            // a heart also works with a double click
            if (want !== '\u2764') return code;
            const was = count();
            send(spot, 'dblclick', MouseEvent, { detail: 2 });
            for (let i = 0; i < 20; i++) { await sleep(100); if (count() !== was) return 0; }
            return code;
          }
          const names = [...new Set(offer.map(o => o.x))];
          if (names.length < 10) { this.offer = names; try { localStorage.setItem('nx-emoji', names.join(' ')); } catch (x) { /* no storage */ } }
          const hit = offer.find(o => o.x === want);
          if (!hit) return 4;
          const was = count();
          (hit.e.closest('button, [role="button"], [tabindex]') || hit.e).click();
          for (let i = 0; i < 25; i++) { await sleep(100); if (!hit.e.isConnected || !hit.e.getClientRects().length || count() !== was) return 0; }
          return 5;
        } finally {
          if (code) this.close();
          hover(false);
          if (view) view.scrollTop = y;
          setTimeout(() => { this.hushed--; }, 300);
        }
      },

      // Shows only the old page's own text field and puts it at the bottom edge
      field: null,
      typing(on) {
        const html = document.documentElement, root = this.find();
        const talk = this.clip && this.clip.talk, scope = talk ? this.talkBox() : root;
        if (talk && !scope) on = false;
        let f = on && scope.querySelector('main textarea, textarea, [contenteditable="true"][role="textbox"], [contenteditable="true"]'), box = null;
        for (let e = f; e && e !== document.body; e = e.parentElement) { const h = e.getBoundingClientRect().height; if (h > innerHeight * 0.45) break; if (h) box = e; }
        if (on && !box && /^\/direct\/t\//.test(location.pathname)) box = this.strip();
        if (this.field && this.field !== box) { delete this.field.dataset.nxShow; delete this.field.dataset.nxField; this.field.style.removeProperty('--nx-dy'); }
        if (!box && this.slid) { this.slid = false; root.style.top = -this.y + 'px'; }
        this.field = box;
        html.toggleAttribute('data-nx-type', !!box);
        if (!box) { if (!this.lent) this.lower(); return 0; }
        box.dataset.nxShow = '1'; box.dataset.nxField = '1';
        if (!this.quiet && !this.ending && !talk) { const open = this.windows(); open.forEach(d => this.raise(d)); if (!open.length && !this.lent) this.lower(); }   // e.g. its sticker window or "Unsend?"
        if (!root.contains(box)) { let e = box; while (e.parentElement !== document.body) e = e.parentElement; e.dataset.nxTop = '1'; return box.offsetHeight; }
        const see = visible(), at = parseFloat(box.style.getPropertyValue('--nx-dy')) || 0;
        // The comments open while the old page may still be scrolled far down, and then their text field is far above the screen
        if (!see.keys && !at && !talk && this.y && !/^\/direct\//.test(location.pathname)) {
          const top = parseFloat(root.style.top) || 0, off = Math.round(see.bottom - box.getBoundingClientRect().bottom);
          if (Math.abs(off) > 1 && Math.abs(top + off) < 200) { root.style.top = top + off + 'px'; this.slid = true; }
        }
        // Moved by itself: the page of a chat is pinned to the screen and doesn't move along with anything around it
        const to = Math.round(at + see.bottom + (see.by || 0) - box.getBoundingClientRect().bottom);
        if (Math.abs(to - at) > 1 && (!/^\/direct\//.test(location.pathname) || Math.abs(to) < (see.keys ? innerHeight : 200))) box.style.setProperty('--nx-dy', to + 'px');
        return box.offsetHeight;
      },

      loading: false,
      async more() {
        if (this.loading || db.ended || !isHome()) return;
        this.loading = true; changed();
        const had = db.feed.length;
        for (let i = 0; i < 40 && db.feed.length === had && !db.ended && isHome(); i++) {
          this.scroll(this.end() - (i % 2));        // a tiny step makes the old page check again
          await sleep(350);
        }
        this.loading = false; changed();
      },
      async moreGrid(name) {
        const box = db.grids.get(name);
        if (!box || !box.more || this.loading) return;
        this.loading = true;
        const had = box.codes.length;
        for (let i = 0; i < 14 && box.codes.length === had && box.more; i++) { this.scroll(this.end() - (i % 2)); await sleep(350); }
        this.loading = false; changed();
      },

      // The next part of the notifications. It comes when the end of the list gets on screen, and suggested people lie below that,
      // so the old page goes down in steps instead of jumping to its end
      async moreNotes() {
        if (this.loading || !db.moreNotes) return;
        this.loading = true;
        const path = location.pathname, had = db.notes.length, last = db.notes[had - 1], row = last && this.row(unmark(last.rich));
        let y = row ? Math.max(0, row.getBoundingClientRect().top + this.y - innerHeight * 0.7) : 0;
        for (let i = 0; i < 40 && db.notes.length === had && db.moreNotes && location.pathname === path; i++) {
          this.scroll(y); await sleep(300);
          y = y >= this.end() ? 0 : Math.min(this.end(), y + innerHeight * 0.7);
        }
        if (db.notes.length === had && location.pathname === path) db.moreNotes = false;      // nothing came: no endless ring
        this.loading = false; changed();
      },

      // ---- stories ----
      async story(name, jump) {
        const root = this.find(), from = location.pathname;
        const hit = () => [...root.querySelectorAll('button, [role="button"], li a, a')].find(b =>
          !b.closest('article') && b.querySelector('img, canvas') &&
          (b.textContent.trim() === name || (b.getAttribute('aria-label') || '').includes(name)));
        this.scroll(0);
        await sleep(60);
        let b = hit();
        if (!b) {
          const row = [...root.querySelectorAll('ul, div')].find(e => !e.closest('article') && e.scrollWidth > e.clientWidth + 50 && /auto|scroll/.test(getComputedStyle(e).overflowX));
          for (let i = 0; row && !b && i < 40 && row.scrollLeft + row.clientWidth < row.scrollWidth - 2; i++) {
            row.scrollLeft += row.clientWidth * 0.8;
            await sleep(80);
            b = hit();
          }
        }
        if (b) b.click(); else if (!jump && location.pathname === from) loadPage('/stories/' + name + '/');
      },
      // The old viewer listens to finger down / finger up, not to clicks
      async storyNext() {
        const zone = [...this.find().querySelectorAll('[role="presentation"] div')].find(e => {
          if (e.childElementCount) return false;
          const r = e.getBoundingClientRect();
          return r.height > innerHeight * 0.5 && r.left > 30 && r.width < innerWidth * 0.95;
        });
        if (!zone) return;
        const r = zone.getBoundingClientRect();
        const o = { bubbles: true, cancelable: true, composed: true, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2, pointerId: 1, pointerType: 'touch', isPrimary: true, button: 0 };
        zone.dispatchEvent(new PointerEvent('pointerdown', { ...o, buttons: 1 }));
        await sleep(40);
        zone.dispatchEvent(new PointerEvent('pointerup', { ...o, buttons: 0 }));
      },
      storyClose() {
        if (!isStory()) return;
        const svg = [...this.find().querySelectorAll('svg')].filter(s => LABEL.close.includes(s.getAttribute('aria-label')) && s.getBoundingClientRect().height);
        const b = svg.length && svg[svg.length - 1].closest('button, [role="button"]');
        if (b) b.click(); else history.back();
      }
    };

    // The old page only hears scrolling when the engine wants it to
    let onMyScroll = () => {}, onAnyScroll = () => {};
    addEventListener('scroll', e => {
      if (!engine.on || engine.pass || (e.target !== document && e.target !== window)) return;
      e.stopImmediatePropagation();
      if (win.long && view !== 'thread') onAnyScroll();
      onMyScroll();
    }, true);
    for (const n of ['scrollTo', 'scrollBy', 'scroll']) {
      const real = window[n];
      window[n] = function () { if (!engine.on) return real.apply(window, arguments); };
    }
    // Its videos stay quiet while it is hidden
    const play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () {
      if (engine.on && engine.root && engine.root.contains(this)) return Promise.reject(new DOMException('hidden', 'NotAllowedError'));
      return play.apply(this, arguments);
    };
    // Pop-ups like "Use the app" or "Turn on notifications" are declined
    const NO = /^(not now|jetzt nicht)$/i;
    setInterval(() => {
      for (const d of document.querySelectorAll('[role="dialog"]')) {
        const b = [...d.querySelectorAll('button, [role="button"]')].find(x => NO.test(x.textContent.trim()));
        if (b && engine.on && !b.dataset.nx) { b.dataset.nx = '1'; b.click(); }
      }
    }, 1500);

    // Thin line at the top while the old page is busy
    let jobs = 0;
    const work = n => { jobs = Math.max(0, jobs + n); if (el.load) el.load.classList.toggle('on', jobs > 0); };

    // ==================================================================
    // Routes: which screen belongs to which address
    // ==================================================================
    const FIXED = /^(explore|direct|reels|reel|p|stories|accounts|notifications|about|legal|web|developer|your_activity|archive|create|emails|session|challenge)$/;
    const born = location.pathname;                          // where this page was loaded
    let trail = [born], popped = false;       // the way back, to know how far away a page is
    // Things that open on top of a page without an address of their own (a video in full screen, a reel from a chat) get a step in the
    // history, so that swiping back closes them and doesn't leave the page. The old page never hears of these steps.
    // They have to be added during the tap: Safari jumps over steps that a page adds on its own.
    const steps = {
      list: [], skip: 0, at: '',
      add(undo) { this.at = location.pathname; history.pushState({ ...(history.state || {}), nx: 1 }, '', location.href); this.list.push(undo); },
      drop() { this.list.pop(); if (history.state && history.state.nx) { this.skip++; history.back(); } },     // closed in another way: take its step out again
      back() { const undo = this.list[this.list.length - 1]; if (undo) { this.drop(); undo(); } return !!undo; }
    };
    // One step back at a time. A second tap before the first has done anything is no second step, and a step that is still being taken out goes first
    // (two at once can cancel each other). A heart that was just tapped gets its moment: outside the chat it couldn't be pressed any more.
    async function goBack(n = 1, swiped = false) {
      const from = location.href;
      if (goBack.from === from && Date.now() < goBack.until) return;
      goBack.from = from; goBack.until = Date.now() + 800;
      if (waiting && /^\/direct\/t\//.test(location.pathname)) { goBack.until += 1200; goBack.wait = true; work(1); await Promise.race([reacting, sleep(1200)]); work(-1); goBack.wait = false; }
      for (let i = 0; i < 30 && steps.skip; i++) await sleep(20);
      steps.skip = 0;
      if (swiped) goBack.until = 0;                          // two swipes in a row are always meant
      if (location.href === from) history.go(-n);
    }
    let looked = () => {};                                   // looks whether the address has changed
    addEventListener('popstate', e => {
      if (steps.skip) { steps.skip--; e.stopImmediatePropagation(); return; }
      // Another address: that was a real step and not one of ours, which stay where they are. One of them is left over when Safari brings back a chat
      // that was left for a page of its own. Until 0.7.30 the old page then didn't hear of the step and stayed in the chat
      if (steps.list.length && steps.at !== location.pathname) steps.list.length = 0;
      if (steps.list.length) { e.stopImmediatePropagation(); steps.list.pop()(); return; }
      popped = true; setTimeout(() => looked(), 0);
      if (e.state && e.state.nx) setTimeout(() => { if (history.state && history.state.nx) { steps.skip++; history.back(); } }, 0);   // a leftover step
    }, true);
    const isHome = () => location.pathname === '/';
    const kindNow = () => { const v = new URLSearchParams(location.search).get('variant') || ''; return v === 'home' ? '' : v; };
    let feedKind = kindNow();
    // The feed that was just chosen. Its posts can arrive before the address changes
    const chosen = { kind: '', until: 0 };
    let feedAt = Date.now();
    const soonKind = () => { if (chosen.until && kindNow() === chosen.kind) chosen.until = 0; return Date.now() < chosen.until ? chosen.kind : kindNow(); };
    function swapFeed(kind) {                                // keeps the old one for later
      feeds.set(feedKind, [db.feed, db.ended, db.caughtUp]);
      [db.feed, db.ended, db.caughtUp] = feeds.get(kind) || [[], false, false];
      feedKind = kind; engine.y = 0; feedAt = Date.now();
      if (el.feed) el.feed.textContent = '';
      if (view === 'home') win.to(0, 0);
    }
    const feeds = new Map(), FEEDNAME = { '': 'Home', following: 'Following', favorites: 'Favorites' };
    const isStory = () => location.pathname.startsWith('/stories/');
    const tabNow = () => (location.pathname.match(/^\/[\w.]+\/(tagged|reposts|saved)\//) || [])[1] || '';
    const profileName = () => {
      const p = location.pathname.split('/').filter(Boolean);
      return p.length && (p.length === 1 || tabNow()) && !FIXED.test(p[0]) ? p[0] : '';
    };
    function route() {
      const p = location.pathname, on = engine.clip;
      if (on && on.at === p) return { view: on.talk ? 'comments' : 'post', code: on.code };
      if (on) engine.clip = null;
      if (p === '/') return { view: 'home' };
      if (isStory()) return { view: 'story' };
      if (/^\/explore\/(search\/)?$/.test(p)) return { view: 'search' };
      if (p === '/notifications/') return { view: 'notes' };
      if (p === '/direct/inbox/') return { view: 'inbox' };
      const t = p.match(/^\/direct\/t\/(\d+)/);
      if (t) return { view: 'thread', key: t[1] };
      const l = p.match(LISTS);
      if (l) return { view: 'people', name: l[1], kind: l[3] ? 'mutual' : l[2], path: p };
      const c = p.match(/\/(?:p|reels?)\/(?!audio\/)([\w-]+)\/(comments\/)?/);
      if (c) return { view: c[2] ? 'comments' : 'post', code: c[1] };
      const n = profileName();
      return n ? { view: 'profile', name: n, tab: tabNow() } : { view: 'classic' };
    }

    // ==================================================================
    // 3. UI
    // ==================================================================
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const count = n => n == null ? '' : n < 10000 ? n.toLocaleString('en') : n < 1e6 ? (n / 1e3).toFixed(n < 1e5 ? 1 : 0).replace('.0', '') + 'K' : (n / 1e6).toFixed(1).replace('.0', '') + 'M';
    const ago = t => {
      if (!t) return '';
      const s = Math.max(1, Date.now() / 1000 - t);
      return s < 3600 ? Math.ceil(s / 60) + 'm' : s < 86400 ? Math.floor(s / 3600) + 'h' : s < 604800 ? Math.floor(s / 86400) + 'd'
        : new Date(t * 1000).toLocaleDateString('en', { day: 'numeric', month: 'short', year: s > 3e7 ? 'numeric' : undefined });
    };
    const rich = t => esc(t).replace(/(^|[\s(])@([\w.]+\w)/g, '$1<b class="at" data-user="$2">@$2</b>').replace(/(^|\s)#([\p{L}\p{N}_]+)/gu, '$1<i class="tagged" data-tag="$2">#$2</i>').replace(/\n/g, '<br>');

    const I = (d, fill) => `<svg viewBox="0 0 24 24" fill="${fill ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
    const ico = {
      home: I('<path d="M4 11.5 12 4l8 7.5V19a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/>'),
      search: I('<circle cx="10.5" cy="10.5" r="6"/><path d="m15.2 15.2 4.8 4.8"/>'),
      chat: I('<path d="M5 5h14a1.5 1.5 0 0 1 1.5 1.5v8A1.5 1.5 0 0 1 19 16h-7l-4.5 4v-4H5a1.5 1.5 0 0 1-1.500-1.500v-8A1.500 1.500 0 0 1 5 5z"/>'),
      me: I('<circle cx="12" cy="8.500" r="4"/><path d="M4.500 20a7.500 7.500 0 0 1 15 0"/>'),
      bell: I('<path d="M6 16.500V11a6 6 0 0 1 12 0v5.500l1.500 1.500h-15z"/><path d="M10 20.500h4"/>'),
      heart: I('<path d="M12 20 4.800 12.600a4.600 4.600 0 0 1 6.500-6.500l.7.7.7-.7a4.600 4.600 0 0 1 6.500 6.500z"/>'),
      hearted: I('<path d="M12 20 4.800 12.600a4.600 4.600 0 0 1 6.500-6.500l.7.7.7-.7a4.600 4.600 0 0 1 6.500 6.500z"/>', true),
      talk: I('<path d="M20 11.500a7.500 7.500 0 0 1-11 6.600L4.500 19.500l1.400-4A7.500 7.500 0 1 1 20 11.500z"/>'),
      share: I('<path d="M20.500 4 3.500 10.200l6.700 3.300L13.600 20.500z"/><path d="m10.200 13.500 4.300-4.200"/>'),
      mark: I('<path d="M7 4h10v16l-5-4-5 4z"/>'), marked: I('<path d="M7 4h10v16l-5-4-5 4z"/>', true),
      back: I('<path d="M15 5l-7 7 7 7"/>'), down: I('<path d="m6 9.500 6 6 6-6"/>'), plus: I('<path d="M12 5v14M5 12h14"/>'), gear: I('<circle cx="12" cy="12" r="3.200"/><path d="M12 3.500v2.300M12 18.200v2.300M3.500 12h2.300M18.200 12h2.300M6 6l1.600 1.600M16.400 16.400 18 18M18 6l-1.600 1.600M7.600 16.400 6 18"/>'),
      again: I('<path d="M7 7h9.500A2.500 2.500 0 0 1 19 9.500V12M17 17H7.500A2.500 2.500 0 0 1 5 14.500V12"/><path d="M9.500 4 6.500 7l3 3M14.500 20l3-3-3-3"/>'), tag: I('<circle cx="12" cy="9" r="3.300"/><path d="M5.500 19.500a6.500 6.500 0 0 1 13 0"/>'), grid: I('<path d="M4.500 4.500h15v15h-15zM9.500 4.500v15M14.500 4.500v15M4.500 9.500h15M4.500 14.500h15"/>'), link: I('<path d="M10 14a4 4 0 0 0 6 .400l2.500-2.500a4 4 0 0 0-5.700-5.700L11.500 7.500M14 10a4 4 0 0 0-6-.400L5.500 12.100a4 4 0 0 0 5.700 5.700l1.300-1.300"/>'), pin: I('<path d="M14.500 4 20 9.500l-3 1-4 4-.500 4-7-7 4-.500 4-4z"/><path d="m8.500 15.500-4 4"/>', true), x: I('<path d="M6 6l12 12M18 6 6 18"/>'), dots: I('<path d="M5 12h.01M12 12h.01M19 12h.01"/>').replace('1.9', '3'),
      play: I('<path d="M8 5.500v13l10.500-6.500z"/>', true), mute: I('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="m16 10 4 4m0-4-4 4"/>'),
      sound: I('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="M16 9a4.500 4.500 0 0 1 0 6"/>'),
      ok: '<svg class="ok" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="var(--accent)"/><path d="m8 12.200 2.800 2.800L16 9.600" fill="none" stroke="#fff" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    };

    const CSS = `
      :host { all: initial; display: block; }
      * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; scrollbar-width: none; }
      *::-webkit-scrollbar { display: none; }              /* it runs under the headers and would be cut off there */
      .app { --bg: #0b0d10; --card: #14181d; --line: #22272e; --text: #f3f5f7; --dim: #98a1ab; --accent: #3e8bff; --love: #ff4d6a; --ring: #ffb020;
        background: var(--bg); color: var(--text); font: 15px/1.38 -apple-system, "SF Pro Text", system-ui, sans-serif; min-height: calc(100lvh + 92px);
        -webkit-text-size-adjust: 100%; touch-action: manipulation; }
      @media (prefers-color-scheme: light) { .app { --bg: #fff; --card: #f3f5f7; --line: #e3e7eb; --text: #101317; --dim: #69727c; } }
      /* Part of the page and not fixed, so it also shows behind Safari's buttons at the bottom. 90px: it has to reach the lower edge of the glass */
      #app { position: absolute; top: 1px; left: 0; right: 0; min-height: 0; height: calc(100lvh + 90px); overflow-x: hidden; overflow-y: auto; overscroll-behavior: contain; }
      #app.short { height: 100dvh; } #app > section { min-height: calc(100% + 1px); }   /* always a bit to scroll, otherwise a pull would move the page underneath */
      #app.roll { position: sticky; top: 0; } #room:has(+ .roll) { display: none; }
      #app.long { height: auto; min-height: calc(100lvh + 260px); overflow-x: clip; overflow-y: visible; }
      #room { height: calc(100lvh + 92px); } #tall { position: fixed; top: 0; width: 0; height: 100lvh; visibility: hidden; }
      button { all: unset; box-sizing: border-box; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }
      button:active { opacity: .55; }
      svg { width: 26px; height: 26px; display: block; }
      img, video { display: block; -webkit-touch-callout: none; }
      .top { position: sticky; top: 0; z-index: 5; background: var(--bg); display: flex; align-items: center; height: 50px; padding: 0 8px 0 16px; gap: 2px; }
      .top h1 { font-size: 22px; font-weight: 750; letter-spacing: -.02em; margin: 0; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .top button { width: 44px; height: 44px; }
      .top.sub { padding-left: 4px; } .top.sub h1 { font-size: 17px; font-weight: 650; }
      .tray { display: flex; gap: 14px; overflow-x: auto; padding: 6px 16px 14px; scrollbar-width: none; }
      .tray::-webkit-scrollbar, .slides::-webkit-scrollbar { display: none; }
      .tray button { flex: none; width: 74px; flex-direction: column; gap: 6px; }
      .ava { border-radius: 50%; object-fit: cover; background: var(--card); flex: none; }
      .tray .ava { width: 74px; height: 74px; border: 3px solid var(--bg); outline: 2.5px solid var(--ring); outline-offset: -1px; }
      .tray .seen .ava { outline: 1.5px solid var(--line); }
      .tray .close .ava { outline-color: #35c46a; }
      .tray span { font-size: 12px; max-width: 74px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .tray .seen span { color: var(--dim); }
      .post { padding-bottom: 18px; contain: layout paint style; }
      .who { display: flex; align-items: center; gap: 10px; padding: 8px 4px 8px 14px; }
      .who .ava { width: 34px; height: 34px; }
      .who > div { flex: 1; min-width: 0; line-height: 1.25; }
      .who b { font-weight: 650; } .who > div > b { padding: 5px 6px; margin: 0 -6px; } .who small { color: var(--dim); font-size: 12.500px; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .ok { width: 15px; height: 15px; display: inline-block; vertical-align: -2.500px; margin-left: 3px; }
      .pic { position: relative; background: var(--card); overflow: hidden; }
      .slides { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; height: 100%; scrollbar-width: none; overscroll-behavior-x: contain; }
      .slide { flex: none; width: 100%; height: 100%; scroll-snap-align: start; scroll-snap-stop: always; position: relative; }
      .slide img, .slide video { width: 100%; height: 100%; object-fit: cover; position: absolute; inset: 0; }
      .num { position: absolute; top: 12px; right: 12px; background: rgba(0,0,0,.6); color: #fff; font-size: 12px; padding: 4px 10px; border-radius: 20px; }
      .vol { position: absolute; right: 10px; bottom: 10px; width: 32px; height: 32px; border-radius: 50%; background: rgba(0,0,0,.6); color: #fff; }
      .vol svg { width: 18px; height: 18px; }
      .go { position: absolute; left: 50%; top: 50%; transform: translate(-50%,-50%); width: 68px; height: 68px; border-radius: 50%; background: rgba(0,0,0,.45); color: #fff; pointer-events: none; }
      .go svg { width: 34px; height: 34px; margin: 17px; } .playing .go { display: none; } .slide video { opacity: 0; } .slide.playing video, .slide.held video, .slide.still video { opacity: 1; }
      .pop { position: absolute; left: 50%; top: 50%; color: var(--love); pointer-events: none; opacity: 0; transform: translate(-50%,-50%) scale(.4); }
      .pop svg { width: 110px; height: 110px; } .pop.go2 { animation: pop .75s ease; }
      @keyframes pop { 25% { opacity: 1; transform: translate(-50%,-50%) scale(1.12); } 45%, 70% { opacity: 1; transform: translate(-50%,-50%) scale(1); } 100% { opacity: 0; transform: translate(-50%,-50%) scale(1); } }
      .dotrow { display: flex; justify-content: center; gap: 5px; padding-top: 10px; }
      .dotrow i { width: 6px; height: 6px; border-radius: 50%; background: var(--line); } .dotrow i.on { background: var(--accent); }
      .acts { display: flex; align-items: center; padding: 4px 6px 0; }
      .acts button { height: 44px; padding: 0 8px; gap: 6px; font-weight: 600; font-size: 14px; }
      .acts .r { margin-left: auto; } .love { color: var(--love); }
      .text { padding: 2px 14px 0; overflow-wrap: anywhere; } .text i { font-style: normal; color: var(--accent); } .text .at { font-weight: 500; color: var(--accent); }
      .text.cut { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
      .sub2 { color: var(--dim); font-size: 13.500px; padding: 4px 14px 0; } .sub2 button { color: var(--dim); padding: 2px 0; }
      .note { text-align: center; color: var(--dim); padding: 34px 30px 20px; } .note b { display: block; color: var(--text); font-size: 17px; margin-bottom: 4px; }
      .pill { background: var(--card); border-radius: 12px; padding: 10px 16px; font-weight: 600; color: var(--text) !important; margin-top: 14px; }
      .spin { width: 26px; height: 26px; border-radius: 50%; border: 2.500px solid var(--line); border-top-color: var(--dim); margin: 24px auto; animation: r .8s linear infinite; }
      @keyframes r { to { transform: rotate(1turn); } }
      .pad { height: calc(100lvh - 100dvh + 176px); }
      .bar { position: fixed; z-index: 20; left: 50%; top: calc(100dvh - 66px); touch-action: none; transform: translate3d(-50%,0,0); width: min(300px, 76vw); height: 54px; border-radius: 27px;
        display: flex; background: color-mix(in srgb, var(--card) 78%, transparent); -webkit-backdrop-filter: blur(18px) saturate(1.5); backdrop-filter: blur(18px) saturate(1.5);
        box-shadow: 0 0 0 .5px var(--line), 0 1px 6px rgba(0,0,0,.2); transition: top .22s ease, opacity .18s ease, transform .22s cubic-bezier(.3,.7,.2,1); }   /* Safari cuts off everything lower than 12px below the bar: shadow and movement stay within that */
      .bar button { flex: 1; position: relative; color: var(--dim); } .bar button.on { color: var(--text); }
      .bar .ava { width: 28px; height: 28px; } .bar .on .ava { outline: 2px solid var(--text); outline-offset: 1.500px; }
      .bar em { position: absolute; top: 8px; left: calc(50% + 5px); min-width: 17px; height: 17px; border-radius: 9px; background: var(--love); color: #fff; font: 700 11px/17px -apple-system, sans-serif; text-align: center; padding: 0 4px; }
      .bar, .home2, .toast { translate: 0 calc(-1 * var(--lift, 0px)); }
      .bar.low { transform: translate3d(-50%, 4px, 0) scale(.94); opacity: 0; pointer-events: none; }
      .bar.off { opacity: 0; pointer-events: none; }
      .head { padding: 10px 16px 14px; } .head .row { display: flex; align-items: center; gap: 22px; } .head .ava { width: 86px; height: 86px; }
      .stat { flex: 1; display: flex; justify-content: space-between; text-align: center; font-size: 13.500px; color: var(--dim); } .stat b { display: block; font-size: 18px; color: var(--text); }
      .bio { padding-top: 12px; overflow-wrap: anywhere; } .bio > b:first-child { display: block; } .bio .known b { padding: 9px 0; } .bio a { color: var(--accent); text-decoration: none; }
      .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2px; } .grid button { position: relative; aspect-ratio: 4/5; background: var(--card); overflow: hidden; }
      .grid img { width: 100%; height: 100%; object-fit: cover; } .grid svg { position: absolute; top: 6px; right: 6px; width: 18px; height: 18px; color: #fff; filter: drop-shadow(0 0 3px rgba(0,0,0,.6)); }
      .shade { position: fixed; inset: 0; z-index: 30; background: rgba(0,0,0,.5); animation: fade .2s; }
      .sheet { position: fixed; z-index: 31; left: 0; right: 0; top: 12dvh; height: 88dvh; background: var(--bg); border-radius: 18px 18px 0 0; box-sizing: border-box; display: flex; flex-direction: column; animation: up .26s cubic-bezier(.2,.8,.2,1); }
      @keyframes up { from { transform: translateY(60%); } } @keyframes fade { from { opacity: 0; } }
      .sheet header { display: flex; align-items: center; padding: 6px 6px 6px 18px; font-weight: 650; font-size: 16px; border-bottom: .5px solid var(--line); } .sheet header button { margin-left: auto; width: 44px; height: 44px; }
      .sheet .in { flex: 1; overflow-y: auto; overscroll-behavior: contain; padding: 6px 0 20px; }
      .sheet::before { content: ''; position: absolute; top: 5px; left: 50%; width: 36px; height: 4px; margin-left: -18px; border-radius: 2px; background: var(--line); }
      .com { display: flex; align-items: flex-start; gap: 11px; padding: 9px 16px; } .com .ava { width: 34px; height: 34px; } .com small { color: var(--dim); font-size: 12.500px; } .com div { min-width: 0; overflow-wrap: anywhere; }
      .com .at, .com i { font-style: normal; font-weight: 500; color: var(--accent); }
      .write { border-top: .5px solid var(--line); padding: 10px 16px calc(12px + env(safe-area-inset-bottom)); } .write button { width: 100%; justify-content: flex-start; background: var(--card); border-radius: 20px; padding: 10px 16px; color: var(--dim); }
      #cover { position: fixed; z-index: 60; left: 0; right: 0; height: 60px; touch-action: none; } #cover[hidden] { display: none; }
      .story { position: fixed; inset: 0; z-index: 40; background: #000; color: #fff; user-select: none; -webkit-user-select: none; touch-action: none; animation: fade .18s; }
      .story .media { position: absolute; inset: 0; height: 100dvh; } .story .media img, .story .media video { width: 100%; height: 100%; object-fit: contain; }
      .story .bars { position: absolute; left: 10px; right: 10px; top: 8px; display: flex; gap: 4px; } .story .bars i { flex: 1; height: 2.500px; border-radius: 2px; background: rgba(255,255,255,.35); overflow: hidden; } .story .bars u { display: block; height: 100%; width: 0; background: #fff; }
      .story .by { position: absolute; left: 12px; right: 4px; top: 18px; display: flex; align-items: center; gap: 9px; text-shadow: 0 0 6px rgba(0,0,0,.6); } .story .by .ava { width: 34px; height: 34px; } .story .by small { opacity: .75; } .story .by button { width: 44px; height: 44px; } .story .by .who { width: auto; min-width: 0; gap: 9px; color: inherit; text-shadow: inherit; } .story .by .who b { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .story .by .sp { margin-left: auto; }
      .toast { position: fixed; z-index: 60; left: 50%; top: calc(100dvh - 86px); transform: translate(-50%, -100%); background: var(--text); color: var(--bg); padding: 10px 16px; border-radius: 12px; font-size: 14px; max-width: 84vw; text-align: center; animation: fade .2s; }
      .menu { position: fixed; z-index: 31; left: 50%; bottom: auto; top: 50%; transform: translate(-50%,-50%); width: min(290px, 80vw); background: var(--card); border-radius: 16px; overflow: hidden; } .menu button { width: 100%; padding: 15px 18px; justify-content: flex-start; } .menu button + button { border-top: .5px solid var(--line); }
      .row { display: flex; align-items: center; gap: 13px; width: 100%; padding: 9px 16px; text-align: left; justify-content: flex-start; min-height: 64px; }
      .row .ava { width: 50px; height: 50px; } .row .t { flex: 1; min-width: 0; line-height: 1.32; } .row .t > * { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .row b { font-weight: 620; } .row small { color: var(--dim); font-size: 13.500px; } .row .new { color: var(--text); font-weight: 620; } .row u { width: 9px; height: 9px; border-radius: 50%; background: var(--accent); flex: none; } .row u.several { width: auto; min-width: 20px; height: 20px; border-radius: 10px; padding: 0 6px; box-sizing: border-box; color: #fff; font: 700 12px/20px -apple-system, sans-serif; text-align: center; text-decoration: none; }
      .row .wrap > * { white-space: normal; } .row .sq { width: 46px; height: 46px; border-radius: 6px; object-fit: cover; flex: none; background: var(--card); } .row .duo { position: relative; width: 50px; height: 50px; flex: none; }
      .duo .ava { position: absolute; width: 34px; height: 34px; } .duo .ava + .ava { right: 0; bottom: 0; border: 2px solid var(--bg); width: 36px; height: 36px; } .row .hash { width: 50px; height: 50px; border-radius: 50%; background: var(--card); display: grid; place-items: center; font-size: 22px; flex: none; }
      .sec { font-weight: 680; font-size: 16px; padding: 18px 16px 6px; }
      .find { flex: 1; display: flex; align-items: center; gap: 8px; background: var(--card); border-radius: 12px; height: 38px; padding: 0 10px; margin-right: 8px; } .find svg { width: 19px; height: 19px; color: var(--dim); flex: none; }
      .find input { all: unset; flex: 1; min-width: 0; font-size: 16px; color: var(--text); } .find input::placeholder { color: var(--dim); } .find input::-webkit-search-cancel-button { display: none; } .find button { width: 28px; height: 28px; }
      .high { display: flex; gap: 16px; overflow-x: auto; padding: 4px 16px 16px; scrollbar-width: none; } .high::-webkit-scrollbar { display: none; } .high button { flex: none; width: 66px; flex-direction: column; gap: 6px; font-size: 12px; } .high .ava { width: 64px; height: 64px; outline: 1.500px solid var(--line); outline-offset: 2.500px; } .high span { max-width: 68px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .two { display: flex; gap: 8px; padding-top: 14px; } .two .pill { flex: 1; margin: 0; padding: 9px 10px; } .pill.main { background: var(--accent); color: #fff !important; } .stat button { display: block; text-align: center; }
      #app > #thread { min-height: 0; } #thread { position: fixed; inset: 0; overflow-x: hidden; overflow-y: auto; overscroll-behavior: contain; background: var(--bg); scrollbar-width: none; } #thread::-webkit-scrollbar { display: none; }   /* scrolls by itself: under Safari's buttons, below everything fixed, the page would show through */
      #thread .top { gap: 10px; } #thread .top .ava { width: 32px; height: 32px; } .chat { display: flex; flex-direction: column; justify-content: flex-end; box-sizing: border-box; min-height: calc(100% - 49px); padding: 10px 12px calc(var(--field, 78px) + 8px); }
      .day { text-align: center; color: var(--dim); font-size: 12px; padding: 16px 0 8px; } .m { display: flex; align-items: flex-end; gap: 8px; margin-top: 2px; max-width: 82%; position: relative; } .m.first { margin-top: 10px; } .m .ava { width: 26px; height: 26px; } .m .gap { width: 26px; flex: none; }
      .m p { margin: 0; padding: 8px 13px; border-radius: 19px; background: var(--card); overflow-wrap: anywhere; min-width: 0; } .m p i { font-style: normal; } .m.me { align-self: flex-end; } .m.me p { background: var(--accent); color: #fff; } .m.me .at { color: #fff; }
      .m p.big { background: none; font-size: 40px; line-height: 1.15; padding: 0 4px; } .m .shot { display: block; border-radius: 16px; overflow: hidden; background: var(--card); max-width: 210px; } .m .shot img { width: 210px; max-height: 280px; object-fit: cover; } .m .shot span { display: block; padding: 9px 13px; font-size: 14px; }
      .m p.gone { background: none; border: 1px solid var(--line); color: var(--dim); font-size: 14px; }
      .m .heart { position: absolute; bottom: -17px; right: 8px; font-size: 13px; background: var(--card); border: 2px solid var(--bg); border-radius: 12px; padding: 1px 6px; } .m:not(.me) .heart { right: auto; left: 44px; } .m.loved { margin-bottom: 18px; } .m .by { font-size: 11.500px; color: var(--dim); padding: 6px 0 2px 46px; }
      .com .side { margin-left: auto; flex: none; } .com .side button { width: 36px; height: 36px; flex-direction: column; font-size: 11px; color: var(--dim); } .com .side svg { width: 16px; height: 16px; } .com .side .love { color: var(--love); } .com.kid { padding-left: 61px; } .com.kid .ava { width: 26px; height: 26px; } .com .more { color: var(--dim); font-size: 13px; padding: 5px 0 2px; } .com .more + .more { margin-left: 14px; } .com .more, .sec button, .com .at, .bio .at, .text .at, .tagged { position: relative; } .com .more::after, .sec button::after, .com .at::after, .bio .at::after, .text .at::after, .tagged::after { content: ''; position: absolute; inset: -8px -5px; }
      .bar .dot, .top .dot { position: absolute; top: 9px; left: calc(50% + 6px); width: 9px; height: 9px; border-radius: 50%; background: var(--love); border: 2px solid var(--bg); } .top button { position: relative; }
      .menu p { margin: 0; padding: 16px 18px 12px; color: var(--dim); font-size: 14px; } .menu .red { color: var(--love); }
      .mb { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; min-width: 0; } .m.me .mb { align-items: flex-end; } .day.info { padding: 8px 30px; } .seen { align-self: flex-end; color: var(--dim); font-size: 12px; padding: 4px 4px 0; }
      .tile { display: block; width: min(232px, 60vw); border-radius: 18px; overflow: hidden; background: var(--card); color: var(--text); text-decoration: none; text-align: left; } .tile.busy { opacity: .6; } .tile .cap { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; margin: 9px 13px; font-size: 14px; line-height: 1.35; overflow-wrap: anywhere; }
      .tile .cap.top1 { display: flex; align-items: center; gap: 8px; margin: 9px 12px; } .tile .cap.top1 b { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 620; } .m .tile .ava { width: 26px; height: 26px; }
      .pix, .pics button { display: block; position: relative; width: 100%; overflow: hidden; background: var(--line); } .pix img, .pics img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; } .pix .big { opacity: 0; transition: opacity .25s; } .pix .big.in { opacity: 1; }
      .tri { position: absolute; inset: 0; margin: auto; width: 52px; height: 52px; border-radius: 50%; background: rgba(0,0,0,.45); color: #fff; display: grid; place-items: center; } .tri svg { width: 28px; height: 28px; margin: 0; }
      .pics { width: min(232px, 60vw); border-radius: 18px; overflow: hidden; } .pics.many { display: grid; grid-template-columns: 1fr 1fr; gap: 2px; } .stick { width: 150px; height: auto; object-fit: contain; }
      .voice { display: flex; align-items: center; gap: 10px; background: var(--card); border-radius: 22px; padding: 4px 16px 4px 4px; min-width: 190px; } .m.me .voice { background: var(--accent); color: #fff; } .voice button { width: 38px; height: 38px; flex: none; } .voice span { flex: 1; min-width: 70px; height: 4px; border-radius: 2px; background: color-mix(in srgb, currentColor 28%, transparent); } .voice i { display: block; height: 100%; width: 0; border-radius: 2px; background: currentColor; } .voice small { font-size: 12px; max-width: 110px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .quote { max-width: 100%; color: var(--dim); font-size: 13px; padding-top: 4px; } .quote small { display: block; font-size: 11.500px; margin: 0 4px 3px; } .m.me .quote small { text-align: right; } .quote span { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; overflow: hidden; border: 1px solid var(--line); border-radius: 15px; padding: 6px 11px; overflow-wrap: anywhere; } .quote img { width: 34px; height: 44px; border-radius: 6px; object-fit: cover; float: left; margin-right: 8px; } .eye { color: var(--dim); font-size: 12px; margin: 2px 6px; }
      .look { position: fixed; inset: 0; z-index: 45; background: #000; animation: fade .18s; } .look .roll { display: flex; height: 100%; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; } .look .roll > div { flex: 0 0 100%; height: 100%; scroll-snap-align: center; display: grid; place-items: center; } .look img, .look video { max-width: 100vw; max-height: 100dvh; object-fit: contain; } .look > button { position: absolute; top: 12px; right: 8px; width: 44px; height: 44px; color: #fff; background: rgba(0,0,0,.4); border-radius: 50%; }
      .look { touch-action: pan-x; } .look .cell { position: relative; } .look .cell img, .look .cell video { position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; } .cell.ready img { display: none; }
      .look .line { position: absolute; left: 16px; right: 64px; bottom: 6px; height: 44px; touch-action: none; } .look .line::before, .look .line i { content: ''; position: absolute; left: 0; bottom: 20px; width: 100%; height: 4px; border-radius: 2px; background: rgba(255,255,255,.3); } .look .line i { background: #fff; width: 0; } .look .line.on::before, .look .line.on i { height: 8px; bottom: 18px; }
      .look .vol { width: 44px; height: 44px; right: 10px; bottom: 6px; }
      #app.film { visibility: hidden; }
      .clip [data-do="save"] { display: none; }
      .picks button svg { color: var(--dim); }
      .m .bb, .m .bb *, .m .heart { -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; }
      .shade.react { z-index: 36; } .m.lift { position: fixed; z-index: 37; margin: 0; max-width: none; pointer-events: none; } .m.lift > * { width: 100%; max-width: none; }
      .picks { position: fixed; z-index: 38; display: flex; padding: 5px 7px; border-radius: 28px; background: var(--card); box-shadow: 0 6px 26px rgba(0,0,0,.35); animation: pop .2s cubic-bezier(.2,1.3,.4,1); } .picks button { width: 45px; height: 45px; font-size: 29px; border-radius: 50%; } .picks button.on { background: var(--line); }
      .menu.copy { z-index: 38; transform: none; left: auto; width: 190px; animation: fade .2s; } @keyframes pop { from { transform: scale(.7); opacity: 0; } }
      .top .ttl { width: auto; flex: 1; justify-content: flex-start; gap: 4px; min-width: 0; } .top .ttl h1 { flex: none; } .top .ttl svg { width: 18px; height: 18px; margin-top: 4px; } .top.low { position: static; height: 46px; padding: 0 8px 6px 16px; }
      .tray .mine { position: relative; } .tray .mine .ava { outline: none; background: var(--card); width: 66px; height: 66px; } .tray .mine em { position: absolute; right: 2px; top: 46px; width: 22px; height: 22px; border-radius: 50%; background: var(--accent); color: #fff; border: 2px solid var(--bg); display: grid; place-items: center; } .tray .mine em svg { width: 13px; height: 13px; stroke-width: 3; }
      .notes button { position: relative; padding-top: 30px; } .notes button i { position: absolute; top: 0; left: 50%; transform: translateX(-50%); max-width: 84px; font-style: normal; font-size: 11.500px; line-height: 1.25; background: var(--card); border-radius: 13px; padding: 5px 9px 0; border-bottom: 5px solid var(--card); display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; z-index: 1; } .notes .ava { outline: none; }
      .who .ring .ava, .face.ring .ava { outline: 2px solid var(--ring); outline-offset: 2px; } .who .ring.seen .ava, .face.ring.seen .ava { outline-color: var(--line); } .who .dots { margin-left: auto; width: 40px; height: 40px; flex: none; }
      .acts .cnt { width: auto; min-width: 0; padding: 0 8px 0 0; margin-left: -6px; font-weight: 600; font-size: 14px; } .acts .cnt[hidden] { display: none; } .acts .did { color: var(--accent); }
      .tagged { cursor: pointer; font-style: normal; color: var(--accent); } .who2 { position: absolute; left: 10px; bottom: 10px; width: 30px; height: 30px; border-radius: 50%; background: rgba(0,0,0,.6); color: #fff; } .who2 svg { width: 16px; height: 16px; } .tg { position: absolute; transform: translate(-50%, 6px); background: rgba(0,0,0,.72); color: #fff; font-size: 13px; padding: 5px 10px; border-radius: 9px; opacity: 0; pointer-events: none; transition: opacity .15s; white-space: nowrap; } .named .tg { opacity: 1; pointer-events: auto; }
      .tabs { display: flex; border-top: .5px solid var(--line); } .tabs button { flex: 1; height: 46px; color: var(--dim); } .tabs .on { color: var(--text); box-shadow: inset 0 -1.500px 0 var(--text); } .tabs svg { width: 23px; height: 23px; } .bio a svg { width: 15px; height: 15px; display: inline-block; vertical-align: -2px; margin-right: 4px; } .bio small { color: var(--dim); } .pill svg { width: 15px; height: 15px; margin-left: 4px; } .stat button { width: auto; }
      .pair { display: flex; align-items: center; } .pair .row { flex: 1; min-width: 0; } .pill.mini { margin: 0 16px 0 0; padding: 7px 14px; font-size: 14px; flex: none; } .drop { width: 44px; height: 44px; margin-right: 6px; flex: none; color: var(--dim); } .drop svg { width: 16px; height: 16px; } .drop.busy { opacity: .3; }
      .sec button { float: right; color: var(--accent); font-size: 14px; font-weight: 600; }
      .top .pins { position: absolute; top: 100%; left: 0; right: 0; width: auto; height: 34px; padding: 0 16px; gap: 8px; justify-content: flex-start; background: var(--bg); border-top: .5px solid var(--line); border-bottom: .5px solid var(--line); font-size: 13px; color: var(--dim); } .pins svg { width: 15px; height: 15px; flex: none; } .pins span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .sheet header .sort { width: auto; margin-left: auto; padding: 0 6px; font-size: 14px; font-weight: 500; color: var(--dim); gap: 3px; } .sheet header .sort svg { width: 14px; height: 14px; } .sheet header .sort:not([hidden]) + button { margin-left: 0; }
      .boom { position: fixed; z-index: 44; font-style: normal; font-size: 46px; line-height: 1; pointer-events: none; animation: boom .7s both; } @keyframes boom { 0% { transform: translate(-50%, -50%) scale(.3); opacity: 0; } 30% { transform: translate(-50%, -50%) scale(1.15); opacity: 1; } 60% { transform: translate(-50%, -50%) scale(1); opacity: 1; } 100% { transform: translate(-50%, -90%) scale(.9); opacity: 0; } }
      .m.flash .mb { animation: flash 1.6s; } @keyframes flash { 20%, 60% { filter: brightness(1.7); } }
      .dim { position: fixed; inset: 0; z-index: 59; background: rgba(0,0,0,.5); animation: fade .2s; }
      .home2 { position: fixed; z-index: 70; left: 12px; bottom: calc(84px + env(safe-area-inset-bottom)); background: var(--accent, #3e8bff); color: #fff; font: 600 14px -apple-system, system-ui, sans-serif; padding: 9px 15px 9px 9px; border-radius: 22px; box-shadow: 0 4px 18px rgba(0,0,0,.35); gap: 2px; } .home2 svg { width: 18px; height: 18px; } .home2[hidden] { display: none; }
      .spots > * { position: absolute; z-index: 2; border-radius: 8px; } .story.lined::after { content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 100px; background: linear-gradient(transparent, rgba(0,0,0,.55)); pointer-events: none; }
      #pull { position: fixed; z-index: 4; left: 50%; top: 50px; width: 28px; height: 28px; margin-left: -14px; opacity: 0; color: var(--dim); pointer-events: none; }
      #pull svg { display: block; width: 28px; height: 28px; transform: rotate(-90deg); fill: none; stroke: currentColor; stroke-width: 2.4; stroke-linecap: round; } #pull.full { color: var(--text); }
      #hint { position: fixed; z-index: 60; left: 0; top: 45%; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; opacity: 0; background: var(--card); color: var(--dim); box-shadow: 0 2px 14px rgba(0,0,0,.35); pointer-events: none; }
      #hint.full { background: var(--accent); color: #fff; } .aside { box-shadow: -1px 0 0 var(--line), -10px 0 30px rgba(0,0,0,.3); pointer-events: none; }
      #pull.turning svg { animation: whirl .8s linear infinite; } @keyframes whirl { from { transform: rotate(-90deg); } to { transform: rotate(270deg); } }
      #edge { position: fixed; bottom: 0; left: 0; width: 1px; height: 1px; visibility: hidden; }
      .app.first > section { visibility: hidden; } #first { position: fixed; top: 0; left: 0; right: 0; padding: 0 16px; pointer-events: none; } #first h1 { height: 52px; line-height: 52px; } #first .spin { display: block; }
      .load { position: fixed; z-index: 50; top: 0; left: 0; right: 0; height: 2.500px; opacity: 0; background: linear-gradient(90deg, transparent, var(--accent), transparent); background-size: 50% 100%; background-repeat: no-repeat; }
      .load.on { opacity: 1; animation: slide 1s linear infinite; } @keyframes slide { from { background-position: -100% 0; } to { background-position: 200% 0; } }
      [hidden] { display: none !important; }
    `;
    // Styles for the old page around it
    const OUTER = `
      html[data-nx-mode="new"], html[data-nx-mode="new"] body { overflow: visible !important; overscroll-behavior-y: none !important; position: static !important; height: auto !important; background: #0b0d10 !important; }
      html[data-nx-mode="new"] body > *:not(#nx) { visibility: hidden !important; pointer-events: none !important; }
      html[data-nx-mode="new"] body > *:not(#nx) *:not([data-nx-show], [data-nx-show] *) { visibility: hidden !important; animation: none !important; transition: none !important; }
      html[data-nx-mode="new"] body > *:not(#nx) [data-nx-show] { visibility: visible !important; pointer-events: auto !important; }
      html[data-nx-mode="new"] [id^="mount_"] { position: fixed !important; left: 0; width: 100vw !important; opacity: 0 !important; z-index: -1 !important; }
      html[data-nx-mode="new"] body > div:not(#nx, [id^="mount_"]) { position: fixed !important; top: 0; left: 0; width: 100%; }   /* in the flow they would make the page longer than the screen, and it could be scrolled into nothing */
      html body > [data-nx-dead] { display: none !important; }
      html[data-nx-mode="new"], html[data-nx-mode="new"] body, #nx { touch-action: manipulation; }   /* no zooming with two quick taps, whatever lies on top at that moment */
      html[data-nx-mode="new"] body > [data-nx-top]:not([id^="mount_"]) { z-index: 60 !important; position: fixed !important; inset: 0 !important; overflow-y: auto !important; }   /* some windows lie in the flow of the page and would end up below the new interface */
      html[data-nx-mode="new"] [id^="mount_"][data-nx-top] { opacity: 1 !important; z-index: 60 !important; position: fixed !important; }
      html[data-nx-mode="new"][data-nx-tale] [id^="mount_"] { opacity: 1 !important; z-index: 41 !important; }
      html[data-nx-mode="new"] [data-nx-field] { translate: var(--nx-side, 0px) calc(var(--nx-dy, 0px) + var(--nx-pull, 0px)) !important; }
      html[data-nx-mode="new"] [data-nx-field], html[data-nx-mode="new"] [data-nx-field] * { touch-action: pan-x; }
      html[data-nx-mode="new"] [data-nx-field] :is(textarea, input, [contenteditable="true"]) { font-size: max(16px, 1em) !important; }   /* anything smaller makes Safari zoom in */
      html[data-nx-mode="new"][data-nx-type] body > [data-nx-top]:not([id^="mount_"]) { z-index: 35 !important; }
      html[data-nx-mode="new"][data-nx-type] [id^="mount_"] { opacity: 1 !important; z-index: 35 !important; }
      html[data-nx-mode="classic"] a[href="/reels/"], html[data-nx-mode="classic"] a[href^="/reels/?"] { display: none !important; }
      html[data-nx-mode="classic"] main a:has(svg[aria-label="Reel"]) { visibility: hidden !important; pointer-events: none !important; }
      html[data-nx-mode="classic"] [data-nx-gone] { display: none !important; }
      html[data-nx-mode="classic"] #nx { position: absolute; top: 0; left: 0; width: 0; height: 0; }
      @media (prefers-color-scheme: light) { html[data-nx-mode="new"], html[data-nx-mode="new"] body { background: #fff !important; } }
      html[data-nx-mode="new"][data-nx-film], html[data-nx-mode="new"][data-nx-film] body { background: #000 !important; }
      ::-webkit-scrollbar { display: none; } html[data-nx-mode="new"] { scrollbar-width: none !important; }
    `;

    let host, root, $;
    function mount() {
      const st = document.createElement('style');
      st.textContent = OUTER;
      document.head.appendChild(st);
      host = document.createElement('div');
      host.id = 'nx';
      root = host.attachShadow({ mode: 'open' });
      root.innerHTML = `<style>${CSS}</style><div id="room"></div><div class="app" id="app">
        <section id="home"><div class="top"><button class="ttl" data-do="feeds" aria-label="Choose feed"><h1>Home</h1>${ico.down}</button><button data-do="create" aria-label="Create">${ico.plus}</button><button data-do="bell" aria-label="Notifications">${ico.bell}</button><button data-do="menu" aria-label="Menu">${ico.dots}</button></div>
          <div class="tray" id="tray" hidden></div><div id="feed"></div><div id="tail"></div><div class="pad"></div></section>
        <section id="profile" hidden></section><section id="post" hidden></section><section id="people" hidden></section><section id="notes" hidden></section><section id="inbox" hidden></section><section id="thread" hidden></section>
        <section id="search" hidden><div class="top"><label class="find">${ico.search}<input id="q" type="search" placeholder="Search people and tags" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="search"><button data-do="clear" hidden aria-label="Clear">${ico.x}</button></label></div><div id="found"></div><div class="pad"></div></section></div>
        <div class="app" style="min-height:0;background:none"><div id="first" hidden><h1></h1><i class="spin"></i></div><i class="load" id="load"></i><button class="home2" id="home2" data-do="return" hidden>${ico.back}New view</button><i id="edge"></i><i id="tall"></i><i id="hint">${ico.back}</i><i id="pull"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" pathLength="100" stroke-dasharray="0 100"/></svg></i><i class="dim" id="dim" data-do="unguest" hidden></i><div id="over"></div>
        <nav class="bar" id="bar"><button data-do="home" aria-label="Home">${ico.home}</button><button data-do="search" aria-label="Search">${ico.search}</button><button data-do="chat" aria-label="Messages">${ico.chat}</button><button data-do="me" aria-label="Profile">${ico.me}</button></nav></div>`;
      document.body.appendChild(host);
      // Taps in here are none of the old page's business. It would take them for taps next to its windows and close them.
      for (const k of ['click', 'dblclick', 'pointerdown', 'pointerup', 'mousedown', 'mouseup', 'touchstart', 'touchend']) host.addEventListener(k, e => e.stopPropagation(), { passive: true });
      $ = s => root.querySelector(s);
      for (const id of ['home', 'tray', 'feed', 'tail', 'profile', 'post', 'people', 'notes', 'inbox', 'thread', 'search', 'q', 'found', 'over', 'edge', 'tall', 'bar', 'app', 'load', 'first', 'home2', 'dim', 'pull', 'hint']) el[id] = $('#' + id);
      initReact();
      root.addEventListener('load', e => { const i = e.target; if (i.classList && i.classList.contains('big')) { if (i.naturalWidth > 200) i.classList.add('in'); else i.remove(); } }, true);
      root.addEventListener('error', e => { const i = e.target; if (i.classList && i.classList.contains('big') && i.nodeName === 'IMG') i.remove(); }, true);
      root.addEventListener('click', onClick);
      reel.init();
    }

    const ava = (u, extra = '') => `<img class="ava" src="${esc(u.pic)}" alt="" loading="lazy" ${extra}>`;
    const tick = u => u.ok ? ico.ok : '';

    const ring = n => { const t = db.tray.find(x => x.name === n); return t ? 'ring' + (t.seen ? ' seen' : '') : ''; };
    function card(m) {
      const s = m.slides[0];
      const ratio = Math.min(1.91, Math.max(0.75, s.w / s.h));
      const many = m.slides.length > 1;
      // Posts by several accounts: each name opens its own profile, "2 others" shows the list
      const name = u => `<b data-user="${esc(u.name)}">${esc(u.name)}</b>${tick(u)}`;
      const more = m.with.length > 1 ? ` and <b data-do="authors">${m.with.length} others</b>` : m.with[0] ? ` and ${name(m.with[0])}` : '';
      return `<article class="post" data-code="${m.code}">
        <div class="who"><button class="${ring(m.user.name)}" ${ring(m.user.name) ? 'data-story' : 'data-user'}="${esc(m.user.name)}">${ava(m.user)}</button><div data-user="${esc(m.user.name)}">${name(m.user)}${more}<small>${esc(m.place ? m.place + ' · ' : '') + ago(m.at)}</small></div><button class="dots" data-do="postmenu" aria-label="More">${ico.dots}</button></div>
        <div class="pic" style="aspect-ratio:${ratio.toFixed(4)}"><div class="slides">${m.slides.map((x, i) => `<div class="slide" ${x.video ? `data-video="${esc(x.video)}"` : ''}>${
          `<img src="${esc(x.src)}" ${x.set ? `srcset="${esc(x.set)}" sizes="100vw"` : ''} alt="${esc(x.alt)}" decoding="async" loading="lazy">` + (x.video ? `<div class="go">${ico.play}</div>` : '') + (x.tags || []).map(t => `<button class="tg" data-user="${esc(t.name)}" style="left:${(t.x * 100).toFixed(1)}%;top:${(t.y * 100).toFixed(1)}%">${esc(t.name)}</button>`).join('')}</div>`).join('')}</div>
          ${m.slides.some(x => (x.tags || []).length) ? `<button class="who2" data-do="tags" aria-label="Tagged people">${ico.tag}</button>` : ''}${many ? `<span class="num">1/${m.slides.length}</span>` : ''}${m.slides.some(x => x.video) ? `<button class="vol" data-do="vol" aria-label="Sound">${speaker()}</button>` : ''}<div class="pop">${ico.hearted}</div></div>
        ${many ? `<div class="dotrow">${m.slides.slice(0, 12).map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')}</div>` : ''}
        <div class="acts"><button data-do="like" aria-label="Like"></button><button class="cnt" data-do="likers" aria-label="Likes"></button><button data-do="talk" aria-label="Comments">${ico.talk}<span>${m.comments ? count(m.comments) : ''}</span></button><button data-do="repost" aria-label="Repost"></button><button data-do="share" aria-label="Send">${ico.share}</button><button class="r" data-do="save" aria-label="Save"></button></div>
        ${m.text ? `<div class="text cut" data-do="grow"><b data-user="${esc(m.user.name)}">${esc(m.user.name)}</b> ${rich(m.text)}</div>` : ''}
        ${m.comments ? `<div class="sub2"><button data-do="talk">View ${m.comments === 1 ? '1 comment' : 'all ' + count(m.comments) + ' comments'}</button></div>` : ''}</article>`;
    }
    function paintActs(box, m) {
      const like = box.querySelector('[data-do="like"]'), save = box.querySelector('[data-do="save"]');
      const again = box.querySelector('[data-do="repost"]'), num = box.querySelector('[data-do="likers"]');
      const state = m.liked + '|' + m.likes + '|' + m.saved + '|' + m.reposted + '|' + m.reposts;
      if (box.dataset.state === state) return;
      box.dataset.state = state;
      like.className = m.liked ? 'love' : '';
      like.innerHTML = m.liked ? ico.hearted : ico.heart;
      num.textContent = m.likes == null ? '' : count(m.likes); num.hidden = !m.likes;
      again.className = m.reposted ? 'did' : ''; again.innerHTML = ico.again + `<span>${m.reposts ? count(m.reposts) : ''}</span>`;
      save.innerHTML = m.saved ? ico.marked : ico.mark;
    }
    function addCards(box, codes) {
      const have = new Set([...box.children].map(c => c.dataset.code));
      const fresh = codes.filter(c => !have.has(c));
      if (fresh.length) {
        const t = document.createElement('template');
        t.innerHTML = fresh.map(c => card(db.media.get(c))).join('');
        const nodes = [...t.content.children];
        box.append(...nodes);
        nodes.forEach(ready);
      }
      for (const c of box.children) paintActs(c, db.media.get(c.dataset.code));
    }
    function ready(node) {
      const strip = node.querySelector('.slides'), dots = node.querySelectorAll('.dotrow i'), num = node.querySelector('.num');
      if (num) strip.addEventListener('scroll', () => {
        const i = Math.round(strip.scrollLeft / strip.clientWidth);
        num.textContent = (i + 1) + '/' + strip.children.length;
        dots.forEach((d, k) => d.classList.toggle('on', k === Math.min(i, dots.length - 1)));
      }, { passive: true });
      node.querySelectorAll('.slide[data-video]').forEach(x => reel.seer.observe(x));
      if (node.querySelector('[data-video]')) strip.addEventListener('scroll', reel.soon, { passive: true });
      let last = 0, timer = 0;
      node.querySelector('.pic').addEventListener('click', e => {
        if (e.target.closest('button')) return;
        const v = e.target.closest('.slide[data-video]');
        if (Date.now() - last < 300) {                      // double tap
          clearTimeout(timer);
          const p = node.querySelector('.pop');
          p.classList.remove('go2'); void p.offsetWidth; p.classList.add('go2');
          if (!db.media.get(node.dataset.code).liked) act.like(node.dataset.code);
          last = 0;
          return;
        }
        last = Date.now();
        if (v) timer = setTimeout(() => { if (v.isConnected && !sheet) reel.open(v); }, 300);
      });
    }

    // ---- videos ----
    // A few players are shared by all posts. The most visible video plays, the next ones are already loading.
    // In Low Power Mode Safari blocks every player until it was used during a tap, so the first tap unlocks all of them.
    // The speaker's last choice is kept. Safari allows sound only after a touch, so until then everything is silent and says so.
    let muted = true;
    try { muted = localStorage.getItem('nx-sound') !== 'on'; } catch (e) { /* no storage */ }
    const silent = () => muted || !reel.free, speaker = () => silent() ? ico.mute : ico.sound;
    const newPlayer = () => {
      const v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.preload = 'auto';
      v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.disableRemotePlayback = true;
      return v;
    };
    const reel = {
      pool: [], near: new Set(), now: null, timer: 0, free: false, freed: 0, seer: null, full: null,

      init() {
        for (let i = 0; i < 4; i++) {
          const v = newPlayer();
          v.addEventListener('playing', () => { if (v.parentElement) v.parentElement.classList.add('playing'); });
          // Stopped somewhere in the middle: its last frame stays, not the cover, which looks as if the video had started again
          v.addEventListener('pause', () => { const x = v.parentElement; if (!x) return; x.classList.remove('playing'); if (v.paused && v.currentTime > 0) x.classList.add('still'); });
          v.addEventListener('emptied', () => { if (v.parentElement) v.parentElement.classList.remove('still'); });
          this.pool.push(v);
        }
        this.seer = new IntersectionObserver(list => {
          for (const e of list) if (e.isIntersecting) this.near.add(e.target); else { this.near.delete(e.target); e.target.classList.remove('held', 'still'); }
          this.soon();
        }, { root: el.app, rootMargin: '250% 0px 300% 0px' });
        for (const t of ['touchend', 'click']) addEventListener(t, () => this.unlock(t), true);
        document.addEventListener('visibilitychange', () => this.soon());
      },
      unlock(type) {
        if (this.free || !(navigator.userActivation ? navigator.userActivation.isActive : type === 'click')) return;
        const v = tale.node && tale.node.querySelector('video'), ran = v && !v.paused;
        this.free = true; this.freed = Date.now();
        for (const q of [...this.pool, tale.video]) if (q.paused) q.load();
        this.update();
        if (!muted) { sound(true); if (v) taleSound(v, ran); }
      },
      soon: () => { if (!reel.timer) reel.timer = setTimeout(() => { reel.timer = 0; reel.update(); }, 80); },

      // How much of a slide can be seen, from 0 to 1
      seen(x) {
        const b = x.getBoundingClientRect(), w = innerWidth;
        if (!b.height || Math.abs(b.left) > w * 0.5) return 0;
        return Math.max(0, Math.min(b.bottom, innerHeight) - Math.max(b.top, 50)) / Math.min(b.height, innerHeight - 50);
      },
      update() {
        if (this.full) return;
        const quiet = !engine.on || !!sheet || document.hidden;
        const list = quiet ? [] : [...this.near].filter(x => x.isConnected && x.offsetParent !== null)
          .map(x => ({ x, see: this.seen(x), top: x.getBoundingClientRect().top, side: Math.abs(x.getBoundingClientRect().left) })).sort((a, b) => a.top - b.top || a.side - b.side);
        for (const a of list) if (a.see < 0.2) a.x.classList.remove('held', 'still');
        const best = list.reduce((m, a) => a.see > 0.5 && (!m || a.see > m.see + 0.05) ? a : m, null);
        this.now = best ? best.x : null;
        const from = best ? best.top : 0;
        const next = list.filter(a => a.x !== this.now && a.top >= from - 1 && a.side < innerWidth * 1.5).slice(0, best ? 2 : 3).map(a => a.x);
        const want = [this.now, ...next].filter(Boolean);
        const spare = this.pool.filter(v => !want.includes(v.parentElement));
        for (const x of want) {
          let v = x.querySelector('video');
          if (!v) {
            v = spare.pop();
            if (!v) continue;
            if (v.parentElement) v.parentElement.classList.remove('playing', 'still');
            v.pause();
            x.appendChild(v);
            v.src = x.dataset.video;
          }
        }
        for (const v of this.pool) if (v.parentElement !== this.now && !v.paused) v.pause();
        if (this.now && !this.now.classList.contains('held')) this.play(this.now);
      },
      play(x) {
        const v = x.querySelector('video');
        if (!v) return;
        v.muted = silent();
        if (v.paused) { const p = v.play(); if (p) p.catch(() => { if (!muted && !v.muted) { v.muted = true; v.play().catch(() => {}); } }); }
      },
      // A tap shows the video in full screen. The player itself moves there, so it goes on where it was
      open(x) {
        let v = x.querySelector('video');
        if (!v) {
          v = this.pool.find(q => q.parentElement !== this.now) || this.pool[0];
          if (v.parentElement) v.parentElement.classList.remove('playing', 'still');
          v.src = x.dataset.video;
        }
        const img = x.querySelector('img'), card = x.closest('[data-code]'), code = card ? card.dataset.code : '';
        x.classList.remove('held', 'playing', 'still');
        const box = film(`<div class="cell">${img ? `<img src="${esc(img.currentSrc || img.src)}" alt="">` : ''}</div>`), cell = box.querySelector('.cell');
        this.full = { x, v }; this.now = cell;
        for (const q of this.pool) if (q !== v && !q.paused) q.pause();
        cell.append(v);
        controls(cell, v, code ? () => { if (!db.media.get(code).liked) act.like(code); } : null);
        this.play(cell);
      },
      back() {                                               // and back to its place in the post
        if (!this.full) return;
        const { x, v } = this.full, ran = !v.paused;
        this.full = null; this.now = null;
        if (x.isConnected && !x.querySelector('video')) { x.append(v); x.classList.toggle('held', !ran); x.classList.toggle('playing', ran); if (ran) { this.now = x; this.play(x); } } else { v.pause(); v.remove(); }
        this.soon();
      }
    };
    function sound(on) {
      const x = reel.now, now = x && x.querySelector('video'), ran = !!now && !now.paused;
      muted = !on;
      reel.pool.forEach(v => { v.muted = muted || v.parentElement !== reel.now; });
      root.querySelectorAll('.vol:not(.own)').forEach(b => { b.innerHTML = speaker(); });
      const on2 = () => { if (now.paused && now.parentElement === x && reel.now === x) reel.play(x); };
      if (ran) { on2(); setTimeout(on2, 120); }              // Safari stops a video that gets its sound back
    }

    // The speaker was tapped. If that was the very first touch, it has just brought the kept sound back: then it stays on
    function flipSound() {
      sound(muted || Date.now() - reel.freed < 700);
      try { localStorage.setItem('nx-sound', muted ? 'off' : 'on'); } catch (e) { /* no storage */ }
    }
    function taleSound(v, ran) {
      const b = tale.node.querySelector('[data-do="talevol"]');
      v.muted = silent();
      if (b) b.innerHTML = speaker();
      if (ran && v.paused) v.play().catch(() => {});
    }

    // ---- full screen ----
    const dark = on => { document.documentElement.toggleAttribute('data-nx-film', on); el.app.classList.toggle('film', on); };   // also behind Safari's buttons
    function film(html) {
      sheet = 'menu';
      el.over.innerHTML = `<div class="look"><div class="roll">${html}</div><button class="x" data-do="back" aria-label="Close">${ico.x}</button></div>`;
      dark(true);
      steps.add(() => closeSheet(true));
      const box = el.over.firstElementChild;
      let g = null;                                          // dragging down closes it
      box.addEventListener('touchstart', e => { g = e.touches.length === 1 && !e.target.closest('.line') ? { x: e.touches[0].clientX, y: e.touches[0].clientY, far: 0, on: false } : null; }, { passive: true });
      box.addEventListener('touchmove', e => {
        if (!g) return;
        const dx = e.touches[0].clientX - g.x, dy = e.touches[0].clientY - g.y;
        if (!g.on) { if (!dx && !dy) return; if (dy <= 0 || Math.abs(dx) > dy || !e.cancelable) { g = null; return; } g.on = true; dark(false); box.style.transition = 'none'; }
        if (e.cancelable) e.preventDefault();
        g.far = Math.max(0, dy);
        box.style.transform = `translateY(${g.far}px)`;
      }, { passive: false });
      const end = e => {
        const q = g; g = null;
        if (!q || !q.on) return;
        const shut = e.type === 'touchend' && q.far > 90;
        box.style.transition = 'transform .2s ease'; box.style.transform = shut ? 'translateY(100%)' : '';
        setTimeout(() => { if (!box.isConnected) return; if (shut) closeSheet(); else if (!g) { box.style.transition = ''; dark(true); } }, 200);
      };
      box.addEventListener('touchend', end); box.addEventListener('touchcancel', end);
      return box;
    }
    // A tap pauses and goes on, twice is a heart. The line at the bottom shows where the video is and can be dragged
    function controls(cell, v, heart) {
      const mine = !reel.pool.includes(v);
      cell.insertAdjacentHTML('beforeend', `<div class="go">${ico.play}</div><div class="pop">${ico.hearted}</div><div class="line"><i></i></div><button class="${mine ? 'own ' : ''}vol" aria-label="Sound">${(mine ? v.muted : silent()) ? ico.mute : ico.sound}</button>`);
      const line = cell.querySelector('.line'), vol = cell.querySelector('.vol'), pop = cell.querySelector('.pop');
      const here = () => v.parentElement === cell, run = () => { if (!here()) return; cell.classList.toggle('playing', !v.paused); if (!v.paused && v.readyState > 1) cell.classList.add('ready'); };
      const time = () => { if (here()) line.firstElementChild.style.width = 100 * v.currentTime / (v.duration || 1) + '%'; };
      const flip = () => { if (v.paused) { if (mine) v.play().catch(() => {}); else reel.play(cell); } else v.pause(); run(); };
      for (const n of ['play', 'playing', 'pause']) v.addEventListener(n, run);
      v.addEventListener('timeupdate', time); time(); run();
      let last = 0;
      cell.addEventListener('click', e => {
        if (e.target.closest('.line, button')) return;
        flip();
        if (heart && Date.now() - last < 300) { last = 0; pop.classList.remove('go2'); void pop.offsetWidth; pop.classList.add('go2'); heart(); } else last = Date.now();
      });
      vol.addEventListener('click', () => { if (mine) { v.muted = !v.muted; vol.innerHTML = v.muted ? ico.mute : ico.sound; } else flipSound(); });
      const seek = e => { const b = line.getBoundingClientRect(); if (v.duration) { v.currentTime = Math.min(.999, Math.max(0, (e.clientX - b.left) / b.width)) * v.duration; time(); } };
      line.addEventListener('pointerdown', e => { try { line.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ } line.classList.add('on'); seek(e); });
      line.addEventListener('pointermove', e => { if (line.classList.contains('on')) seek(e); });
      for (const n of ['pointerup', 'pointercancel']) line.addEventListener(n, () => line.classList.remove('on'));
    }

    // ---- screens ----
    let view = '', shown = '', sheet = '', keepY = {}, booted = false;
    function paintHome() {
      el.tray.hidden = !db.tray.length && !myName();
      const key = db.tray.map(t => t.name + t.seen).join() + (myName.pic ? 1 : 0);
      if (el.tray.dataset.key !== key) {
        el.tray.dataset.key = key;
        el.tray.innerHTML = `<button class="mine" data-do="create">${myName.pic ? `<img class="ava" src="${esc(myName.pic)}" alt="">` : '<i class="ava"></i>'}<em>${ico.plus}</em><span>Your story</span></button>` + db.tray.map(t => `<button class="${t.seen ? 'seen' : ''} ${t.close ? 'close' : ''}" data-story="${esc(t.name)}">${ava(t)}<span>${esc(t.name)}</span></button>`).join('');
      }
      addCards(el.feed, db.feed);
      soon.pump();
      if (el.feed.dataset.key !== key) {                     // rings around people who posted a story
        el.feed.dataset.key = key;
        for (const b of el.feed.querySelectorAll('.who > button:first-child')) {
          const n = b.dataset.story || b.dataset.user, c = ring(n);
          b.className = c; b.removeAttribute(c ? 'data-user' : 'data-story'); b.dataset[c ? 'story' : 'user'] = n;
        }
      }
      const older = kindNow() !== 'following', title = el.home.querySelector('h1');
      if (title.textContent !== FEEDNAME[kindNow()]) title.textContent = FEEDNAME[kindNow()] || 'Home';
      const none = kindNow() && !db.feed.length && Date.now() - feedAt > 3500;
      if (kindNow() && !db.feed.length && !none) { clearTimeout(paintHome.t); paintHome.t = setTimeout(changed, 3600); }
      el.tail.innerHTML = none ? `<div class="note"><b>Nothing here yet</b>${kindNow() === 'favorites' ? 'Posts of the people you mark as favorites show up here.<br><button class="pill" data-do="classic">Choose favorites</button>' : 'Follow people to see their posts here.'}</div>` : db.ended ? `<div class="note"><b>You've seen everything new</b>No suggestions, no ads.${older ? `<br><button class="pill" data-do="older">Show older posts</button>` : ''}</div>`
        : `<div class="spin"></div>`;
    }

    const TABS = [['', 'grid', 'Posts'], ['reposts', 'again', 'Reposts'], ['tagged', 'tag', 'Tagged']], OWN = [['', 'grid', 'Posts'], ['saved', 'mark', 'Saved'], ['tagged', 'tag', 'Tagged']];
    const bare = l => l.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
    // "Followed by": from the data, otherwise in the words of the old page, which builds that line a little later than the rest
    const knownLine = (name, k) => {
      const all = t => `<b data-list="followers/mutualOnly">${t}</b>`;
      const one = n => `<b data-user="${esc(n)}">${esc(n)}</b>`, top = k.names.slice(0, 2), rest = k.count - top.length;
      if (top.length) return `Followed by ${top.map(one).join(rest > 0 ? ', ' : ' and ')}${rest > 0 ? ` and ${all(count(rest) + ' more')}` : ''}`;
      const said = heard.name === name ? heard.text : '';
      return said ? all(esc(said)) : k.count ? `Followed by ${all(`${count(k.count)} ${k.count === 1 ? 'person' : 'people'} you follow`)}` : '';
    };
    const heard = { name: '', text: '' };
    function listenFor(name) {
      if (heard.name === name) return;
      heard.name = name; heard.text = '';
      for (const t of [0, 400, 1000, 2000, 4000, 8000]) setTimeout(() => {
        if (heard.name !== name || heard.text || profileName() !== name || (db.know.get(name) || NOBODY).names.length) return;
        heard.text = engine.knownBy(name);
        if (heard.text) changed();
      }, t);
    }
    function paintProfile(name) {
      const u = db.users.get(name), tab = tabNow(), g = db.grids.get(tab ? name + '/' + tab : name), h = db.high.get(name), mine = name === myName();
      if (!mine) listenFor(name);
      const known = mine ? '' : knownLine(name, db.know.get(name) || NOBODY);
      const key = name + tab + known + (u ? u.followed + '' + u.asked + u.followers + u.links.length : 0) + (h ? h.length : '') + (g ? g.codes.length + '' + g.more : '') + engine.loading + mine + ring(name);
      if (el.profile.dataset.key === key) return;
      el.profile.dataset.key = key;
      const links = u ? (u.links.length ? u.links : u.link ? [{ url: u.link, title: '' }] : []).filter(l => /^https?:/.test(l.url)) : [];
      const badge = m => m.pinned ? ico.pin : m.slides.length > 1 ? I('<rect x="4" y="8" width="12" height="12" rx="2"/><path d="M8 4.500h10A1.500 1.500 0 0 1 19.500 6v10"/>') : m.slides[0].video ? ico.play : '';
      el.profile.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1>${esc(name)}${u ? tick(u) : ''}</h1>${mine ? `<button data-do="create" aria-label="Create">${ico.plus}</button><button data-do="ownmenu" aria-label="Settings">${ico.gear}</button>` : `<button data-do="usermenu" aria-label="More">${ico.dots}</button>`}</div>
        ${u ? `<div class="head"><div class="row"><button class="face ${ring(name)}" ${ring(name) ? `data-story="${esc(name)}"` : 'data-do="bigface"'} aria-label="Picture"><img class="ava" src="${esc(u.pic)}" alt=""></button><div class="stat"><button data-tab=""><b>${count(u.posts)}</b>posts</button><button data-list="followers"><b>${count(u.followers)}</b>followers</button><button data-list="following"><b>${count(u.following)}</b>following</button></div></div>
          <div class="bio"><b>${esc(u.full)}</b>${u.words ? ` <small>${esc(u.words)}</small>` : ''}${u.kind ? `<br><small>${esc(u.kind)}</small>` : ''}${u.bio ? '<br>' + rich(u.bio) : ''}${links.map(l => `<br><a href="${esc(l.url)}" target="_blank" rel="noopener">${ico.link}${esc(l.title || bare(l.url))}</a>`).join('')}${known ? `<br><small class="known">${known}</small>` : ''}</div>
          <div class="two">${mine ? '<button class="pill" data-do="editme">Edit profile</button><button class="pill" data-do="archive">Archive</button>' : `<button class="pill ${u.followed || u.asked ? '' : 'main'}" data-do="follow">${u.followed ? 'Following' + ico.down : u.asked ? 'Requested' : u.followsMe ? 'Follow back' : 'Follow'}</button><button class="pill" data-do="write">Message</button>`}</div></div>` : ''}
        ${h ? `<div class="high">${h.map(x => `<button data-high="${esc(x.id)}"><img class="ava" src="${esc(x.pic)}" alt="" loading="lazy"><span>${esc(x.title)}</span></button>`).join('')}</div>` : ''}
        ${u && (mine || !u.closed || u.followed) ? `<div class="tabs">${(mine ? OWN : TABS).map(([t, i, n]) => `<button data-tab="${t}" class="${t === tab ? 'on' : ''}" aria-label="${n}">${ico[i]}</button>`).join('')}</div>` : ''}
        ${g ? `<div class="grid">${g.codes.map(c => { const m = db.media.get(c); return `<button data-open="${c}"><img src="${esc(m.slides[0].src)}" alt="" loading="lazy" decoding="async">${badge(m)}</button>`; }).join('')}</div>` : ''}
        ${!u || (g ? g.more : !u.closed || u.followed || mine) ? '<div class="spin"></div>' : g && g.codes.length ? '' : `<div class="note"><b>Nothing to see here</b>${u.closed && !u.followed && !mine ? 'This account is private.' : tab === 'saved' ? 'Posts you save show up here.' : 'No posts yet.'}</div>`}<div class="pad"></div>`;
    }

    function paintPost(code) {
      const m = db.media.get(code);
      if (!m) { el.post.dataset.code = ''; el.post.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1>Post</h1></div><div class="spin"></div>`; return; }
      el.post.classList.toggle('clip', !!engine.clip);
      if (el.post.dataset.code !== code) {
        el.post.dataset.code = code;
        el.post.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1>${esc(m.user.name)}</h1></div><div id="one"></div><div class="pad"></div>`;
      }
      addCards($('#one'), [code]);
    }

    const comment = (c, i, kid) => `<div class="com ${kid ? 'kid' : ''}" data-c="${i}"><button data-user="${esc(c.user.name)}">${ava(c.user)}</button><div><b>${esc(c.user.name)}</b>${tick(c.user)} <small>${c.draft ? 'now' : ago(c.at)}</small><br>${rich(c.text)}<br>${
      kid || c.draft ? '' : `<button class="more" data-do="answer">Reply</button>${c.replies > c.kids.length ? `<button class="more" data-do="kids">${c.kids.length ? 'More replies' : c.replies === 1 ? 'Show 1 reply' : `Show ${count(c.replies)} replies`}</button>` : ''}`}</div>${
      c.draft || kid ? '' : `<div class="side"><button data-do="clike" class="${c.liked ? 'love' : ''}" aria-label="Like">${c.liked ? ico.hearted : ico.heart}${c.likes ? count(c.likes) : ''}</button></div>`}</div>` + (c.kids || []).map(k => comment(k, i, true)).join('');
    function paintComments(code) {
      const box = db.comments.get(code);
      if (sheet !== 'c' + code) {
        sheet = 'c' + code;
        el.over.innerHTML = `<div class="shade" data-do="back"></div><div class="sheet"><header>Comments<button class="sort" data-do="sort" hidden></button><button data-do="back" aria-label="Close">${ico.x}</button></header><div class="in"></div></div>`;
        const list = el.over.querySelector('.in');
        list.addEventListener('scroll', () => moreComments(code), { passive: true });
      }
      paintSorter();
      const list = el.over.querySelector('.in');
      const key = box ? box.more + box.list.map(c => c.id + c.kids.length + c.liked + c.likes).join() : 'wait';
      if (list.dataset.key === key) return;
      list.dataset.key = key;
      list.innerHTML = !box ? '<div class="spin"></div>' : !box.list.length ? '<div class="note"><b>No comments yet</b>Be the first.</div>'
        : box.list.map((c, i) => comment(c, i)).join('') + (box.more ? '<div class="spin"></div>' : '');
      setTimeout(() => moreComments(code), 200);
    }
    function paintSorter() {
      const b = sheet[0] === 'c' && el.over.querySelector('.sort'), old = b && engine.sorter(), text = old ? flat(engine.words2(old)) : '';
      if (b && !engine.lent && b.dataset.t !== text) { b.dataset.t = text; b.hidden = !text; b.innerHTML = esc(text) + ico.down; }
    }
    const orders = new Map();                                // the old page asks only once for each order, so all of them are kept
    async function sortComments(code) {
      const b = engine.sorter(), from = b && flat(engine.words2(b));
      if (!b) return;
      await lendOut(() => engine.poke(b), { seen: (t, x) => {
        const to = flat(engine.words2(x));
        if (!to || to === from || x.closest('#nx') || !x.closest('[role="dialog"], [role="menu"]')) return;
        orders.set(code + from, db.comments.get(code));
        const had = orders.get(code + to);
        if (had) db.comments.set(code, had); else db.comments.delete(code);
        const l = el.over.querySelector('.in'); if (l) l.scrollTop = 0;
        changed();
      } });
      paintSorter();
    }
    function moreComments(code) {
      const box = db.comments.get(code), list = el.over.querySelector('.in');
      if (!list || !box || !box.more || route().view !== 'comments' || list.scrollTop + list.clientHeight < list.scrollHeight - 900) return;
      const had = box.list.length;
      engine.pull(() => box.list.length > had || !box.more, false, box);
    }

    // ---- search ----
    let asked = '', askTimer = 0, looking = 0;                 // `looking`: since when it waits for the recent searches
    const line = (u, extra = '') => `<button class="row" data-user="${esc(u.name)}">${ava(u)}<span class="t"><span><b>${esc(u.name)}</b>${tick(u)}</span><small>${esc([u.full, u.info].filter(Boolean).join(' · '))}</small></span>${extra}</button>`;
    function onType() {
      const q = el.q.value.trim();
      el.search.querySelector('[data-do="clear"]').hidden = !el.q.value;
      clearTimeout(askTimer);
      askTimer = setTimeout(async () => { if (q === asked) return; asked = q; db.search = null; db.sought = ''; paintSearch(); if (q || location.pathname !== '/explore/') await engine.type(q); if (q) recall(q); }, 220);
    }
    // Searched for before: no request goes out and no data comes in, so the answer is read from the old page
    async function recall(q) {
      for (let i = 0; i < 12; i++) {
        await sleep(i ? 300 : 700);
        if (asked !== q || db.search || db.sought) return;
        const got = engine.hits();
        if (got.users.length || got.tags.length) { db.search = got; paintSearch(); return; }
      }
    }
    // Recent searches are taken off the list only when Instagram has really deleted them. One after the other, so that each answer belongs to its tap
    let wiping = Promise.resolve();
    const going = new Set();
    function forget(name) {
      if (going.has(name)) return;
      going.add(name); work(1); paintSearch();
      wiping = wiping.then(async () => {
        const done = await engine.forget(name).catch(() => false);
        going.delete(name); work(-1);
        if (done) { db.recent = name ? db.recent.filter(u => u.name !== name) : []; lately.save(); }
        else toast(name ? `Couldn't remove ${name}` : "Couldn't clear your searches");
        paintSearch();
      });
    }
    function paintSearch() {
      const q = el.q.value.trim(), f = db.search;
      const html = !q ? (db.recent.length ? '<div class="sec">Recent<button data-do="forget">Clear all</button></div>' + db.recent.map(u => `<div class="pair">${line(u)}<button class="drop${going.has(u.name) ? ' busy' : ''}" data-drop="${esc(u.name)}" aria-label="Remove ${esc(u.name)}">${ico.x}</button></div>`).join('') : !db.gotRecent && Date.now() - looking < 8000 ? '<div class="spin"></div>' : '<div class="note"><b>Find people</b>Type a name or a tag. Only what you search for shows up here, no suggested Reels.</div>')
        : !f ? '<div class="spin"></div>'
          : (f.users.map(u => line(u)).join('') + f.tags.map(t => `<button class="row" data-tag="${esc(t.name)}"><span class="hash">#</span><span class="t"><b>#${esc(t.name)}</b><small>${t.posts ? count(t.posts) + ' posts' : ''}</small></span></button>`).join('')) || '<div class="note"><b>Nothing found</b>Try a different spelling.</div>';
      if (el.found.dataset.html !== html) { el.found.dataset.html = html; el.found.innerHTML = html; }
    }

    // ---- followers / following ----
    let wanted = '';
    function paintPeople(r) {
      const box = db.lists.get(r.path), mine = r.name === myName();
      if (el.people.dataset.path !== r.path) {
        el.people.dataset.path = r.path; el.people.dataset.key = ''; wanted = '';
        el.people.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1>${{ followers: 'Followers', following: 'Following', mutual: 'Mutual followers' }[r.kind]}</h1></div>
          <div class="top low"${r.kind === 'mutual' ? ' hidden' : ''}><label class="find">${ico.search}<input data-in="people" type="search" placeholder="Search" autocapitalize="off" autocorrect="off" spellcheck="false"></label></div><div class="all"></div>`;
      }
      const list = box ? box.list.filter(u => !wanted || (u.name + ' ' + u.full).toLowerCase().includes(wanted)) : [];
      const act = u => { const q = db.rel.get(u.pk); if (u.name === myName()) return ''; const word = mine && r.kind === 'followers' ? 'Remove' : q ? (q.on ? 'Following' : q.asked ? 'Requested' : q.me ? 'Follow back' : 'Follow') : ''; return word ? `<button class="pill mini ${/^Follow( back)?$/.test(word) ? 'main' : ''}" data-rel="${esc(u.name)}">${word}</button>` : ''; };
      const html = list.map(u => `<div class="pair">${line(u)}${act(u)}</div>`).join('') + (!box || (box.more && !wanted) ? '<div class="spin"></div>' : list.length ? '' : '<div class="note"><b>Nobody found</b></div>') + '<div class="pad"></div>';
      if (el.people.dataset.key !== html) { el.people.dataset.key = html; el.people.querySelector('.all').innerHTML = html; }
    }
    async function relate(name) {
      const u = (db.lists.get(location.pathname) || { list: [] }).list.find(x => x.name === name) || (view === 'notes' && (db.notes || []).map(x => x.who).find(x => x && x.name === name)), b = engine.rowButton(name);
      if (!u || !b) { toast("Couldn't find this row on the old page"); return; }
      const word = flat(b.textContent), q = db.rel.get(u.pk) || { on: false, asked: false };
      const plus = WORD.follow.test(word);
      const read = () => { const b = engine.rowButton(name); return b ? flat(b.textContent) : ''; };
      if (/^(remove|entfernen)$/i.test(word)) {
        await lendOut(() => { engine.poke(b); }, { wait: 1200 });
        for (let i = 0; i < 10 && read() === word; i++) await sleep(120);
        if (!read()) { const box = db.lists.get(location.pathname); box.list = box.list.filter(x => x !== u); }
        changed();
      } else if (!plus) await unfollowMenu(u, () => { engine.poke(b); }, read, 1200);
      else {
        follows(u, true, false); engine.poke(b);                   // shown right away, checked below
        let now = word;
        for (let i = 0; i < 25 && (!now || now === word); i++) { await sleep(120); now = read(); }
        if (now === word) toast("That didn't go through. Please try again.");
        if (now) follows(u, WORD.on.test(now), WORD.asked.test(now));
      }
    }

    // ---- notifications ----
    const noteText = t => esc(t).replace(/\{([^|}]*)\|[^}]*\}/g, '<b>$1</b>'), unmark = t => t.replace(/\{([^|}]*)\|[^}]*\}/g, '$1');
    // Whoever is followed already gets a button that opens the profile: on this page Instagram's own button would unfollow without asking
    const backTo = u => { const q = u && db.rel.get(u.pk); return !q ? '' : q.on || q.asked ? `<button class="pill mini" data-user="${esc(u.name)}">${q.on ? 'Following' : 'Requested'}</button>` : `<button class="pill mini main" data-rel="${esc(u.name)}">${q.me ? 'Follow back' : 'Follow'}</button>`; };
    function paintNotes() {
      const n = db.notes;
      const html = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1>Notifications</h1></div>` + (!n ? '<div class="spin"></div>'
        : (db.asks ? `<button class="row" data-do="classic"><span class="hash">${db.asks}</span><span class="t"><b>Follow requests</b><small>Tap to answer them</small></span></button>` : '') +
          (n.length ? n.map((x, i) => (x.head ? `<div class="sec">${esc(x.head)}</div>` : '') + `<div class="pair"><button class="row" data-note="${i}">${x.pic ? `<img class="${x.round ? 'ava' : 'sq'}" src="${esc(x.pic)}" alt="" loading="lazy">` : '<span class="hash">!</span>'}<span class="t wrap"><span>${noteText(x.rich)} <small style="display:inline">${ago(x.at)}</small></span></span>${x.media && x.media.src ? `<img class="sq" src="${esc(x.media.src)}" alt="" loading="lazy">` : ''}${x.fresh ? '<u></u>' : ''}</button>${backTo(x.who)}</div>`).join('') + (db.moreNotes ? '<div class="spin"></div>' : '')
            : '<div class="note"><b>All quiet</b>Likes, comments and new followers show up here.</div>')) + '<div class="pad"></div>';
      if (el.notes.dataset.key !== html) { el.notes.dataset.key = html; el.notes.innerHTML = html; }
    }
    function openNote(x) {
      const row = engine.row(unmark(x.rich));
      const user = (x.to.match(/username=([\w.]+)/) || [])[1] || (x.round && /^[\w.]+$/.test(x.name) ? x.name : '');
      const press = '[role="button"], button, a', go = (test, to) => { if (!engine.link(test) && row && row.matches(press)) row.click(); else engine.open(test, to); };
      if (x.media && x.media.id) { const c = codeOf(x.media.id); go(h => h.includes('/' + c + '/'), `/p/${c}/`); }
      else if (user) go(h => h === `/${user}/`, `/${user}/`);
      else { forced = location.pathname; paint(); const b = row && (row.matches(press) ? row : row.querySelector(press)); if (b) b.click(); }   // login warnings and the like: better answered on the real page
    }

    // ---- messages ----
    const inbox = () => [...db.threads.values()].filter(t => t.list.length && (!t.folder || /inbox|primary/i.test(t.folder))).sort((a, b) => b.at - a.at);
    const when = ms => ago(ms / 1000);
    let sought = '', everyone = false;
    function paintInbox() {
      if (!el.inbox.firstElementChild) {
        el.inbox.innerHTML = `<div class="top"><h1>Messages</h1><button data-do="compose" aria-label="New message">${I('<path d="M12 5H6.500A1.500 1.500 0 0 0 5 6.500v11A1.500 1.500 0 0 0 6.500 19h11a1.500 1.500 0 0 0 1.500-1.500V12"/><path d="m18 4 2 2-8 8-2.700.700L10 12z"/>')}</button><button data-do="inboxmenu" aria-label="More">${ico.dots}</button></div>
          <div class="top low"><label class="find">${ico.search}<input data-in="inbox" type="search" placeholder="Search chats and people" autocapitalize="off" autocorrect="off" spellcheck="false"></label></div><div class="all"></div>`;
      }
      const all = inbox().filter(t => !sought || (t.title + ' ' + t.users.map(u => u.name + ' ' + u.full).join(' ')).toLowerCase().includes(sought));
      const row = t => {
        const l = latest(t), n = unread(t), k = n && fresh(t), u = t.users;
        return `<button class="row" data-thread="${t.key}">${u.length > 1 ? `<span class="duo">${ava(u[0])}${ava(u[1])}</span>` : ava(u[0] || { pic: '' })}<span class="t"><b>${esc(t.title)}</b><small class="${n ? 'new' : ''}">${esc(l.text.replace(/\n/g, ' '))} · ${when(l.at)}</small></span>${!n ? '' : k.n > 1 ? `<u class="several">${k.n}${k.more ? '+' : ''}</u>` : '<u></u>'}</button>`;
      };
      const html = (!sought && db.bubbles.length ? `<div class="tray notes">${db.bubbles.map(n => `<button data-user="${esc(n.user.name)}"><i>${esc(n.text)}</i>${ava(n.user)}<span>${esc(n.user.name)}</span></button>`).join('')}</div>` : '')
        + (all.length ? all.map(row).join('') : sought ? '' : db.gotInbox ? '<div class="note"><b>No messages yet</b></div>' : db.slowInbox ? '<div class="note"><b>Your messages haven\'t loaded</b>They show up here as soon as they arrive.<br><button class="pill" data-do="reload">Try again</button></div>' : '<div class="spin"></div>')
        + (sought ? (everyone ? '<div class="sec">Everyone</div>' + (db.found ? db.found.filter(u => !all.some(t => t.users.length === 1 && t.users[0].name === u.name)).map(u => line(u).replace('data-user', 'data-begin')).join('') || '<div class="note"><b>Nobody found</b></div>' : '<div class="spin"></div>')
          : `<button class="row" data-do="everyone"><span class="hash">${ico.search}</span><span class="t"><b>Search everyone</b><small>Find “${esc(sought)}” on Instagram and start a chat</small></span></button>`) : '') + '<div class="pad"></div>';
      if (el.inbox.dataset.html !== html) { el.inbox.dataset.html = html; el.inbox.querySelector('.all').innerHTML = html; }
    }
    function seekPeople(q) {
      clearTimeout(seekPeople.t);
      db.found = null; paintInbox();
      seekPeople.t = setTimeout(() => { const f = engine.find().querySelector('input[type="text"], input[type="search"]'); if (f) { f.focus({ preventScroll: true }); f.click(); engine.ask(q, f); inputNow('inbox').focus({ preventScroll: true }); } }, 260);
    }
    const inputNow = n => el.app.querySelector(`input[data-in="${n}"]`);
    // Back to the normal list of chats on the old page too
    function endSeek() { if (!everyone) return; everyone = false; db.found = null; engine.ask('', engine.find().querySelector('input[type="text"], input[type="search"]')); const x = engine.find().querySelector('[aria-label="Clear search"], [aria-label="Suche löschen"]'); if (x) (x.closest('button, [role="button"]') || x).click(); const all = [...engine.find().querySelectorAll(LABEL.back.map(l => `svg[aria-label="${l}"]`).join())], b = all.length > 1 && all[all.length - 1].closest('button, [role="button"]'); if (b) b.click(); }
    async function begin(name) {                             // a chat with somebody found by searching
      const b = [...engine.find().querySelectorAll('[role="button"], button, a')].find(x => { const h = x.getBoundingClientRect().height; return h > 40 && h < 130 && x.querySelector('img') && flat(engine.said(x)).includes(name); });
      if (!b) { toast("Couldn't open a chat with " + name); return; }
      work(1); engine.poke(b);
      for (let i = 0; i < 50 && !/^\/direct\/t\//.test(location.pathname); i++) await sleep(80);
      work(-1);
      if (/^\/direct\/t\//.test(location.pathname)) { everyone = false; sought = ''; const f = inputNow('inbox'); if (f) f.value = ''; } else toast("Couldn't open a chat with " + name);
    }
    const day = ms => { const d = new Date(ms), n = new Date(), days = Math.round((new Date(n.getFullYear(), n.getMonth(), n.getDate()) - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5);
      return (days < 1 ? 'Today' : days < 2 ? 'Yesterday' : d.toLocaleDateString('en', { weekday: days < 7 ? 'long' : undefined, day: days < 7 ? undefined : 'numeric', month: days < 7 ? undefined : 'short', year: days > 300 ? 'numeric' : undefined })) + ', ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); };
    const clock = n => Math.floor(n / 60) + ':' + String(Math.round(n % 60)).padStart(2, '0');
    const ratio = (w, h, least) => Math.max(least, Math.min(1.8, w / h || 1)).toFixed(3);
    // The picture that comes with a shared post is tiny. The sharp one is laid on top as soon as it is on screen.
    function sharp(x) {
      const own = db.media.get(x.code), big = own && own.slides[0].src !== x.pic ? own.slides[0].src : x.code && x.w < 500 ? `/p/${x.code}/media/?size=l` : '';
      return `<span class="pix" style="aspect-ratio:${ratio(x.w, x.h, .72)}">${x.pic ? `<img src="${esc(x.pic)}" alt="">` : ''}${big ? `<img class="big" src="${esc(big)}" alt="" loading="lazy">` : ''}${x.reel ? `<i class="tri">${ico.play}</i>` : ''}</span>`;
    }
    function content(m) {
      const id = `data-at="${esc(m.id)}"`;
      const text = m.text ? `<p class="${m.kind === 'share' ? '' : 'bb '}${onlyEmoji(m.text) ? 'big' : ''}">${rich(m.text).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener" style="color:inherit">$1</a>')}</p>` : '';
      if (m.kind === 'share') {
        const x = m.share, cap = x.title && x.title !== x.head ? x.title : x.sub;
        const inner = `${x.head ? `<span class="cap top1">${x.icon ? `<img class="ava" src="${esc(x.icon)}" alt="">` : ''}<b>${esc(x.head)}</b></span>` : ''}${x.pic || x.code ? sharp(x) : ''}${cap || !x.head ? `<span class="cap">${esc(cap || x.name)}</span>` : ''}`;
        return (x.eye ? `<small class="eye">${esc(x.eye)}</small>` : '') + (x.link ? `<a class="bb tile" href="${esc(x.link)}" target="_blank" rel="noopener">${inner}</a>` : `<button class="bb tile" data-do="visit" ${id}>${inner}</button>`) + text;
      }
      if (m.kind === 'files') return `<div class="bb pics ${m.files.length > 1 ? 'many' : ''}">${m.files.map((x, n) => `<button data-do="look" ${id} data-n="${n}" style="aspect-ratio:${m.files.length > 1 ? 1 : ratio(x.w, x.h, .6)}"><img src="${esc(x.clip ? x.pre : x.src || x.pre)}" ${x.clip || !x.pre ? '' : `style="background:center/cover url('${esc(x.pre)}')"`} alt="" loading="lazy">${x.clip ? `<i class="tri">${ico.play}</i>` : ''}</button>`).join('')}</div>`;
      if (m.kind === 'voice') return `<div class="bb voice"><button data-do="voice" ${id} aria-label="Play">${ico.play}</button><span><i></i></span><small>${m.what === 'Voice message' ? clock(m.long) : esc(m.what)}</small></div>`;
      if (m.kind === 'sticker') return `<img class="bb stick" src="${esc(m.files[0].src || m.files[0].pre)}" alt="${esc(m.what)}" style="aspect-ratio:${ratio(m.files[0].w, m.files[0].h, .5)}">`;
      if (m.kind === 'text' || m.draft) return text;
      if (m.kind === 'gone') return `<p class="bb gone">${esc(m.what)}</p>`;
      return `<button class="bb tile" data-do="classic"><span class="cap"><b>${esc(m.what)}</b><br>Tap to see it on the old page</span></button>`;
    }
    function bubble(t, m, i) {
      const p = t.list[i - 1], n = t.list[i + 1], gap = !p || m.at - p.at > 36e5, group = t.users.length > 1;
      if (m.kind === 'note') return (gap ? `<div class="day">${day(m.at)}</div>` : '') + `<div class="day info">${esc(m.text)}</div>`;
      const first = gap || p.kind === 'note' || p.from !== m.from || p.mine !== m.mine, last = !n || n.kind === 'note' || n.from !== m.from || n.mine !== m.mine || n.at - m.at > 36e5;
      const name = id => t.users.find(x => x.id === id) || t.users[0] || { pic: '', name: '' }, u = name(m.from), q = m.quote;
      return (gap ? `<div class="day">${day(m.at)}</div>` : '') + (first && group && !m.mine ? `<div class="by">${esc(u.name)}</div>` : '') +
        `<div data-m="${esc(m.id)}" class="m ${m.mine ? 'me' : ''} ${first ? 'first' : ''} ${m.love.length ? 'loved' : ''}">${m.mine ? '' : last ? `<button data-user="${esc(u.name)}">${ava(u)}</button>` : '<span class="gap"></span>'}<div class="mb">${
          q ? `<div class="quote"><small>${m.mine ? 'You' : esc(u.full || u.name)} replied to ${q.mine ? (m.mine ? 'yourself' : 'you') : q.from === m.from ? 'themselves' : esc(name(q.from).full || name(q.from).name)}</small><span>${q.pic ? `<img src="${esc(q.pic)}" alt="">` : ''}${esc(q.text.slice(0, 160))}</span></div>` : ''}${content(m)}</div>${
          m.love.length ? `<span class="heart">${esc([...new Set(m.love)].join(''))}${m.love.length > 1 ? ' ' + m.love.length : ''}</span>` : ''}</div>`;
    }
    let atEnd = true, lastY = 0;
    // The old page's text field has a background of its own, a touch lighter than ours. In a chat everything takes on that color, so no strip shows.
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { if (el.app) el.app.style.removeProperty('--bg'); });
    function sameShade() {
      if (el.app.style.getPropertyValue('--bg')) return;
      const rgb = c => (c.match(/[\d.]+/g) || []).map(Number), ours = rgb(getComputedStyle(el.app).backgroundColor), wide = innerWidth * .9;
      const e = [engine.field, ...engine.field.querySelectorAll('div')].find(x => { const c = rgb(getComputedStyle(x).backgroundColor); return c.length > 2 && c[3] !== 0 && x.getBoundingClientRect().width > wide; });
      const c = e && rgb(getComputedStyle(e).backgroundColor);
      if (c && c.slice(0, 3).every((n, i) => Math.abs(n - ours[i]) < 12)) el.app.style.setProperty('--bg', `rgb(${c.slice(0, 3).join()})`);
    }
    const grown = new ResizeObserver(() => { if (atEnd && view === 'thread') el.thread.scrollTop = el.thread.scrollHeight; });
    function paintThread(key) {
      const t = db.threads.get(key), field = engine.typing(true);
      if (field) { el.thread.style.setProperty('--field', field + 'px'); sameShade(); }
      if (el.thread.dataset.for !== key) { el.thread.dataset.for = key; el.thread.dataset.key = ''; atEnd = true; }
      if (!t) { if (!el.thread.dataset.key) { el.thread.dataset.key = 'wait'; el.thread.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button><h1></h1></div><div class="spin"></div>`; } return; }
      const u = t.users[0] || { pic: '', name: '' }, last = t.list[t.list.length - 1];
      if (last && !last.mine) t.seen = Math.max(t.seen, last.at);
      const end = t.list.filter(m => m.kind !== 'note').pop(), saw = end && end.mine && !end.draft ? t.users.filter(x => (t.saw[x.id] || 0) >= end.at) : [];
      const state = field + '|' + t.more + '|' + saw.length + '|' + t.list.map(m => m.id + m.kind + m.love.join('') + (m.text || '').length + (m.quote ? 'q' : '')).join();
      if (el.thread.dataset.key === state) return;
      const page = el.thread, fromEnd = page.scrollHeight - page.scrollTop, first = !el.thread.querySelector('.chat');
      el.thread.dataset.key = state;
      el.thread.innerHTML = `<div class="top sub"><button data-do="back" aria-label="Back">${ico.back}</button>${ava(u)}<h1 ${t.users.length === 1 ? `data-user="${esc(u.name)}"` : 'data-do="chatinfo"'}>${esc(t.title)}</h1><button data-do="chatinfo" aria-label="Information">${ico.dots}</button></div>
        <div class="chat">${t.more ? '<div class="spin"></div>' : ''}${t.list.map((m, i) => bubble(t, m, i)).join('')}${saw.length ? `<div class="seen">${t.users.length > 1 ? 'Seen by ' + esc(saw.map(x => x.name).join(', ')) : 'Seen'}</div>` : ''}</div>`;
      paintPins();
      grown.disconnect(); grown.observe(el.thread.querySelector('.chat'));
      const sent = !first && last && last.mine && t.list.length > paintThread.n && last.id !== paintThread.id;   // you wrote something: down to it
      paintThread.n = t.list.length; paintThread.id = last && last.id;
      if (first || atEnd || sent) toEnd(); else page.scrollTop = page.scrollHeight - fromEnd;
    }
    function paintPins() {
      const top = view === 'thread' && el.thread.querySelector('.top'), old = top && top.querySelector('.pins'), text = top ? engine.pinned() : '';
      if (!top || (old ? old.dataset.t : '') === text) return;
      if (old) old.remove();
      if (text) top.insertAdjacentHTML('beforeend', `<button class="pins" data-do="pinned" data-t="${esc(text)}">${ico.pin}<span>${esc(text)}</span></button>`);
    }
    function toPinned(text) {
      const t = chatNow(), say = text.replace(/(…|\.\.\.)$/, ''), kind = /voice|sprach/i.test(text) ? 'voice' : /photo|video|foto/i.test(text) ? 'files' : /post|reel|beitrag/i.test(text) ? 'share' : '';
      const list = t ? [...t.list].reverse() : [], m = list.find(x => x.kind === 'text' && flat(x.text).startsWith(say)) || (kind && list.find(x => x.kind === kind));
      const e = m && [...el.thread.querySelectorAll('[data-m]')].find(x => x.dataset.m === m.id);
      if (!e) { toast('It is further up in this chat'); return; }
      const q = e.getBoundingClientRect();
      atEnd = false; el.thread.scrollTo({ top: el.thread.scrollTop + q.top - Math.max(100, (innerHeight - q.height) / 2), behavior: 'smooth' });
      e.classList.add('flash'); setTimeout(() => e.classList.remove('flash'), 1600);
    }
    const toEnd = () => { const go = () => { el.thread.scrollTop = el.thread.scrollHeight; }; atEnd = true; go(); requestAnimationFrame(go); };
    // New messages usually arrive as data. This also reads the newest bubbles of the old page, in case one didn't.
    function readBubbles(key) {
      const t = db.threads.get(key);
      if (!t || !t.list.length || engine.quiet) return;
      if (engine.rows().some(r => { const id = engine.idOf(r), hit = id && !t.list.some(m => m.id === id) && inThread(id); return hit && hit.t !== t; })) return;   // the old page still shows the chat before
      const seen = engine.rows().slice(-30).map(x => engine.pure(x)).filter(Boolean), mine = t.list.filter(m => m.kind === 'text' && !onlyEmoji(m.text.trim())).map(m => flat(m.text));
      const known = new Set(mine.slice(-60)), tail = mine.slice(-3).reverse(), text = seen.map(x => flat(x.text));
      // Where does what we already have end? The last three in the same order are the safest sign, otherwise the last known text
      let i = seen.length - 1;
      while (i >= 0 && !tail.every((x, n) => i - n < 0 || text[i - n] === x)) i--;
      if (i < 0) { i = seen.length - 1; while (i >= 0 && !known.has(text[i])) i--; }
      const fresh = i < 0 ? [] : seen.slice(i + 1), key2 = key + fresh.map(x => x.text).join('|');
      if (!fresh.length || readBubbles.last !== key2) { readBubbles.last = key2; return; }   // the data usually follows within a second
      for (const x of fresh) t.list.push({ id: 'page' + Date.now() + Math.random(), kind: 'text', draft: true, at: Math.max(Date.now(), t.at + 1), from: x.mine ? t.me : (t.users[0] || {}).id, mine: x.mine, text: x.text, what: '', files: [], said: [], love: [], own: '', quote: null });
      changed();
    }

    // ---- reactions: hold a message or tap it twice ----
    const SIX = ['\u2764\uFE0F', '\u{1F602}', '\u{1F62E}', '\u{1F622}', '\u{1F621}', '\u{1F44D}'];
    const WHY = ['', "Couldn't find this message on the old page", "Couldn't find the reaction button", "The emoji row didn't open", 'Instagram offers other emojis here. Hold the message again to see them', "The reaction didn't go through"];
    const shift = { at: 0, fresh: 0 };                       // when the screen last changed, and when a chat or a reel from it last appeared
    let slideOut = () => false, leaving = () => false, late = () => {};   // comments on their way out, see `tug`
    let reacting = Promise.resolve(), waiting = 0, moves = 0, swallow = false;      // swallow: the next click has already been dealt with; the next finger ends this, clicks made by scripts don't count
    const chatNow = () => db.threads.get(route().key);
    function setReaction(id, emoji) {
      const t = chatNow(), m = t && t.list.find(x => x.id === id);
      if (!m) return;
      const was = m.said, off = !!m.own && plain(m.own) === plain(emoji);
      const now = m.said = m.said.filter(q => q.who !== t.me).concat(off ? [] : { who: t.me, e: emoji });
      react2(m, t);
      changed();
      waiting++; m.wait = (m.wait || 0) + 1;
      reacting = reacting.then(async () => {
        const live = t.list.includes(m) ? m : t.list.find(x => x.mine === m.mine && flat(x.text) === flat(m.text) && Math.abs(x.at - m.at) < 6e4) || m;
        const once = () => engine.alone(async () => await engine.chatThere(t) ? engine.react(t, live, emoji) : 1).catch(() => 5);
        let code = 0, at = 0, n = 0;
        do { at = moves; code = await once(); } while (code && code < 4 && moves !== at && ++n < 4 && location.pathname.includes(t.key));      // you went out and in again meanwhile
        waiting--; m.wait--;
        if (!code) return;
        if (live.said === now) { live.said = was; react2(live, t); changed(); }
        if (location.pathname.includes(t.key)) toast(`${WHY[code]} (code ${code}).`); else if (!waiting) toast('You left the chat before the reaction went through');
      });
    }
    function openReact(id) {
      const t = chatNow(), m = t && t.list.find(x => x.id === id), node = m && [...el.thread.querySelectorAll('.m')].find(x => x.dataset.m === id);
      const b = node && node.querySelector('.bb');
      if (!b) return;
      if (!engine.offer) try { engine.offer = (localStorage.getItem('nx-emoji') || '').split(' ').filter(Boolean); } catch (e) { engine.offer = []; }
      const list = (engine.offer || []).length > 2 ? engine.offer.map(x => x === '\u2764' ? SIX[0] : x) : SIX;
      const q = b.getBoundingClientRect(), v = window.visualViewport, high = v ? v.offsetTop : 0, low = high + (v ? v.height : innerHeight);
      const top = Math.max(high + 56, Math.min(q.top - 60, low - 290)), menu = Math.min(Math.max(q.bottom + 10, top + 62), low - 156), side = m.mine ? 'right:12px' : 'left:' + Math.min(q.left, innerWidth - 12 - (list.length + 1) * 45 - 14) + 'px';
      sheet = 'menu';
      el.over.innerHTML = `<div class="shade react" data-do="back"></div><div class="m lift ${m.mine ? 'me' : ''}" data-of="${esc(id)}" data-high="${Math.round(low)}" style="left:${q.left}px;top:${q.top}px;width:${q.width}px"></div><div class="picks" style="top:${top}px;${side}">${list.map(x => `<button data-react="${esc(id)}" class="${m.own && plain(m.own) === plain(x) ? 'on' : ''}">${x}</button>`).join('')}<button data-do="allemoji" data-at="${esc(id)}" aria-label="More emojis">${I('<path d="M12 6v12M6 12h12"/>')}</button></div><div class="menu copy" style="top:${menu}px;${side}"><button data-do="answermsg" data-at="${esc(id)}">Reply</button>${m.text ? `<button data-copy="${esc(id)}">Copy</button>` : ''}<button data-do="moremsg" data-at="${esc(id)}">${m.mine ? 'Unsend, forward…' : 'Forward, report…'}</button></div>`;
      const twin = b.cloneNode(true);
      el.over.querySelector('.lift').append(twin);
    }
    // The old page's own window for sending a post to someone. You choose and press Send in there yourself.
    async function lendOut(press, more = {}) {
      if (busy.has('lend')) return true;                       // tapped twice: it is on its way
      busy.add('lend'); work(1);
      engine.onLent = () => { work(-1); engine.onLent = null; el.dim.style.zIndex = document.documentElement.hasAttribute('data-nx-type') ? 34 : ''; el.dim.hidden = !!more.find; };
      try { return await engine.borrow(press, more); } finally { if (engine.onLent) { work(-1); engine.onLent = null; } el.dim.hidden = true; busy.delete('lend'); }
    }
    const heardOf = t => { if (/^(copy link|link kopieren)$/i.test(t)) toast('Link copied'); else if (/^(send|senden|send separately|separat senden)$/i.test(t)) toast('Sent'); };
    async function sendTo(code) {
      if (await lendOut(() => engine.press(code, LABEL.send), { seen: heardOf })) return;
      const url = `https://www.instagram.com/p/${code}/`;
      if (navigator.share) navigator.share({ url }).catch(() => {}); else toast("Couldn't open the list of people");
    }
    function authors(code) {
      const m = db.media.get(code);
      sheet = 'menu';
      el.over.innerHTML = `<div class="shade" data-do="back"></div><div class="sheet"><header>Posted by<button data-do="back" aria-label="Close">${ico.x}</button></header><div class="in">${[m.user, ...m.with].map(u => line(u)).join('')}</div></div>`;
    }
    // Who liked a post, in a sheet of our own
    async function likedBy(code) {
      const b = await engine.ready(code, () => engine.icon(engine.post(code), [...LABEL.like, ...LABEL.unlike])) && engine.likesButton(code);
      if (!b) { toast("Instagram doesn't show who liked this"); return; }
      db.likers = null;
      sheet = 'menu';
      el.over.innerHTML = `<div class="shade" data-do="back"></div><div class="sheet"><header>Likes<button data-do="back" aria-label="Close">${ico.x}</button></header><div class="in"><div class="spin"></div></div></div>`;
      const mine = el.over.lastElementChild, had = new Set(engine.windows());
      engine.poke(b);
      for (let i = 0; i < 60 && !db.likers; i++) await sleep(80);
      for (const w of engine.windows()) if (!had.has(w)) await engine.dismiss(w);
      if (!mine.isConnected) return;
      mine.querySelector('.in').innerHTML = db.likers ? db.likers.map(u => line(u)).join('') || '<div class="note"><b>No likes yet</b></div>' : '<div class="note"><b>Couldn\'t load this</b></div>';
    }
    const press = (names, box) => { const b = engine.icon(box || engine.find(), names); if (!b) return false; engine.poke(b); };
    function options(list, title) {
      sheet = 'menu';
      el.over.innerHTML = `<div class="shade" data-do="back"></div><div class="menu">${title ? `<p>${esc(title)}</p>` : ''}${list.map(([d, n, c]) => `<button data-do="${d}" ${c ? `class="${c}"` : ''}>${n}</button>`).join('')}</div>`;
    }
    const goTo = path => { closeSheet(); engine.open(h => h.split('?')[0] === path, path); };
    // Shows a menu of the old page and waits until it is gone
    async function lend(id, kind) {
      const t = chatNow(), m = t && t.list.find(x => x.id === id);
      closeSheet();
      if (!m) return;
      sheet = 'menu';
      el.over.innerHTML = '<div class="shade" data-do="unlend"></div>';
      work(1);
      const mine = el.over.firstElementChild, wanted = () => mine.isConnected;   // tapped away meanwhile, or another menu is open: this one leaves it alone
      let done;
      const got = await new Promise(ok => engine.alone(async () => { const x = await engine.lend(t, m, kind, wanted).catch(() => null); ok(x); if (x) await new Promise(q => { done = q; }); }));
      work(-1);
      if (!got) { if (!wanted()) return; closeSheet(); toast("Couldn't open this. The \u22EF at the top shows the old page"); return; }
      let pick = '';
      if (kind !== 'more') got.box.addEventListener('click', e => { const b = e.target.closest('[role="button"], button'), x = b && engine.said(b).trim(); if (x && ONE.test(plain(x))) pick = x; }, true);
      const rows = engine.rows().length;
      for (let gone = 0; gone < 4 && location.pathname.includes(t.key);) { await sleep(150); gone = engine.layers().length ? 0 : gone + 1; }
      done();
      if (wanted()) closeSheet();
      if (pick) { m.said = m.said.filter(q => q.who !== t.me).concat({ who: t.me, e: pick }); react2(m, t); changed(); }
      if (kind === 'more' && m.mine) for (let i = 0; i < 12; i++) {   // taken back: gone here too
        await sleep(250);
        if (engine.rows().length < rows && (!got.row.isConnected || !got.row.querySelector('[role="article"]'))) { const n = t.list.indexOf(m); if (n >= 0) t.list.splice(n, 1); changed(); break; }
      }
    }
    // ---- photos, videos and voice messages from a chat ----
    function look(m, n) {
      const box = film(m.files.map(x => x.clip ? `<div class="cell"><video src="${esc(x.src)}" poster="${esc(x.pre)}" loop playsinline preload="metadata"></video></div>` : `<div><img src="${esc(x.src || x.pre)}" alt=""></div>`).join('')), roll = box.firstElementChild;
      const clips = [...roll.children].map(c => c.querySelector('video'));
      clips.forEach((v, i) => { if (v) controls(roll.children[i], v); });
      roll.scrollLeft = roll.clientWidth * n;
      if (clips[n]) clips[n].play().catch(() => {});
      roll.addEventListener('scroll', () => { const i = Math.round(roll.scrollLeft / roll.clientWidth); clips.forEach((v, k) => { if (v && k !== i && !v.paused) v.pause(); }); }, { passive: true });
    }
    const voice = new Audio();
    voice.at = '';
    function voiceNow() {
      for (const n of el.thread.querySelectorAll('.voice')) {
        const on = n.closest('.m').dataset.m === voice.at, b = n.querySelector('button'), play = on && !voice.paused;
        n.querySelector('i').style.width = on ? Math.min(100, voice.currentTime / (voice.duration || 1) * 100) + '%' : 0;
        if (b.dataset.on !== String(play)) { b.dataset.on = play; b.innerHTML = play ? I('<path d="M9 6v12M15 6v12"/>').replace('1.9', '3') : ico.play; }
      }
    }
    for (const k of ['play', 'pause', 'ended', 'timeupdate']) voice.addEventListener(k, voiceNow);
    voice.addEventListener('error', () => { if (voice.at) toast("Couldn't play this"); });
    function speak(m) {
      if (voice.at === m.id && !voice.paused) { voice.pause(); return; }
      if (voice.at !== m.id) { voice.at = m.id; voice.src = m.sound; }
      voice.play().catch(() => {});
    }

    function initReact() {
      let timer = 0, x = 0, y = 0, last = '', when = 0, later = 0, passing = false;
      const stop = () => clearTimeout(timer), root = el.thread.getRootNode();
      // The second of two quick taps often arrives when the first has already changed the screen, and would open whatever lies there now. So a tap
      // at the same spot right after a change doesn't count, and neither does one on a chat or on a reel from a chat that has only just appeared.
      // Counted from when the finger came down: on a busy phone the second tap is only handled much later.
      let tapped = { x: 0, y: 0, at: 0, down: 0 }, early = false, down = 0;
      const since = e => { const late = performance.now() - e.timeStamp; return Date.now() - (late > 0 && late < 1e4 ? late : 0); };
      const spot = (p, ms) => shift.at >= tapped.at && down - tapped.down < ms && Math.hypot(p.clientX - tapped.x, p.clientY - tapped.y) < 30;
      root.addEventListener('pointerdown', e => { swallow = false; down = since(e); early = down - shift.fresh < 250 && !!e.composedPath().find(q => q.classList && (q.classList.contains('chat') || q.classList.contains('post'))) && !e.composedPath().some(q => q.dataset && q.dataset.do === 'back'); }, true);
      root.addEventListener('click', e => {
        if (!e.isTrusted || !e.detail) return;               // made by a script or by a keyboard
        const again = spot(e, 400);
        if (!early && !again) { tapped = { x: e.clientX, y: e.clientY, at: Date.now(), down }; if (e.target.closest('#bar button, [data-do="back"]')) shift.cover(); return; }
        early = false; e.stopImmediatePropagation(); e.preventDefault();
      }, true);
      // Safari zooms in on such a second tap, often without telling the page about it: it takes what lies under the finger, and makes that as wide as
      // the screen. So for a moment something invisible lies there that is that wide already: once the screen has changed, and on narrow buttons at once.
      root.addEventListener('touchend', e => { if (!e.touches.length && e.cancelable && spot(e.changedTouches[0], 400)) e.preventDefault(); }, { capture: true, passive: false });
      const cover = document.createElement('i');
      cover.id = 'cover'; cover.hidden = true; root.getElementById('over').after(cover);
      shift.cover = () => {
        if (Date.now() - tapped.at > 1500) return;
        cover.style.top = tapped.y - 30 + 'px'; cover.hidden = false;
        clearTimeout(shift.t); shift.t = setTimeout(() => { cover.hidden = true; }, 450);
      };
      cover.addEventListener('click', e => { cover.hidden = true; const n = root.elementFromPoint(e.clientX, e.clientY); if (n) n.dispatchEvent(new MouseEvent('click', { bubbles: true, composed: true, cancelable: true, clientX: e.clientX, clientY: e.clientY })); });   // a tap beside the first one: meant for what is there
      root.addEventListener('click', e => { if ((swallow || leaving()) && e.isTrusted) { if (!swallow) late(e.target); swallow = false; e.stopImmediatePropagation(); e.preventDefault(); } }, true);   // letting go after holding is not a tap
      const at = e => { const n = e.target.closest('.bb, .heart, .quote'); return n && n.closest('.m[data-m]'); };
      el.thread.addEventListener('pointerdown', e => {
        const n = at(e);
        stop();
        if (!n || e.button || early) return;
        x = e.clientX; y = e.clientY;
        timer = setTimeout(() => { swallow = true; openReact(n.dataset.m); }, 380);
      });
      el.thread.addEventListener('pointermove', e => { if (Math.hypot(e.clientX - x, e.clientY - y) > 9) stop(); });
      for (const k of ['pointerup', 'pointercancel']) el.thread.addEventListener(k, stop);
      el.thread.addEventListener('contextmenu', e => { const n = at(e); if (n) { e.preventDefault(); stop(); openReact(n.dataset.m); } });
      el.thread.addEventListener('click', e => {
        const n = at(e), id = n && n.dataset.m, hot = n && e.target.closest('a, button');
        if (!n || passing) return;
        if (e.target.closest('.heart')) { openReact(id); return; }
        if (hot && (hot.dataset.do === 'voice' || (hot.nodeName === 'A' && !hot.classList.contains('tile')))) return;     // plays or opens at once
        const twice = last === id && Date.now() - when < 450;
        clearTimeout(later);
        if (hot) { e.preventDefault(); e.stopPropagation(); }
        if (twice) { last = ''; beat(id); return; }
        last = id; when = Date.now();
        if (hot) later = setTimeout(() => {                    // a photo, a reel or a post: opens only if no second tap follows
          last = '';
          const row = [...el.thread.querySelectorAll('.m[data-m]')].find(q => q.dataset.m === id);
          const b = hot.isConnected ? hot : row && (hot.nodeName === 'A' ? row.querySelector('a.tile') : row.querySelector(`[data-do="${hot.dataset.do}"]` + (hot.dataset.n ? `[data-n="${hot.dataset.n}"]` : '')));
          if (b) { passing = true; b.click(); passing = false; }
        }, 350);
      });
      const beat = id => {
        setReaction(id, SIX[0]);
        const m = chatNow() && chatNow().list.find(q => q.id === id), row = [...el.thread.querySelectorAll('.m[data-m]')].find(q => q.dataset.m === id), b = row && row.querySelector('.bb');
        if (!b || !m || !m.own) return;
        const q = b.getBoundingClientRect(), h = document.createElement('i');
        h.className = 'boom'; h.textContent = SIX[0]; h.style.left = q.left + q.width / 2 + 'px'; h.style.top = Math.max(90, Math.min(innerHeight - 160, q.top + q.height / 2)) + 'px';
        el.bar.parentElement.appendChild(h); setTimeout(() => h.remove(), 700);
      };
    }

    // ---- story viewer ----
    const tale = { key: '', i: 0, timer: 0, left: 0, node: null, held: false, marks: new Map(), video: newPlayer() };
    tale.video.loop = false;
    function openTale(key) {
      const pk = (location.pathname.match(/^\/stories\/[^/]+\/(\d+)/) || [])[1], had = db.reels.get(key), from = had && location.pathname.includes(`/${key}/`) ? had.items.findIndex(x => x.pk === pk) : 0;
      Object.assign(tale, { key, i: Math.max(0, from), held: false, owed: 0, jumps: 0, late: 0, jumped: Date.now() });
      sheet = 'story';
      el.over.innerHTML = '<div class="story"><div class="media"></div><div class="spots"></div><div class="bars"></div><div class="by"></div></div>';
      tale.node = el.over.firstElementChild;
      let sx = 0, sy = 0, st = 0;
      tale.node.addEventListener('pointerdown', e => { if (e.target.closest('button, a')) return; if (typingTale()) { document.activeElement.blur(); return; } sx = e.clientX; sy = e.clientY; st = Date.now(); hold(true); });
      tale.node.addEventListener('pointerup', e => {
        if (!st) return;
        const dx = e.clientX - sx, dy = e.clientY - sy, quick = Date.now() - st < 300;
        st = 0; hold(false);
        swallow = true;                                      // the click that follows belongs to this tap, not to whatever is under the finger by then
        if (dy > 90 && Math.abs(dx) < 90) closeTale();
        else if (Math.abs(dx) > 70) stepUser(dx < 0 ? 1 : -1);
        else if (quick) step(e.clientX < innerWidth * 0.3 ? -1 : 1, true);
      });
      tale.node.addEventListener('pointercancel', () => { st = 0; hold(false); });
      showTale();
      chase();
    }
    // Remembers the newest picture shown of each person, for the rings and for telling the old page
    function watched(r, s) {
      if (r.key.startsWith('highlight:')) return;
      const old = tale.marks.get(r.key), t = db.tray.find(x => x.name === r.key), end = s === r.items[r.items.length - 1];
      if (!old || s.at > old.at) tale.marks.set(r.key, { pk: s.pk, at: s.at });
      saw.set(r.key, end && t ? Math.max(s.at, Math.min(t.last, r.got)) : s.at);     // after the last one, nothing that was up when it was loaded is new
    }
    // Has the old page reported everything you watched of this person?
    function reported(name) {
      const m = tale.marks.get(name), r = db.reels.get(name), t = db.tray.find(x => x.name === name);
      return !m || !!(t && t.known >= m.at) || !!(r && r.items.some(x => x.at >= m.at && told.has(x.pk)));
    }
    // What a highlight is called and whose it is, from the profile's list: its own data only comes a moment after opening.
    // Opened by a link nothing is known yet. Then the name stays empty, its key is only a number.
    function highOf(key) {
      if (!key.startsWith('highlight:')) return null;
      const id = key.slice(10);
      for (const [name, list] of db.high) { const h = list.find(x => x.id === id); if (h) return { name: h.title || name, pic: (db.users.get(name) || {}).pic || '' }; }
      return { name: '', pic: '' };
    }
    function showTale() {
      clearTimeout(tale.timer);
      if (!tale.node) return;
      const r = db.reels.get(tale.key), media = tale.node.querySelector('.media');
      const who = r ? r.user : highOf(tale.key) || db.tray.find(t => t.name === tale.key) || { name: tale.key, pic: '' };
      const s = r && r.items[tale.i];
      tale.node.querySelector('.by').innerHTML = `<button class="who" data-do="taleuser">${ava(who)}<b>${esc((r && r.title) || who.name)}</b></button><small>${s ? ago(s.at) : ''}</small><span class="sp"></span>${s && s.video ? `<button data-do="talevol" aria-label="Sound">${speaker()}</button>` : ''}<button data-do="talemenu" aria-label="More">${ico.dots}</button><button data-do="taleclose" aria-label="Close">${ico.x}</button>`;
      {                                                      // where links, names and posts are in the picture
        const W = innerWidth, H = tale.node.clientHeight || innerHeight, k = s ? Math.min(W / s.w, H / s.h) : 0, w = s ? s.w * k : 0, h = s ? s.h * k : 0;
        tale.node.querySelector('.spots').innerHTML = s ? (s.spots || []).map(q => { const box = `style="left:${((W - w) / 2 + (q.x - q.w / 2) * w).toFixed(1)}px;top:${((H - h) / 2 + (q.y - q.h / 2) * h).toFixed(1)}px;width:${(q.w * w).toFixed(1)}px;height:${(q.h * h).toFixed(1)}px" aria-label="${esc(q.say)}"`; return q.link ? `<a href="${esc(q.link)}" target="_blank" rel="noopener" ${box}></a>` : `<button data-do="spot" data-kind="${q.user ? 'user' : q.open ? 'open' : 'tag'}" data-val="${esc(q.user || q.open || q.tag)}" ${box}></button>`; }).join('') : '';
      }
      if (!r) {                                              // not loaded yet: nothing may be left over from the person before
        tale.video.pause();
        tale.node.querySelector('.bars').innerHTML = '';
        media.innerHTML = '<div class="spin" style="margin-top:45dvh"></div>';
        tale.wait = true;
        return;
      }
      tale.i = Math.max(0, Math.min(tale.i, r.items.length - 1));
      tale.wait = false;
      watched(r, s);
      tale.node.querySelector('.bars').innerHTML = r.items.map((_, i) => `<i><u style="width:${i < tale.i ? 100 : 0}%"></u></i>`).join('');
      const v = s.video ? tale.video : null;
      tale.video.onended = tale.video.ontimeupdate = tale.video.onerror = null;
      if (v) { v.poster = s.src; v.src = s.video; media.replaceChildren(v); }
      else { tale.video.pause(); media.innerHTML = `<img src="${esc(s.src)}" ${s.set ? `srcset="${esc(s.set)}" sizes="100vw"` : ''} alt="${esc(s.alt)}">`; }
      if (v) { v.muted = silent(); const p = v.play(); if (p) p.catch(e => { if (e.name === 'NotAllowedError' && !v.muted && v.isConnected) { v.muted = true; v.play().catch(() => {}); } }); v.onended = () => step(1); v.ontimeupdate = () => bar(v.currentTime / (v.duration || 1)); v.onerror = () => step(1); }
      else { tale.left = 5000; run(); }
      for (const n of [r.items[tale.i + 1], r.items[tale.i + 2]]) if (n && n.src) { const im = new Image(); if (n.set) { im.sizes = '100vw'; im.srcset = n.set; } else im.src = n.src; }
    }
    const bar = f => { const u = tale.node && tale.node.querySelectorAll('.bars u')[tale.i]; if (u) u.style.width = Math.min(100, f * 100) + '%'; };
    function run() {
      const end = Date.now() + tale.left;
      const loop = () => {
        if (!tale.node || tale.held) return;
        tale.left = end - Date.now();
        bar(1 - tale.left / 5000);
        if (tale.left <= 0) step(1); else tale.timer = setTimeout(loop, 33);
      };
      clearTimeout(tale.timer); loop();
    }
    function hold(on) {
      if (!tale.node || tale.wait) return;
      if (!on && (tale.typing || engine.lent)) return;
      tale.held = on;
      const v = tale.node.querySelector('video');
      if (v) { if (on) v.pause(); else v.play().catch(() => {}); } else if (!on) run(); else clearTimeout(tale.timer);
    }
    function step(d, byHand) {
      const r = db.reels.get(tale.key);
      if (!r) { if (byHand && Date.now() - tale.moved > 250) stepUser(d); return; }
      if (tale.i + d < 0) { tale.i = 0; showTale(); return; }
      if (tale.i + d >= r.items.length) { stepUser(1); return; }
      tale.i += d; showTale();
      if (d > 0 && byHand) tale.owed++;
    }
    function stepUser(d) {
      const old = db.tray.find(t => t.name === tale.key);
      const at = db.tray.findIndex(t => t.name === tale.key), next = at < 0 ? null : db.tray[at + d];
      if (!next || (d > 0 && next.seen && !(old && old.again))) { closeTale(); return; }
      Object.assign(tale, { key: next.name, i: 0, moved: Date.now(), late: 0, jumps: 0, owed: 0 });
      showTale();
    }
    // Is the old viewer at the very same picture? Only then its reply line may be used.
    function together() {
      if (!tale.node || tale.wait || tale.owed > 0) return false;
      const r = db.reels.get(tale.key), at = location.pathname.match(/^\/stories\/([^/]+)\/(\d+)?/);
      if (!r || !at) return false;
      if (tale.key.startsWith('highlight:')) return at[2] === tale.key.slice(10) && Date.now() - (tale.pushed || 0) > 500;
      return at[1] === tale.key && (at[2] ? at[2] === r.items[tale.i].pk : tale.i === 0);     // without a number it is the first one
    }
    function taleLine() {
      const q = engine.storyLine(together());
      if (tale.node) tale.node.classList.toggle('lined', !!q);
    }
    const typingTale = () => !!(engine.told && engine.told.contains(document.activeElement) && /^(TEXTAREA|INPUT)$/.test(document.activeElement.nodeName));
    // Leaves the viewer for a profile, a post or a tag seen in it
    async function taleTo(test, path) {
      const node = tale.node;
      if (!node || node.dataset.going) return;
      node.dataset.going = '1'; node.style.pointerEvents = 'none';
      hold(true); clearTimeout(tale.timer); tale.video.pause(); tale.run = null; engine.storyLine(false);
      work(1);
      const a = engine.link(test);
      if (a) a.click(); else { engine.storyClose(); for (let i = 0; i < 25 && isStory(); i++) await sleep(60); await engine.open(test, path); }
      for (let i = 0; i < 40 && isStory(); i++) await sleep(60);
      work(-1);
      if (tale.node !== node) return;
      tale.node = null; tale.closed = 0; sheet = ''; el.over.innerHTML = '';
      changed();
    }
    // Keeps the old viewer at the same place, however fast you tap. It runs along by itself and is only pushed when it is behind,
    // so nothing counts as seen too early. If the next person isn't loaded yet, it is sent straight to them.
    async function chase() {
      const run = tale.run = {};
      const spot = n => db.tray.findIndex(t => t.name === n);
      while (tale.node && tale.run === run) {
        await sleep(110);
        if (!tale.node || tale.run !== run) return;
        if (tale.typing || engine.lent) continue;              // you are writing, or using one of its menus
        if (tale.key.startsWith('highlight:')) { if (tale.owed > 0) { tale.owed--; tale.pushed = Date.now(); await engine.storyNext(); await sleep(150); } continue; }
        const at = location.pathname.match(/^\/stories\/([^/]+)\/(\d+)?/), key = tale.key, r = db.reels.get(key);
        if (!r) {
          tale.late += 110;
          if (tale.late > 500 && Date.now() - tale.jumped > 2200) {
            if (tale.jumps++ > 2) { toast(`Couldn't load ${key}, skipping`); stepUser(1); continue; }
            tale.jumped = Date.now();
            engine.storyClose();
            for (let n = 0; n < 25 && isStory(); n++) await sleep(60);
            if (tale.node && tale.run === run) await engine.story(tale.key, true);
          }
          continue;
        }
        if (!at) continue;
        const behind = at[1] === key ? (at[2] ? r.items.findIndex(x => x.pk === at[2]) < tale.i && r.items.some(x => x.pk === at[2]) : tale.i > 0)
          : spot(at[1]) >= 0 && spot(at[1]) < spot(key);
        if (behind && at[1] !== key && !reported(at[1])) {      // it leaves a picture you watched to the end only once that is reported
          const m = tale.marks.get(at[1]), its = (db.reels.get(at[1]) || { items: [] }).items;
          if (tale.stay !== at[0]) { tale.stay = at[0]; tale.stayed = Date.now(); }
          if ((at[2] || (its[0] || {}).pk) === m.pk && Date.now() - tale.stayed < 1500) continue;
        }
        if (behind) { tale.fore = 0; await engine.storyNext(); await sleep(60); continue; }
        const n = at[1] === key && at[2] ? r.items.findIndex(x => x.pk === at[2]) : -1;
        tale.fore = n > tale.i ? (tale.fore || 0) + 110 : 0;                            // it ran ahead while you were holding or reading
        if (tale.fore > 900) { tale.fore = 0; await engine.storyPrev(); await sleep(120); }
      }
      if (!tale.node) endStory();
    }
    // After closing: the old viewer catches up with the last picture you saw and reports it, which takes about a second. A tap ends this early.
    async function settle(key) {
      const run = tale.run = {}, end = Date.now() + 2600, spot = n => db.tray.findIndex(t => t.name === n);
      while (!tale.node && tale.run === run && Date.now() < end && !reported(key)) {
        const at = location.pathname.match(/^\/stories\/([^/]+)\/(\d+)?/), its = (db.reels.get(key) || { items: [] }).items, no = pk => its.findIndex(x => x.pk === pk);
        if (at) {
          const gap = at[1] === key ? no(tale.marks.get(key).pk) - (at[2] ? no(at[2]) : 0) : spot(at[1]) >= 0 && spot(at[1]) < spot(key) ? 1 : -1;
          if (gap < 0) break;                                // it is past it already
          if (gap > 0) await engine.storyNext();
        }
        await sleep(110);
      }
    }
    async function leaveTale() {
      tale.run = {}; tale.leaving = null;                    // from here on only this closes it: pressing twice would go back one page too far
      for (let n = 0; n < 30 && isStory() && !tale.node; n++) { if (n % 8 === 0) engine.storyClose(); await sleep(50); }
    }
    // Makes sure the old viewer is really closed, even if it was just about to open
    async function endStory() {
      tale.closed = Date.now();
      for (let n = 0; n < 6 && !tale.node; n++) { engine.storyClose(); await sleep(450); }
    }
    // A tap on the name: the old viewer has a link to the profile, so "back" returns to the story
    async function taleUser() {
      const r = db.reels.get(tale.key), name = r && r.user ? r.user.name : tale.key, node = tale.node, path = `/${name}/`;
      if (!node || node.dataset.going) return;
      if (tale.key.startsWith('highlight:')) { closeTale(); return; }   // you came from that profile
      node.dataset.going = '1'; node.style.pointerEvents = 'none';
      hold(true); clearTimeout(tale.timer); tale.video.pause(); tale.run = null;
      work(1);
      let a = null;
      for (let i = 0; i < 20 && !a; i++) { a = location.pathname.startsWith(`/stories/${name}/`) && engine.link(h => h === path); if (!a) await sleep(70); }
      if (a) a.click();
      else { engine.storyClose(); for (let i = 0; i < 25 && isStory(); i++) await sleep(60); await engine.open(h => h === path, path); }
      for (let i = 0; i < 50 && location.pathname !== path; i++) await sleep(60);
      work(-1);
      if (tale.node !== node) return;
      if (location.pathname !== path) { closeTale(); return; }
      tale.node = null; tale.closed = 0; sheet = ''; el.over.innerHTML = '';
      changed();
    }
    function closeTale() {
      clearTimeout(tale.timer);
      tale.video.pause();
      tale.node = null; sheet = ''; el.over.innerHTML = '';
      engine.storyLine(false);
      tale.closed = Date.now();
      const mine = tale.leaving = settle(tale.key).then(() => { if (tale.leaving !== mine) return; tale.leaving = null; if (!tale.node) endStory(); });
      changed();
    }

    // ---- taps ----
    const toast = t => { const d = document.createElement('div'); d.className = 'toast'; d.textContent = t; el.bar.parentElement.appendChild(d); setTimeout(() => d.remove(), 2600); };
    const busy = new Set();
    const act = {
      async like(code) { await flip(code, 'liked', LABEL.like, LABEL.unlike, 1); },
      async save(code) { await flip(code, 'saved', LABEL.save, LABEL.unsave, 0); },
      // The button looks the same before and after, so the answer of the server decides
      async repost(code) {
        const m = db.media.get(code), id = code + 'repost';
        if (busy.has(id)) return;
        busy.add(id);
        const want = m.reposted = !m.reposted, t0 = Date.now();
        m.reposts = Math.max(0, m.reposts + (want ? 1 : -1)); changed();
        const old = await engine.ready(code, () => engine.reposts(code)), signs = () => (engine.reposts(code) || old || {}).signs;
        if (old && old.button) engine.poke(old.button);
        for (let i = 0; old && old.button && i < 40 && db.reposted.at < t0 && signs() === old.signs; i++) await sleep(100);
        if (db.reposted.at < t0 && old && signs() !== old.signs) db.reposted = { on: signs() > old.signs, at: Date.now() };
        if (db.reposted.at < t0) { m.reposted = !want; m.reposts += want ? -1 : 1; toast("That didn't go through. Please try again."); }
        else { if (db.reposted.on !== want) { m.reposted = db.reposted.on; m.reposts += want ? -1 : 1; } toast(m.reposted ? 'Reposted to your profile' : 'Repost removed'); }
        busy.delete(id); changed();
      }
    };
    // Shows the change at once, presses the real button, and takes it back if the old page didn't react
    async function flip(code, field, off, on, n) {
      if (busy.has(code + field)) return;
      busy.add(code + field);
      const m = db.media.get(code), now = !m[field];
      m[field] = now;
      if (n && m.likes != null) m.likes += now ? 1 : -1;
      changed();
      const ok = await engine.toggle(code, now ? off : on, now ? on : off);
      if (!ok) { m[field] = !now; if (n && m.likes != null) m.likes -= now ? 1 : -1; changed(); toast("That didn't go through. Please try again."); }
      busy.delete(code + field);
    }

    // Whether somebody is followed is shown on the profile, in lists and in notifications. A change in one place counts everywhere
    function follows(who, on, asked) {
      const q = db.rel.get(who.pk), u = db.users.get(who.name);
      if (who.pk && (q || u)) db.rel.set(who.pk, { me: q ? q.me : u.followsMe, on, asked });
      if (u) { if (u.followed !== on) u.followers += on ? 1 : -1; u.followed = on; u.asked = asked; }
      changed();
    }
    // Instagram's menu for somebody who is followed. Its own button only changes once the server has answered, so the tap on
    // "Unfollow" is shown at once and then checked. `text` reads the button of the old page
    async function unfollowMenu(who, press, text, wait) {
      const was = text();
      let left = false;
      const open = await lendOut(press, { wait, seen: t => { if (WORD.unfollow.test(t)) { left = true; follows(who, false, false); } else if (left && /^(cancel|abbrechen)$/i.test(t)) { left = false; follows(who, WORD.on.test(was), WORD.asked.test(was)); } } });
      let now = text();
      for (let i = 0; i < (left ? 50 : 10) && (!now || now === was); i++) { await sleep(120); now = text() || now; }
      if (now && (open || now !== was)) follows(who, WORD.on.test(now), WORD.asked.test(now));
      if (left && now === was) toast("That didn't go through. Please try again.");
      return open || now !== was;
    }
    async function setFollow(u, on) {
      if (busy.has('f' + u.name)) return;
      busy.add('f' + u.name);
      const was = [u.followed, u.asked];
      follows(u, on && !u.closed, on && u.closed);
      if (!await engine.follow(u.name, on)) { follows(u, ...was); toast("That didn't go through. Please try again."); }
      busy.delete('f' + u.name);
    }

    const ME = () => 'nx-me-' + ((document.cookie.match(/ds_user_id=(\d+)/) || [])[1] || '');
    const myName = () => {
      if (myName.v) return myName.v;
      const reels = engine.find() && engine.link(h => h === '/reels/');
      let row = reels;
      while (row && row.parentElement && row.querySelectorAll('a[href]').length < 4) row = row.parentElement;
      const all = row ? [...row.querySelectorAll('a[href]')] : [];
      const a = all[all.length - 1], n = a && (a.getAttribute('href').match(/^\/([\w.]+)\/$/) || [])[1];
      if (n && !FIXED.test(n)) { if (myName.v !== n) try { localStorage.setItem(ME(), n); } catch (e) { /* no storage */ } myName.v = n; const im = a.querySelector('img'); if (im) myName.pic = im.currentSrc || im.src; }
      return myName.v || '';
    };

    const TAB = {
      home: () => isHome() ? win.to({ top: 0, behavior: 'smooth' }) : engine.open(h => h === '/', '/'),
      search: () => engine.open(h => h === '/explore/', '/explore/'),
      chat: () => engine.open(h => h.startsWith('/direct/inbox'), '/direct/inbox/'),
      me: () => { let n = myName(); if (!n) try { n = localStorage.getItem(ME()); } catch (e) { /* no storage */ }      // opened on the messages: no button bar to read it from
        if (n) engine.open(h => h === `/${n}/`, `/${n}/`); }
    };

    // Opened anew: from Instagram's home page on to the last tab, with its own button. So Home is loaded already and one step back.
    first.go = async function () {
      const until = Date.now() + 8000, is = { search: h => h === '/explore/', chat: h => h.startsWith('/direct/inbox'), me: h => h === `/${myName()}/` };
      if (!this.want) return;
      work(1);
      while (this.want && isHome() && Date.now() < until) {
        const a = engine.link(is[this.want]);
        if (a) a.click();
        for (let i = 0; i < (a ? 20 : 1) && this.want && isHome(); i++) await sleep(50);      // a tap that came too early is repeated
      }
      this.want = ''; work(-1); paint();
    };

    async function onClick(e) {
      const t = e.composedPath().find(x => x.dataset && (x.dataset.do || x.dataset.user || x.dataset.open || x.dataset.story || x.dataset.thread || x.dataset.note || x.dataset.list || x.dataset.high || x.dataset.tag || x.dataset.tab !== undefined || x.dataset.rel || x.dataset.drop || x.dataset.begin || x.dataset.react || x.dataset.copy));
      if (!t) return;
      if (goBack.wait) return;                               // on the way out of a chat
      const box = t.closest('.post'), code = box && box.dataset.code, d = t.dataset;
      if (tale.leaving && !tale.node && isStory()) await leaveTale();
      if (d.story) { openTale(d.story); if (isHome()) engine.story(d.story); else if (profileName() === d.story) engine.face(d.story); else { engine.open(h => h === `/${d.story}/`, `/${d.story}/`); for (let i = 0; i < 60 && profileName() !== d.story; i++) await sleep(60); await sleep(500); engine.face(d.story); } return; }
      if (d.react) { closeSheet(); setReaction(d.react, t.textContent); return; }
      if (d.copy) { const m = chatNow().list.find(x => x.id === d.copy); closeSheet(); navigator.clipboard.writeText(m.text).then(() => toast('Copied'), () => toast("Couldn't copy")); return; }
      if (d.do === 'spot') { const v = d.val; if (d.kind === 'user') taleTo(h => h === `/${v}/`, `/${v}/`); else if (d.kind === 'open') taleTo(h => h.includes(`/${v}/`), `/p/${v}/`); else taleTo(h => h.startsWith(`/explore/tags/${v}`), `/explore/tags/${v}/`); return; }
      if (d.rel) { await relate(d.rel); return; }
      if (d.begin) { begin(d.begin); return; }
      if (d.tab !== undefined) { const p = `/${profileName()}/` + (d.tab ? d.tab + '/' : ''); if (location.pathname !== p) engine.open(h => h === p, p); return; }
      if (d.drop) { forget(d.drop); return; }
      if (d.user) { if (sheet === 'menu') closeSheet(); if (d.user !== profileName() || tabNow()) { const row = t.closest('[data-m]'), chat = row && chatNow(), m = chat && chat.list.find(x => x.id === row.dataset.m); engine.open(h => h === `/${d.user}/`, `/${d.user}/`, m ? { id: m.id, of: chat, m } : code); } return; }
      if (d.open) { delete keepY['post' + d.open]; const g = db.grids.get(gridKey(tabNow())); engine.open(h => h.includes(`/${d.open}/`), `/p/${d.open}/`, g ? g.codes.indexOf(d.open) / g.codes.length : 0); return; }
      if (d.thread) { if (engine.entering) return; work(1); await engine.thread(db.threads.get(d.thread)); work(-1); return; }
      if (d.note) { openNote(db.notes[d.note]); return; }
      if (d.list) { const p = `/${profileName()}/${d.list}`; engine.open(h => h.replace(/\/$/, '') === p, /mutual/.test(p) ? p : p + '/'); return; }
      if (d.high) { openTale('highlight:' + d.high); engine.open(h => h.includes('/stories/highlights/' + d.high), `/stories/highlights/${d.high}/`); return; }
      if (d.tag) { const p = `/explore/tags/${d.tag}/`; engine.open(h => h.startsWith(p), p); return; }
      const inChat = d.at && chatNow() && chatNow().list.find(x => x.id === d.at);
      if (inChat) {
        if (d.do === 'look') look(inChat, Number(d.n) || 0);
        else if (d.do === 'voice') speak(inChat);
        else if (d.do === 'allemoji') lend(d.at, 'emoji');
        else if (d.do === 'moremsg') lend(d.at, 'more');
        else if (d.do === 'answermsg') {
          closeSheet();
          const th = chatNow(), down = () => setTimeout(() => { if (atEnd) toEnd(); }, 500);
          if (engine.answer(th, inChat)) down();             // at once, so that the keyboard may open
          else { work(1); const ok = await engine.alone(async () => await engine.chatThere(th) && await engine.reach(th, inChat) && engine.answer(th, inChat)); work(-1); if (ok) down(); else if (chatNow() === th) toast("Couldn't start a reply to this message"); }
        }
        else if (d.do === 'visit') { if (engine.visiting) return; if (inChat.share.code) delete keepY['post' + inChat.share.code]; t.classList.add('busy'); work(1); await engine.visit(chatNow(), inChat); work(-1); t.classList.remove('busy'); changed(); }
        return;
      }
      if (d.do === 'unguest') { if (engine.guests) for (const w of engine.guests()) engine.dismiss(w); return; }
      if (d.do === 'unlend') { engine.close(); closeSheet(); return; }
      const cbox = t.closest('.com'), talk = cbox && db.comments.get(route().code), c = talk && talk.list[cbox.dataset.c];
      switch (d.do) {
        case 'clear': el.q.value = ''; onType(); el.q.focus(); break;
        case 'kids': if (c && !engine.replies(c)) toast("Couldn't open the replies"); break;
        case 'answer': { const row = c && engine.comment(c), b = row && engine.words(WORD.reply, row); if (b) { b.click(); toast('Replying to ' + c.user.name); } break; }
        case 'clike': if (c) {
          const row = engine.comment(c), b = engine.icon(row, c.liked ? LABEL.unlike : LABEL.like);
          if (b) { b.click(); c.liked = !c.liked; c.likes += c.liked ? 1 : -1; changed(); } else toast("That didn't go through. Please try again.");
        } break;
        case 'compose': { const f = inputNow('inbox'); f.focus(); if (!sought) toast('Type a name to start a chat'); everyone = true; break; }
        case 'everyone': everyone = true; seekPeople(sought); break;
        case 'inboxmenu': options([['requests', 'Message requests'], ['group', 'New group chat'], ['classic', 'Show the old page']]); break;
        case 'requests': goTo('/direct/requests/'); break;
        case 'group': goTo('/direct/new/'); break;
        case 'chatinfo': {
          if (busy.has('info')) break;
          busy.add('info'); work(1);
          const at = location.pathname, th = chatNow(), here = () => location.pathname === at;
          if (th) await engine.chatThere(th, 3000);
          for (let i = 0; i < 40 && here() && !engine.icon(engine.find(), LABEL.info); i++) await sleep(60);
          work(-1); busy.delete('info');
          if (here() && !await lendOut(() => press(LABEL.info), { find: () => engine.panel().concat(engine.windows()) }) && here()) { forced = at; paint(); }
          break;
        }
        case 'feeds': options([['feed0', 'For you' + (kindNow() ? '' : ' ✓')], ['feed1', 'Following, newest first' + (kindNow() === 'following' ? ' ✓' : '')], ['feed2', 'Favorites' + (kindNow() === 'favorites' ? ' ✓' : '')]]); break;
        case 'feed0': closeSheet(); if (kindNow()) engine.feed(''); break;
        case 'feed1': closeSheet(); if (kindNow() !== 'following') engine.feed('following'); break;
        case 'feed2': closeSheet(); if (kindNow() !== 'favorites') engine.feed('favorites'); break;
        case 'postmenu': if (!await lendOut(() => engine.press(code, LABEL.more), { seen: heardOf })) toast("Couldn't open the menu"); break;
        case 'likers': likedBy(code); break;
        case 'authors': authors(code); break;
        case 'repost': act.repost(code); break;
        case 'sort': sortComments(route().code); break;
        case 'pinned': toPinned(t.dataset.t); break;
        case 'tags': t.closest('.pic').classList.toggle('named'); break;
        case 'usermenu': if (!await lendOut(() => press(LABEL.options), { seen: heardOf })) toast("Couldn't open the menu"); break;
        case 'ownmenu': options([['settings', 'Settings'], ['activity', 'Your activity'], ['archive', 'Archive'], ['swap', 'Switch profile'], ['off', 'Turn this app off']]); break;
        case 'settings': goTo('/accounts/settings/'); break;
        case 'activity': goTo('/your_activity/'); break;
        case 'archive': goTo('/archive/stories/'); break;
        case 'editme': goTo('/accounts/edit/'); break;
        case 'swap': closeSheet(); if (!await lendOut(() => { const b = [...engine.find().querySelectorAll('[role="button"], button')].find(x => x.querySelector('svg') && flat(engine.words2(x)) === myName()); if (!b) return false; engine.poke(b); })) toast("Couldn't open the list of profiles"); break;
        case 'bigface': { const u = db.users.get(profileName()); if (u) look({ files: [{ src: u.pic, pre: u.pic, clip: false }] }, 0); break; }
        case 'talemenu': hold(true); await lendOut(() => press(LABEL.menu), { seen: heardOf }); hold(false); break;
        case 'forget': el.q.blur(); options([['wipe', 'Clear all', 'red'], ['back', 'Cancel']], "Clear all recent searches? This can't be undone."); break;
        case 'wipe': closeSheet(); forget(); break;
        case 'return': comeBack(); break;
        case 'write': { const b = engine.words(WORD.message, engine.find().querySelector('main')); if (busy.has('write')) break; if (b) { const at = location.pathname; busy.add('write'); b.click(); for (let i = 0; i < 60 && location.pathname === at; i++) await sleep(50); busy.delete('write'); looked(); } else { forced = location.pathname; paint(); } break; }
        case 'follow': {
          const u = db.users.get(profileName());
          const own = () => { const m = engine.find().querySelector('main'); return engine.words(WORD.following, m) || engine.words(WORD.follow, m) || engine.words(/[^\d\s.,]\s*(following|abonniert|gefolgt)$/i, m); };
          if (u.followed && await unfollowMenu(u, () => { const b = own(); if (!b) return false; engine.poke(b); }, () => { const b = own(); return b ? flat(b.textContent) : ''; }, 1800)) { /* done in there */
          } else if (u.followed || u.asked) { sheet = 'menu'; el.over.innerHTML = `<div class="shade" data-do="back"></div><div class="menu"><p>${u.asked ? 'Take back your request to' : 'Stop following'} ${esc(u.name)}?</p><button class="red" data-do="unfollow">${u.asked ? 'Take back' : 'Unfollow'}</button><button data-do="back">Cancel</button></div>`; } else setFollow(u, true);
          break;
        }
        case 'unfollow': closeSheet(); setFollow(db.users.get(profileName()), false); break;
        case 'home': case 'search': case 'chat': case 'me': if (first.want) { first.want = ''; paint(); } closeSheet(); { const at = location.pathname, now = Date.now(); if (d.do !== 'home' && tabbed.do === d.do && tabbed.at === at && now < tabbed.until) break; tabbed = { do: d.do, at, until: now + 1200 }; if (d.do === 'chat' && at === '/direct/inbox/') break; } TAB[d.do](); break;
        case 'like': act.like(code); break;
        case 'save': act.save(code); break;
        case 'talk': opening = Date.now() + 8000; paintComments(code); work(1); if (!engine.clip) await drawn(); await openTalk(code); work(-1); break;
        case 'share': sendTo(code); break;
        case 'vol': flipSound(); break;
        case 'talevol': { const v = tale.node && tale.node.querySelector('video'), ran = v && !v.paused; flipSound(); if (v) taleSound(v, ran); break; }
        case 'taleclose': closeTale(); break;
        case 'taleuser': taleUser(); break;
        case 'grow': t.classList.remove('cut'); break;
        case 'back': if (sheet[0] === 'c' && slideOut()) break; if (!sheet && view === 'profile') { const n = profileName(); let k = 0; while (k < trail.length - 1 && trail[trail.length - 1 - k].split('/')[1] === n) k++; history.go(-Math.max(1, k)); } else if (sheet === 'menu' || (sheet[0] === 'c' && route().view !== 'comments')) { opening = 0; closeSheet(); } else if (engine.clip) { if (!steps.back()) leaveClip(); } else if (engine.visiting) { engine.visiting = null; const n = steps.list.length && history.state && history.state.nx ? 2 : 1; steps.list.length = 0; goBack(n); } else goBack(); break;
        case 'older': engine.feed('following'); break;
        case 'bell': engine.open(h => h.startsWith('/notifications'), '/notifications/'); break;
        case 'menu': sheet = 'menu'; el.over.innerHTML = '<div class="shade" data-do="back"></div><div class="menu"><button data-do="reload">Refresh</button><button data-do="settings">Settings</button><button data-do="classic">Show the old page</button><button data-do="off">Turn this app off</button></div>'; break;
        case 'reload': location.reload(); break;
        case 'create': {
          closeSheet();
          const plus = () => engine.icon(engine.find(), LABEL.create) || [...engine.find().querySelectorAll('a[href="#"], [role="button"]')].find(x => /^(create|erstellen)$/i.test(flat(x.textContent) || x.getAttribute('aria-label') || ''));
          if (!plus() && !isHome()) { engine.open(h => h === '/', '/'); for (let i = 0; i < 40 && !(isHome() && plus()); i++) await sleep(100); }
          if (!await lendOut(() => { const b = plus(); if (!b) return false; engine.poke(b); })) toast(isHome() ? "Couldn't open this" : 'Tap + on the home screen');
          break;
        }
        case 'off': try { localStorage.setItem('nx-off', '1'); } catch (x) { /* no storage */ } location.reload(); break;
        case 'classic': forced = location.pathname; closeSheet(); paint(); break;
      }
    }
    function closeSheet(stepped) {
      if (!sheet) return;
      sheet = ''; clearTimeout(tale.timer); tale.video.pause(); tale.node = null;
      if (el.over.querySelector('.look')) { shift.at = Date.now(); shift.cover(); reel.back(); dark(false); if (!stepped) steps.drop(); }
      el.over.innerHTML = '';
      reel.soon();                                           // the video underneath goes on, nothing else may happen to wake it
    }
    // Until the screen has been drawn once: the comments start to slide in before Instagram is busy building its own
    const drawn = () => new Promise(ok => { requestAnimationFrame(() => setTimeout(ok, 0)); setTimeout(ok, 80); });
    async function openTalk(code) {
      const clip = engine.clip, turn = {}, from = location.pathname;
      if (clip) {
        steps.add(leaveClip); clip.talk = true; clip.turn = turn; paint();
        await engine.closing;                                // closed and opened again quickly: first the old window has to be gone
        if (engine.clip !== clip || !clip.talk || clip.turn !== turn) return;
        clip.due = true;
      }
      if (!await engine.press(code, LABEL.comment) && (!clip || (engine.clip === clip && clip.talk)) && location.pathname === from) loadPage(`/p/${code}/comments/`);
    }
    function leaveClip() { engine.leave(); if (sheet[0] === 'c') closeSheet(); paint(); }
    let forced = '', opening = 0, tabbed = {};

    // From the old page back into the new one
    function comeBack() {
      if (forced) { forced = ''; paint(); return; }
      const i = trail.length - 1; let k = i;
      while (k >= 0 && !/^\/$|^\/direct\/inbox|^\/direct\/t\/|^\/notifications|^\/explore\/(search\/)?$/.test(trail[k]) && (FIXED.test(trail[k].split('/')[1] || 'x'))) k--;
      if (k >= 0 && k < i) history.go(k - i);
      else if (document.referrer.startsWith(location.origin)) {   // the page was loaded freshly: one further back is where you came from
        const at = location.href; history.go(-trail.length);
        setTimeout(() => { if (location.href === at) loadPage('/'); }, 1500);
      } else loadPage('/');
    }

    // ---- decides what to show ----
    function paint() {
      if (!host) return;
      if (history.scrollRestoration !== 'manual') history.scrollRestoration = 'manual';   // every screen remembers its own position
      const r = route();
      if (forced && forced !== location.pathname) forced = '';
      let v = forced ? 'classic' : r.view;
      const under = view === 'classic' || !view ? 'home' : view;
      if (v !== 'thread' && v !== 'comments' && engine.field) engine.typing(false);
      if (v === 'comments' || v === 'story') {              // sheets lie on top of the current screen
        opening = 0;
        if (v === 'comments') paintComments(r.code);
        else if (!tale.node && booted && sheet !== 'story' && Date.now() - (tale.closed || 0) > 3000) {
          const h = location.pathname.match(/highlights\/(\d+)/), who = location.pathname.split('/')[2];
          openTale(h ? 'highlight:' + h[1] : who);
        }
        v = under;
      } else if (sheet && sheet !== 'menu' && !tale.node && Date.now() > opening) closeSheet();
      if (tale.node && tale.wait && db.reels.has(tale.key)) showTale();

      if (win.long && (v === 'thread' || v === 'classic' || sheet || r.view === 'comments' || r.view === 'story')) win.change(false);
      const id = v + (v === 'profile' ? r.name || shown : v === 'post' ? r.code : v === 'thread' ? r.key : v === 'people' ? r.path : '');
      const switched = v !== view || (r.view === v && id !== shown);
      if (switched && view) keepY[shown] = win.y();
      if (v === 'classic') { if (engine.on || switched) engine.hide(false); }
      else if (!engine.on) engine.hide(true);
      el.app.hidden = v === 'classic'; $('#room').hidden = el.app.hidden;
      el.app.classList.toggle('short', r.view === 'comments' || r.view === 'story');   // behind a sheet with a text field nothing may peek out below
      el.home2.hidden = v !== 'classic';
      for (const n of ['home', 'profile', 'post', 'people', 'notes', 'inbox', 'thread', 'search']) el[n].hidden = v !== n;
      if (v === 'home') paintHome();
      if (v === 'profile' && r.view === 'profile') paintProfile(r.name);
      if (v === 'post' && r.view === 'post') paintPost(r.code);
      if (v === 'people' && r.view === 'people') paintPeople(r);
      if (v === 'notes') paintNotes();
      if (v === 'inbox') paintInbox();
      if (v === 'search') {
        if (switched && !db.gotRecent) { looking = Date.now(); lately.load(); setTimeout(paintSearch, 8050); }
        paintSearch();
      }
      if (v === 'thread' && r.view === 'thread' && !switched) paintThread(r.key);
      if (switched) {
        const old = shown;
        if (/^(inbox|thread)$/.test(v) || /^(inbox|thread)$/.test(view)) { shift.at = Date.now(); shift.fresh = (v === 'thread' ? view !== 'post' : v === 'post') ? shift.at : 0; shift.cover(); }
        view = v; if (r.view === v || v === 'classic') shown = id;
        if ((old || v !== 'home') && v !== 'thread') win.to(0, v === 'classic' ? 0 : keepY[shown] || 0);
        if (v !== 'classic' && !win.long) scrollNow(0, 1);
        if (v !== 'classic' && v !== 'home') { engine.y = 0; if (engine.on) engine.find().style.top = '0px'; }
        if (v === 'thread' && r.view === 'thread') { if (!atEnd && keepY[shown] !== undefined) el.thread.scrollTop = keepY[shown]; paintThread(r.key); }
        if (v !== 'thread') el.app.style.removeProperty('--bg');
        if (v === 'search' && location.pathname === '/explore/') setTimeout(() => engine.type(el.q.value.trim()), 60);
      }

      if (switched) { el.bar.classList.remove('low'); }
      reckon();
      reel.soon();
      // tab bar
      const p = location.pathname;
      el.bar.classList.toggle('off', (/^\/direct\/t\//.test(p) && v !== 'inbox') || !!tale.node || (sheet || '')[0] === 'c');
      const on = v === 'home' ? 'home' : p.startsWith('/explore') || v === 'search' ? 'search' : p.startsWith('/direct') ? 'chat' : v === 'profile' && r.name === myName() ? 'me' : '';
      const to = first.want;
      if (r.view !== 'comments' && r.view !== 'story') first.keep(on);
      el.app.classList.toggle('first', !!to); el.first.hidden = !to;
      if (to) el.first.firstChild.textContent = to === 'chat' ? 'Messages' : '';
      el.bar.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.do === (to || on)));
      const me = el.bar.querySelector('[data-do="me"]');
      myName();
      if (myName.pic && !me.querySelector('img')) me.innerHTML = `<img class="ava" src="${esc(myName.pic)}" alt="">`;
    }

    // The number of unread chats. Instagram's own stands in its button bar, but on its phone page that bar is missing in the messages. There we
    // count on from the last one we saw: a chat that has been read takes one off, one with news since then adds one.
    const news = { n: 0, old: null, at: 0, was: new Map(), back: 0 };
    function reckon() {
      const link = engine.find() && !/^\/direct\//.test(location.pathname) && engine.link(h => h.startsWith('/direct/inbox')), own = link ? Number((link.textContent.match(/\d+/) || [0])[0]) : -1;
      const all = [...db.threads.values()].filter(t => t.list.length), here = new Set(inbox());
      if (!link) news.back = 0; else if (!news.back) news.back = Date.now();
      // Just back from the messages its bar may still show the number from before: then ours is newer
      const sure = link && (own !== news.old || Date.now() - news.back > 5000);
      if (sure) { news.n = news.old = own; news.at = Date.now(); news.was = new Map(all.map(t => [t.key, unread(t)])); }
      else for (const t of all) {
        const now = unread(t), was = news.was.get(t.key);
        if (was && !now) news.n--;
        else if (!was && now && here.has(t) && !t.mute && t.at > news.at) news.n++;
        news.was.set(t.key, now);
      }
      const open = inbox().filter(t => !t.mute && unread(t)), chats = sure ? own : Math.max(0, news.n, open.length);      // never less than the list shows
      // Instagram counts chats. Here every new message counts, so four reels in one chat are 4
      const each = open.slice(0, chats).map(fresh), n = chats ? chats + each.reduce((a, x) => a + x.n - 1, 0) + (each.some(x => x.more) ? '+' : '') : '';
      const b = el.bar.querySelector('[data-do="chat"]'), had = b.querySelector('em');
      if (n && !had) b.insertAdjacentHTML('beforeend', `<em>${n}</em>`); else if (had) { if (!n) had.remove(); else if (had.textContent !== String(n)) had.textContent = n; }
    }

    // Hides the old button bar, whatever page it is on
    function tidy() {
      document.querySelectorAll('meta[name="apple-itunes-app"]').forEach(m => m.remove());
      for (const b of engine.find() ? engine.root.querySelectorAll('button') : []) {
        if (!/^(use the app|open app|app verwenden|app öffnen)$/i.test(b.textContent.trim()) || b.closest('[data-nx-gone], [role="dialog"]')) continue;
        let x = b;
        while (x.parentElement && x.parentElement !== document.body && !x.parentElement.querySelector('main, nav, a[href], input')) x = x.parentElement;
        x.dataset.nxGone = '1';
      }
      const reels = engine.find() && engine.link(h => h === '/reels/');
      reckon();
      if (!reels) return;
      let box = reels;
      while (box && box !== document.body && getComputedStyle(box).position !== 'fixed') box = box.parentElement;
      if (box && box !== document.body && box.id.indexOf('mount_') !== 0) box.dataset.nxGone = '1';
      const bell = engine.link(h => h === '/notifications/'), at = el.home.querySelector('[data-do="bell"]');
      if (bell) {
        const red = [...bell.querySelectorAll('div, span')].some(e => { const c = (getComputedStyle(e).backgroundColor.match(/[\d.]+/g) || []).map(Number), w = e.getBoundingClientRect().width; return w > 3 && w < 30 && c[0] > 200 && c[1] < 100 && c[2] < 120 && c[3] !== 0; });
        const dot = at.querySelector('.dot');
        if (red && !dot) at.insertAdjacentHTML('beforeend', '<i class="dot"></i>'); else if (!red && dot) dot.remove();
      }
    }

    // ---- loading ahead ----
    // What you see next comes first. In this order:
    //  1. pictures of the next posts (the next two videos are up to `reel`), then their second pictures, then the rest of the next 20
    //  2. once those are there and nothing is scrolling: the first stories, messages, your profile
    // Messages and profile: the old page loads them itself as soon as a finger touches their button, see engine.hint. It opens nothing,
    // so no chat gets read. Notifications are left out: their data and "seen" may be the same request. Search has nothing to load but suggested Reels.
    const AHEAD = 20, SLOTS = 4;
    let spot = 0;
    const soon = {
      who: '', busy: new Map(), had: new Set(), extra: [], kept: [], calm: false, since: 0, stories: '', inbox: { at: 0, n: '' }, me: 0, lock: false,

      // Pictures of the feed that are not there yet, the most urgent first
      next() {
        const cards = el.feed.children, out = [], add = (i, k) => { const im = cards[i] && cards[i].querySelectorAll('.slide img')[k]; if (im && im.loading === 'lazy') { if (im.complete && im.naturalWidth) im.loading = 'eager'; else out.push(im); } };
        for (let i = spot; i < spot + 8; i++) add(i, 0);
        for (let i = spot; i < spot + 3; i++) add(i, 1);
        const strip = cards[spot] && cards[spot].querySelector('.slides');      // swiping through this one: two more
        if (strip && strip.scrollLeft > 10) { const k = Math.round(strip.scrollLeft / strip.clientWidth); add(spot, k + 1); add(spot, k + 2); }
        const urgent = out.length;
        for (let i = spot + 8; i < spot + AHEAD; i++) add(i, 0);
        for (let i = spot + 3; i < spot + 8; i++) add(i, 1);
        return { out, urgent };
      },
      // A few at a time, so that far away pictures never slow down the near ones
      pump() {
        for (const [im, at] of this.busy) if (im.complete || Date.now() - at > 8000) this.busy.delete(im);
        const home = view === 'home' && !document.hidden, { out, urgent } = home ? this.next() : { out: [], urgent: 0 };
        while (out.length && this.busy.size < SLOTS) { const im = out.shift(); this.watch(im); im.loading = 'eager'; }
        this.calm = !urgent && !out.length && !this.busy.size;
        while (!out.length && !document.hidden && this.extra.length && this.busy.size < SLOTS - 1) {
          const x = this.extra.shift(), im = new Image();
          this.watch(im);
          if (x.set) { im.sizes = '100vw'; im.srcset = x.set; } else im.src = x.src;
          this.kept.push(im); if (this.kept.length > 60) this.kept.shift();
        }
      },
      watch(im) {
        const done = () => { if (this.busy.delete(im)) this.pump(); };
        this.busy.set(im, Date.now());
        im.addEventListener('load', done, { once: true }); im.addEventListener('error', done, { once: true });
      },
      pictures(list) { for (const x of list) if (x && x.src && !this.had.has(x.src)) { this.had.add(x.src); this.extra.push(x); } this.pump(); },

      // One step at a time, each only when the one before is done and you are not scrolling
      async screens() {
        if (!isHome() || this.lock || this.extra.length || this.busy.size || engine.loading || engine.lent || jobs || document.hidden) return;
        const loading = reel.pool.some(v => v.parentElement && v.parentElement.isConnected && v.readyState < 3);
        if (!this.calm || loading) { if (!this.since) this.since = Date.now(); if (!this.calm || Date.now() - this.since < 6000) return; } else this.since = 0;   // in Low Power Mode videos may never load
        const first = db.tray.filter(t => !t.seen).slice(0, 3), key = first.map(t => t.name + (db.reels.has(t.name) ? 1 : 0)).join();
        if (this.stories !== key) { this.stories = key; this.pictures(first.flatMap((t, n) => ((db.reels.get(t.name) || {}).items || []).slice(0, n ? 1 : 2))); return; }
        // Messages: once, and again when the number of unread ones changes
        const a = engine.link(h => h.startsWith('/direct/inbox')), n = a && (a.textContent.match(/\d+/) || [''])[0], old = this.inbox;
        if (a && (!old.at || (n !== old.n && Date.now() - old.at > 60000))) {
          this.inbox = { at: Date.now(), n };
          const had = db.chats;
          await this.touch(a, () => db.chats !== had);
          this.chats(); return;
        }
        const me = myName(), b = me && !this.me && engine.link(h => h === `/${me}/`);
        if (b) {
          this.me = Date.now(); this.who = me;
          await this.touch(b, () => db.users.has(me) && db.grids.has(me));
          setTimeout(() => { this.who = ''; }, 4000);
          this.pictures([{ src: (db.users.get(me) || {}).pic }, ...((db.grids.get(me) || {}).codes || []).slice(0, 9).map(c => ({ src: db.media.get(c).slides[0].src }))]);
        }
      },
      async touch(a, done) {
        this.lock = true;
        try { await engine.hint(a); for (let i = 0; i < 40 && !done(); i++) await sleep(100); } finally { this.lock = false; }
      },
      // Faces of the list of chats
      chats() { this.pictures([...db.bubbles.slice(0, 5).map(n => ({ src: n.user.pic })), ...inbox().slice(0, 10).flatMap(t => t.users.slice(0, 2).map(u => ({ src: u.pic })))]); },
      // While the list of chats is open: what was sent last in the first ones
      sent() {
        if (this.extra.length || document.hidden) return;
        this.pictures(inbox().slice(0, 5).flatMap(t => t.list.slice(-8).flatMap(m => m.share ? [{ src: m.share.pic }] : m.kind === 'files' ? m.files.map(x => ({ src: x.clip ? x.pre : x.src || x.pre })) : [])));
      }
    };
    function ahead(idle, still) {
      const cards = el.feed.children;
      if (!cards.length) { if (db.batches && !db.ended) engine.more(); return; }
      spot = Math.min(spot, cards.length - 1);
      while (spot < cards.length - 1 && cards[spot].getBoundingClientRect().bottom < 60) spot++;
      while (spot > 0 && cards[spot - 1].getBoundingClientRect().bottom > 60) spot--;
      const left = db.feed.length - 1 - spot;
      if (left < AHEAD && !db.ended && (idle || left < 7)) engine.more();
      soon.pump();
      for (let i = spot; i < Math.min(cards.length, spot + 7); i++) {
        const c = cards[i];
        if (!c.dataset.ready) {
          const im = c.querySelector('.slide img');
          if (im && im.loading !== 'lazy' && im.complete && im.decode) { c.dataset.ready = '1'; im.decode().catch(() => {}); }
        }
      }
      if (still) soon.screens();
    }

    async function boot() {
      while (!document.body || !engine.find()) await sleep(50);
      mount();
      readEmbedded();
      listeners.add(paint);
      booted = true;
      paint(); tidy(); first.go();
      let last = location.pathname;
      setInterval(looked = () => {
        const kind = isHome() ? soonKind() : feedKind;
        if (location.pathname === last && kind === feedKind) return;
        if (kind !== feedKind) swapFeed(kind);
        if (location.pathname !== last) {
          last = location.pathname; steps.list.length = 0; goBack.until = 0; moves++;
          const i = trail.lastIndexOf(last);
          if (popped && i >= 0) trail = trail.slice(0, i + 1); else trail.push(last);
        }
        popped = false;
        readEmbedded(); paint();
      }, 100);
      el.app.addEventListener('input', e => {
        const n = e.target.dataset.in, q = e.target.value.trim().toLowerCase();
        if (n === 'people') { wanted = q; paint(); clearTimeout(paintPeople.t); const text = e.target.value.trim(); paintPeople.t = setTimeout(() => engine.ask(text), 350); }
        if (n === 'inbox') { sought = q; if (!q) endSeek(); else if (everyone) seekPeople(e.target.value.trim()); paint(); }
      });
      el.q.addEventListener('input', onType);
      el.q.addEventListener('keydown', e => { if (e.key === 'Enter') el.q.blur(); });
      let beat = 0, since = 0;
      const lost = { code: '', at: 0 };
      setInterval(() => { paintPins(); paintSorter(); }, 700);
      setInterval(() => { if (tale.node) { taleLine(); const t = typingTale(); if (t !== !!tale.typing) { tale.typing = t; hold(t); } } else if (engine.told) engine.storyLine(false); }, 160);
      setInterval(() => {                                    // chats and comments: keep the text field in place and look for news
        const r = route();
        if (!engine.on || forced) return;
        if (r.view === 'thread') { if (beat++ % 3 === 0) readBubbles(r.key); seat(); paint(); } else if (!voice.paused) voice.pause();
        else if (r.view === 'comments') seat();
        if (r.view === 'post' && !db.media.has(r.code)) { if (lost.code !== r.code) { lost.code = r.code; lost.at = Date.now(); } else if (Date.now() - lost.at > 8000) { forced = location.pathname; paint(); toast('Showing the old page for this one'); } }
        if (r.view !== 'inbox' || db.gotInbox) since = 0; else if (!since) since = Date.now(); else if (!db.slowInbox && Date.now() - since > 8000) { db.slowInbox = true; paint(); }
      }, 400);
      document.addEventListener('submit', () => {            // your own comment appears right away
        const r = route(), t = engine.field && engine.field.querySelector('textarea'), box = r.view === 'comments' && db.comments.get(r.code);
        if (box && t && t.value.trim()) { box.list.unshift({ id: 'mine' + Date.now(), draft: true, user: { name: myName(), pic: myName.pic || '' }, text: t.value.trim(), at: Date.now() / 1000, likes: 0, replies: 0, kids: [] }); changed(); }
      }, true);
      // With the keyboard open, the chat takes exactly the part you can still see: its header at the top, the text field right above the keyboard
      const seat = () => {
        const v = route().view;
        if (tug && tug.on) return;                             // a sheet is following the finger
        if (v === 'comments' && sliding()) return;             // the text field comes once the comments have slid in
        if (!engine.on || forced || (v !== 'thread' && v !== 'comments')) { el.thread.style.top = el.thread.style.height = ''; return; }
        const see = visible(), t = el.thread.style, end = atEnd, on = see.keys && v === 'thread', top = on ? Math.round(see.top) + 'px' : '', high = on ? Math.round(see.bottom - see.top) + 'px' : '';
        if (t.top !== top || t.height !== high) { t.top = top; t.height = high; if (end) toEnd(); }
        // Safari has pushed the page up to show the text field. The field is in view by itself now, so the page can go back
        if (see.keys && see.top > 1 && writing() && Date.now() - sight.since < 2500) scrollNow(0, 1);
        engine.typing(true);
        // The list of comments ends where the text field begins, which has no background of its own
        const sheet2 = v === 'comments' && el.over.querySelector('.sheet'), f = sheet2 && engine.field && engine.field.getBoundingClientRect();
        if (sheet2) { const low = f && f.height ? Math.max(0, Math.round(el.edge.getBoundingClientRect().bottom - f.top)) + 'px' : ''; if (sheet2.style.paddingBottom !== low) sheet2.style.paddingBottom = low; }
        const held = el.over.querySelector('.m.lift');         // a message is being held: it moves along
        if (held) { const n = [...el.thread.querySelectorAll('.m')].find(x => x.dataset.m === held.dataset.of), b = n && n.querySelector('.bb'); const v = window.visualViewport; if (b && (Math.abs(b.getBoundingClientRect().top - parseFloat(held.style.top)) > 2 || (v && Math.abs(v.offsetTop + v.height - held.dataset.high) > 2))) openReact(held.dataset.of); }
      };
      // Comments and lists of people: pulled down by the header, or by the list when it is at its top, they close
      let tug = null;
      const tugTo = (g, y, soft) => {
        const way = soft ? 'transform .2s ease, opacity .2s ease' : 'none', f = engine.field;
        if (!g.high) { g.high = g.box.offsetHeight; g.box.style.animation = g.dark.style.animation = 'none'; }   // measured only once, or every step would lay out the page anew
        g.box.style.transition = g.dark.style.transition = way; g.box.style.transform = y ? `translateY(${y}px)` : ''; g.dark.style.opacity = y ? Math.max(0, 1 - y / g.high) : '';
        // On the field and not on <html>: from there Safari would pass it on to every element of the old page, at every step
        if (f && sheet[0] === 'c') { f.style.transition = soft ? 'translate .2s ease' : 'none'; f.style.setProperty('--nx-pull', y + 'px'); }
      };
      const tugOff = g => { const f = engine.field; if (f) { f.style.transition = ''; f.style.removeProperty('--nx-pull'); } if (tug === g) tug = null; };
      const sliding = () => { const b = el.over.querySelector('.sheet'); return !!b && !!b.getAnimations && b.getAnimations().some(a => a.animationName === 'up' && a.playState === 'running'); };
      el.over.addEventListener('animationend', e => { if (e.animationName === 'up') settle(); });
      // Out of the screen first, then really closed. From the first moment on, a swipe belongs to the screen underneath: the unseen layer used to
      // catch it, and the whole page moved up to its end, which made Safari's bar large
      const shutDown = g => {
        g.done = g.shut = true;
        tugTo(g, g.high || g.box.offsetHeight, true);
        g.box.style.pointerEvents = g.dark.style.pointerEvents = 'none';
        const end = Date.now() + 2000;
        const over = () => {
          if ((g.box.isConnected || steps.skip) && Date.now() < end) { setTimeout(over, 50); return; }   // the step back takes a moment too: a new one before that would be lost
          tugOff(g);
          if (g.box.isConnected && sheet) { g.box.style.pointerEvents = g.dark.style.pointerEvents = ''; tugTo(g, 0); }   // it didn't close: back again
          settle();
          if (g.next && g.next.isConnected && !sheet) g.next.dispatchEvent(new MouseEvent('click', { bubbles: true, composed: true, cancelable: true }));   // often a drawing, which has no click()
        };
        setTimeout(() => { if (g.dark.isConnected) g.dark.click(); over(); }, 210);
      };
      slideOut = () => {
        const box = el.over.querySelector('.sheet'), dark = el.over.querySelector('.shade');
        if (!box || !dark || (tug && tug.shut)) return false;
        if (writing()) document.activeElement.blur();
        tug = { box, dark, on: true };
        shutDown(tug);
        return true;
      };
      leaving = () => !!tug && !!tug.shut;
      late = t => { tug.next = t; };                         // tapped while they leave: done as soon as they are gone
      // What can't scroll itself must not move the page underneath
      const rolls = e => e.composedPath().some(q => q.nodeType === 1 && el.over.contains(q) && q !== el.over && (q.scrollHeight > q.clientHeight + 1 || q.scrollWidth > q.clientWidth + 1) && /auto|scroll/.test(getComputedStyle(q).overflow));
      let stuck = null;
      el.over.addEventListener('touchstart', e => {
        const box = e.target.closest('.sheet'), list = e.target.closest('.in');
        stuck = e.target.closest('.shade, .sheet, .menu') && !rolls(e) ? { clientX: e.touches[0].clientX, clientY: e.touches[0].clientY } : null;   // copied: Safari goes on changing its own
        if (tug && tug.on) return;
        tug = box && e.touches.length === 1 && !(list && list.scrollTop > 0) ? { box, dark: el.over.querySelector('.shade'), x: e.touches[0].clientX, y: e.touches[0].clientY, at: 0, last: 0, speed: 0, on: false } : null;
      }, { passive: true });
      el.over.addEventListener('touchmove', e => {
        const g = tug, q = e.touches[0];
        if (stuck && e.touches.length === 1 && e.cancelable && Math.hypot(q.clientX - stuck.clientX, q.clientY - stuck.clientY) > 2) e.preventDefault();   // a tap stays a tap
        if (!g || g.done) return;
        if (!g.on) {
          const dx = q.clientX - g.x, dy = q.clientY - g.y;
          if (!dx && !dy) return;
          if (dy <= 0 || Math.abs(dx) > dy || !e.cancelable) { tug = null; return; }
          g.on = true;
          if (writing()) document.activeElement.blur();
        }
        if (e.cancelable) e.preventDefault();
        const y = Math.max(0, q.clientY - g.y), now = performance.now();
        if (now > g.at) g.speed = g.at ? (y - g.last) / (now - g.at) : 0;
        g.at = now; g.last = y;
        tugTo(g, y);
      }, { passive: false });
      const tugEnd = e => {
        const g = tug;
        if (!g || g.done) return;
        if (!g.on) { tug = null; return; }
        if (e.type === 'touchend' && (g.last > 120 || (g.last > 25 && g.speed > .5 && performance.now() - g.at < 80))) { shutDown(g); return; }
        g.done = true;
        tugTo(g, 0, true);
        setTimeout(() => { tugOff(g); g.box.style.transition = g.dark.style.transition = ''; settle(); }, 210);
      };
      el.over.addEventListener('touchend', tugEnd); el.over.addEventListener('touchcancel', tugEnd);
      const settle = () => { seat(); for (const ms of [60, 180, 350, 600, 1000]) setTimeout(seat, ms); };
      if (window.visualViewport) for (const n of ['resize', 'scroll']) visualViewport.addEventListener(n, seat);
      document.addEventListener('focusin', () => { if (writing()) { sight.since = Date.now(); settle(); } });
      document.addEventListener('focusout', () => setTimeout(settle, 0));
      setInterval(tidy, 1500);
      // Safari's strip "Open in the Instagram app". Safari draws it itself above the page as soon as the app is installed, so nothing in the
      // page can remove it. It comes into view when the page is moved to its very top, and pushes everything fixed down by its height.
      // So the page itself doesn't scroll: the screens do, inside their own box. Should the page be moved all the same (after loading, by a
      // tap on the clock, by the keyboard), it is put back at once.
      const field = () => { let e = document.activeElement; while (e && e.shadowRoot && e.shadowRoot.activeElement) e = e.shadowRoot.activeElement; return !!e && (/^(INPUT|TEXTAREA)$/.test(e.nodeName) || e.isContentEditable); };
      // While the strip shows, Safari counts from its upper edge: going to 1 moves it by a single point, and it creeps away over ten seconds.
      // A jump by its height (to 50 and back) sent it off in one go, but was seen as a jump of the screen whenever the page reached its very top.
      // Since every address ends in #weblink the strip doesn't come any more, so the jump is gone.
      let fingers = 0, still = 0, tried = 0, calm = 0, was = NaN, lifted = 0;
      const pageY = () => window.scrollY;
      const lift = () => {
        const v = window.visualViewport, y = pageY();
        let up = 0;
        if (y < 1 && !field() && (!v || v.scale < 1.05)) up = Math.max(0, -y, v ? el.edge.getBoundingClientRect().bottom - v.offsetTop - v.height : 0);
        up = Math.round(Math.min(up, 160));
        if (writing() && !el.home2.offsetHeight) { const s = visible(); if (s.keys) up = Math.round(el.edge.getBoundingClientRect().bottom - (s.by || 0) - s.bottom); }   // messages stay above the keyboard
        if (up !== lifted) { lifted = up; host.style.setProperty('--lift', up + 'px'); }
      };
      const html = document.documentElement;
      for (const n of ['touchstart', 'touchend', 'touchcancel']) addEventListener(n, e => {
        if (!e.isTrusted) return;
        fingers = e.touches.length; still = tried = 0;
        if (n === 'touchstart') {
          win.halt(); own = null;
          if (win.long && win.pinned && fingers === 1 && engine.on && !field()) { win.change(false, win.ahead()); own = { y: e.touches[0].clientY, at: el.app.scrollTop, on: false }; win.mark(e); }
        }
        if (n === 'touchstart') grip = fingers === 1 && !e.composedPath().some(q => q === el.over) && engine.on && win.y() <= 3 && !field() ? { x: e.touches[0].clientX, y: e.touches[0].clientY, on: false, far: 0 } : null;
        else if (!fingers && grip) { const g = grip; grip = null; if (g.on) pulled(g, n === 'touchend'); }
      }, { capture: true, passive: true });
      // The one finger that comes while the page still rolls. Safari has already decided that it belongs to the page, so the script moves the box
      let own = null;
      const pull = e => {
        if (!own || !e.isTrusted) return;
        if (e.type === 'touchstart') { if (e.cancelable) e.preventDefault(); return; }  // from the very start, or a swipe up still makes the bar large
        if (e.type === 'touchmove') {
          if (e.touches.length !== 1) { own = null; return; }
          win.mark(e);
          const y = e.touches[0].clientY;
          own.on = true;
          if (e.cancelable) e.preventDefault();
          el.app.scrollTop = own.at + own.y - y;
        } else {
          const o = own; own = null;
          if (o.on && e.type === 'touchend') { win.gone = e.timeStamp; const v = win.speed(); if (Math.abs(v) > .05) win.glide(v); }
        }
      };
      let guarded = false;
      const guard = () => {                                    // only while it is needed: otherwise every scroll would have to wait for it
        const want = win.pinned || !!own;
        if (want === guarded) return;
        guarded = want;
        for (const n of ['touchstart', 'touchmove', 'touchend', 'touchcancel']) if (want) addEventListener(n, pull, { capture: true, passive: false }); else removeEventListener(n, pull, { capture: true });
      };
      // Pulling down at the top: that movement never reaches Safari, so its strip stays away. Instead the page can be refreshed this way
      let grip = null, armed = false;
      const canPull = () => ['home', 'inbox', 'notes', 'profile'].includes(view) && !sheet && !tale.node && !engine.lent;
      const above = e => e.composedPath().some(q => q.nodeType === 1 && q !== html && q !== document.body && q.scrollTop > 0 && q.scrollHeight > q.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(q).overflowY));
      const drag = e => {
        if (!grip || !e.isTrusted || e.touches.length !== 1) return;
        const dx = e.touches[0].clientX - grip.x, dy = e.touches[0].clientY - grip.y;
        if (!grip.on) {
          if (!dx && !dy) return;
          if (dy <= 0 || Math.abs(dx) > Math.abs(dy) || !e.cancelable || above(e)) { grip = null; return; }
          grip.on = true; grip.may = canPull();
        }
        if (e.cancelable) e.preventDefault();
        if (!grip.may) return;
        grip.far = Math.max(0, dy);
        if (!grip.parts) grip.parts = [...el[view].children].filter(q => !q.classList.contains('top') || q.classList.contains('low'));
        slide(grip.parts, grip.far < 130 ? grip.far * .5 : 65 + (grip.far - 130) * .12, Math.min(1, grip.far / 130));
      };
      // The page moves down with the finger, and a ring fills up in the gap between header and page
      const slide = (parts, gap, way, soft) => {
        for (const q of parts) { q.style.transition = soft ? 'transform .22s ease' : 'none'; q.style.transform = gap ? `translateY(${gap.toFixed(1)}px)` : ''; }
        el.pull.style.transition = soft ? 'transform .22s ease, opacity .22s ease' : 'none';
        el.pull.style.transform = `translateY(${(gap / 2 - 14).toFixed(1)}px)`;
        el.pull.style.opacity = Math.max(0, way * 1.4 - .4).toFixed(2);
        el.pull.classList.toggle('full', way >= 1);
        el.pull.querySelector('circle').setAttribute('stroke-dasharray', `${Math.round(way * 78)} 100`);
      };
      function pulled(g, done) {
        if (!g.may || !g.parts) return;
        if (done && g.far >= 130) { slide(g.parts, 56, 1, true); el.pull.classList.add('turning'); setTimeout(() => location.reload(), 260); return; }
        slide(g.parts, 0, 0, true);
        setTimeout(() => { if (!grip) for (const q of g.parts) q.style.transition = q.style.transform = ''; }, 260);
      }
      // Swiping back. Safari's own swipe only starts at the very edge of the screen and no page can widen that, so this one starts anywhere. Not on
      // Home, and not where a finger moves something sideways itself: pictures further along in a row, a video's line. At the left edge (44 points) it
      // always counts. Safari's own still works too: as soon as it takes the finger, it cancels ours.
      const ENOUGH = 60;                                     // points the finger has to go, less when it is quick
      let side = null, sided = false;
      const layer = () => el.over.firstElementChild, plain = () => !layer() || !!el.over.querySelector('.look, .sheet');
      const canBack = () => engine.on && !engine.lent && !tale.node && !!view && view !== 'classic' && plain() && (view !== 'home' || !!layer()) && !leaving() && history.length > 1;
      const sideTo = (g, x, soft) => {
        const way = soft ? 'transform .16s ease-out, opacity .16s, translate .16s ease-out' : 'none';
        if (g.box) { g.box.classList.add('aside'); g.box.style.transition = way; g.box.style.transform = `translateX(${x}px)`; }
        if (g.field) { g.field.style.transition = way; g.field.style.setProperty('--nx-side', x + 'px'); }
        const shown = soft ? 0 : Math.min(1, x / 50);
        el.hint.style.transition = way; el.hint.style.opacity = shown; el.hint.style.transform = `translateX(${Math.min(x, 70) - 54}px)`;
        el.hint.classList.toggle('full', !soft && x > ENOUGH);
      };
      const sideOff = g => {
        if (g.box) { g.box.classList.remove('aside'); g.box.style.transition = g.box.style.transform = ''; }
        if (g.field) { g.field.style.transition = ''; g.field.style.removeProperty('--nx-side'); }
        el.hint.style.transition = el.hint.style.transform = el.hint.style.opacity = '';
        if (side === g) side = null;
      };
      const sideBack = g => { sideTo(g, 0, true); setTimeout(() => { sideOff(g); if (g.film && g.box.isConnected) dark(true); }, 170); };
      const sideStart = e => {
        if (!e.isTrusted || (side && side.done)) return;
        if (side && side.on) { side.done = true; sideBack(side); return; }      // a second finger
        side = null;
        const path = e.composedPath(), v = window.visualViewport, t = e.touches[0];
        if (e.touches.length !== 1 || !path.includes(host) || !canBack() || (v && v.scale > 1.05)) return;
        const parts = path.slice(0, path.indexOf(host)).filter(q => q.nodeType === 1);
        if (parts.some(q => q.classList.contains('line')) || (field() && /^(INPUT|TEXTAREA)$/.test(parts[0].nodeName))) return;
        const row = parts.find(q => q.scrollWidth > q.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(q).overflowX));
        if (row && row.scrollLeft > 1 && t.clientX > 44) return;
        side = { x: t.clientX, y: t.clientY, need: row ? 1 : 8, over: layer(), on: false, far: 0, way: [] };
      };
      const sideMove = e => {
        const g = side;
        if (!g || g.done || !e.isTrusted || e.touches.length !== 1) return;
        const dx = e.touches[0].clientX - g.x, dy = e.touches[0].clientY - g.y;
        if (!g.on) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) < g.need) return;
          if (dx < Math.abs(dy) * 1.2 || !e.cancelable || (grip && grip.on) || (tug && tug.on) || layer() !== g.over) { side = null; return; }
          g.on = true; grip = own = null; if (tug && !tug.done) tug = null;
          g.film = !!el.over.querySelector('.look');
          g.box = g.film ? g.over : g.over ? null : el[view];             // a sheet stays where it is and leaves downwards, as always
          g.field = !g.over && view === 'thread' ? engine.field : null;
          if (g.film) dark(false);
        }
        if (e.cancelable) e.preventDefault();
        const x = g.far = Math.max(0, dx);
        g.way.push([e.timeStamp, x]); while (g.way.length > 2 && e.timeStamp - g.way[0][0] > 90) g.way.shift();
        sideTo(g, x);
      };
      const sideEnd = e => {
        const g = side;
        if (!g || g.done || !e.isTrusted) return;
        if (!g.on) { side = null; return; }
        g.done = true;
        const a = g.way[0], z = g.way.at(-1), speed = z[0] > a[0] && e.timeStamp - z[0] < 80 ? (z[1] - a[1]) / (z[0] - a[0]) : 0;   // points per millisecond
        if (e.type !== 'touchend' || speed < -.2 || !(g.far > ENOUGH || (g.far > 20 && speed > .25))) { sideBack(g); return; }
        if (writing()) document.activeElement.blur();
        if (g.over && !g.film) { sideTo(g, 0, true); sideOff(g); const shade = el.over.querySelector('.shade'); if (shade) shade.click(); return; }
        sideTo(g, innerWidth, true);
        setTimeout(() => {
          const from = location.href, many = steps.list.length, end = Date.now() + 2500;
          goBack(1, true);
          const wait = () => {
            if (location.href !== from || steps.list.length !== many) { looked(); sideOff(g); }       // the screen before is drawn first
            else if (Date.now() < end) setTimeout(wait, 16);
            else sideBack(g);                                // there was nothing to go back to
          };
          wait();
        }, 150);
      };
      addEventListener('touchstart', sideStart, { capture: true, passive: true });
      for (const n of ['touchend', 'touchcancel']) addEventListener(n, sideEnd, { capture: true, passive: true });
      // Left for another page while it was moved aside: Safari can bring this one back from its memory just like that
      for (const n of ['pagehide', 'pageshow']) addEventListener(n, () => { if (side && side.done) sideOff(side); });
      const armSide = () => {                                  // Home without anything on top scrolls without ever waiting for it
        const want = canBack();
        if (want === sided) return;
        sided = want;
        if (want) addEventListener('touchmove', sideMove, { capture: true, passive: false }); else removeEventListener('touchmove', sideMove, { capture: true });
      };
      const arm = () => {                                      // only near the top, so that scrolling elsewhere never has to wait for it
        const want = win.y() < 120;
        if (want === armed) return;
        armed = want;
        if (want) addEventListener('touchmove', drag, { capture: true, passive: false }); else removeEventListener('touchmove', drag, { capture: true });
      };
      arm();
      if (window.visualViewport) for (const n of ['resize', 'scroll']) visualViewport.addEventListener(n, lift);
      setInterval(() => {
        const y = pageY();
        lift(); arm(); armSide(); guard();
        if (!engine.on) { still = tried = calm = 0; if (win.rolling) win.land(); return; }
        if (win.rolling) {
          if (fingers || y !== was || Date.now() - rest < 200) { was = y; still = 0; } else if (++still > 1) { still = 0; win.land(); settle(); }
          return;
        }
        fit();
        if (win.long && y > 1) { still = tried = calm = 0; return; }
        if (y === 1) { still = 0; if (++calm > 8) tried = 0; return; }        // it also says 1 for a moment while the strip is still there
        calm = 0;
        if (fingers || field() || y !== was) { was = y; still = 0; return; }
        if (++still < 2) return;
        still = 0; tried++;
        if (y > 1) scrollNow(0, 1);
        else if (tried < 8) scrollNow(0, 1);
      }, 60);
      // Which of the two scrolls: see `win`
      const fit = () => {
        const free = !fingers && !field() && !sheet && !tale.node && !el.app.classList.contains('short');
        if (!free || !view || view === 'classic' || view === 'thread') return;
        const quiet = Date.now() - rest > 160, less = el.tall.offsetHeight - innerHeight;   // how much of the screen Safari's bar takes
        if (!win.long) { if (less > 15 && quiet) win.change(true); }
        else if (less > 15) win.pin(false);
        else if (quiet) win.change(false);
        else if (less < 4) win.pin(true);
        guard();
      };
      addEventListener('resize', () => { if (win.long && engine.on) fit(); });
      let from = 0, before = 0, rest = 0;
      onAnyScroll = () => {                                  // the button bar leaves while scrolling down
        rest = Date.now(); arm(); if (win.long) win.step();
        const end = win.y() + win.left(), y = Math.max(0, Math.min(win.y(), end));
        if ((y - before) * (before - from) < 0) from = before;
        before = y;
        if (y < 60) { el.bar.classList.remove('low'); from = y; }
        else if (y - from > 14) el.bar.classList.add('low');
        else if (from - y > 60) el.bar.classList.remove('low');   // a small correction upwards doesn't bring it back
      };
      onMyScroll = () => {
        reel.soon();
      };
      el.app.addEventListener('scroll', e => { if (e.target === el.app && view !== 'thread' && !win.long) { onAnyScroll(); onMyScroll(); } }, { passive: true });
      el.thread.addEventListener('scroll', () => {
        const p = el.thread, y = p.scrollTop, t = db.threads.get(route().key);
        if (view !== 'thread' || p.hidden) return;
        if (p.scrollHeight - y - p.clientHeight < 80) atEnd = true; else if (y < lastY - 1) atEnd = false;   // growing pictures don't count as scrolling up
        lastY = y;
        if (t && t.more && y < 500 && !engine.loading) { const n = t.list.length; engine.pull(() => t.list.length > n || !t.more, true, t); }
      }, { passive: true });
      // Some things can only be opened by loading a page anew, such as the profile of somebody the chat has no link to. The chat then starts from
      // nothing on the way back. So it notes the first message on the screen when it is left like that, and goes back to it
      const PLACE = 'nx-place';
      addEventListener('pagehide', () => {
        try {
          if (view !== 'thread') return;                       // the page that was opened from the chat: the note is still needed
          sessionStorage.removeItem(PLACE);
          const r = route(), t = !atEnd && db.threads.get(r.key), top = t && el.thread.querySelector('.top');
          const from = top ? top.getBoundingClientRect().bottom : 0, e = t && [...el.thread.querySelectorAll('[data-m]')].find(x => x.getBoundingClientRect().bottom > from && t.list.some(m => m.id === x.dataset.m && !m.draft));
          if (e) sessionStorage.setItem(PLACE, JSON.stringify({ key: r.key, id: e.dataset.m, top: e.getBoundingClientRect().top, at: Date.now() }));
        } catch (_) { /* no storage: the chat opens at its end */ }
      });
      (async () => {
        let p = null;
        try { p = JSON.parse(sessionStorage.getItem(PLACE)); if (p && p.key === route().key) sessionStorage.removeItem(PLACE); } catch (_) { return; }
        const nav = performance.getEntriesByType('navigation')[0];
        if (!p || !nav || nav.type !== 'back_forward' || route().key !== p.key || Date.now() - p.at > 1800000) return;
        let own = false;                                     // touched or left meanwhile: then it stays where you are
        const stop = () => { own = true; }, on = ['touchstart', 'mousedown', 'wheel', 'keydown'], off = () => own || route().key !== p.key, until = Date.now() + 40000;
        for (const n of on) addEventListener(n, stop, { capture: true, passive: true });
        const row = () => [...el.thread.querySelectorAll('[data-m]')].find(x => x.dataset.m === p.id);
        work(1);
        try {
          while (!off() && Date.now() < until) {
            const t = db.threads.get(p.key), e = view === 'thread' && row();
            if (e) { atEnd = false; el.thread.scrollTop += e.getBoundingClientRect().top - p.top; lastY = el.thread.scrollTop; break; }
            if (!t || !t.list.length || engine.loading || t.list.some(m => m.id === p.id)) { await sleep(60); continue; }
            if (!t.more) break;
            const n = t.list.length;
            await engine.pull(() => t.list.length > n || !t.more || own, true, t);
          }
        } finally { work(-1); for (const n of on) removeEventListener(n, stop, { capture: true }); }
      })();
      const idle = () => Date.now() - rest > 160;
      setInterval(() => { if (engine.on && !sheet) { if (view === 'inbox' && idle() && !sought) soon.sent();
        if (view === 'home') ahead(idle(), Date.now() - rest > 900); else if (view === 'profile' && idle()) { if (win.left() < innerHeight * 4) engine.moreGrid(gridKey(tabNow())); }
        else if (view === 'notes') { if (db.moreNotes && idle() && win.left() < innerHeight * 2) engine.moreNotes(); }
        else if ((view === 'people' || view === 'inbox') && idle() && !engine.loading && win.left() < innerHeight * 2) {
          const box = view === 'people' ? db.lists.get(location.pathname) : null, size = () => box ? box.list.length : db.threads.size, had = size();
          if (box ? box.more : db.threads.size > 9 && had !== inbox.tried) { if (!box) inbox.tried = had; engine.pull(() => size() > had || (box && !box.more), false, box); }
        } } }, 250);
      // Safety net for a Home without posts. A page that was loaded in a chat has none with it: the old page asks for them once Home opens, and only
      // once. If that fails, the page is loaded anew, which brings them along. If there are none even then, the old page is shown (perhaps you are signed out)
      let bare = 0, gave = false;
      setInterval(() => {
        const none = isHome() && !kindNow() && !db.feed.length;
        if (gave && !(none && forced)) { gave = false; if (forced === '/') { forced = ''; paint(); } }      // they came after all, or you went back to the new view
        if (!none || gave || forced || first.want || document.hidden || !navigator.onLine) { bare = 0; return; }
        if (!bare) bare = Date.now();
        const long = Date.now() - bare;
        if (born !== '/') { if (long > 7000 && !engine.find().querySelector('input[type="password"]')) { bare = 0; loadPage('/'); } }
        else if (long > 14000 && !db.ended) { gave = true; forced = '/'; paint(); toast("New view couldn't load the feed, showing the old page"); }
      }, 500);
      await sleep(3000); readEmbedded();
    }
    boot();
    window.__nxTest = { db, engine, act, paint, route };
  }

  // Safari's banner for the Instagram app: the page asks for it in its first lines, so the request has to go before Safari reads it
  const noBanner = () => document.querySelectorAll('meta[name="apple-itunes-app"]').forEach(m => { m.removeAttribute('content'); m.remove(); });
  noBanner();
  const early = new MutationObserver(noBanner);
  early.observe(document, { childList: true, subtree: true });
  addEventListener('load', () => setTimeout(() => { early.disconnect(); if (document.head) early.observe(document.head, { childList: true }); }, 1000));

  // Instagram only runs scripts that carry its page's own key, so the interface is added with that key
  const VERSION = '0.7.38';
  let tries = 0;
  function putInside() {
    if (document.documentElement && document.documentElement.dataset.nx) return true;
    const holder = [...document.querySelectorAll('script')].find(s => s.nonce);
    if (!holder) return false;
    const s = document.createElement('script');
    s.nonce = holder.nonce;
    s.textContent = '(' + app + ')(' + JSON.stringify(VERSION) + ')';
    (document.head || document.documentElement).appendChild(s);
    s.remove();
    return !!document.documentElement.dataset.nx || ++tries > 20;
  }
  if (!putInside()) {
    const wait = new MutationObserver(() => { if (putInside()) wait.disconnect(); });
    wait.observe(document, { childList: true, subtree: true });
  }
})();
