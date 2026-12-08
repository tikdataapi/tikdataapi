import { describe, expect, it, vi } from 'vitest';

import { Tikdataapi } from '../nodes/Tikdataapi/Tikdataapi.node';
import {
	OPERATIONS,
	cleanHashtag,
	cleanList,
	cleanQuery,
	cleanUser,
	findOperation,
	pageSize,
	segment,
} from '../nodes/Tikdataapi/operations';

type Body = Record<string, unknown>;

/** The tools of the hosted MCP server (docs/03-architecture.md section 6). */
const MCP_TOOLS = [
	'get_user',
	'get_users',
	'get_user_videos',
	'get_users_videos',
	'get_user_followers',
	'get_user_following',
	'get_video',
	'get_videos',
	'get_videos_comments',
	'get_comments',
	'get_comment_replies',
	'get_hashtag',
	'get_hashtag_videos',
	'search_videos',
	'search_users',
	'get_music',
	'get_music_videos',
	'get_user_reposts',
	'get_user_playlists',
	'get_playlist_videos',
	'get_related_videos',
	'get_trending_videos',
	'search_music',
	'search_live',
	'get_user_live',
	'get_video_transcript',
	'search_hashtags',
	'get_balance',
];

/** A stand-in for the n8n execution context, with a scripted sequence of responses. */
function context(params: Record<string, unknown>, responses: Body[], opts: { items?: number; continueOnFail?: boolean } = {}) {
	const requests: Array<Record<string, unknown>> = [];
	let call = 0;
	const ctx = {
		getInputData: () => Array.from({ length: opts.items ?? 1 }, () => ({ json: {} })),
		getNodeParameter: (name: string, _i: number, fallback?: unknown) =>
			name in params ? params[name] : fallback,
		continueOnFail: () => opts.continueOnFail ?? false,
		getNode: () => ({ name: 'tikdataapi', type: 'tikdataapi' }),
		helpers: {
			httpRequestWithAuthentication: vi.fn(async function (this: unknown, _cred: string, request: Record<string, unknown>) {
				requests.push(request);
				const next = responses[Math.min(call, responses.length - 1)];
				call += 1;
				if (next instanceof Error) throw next;
				return next;
			}),
		},
	};
	return { ctx, requests };
}

const run = async (ctx: unknown) => (await Tikdataapi.prototype.execute.call(ctx as never))[0];

describe('the operation table', () => {
	it('strips the at sign and the spaces from a username', () => {
		expect(cleanUser('  @tiktok ')).toBe('tiktok');
	});

	it('strips the hash sign from a hashtag and keeps its case', () => {
		expect(cleanHashtag(' #FYP ')).toBe('FYP');
	});

	it('makes each run of spaces in a search query one space and keeps the case', () => {
		expect(cleanQuery('  Street \t  Food ')).toBe('Street Food');
	});

	it('folds a messy list into one comma separated string', () => {
		expect(cleanList('a, @b ,, c ', true)).toBe('a,b,c');
	});

	it('leaves ids alone but still trims them', () => {
		expect(cleanList(' 7106594312292453675 ,7106594312292453676', false)).toBe(
			'7106594312292453675,7106594312292453676',
		);
	});

	it('never asks for more than one page holds', () => {
		expect(pageSize(500)).toBe(50);
		expect(pageSize(7)).toBe(7);
		expect(pageSize(0)).toBe(1);
	});

	it('refuses an operation that does not exist', () => {
		expect(() => findOperation('user', 'delete')).toThrow(/Unknown operation/);
		expect(() => findOperation('video', 'getUser')).toThrow(/Unknown operation/);
	});

	it('says what every operation costs, so the cost shows while building a flow', () => {
		for (const specs of Object.values(OPERATIONS)) {
			for (const spec of specs) {
				expect(spec.credits.toLowerCase()).toMatch(/credit|free/);
			}
		}
	});

	it('offers every MCP tool, with the same name, and nothing else', () => {
		const snake = Object.values(OPERATIONS)
			.flat()
			.map((spec) => spec.name.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`));
		expect(snake.sort()).toEqual([...MCP_TOOLS].sort());
	});

	it('has no read that a logged-out visitor of TikTok cannot do', () => {
		const paths = Object.values(OPERATIONS)
			.flat()
			.map((spec) =>
				spec.path({ user: 'a', videoId: '1', commentId: '2', hashtag: 'b', query: 'c', musicId: '3', playlistId: '4' }),
			);
		// Video, account, sound and live search, followers and following are read logged out.
		// Hashtag search ranks the hashtags of the general search (TikTok's own is empty logged
		// out). Liked videos are not read.
		for (const path of paths) {
			expect(path).not.toMatch(/search\/(accounts|sounds|challenge)|liked/);
			if (path.includes('/search/'))
				expect([
					'/v1/search/videos',
					'/v1/search/users',
					'/v1/search/music',
					'/v1/search/live',
					'/v1/search/hashtags',
				]).toContain(path);
		}
	});
});

describe('reading one object', () => {
	it('unwraps data and returns a single item', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUser', user: '@tiktok' },
			[{ data: { username: 'tiktok', followers: 12 }, credits_charged: 1 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/users/tiktok');
		expect(requests[0].method).toBe('GET');
		expect(out).toHaveLength(1);
		expect(out[0].json).toEqual({ username: 'tiktok', followers: 12 });
	});

	it('reads a profile by sec_uid on the same route', async () => {
		const secUid = 'MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM';
		const { ctx, requests } = context({ resource: 'user', operation: 'getUser', user: ` ${secUid} ` }, [
			{ data: { sec_uid: secUid } },
		]);
		await run(ctx);
		expect(requests[0].url).toBe(`/v1/users/${secUid}`);
	});

	it('reads a video by id', async () => {
		const { ctx, requests } = context(
			{ resource: 'video', operation: 'getVideo', videoId: ' 7106594312292453675 ' },
			[{ data: { id: '7106594312292453675', plays: 10 }, credits_charged: 1 }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/videos/7106594312292453675');
		expect(out[0].json).toEqual({ id: '7106594312292453675', plays: 10 });
	});

	it('reads a hashtag without its hash sign', async () => {
		const { ctx, requests } = context({ resource: 'hashtag', operation: 'getHashtag', hashtag: '#fyp' }, [
			{ data: { id: '1636', name: 'fyp' } },
		]);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/hashtags/fyp');
		expect(out[0].json).toEqual({ id: '1636', name: 'fyp' });
	});

	it('adds _meta only when asked', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'getUser', user: 'tiktok', options: { includeMetadata: true } },
			[{ data: { username: 'tiktok' }, credits_charged: 1, balance_remaining: 4678, cache: 'miss' }],
		);
		const out = await run(ctx);
		expect((out[0].json as Body)._meta).toMatchObject({ credits_charged: 1, balance_remaining: 4678 });
	});

	it('reads the balance with no query at all', async () => {
		const { ctx, requests } = context({ resource: 'account', operation: 'getBalance' }, [
			{ balance: 4679.87, rate_limit_qps: 20 },
		]);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/me');
		expect(requests[0].qs).toEqual({});
		expect(out[0].json).toMatchObject({ balance: 4679.87 });
	});

	it('leaves fresh out unless the option is on, and sends it when it is', async () => {
		const off = context({ resource: 'video', operation: 'getVideo', videoId: '1' }, [{ data: {} }]);
		await run(off.ctx);
		expect(off.requests[0].qs).not.toHaveProperty('fresh');
		const on = context({ resource: 'video', operation: 'getVideo', videoId: '1', options: { fresh: true } }, [
			{ data: {} },
		]);
		await run(on.ctx);
		expect(on.requests[0].qs).toMatchObject({ fresh: true });
	});
});

describe('paging', () => {
	it('stops at the limit instead of buying a whole page', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserVideos', user: 'tiktok', limit: 3 },
			[{ data: [{ id: '1' }, { id: '2' }, { id: '3' }], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/tiktok/videos');
		expect(requests[0].qs).toMatchObject({ count: 3 });
		expect(out).toHaveLength(3);
	});

	it('asks for a second page only when the first did not fill the limit', async () => {
		const { ctx, requests } = context(
			{ resource: 'video', operation: 'getComments', videoId: '7106594312292453675', limit: 4 },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: 'c1' },
				{ data: [{ id: '3' }, { id: '4' }], next_cursor: 'c2' },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests[0].url).toBe('/v1/videos/7106594312292453675/comments');
		expect(requests[1].qs).toMatchObject({ cursor: 'c1', count: 2 });
		expect(out).toHaveLength(4);
	});

	it('follows the cursor to the end when Return All is on', async () => {
		const { ctx, requests } = context(
			{ resource: 'hashtag', operation: 'getHashtagVideos', hashtag: 'fyp', returnAll: true },
			[
				{ data: [{ id: '1' }], next_cursor: 'c1' },
				{ data: [{ id: '2' }], next_cursor: 'c2' },
				{ data: [{ id: '3' }] },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(3);
		expect(requests[0].url).toBe('/v1/hashtags/fyp/videos');
		expect(requests[0].qs).toMatchObject({ count: 50 });
		expect(out.map((item) => (item.json as Body).id)).toEqual(['1', '2', '3']);
	});

	it('stops at Max Pages even when the cursor keeps going', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserVideos', user: 'tiktok', returnAll: true, options: { maxPages: 2 } },
			[{ data: [{ id: '1' }], next_cursor: 'always' }],
		);
		await run(ctx);
		expect(requests).toHaveLength(2);
	});

	it('stops on an empty page even when a cursor comes back', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserVideos', user: 'tiktok', returnAll: true },
			[{ data: [], next_cursor: 'c1' }],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(out).toHaveLength(0);
	});

	it('never pages a single read', async () => {
		const { ctx, requests } = context({ resource: 'video', operation: 'getVideo', videoId: '20' }, [
			{ data: { id: '20' }, next_cursor: 'c1' },
		]);
		await run(ctx);
		expect(requests).toHaveLength(1);
	});

	it('pages the followers and the following of an account like its videos', async () => {
		const followers = context(
			{ resource: 'user', operation: 'getUserFollowers', user: '@tiktok', limit: 3 },
			[
				{ data: [{ username: 'a' }, { username: 'b' }], next_cursor: 'c1' },
				{ data: [{ username: 'c' }], next_cursor: 'c2' },
			],
		);
		const out = await run(followers.ctx);
		expect(followers.requests).toHaveLength(2);
		expect(followers.requests[0].url).toBe('/v1/users/tiktok/followers');
		expect(followers.requests[0].qs).toEqual({ count: 3 });
		expect(followers.requests[1].qs).toEqual({ count: 1, cursor: 'c1' });
		expect(out.map((item) => (item.json as Body).username)).toEqual(['a', 'b', 'c']);

		const following = context(
			{ resource: 'user', operation: 'getUserFollowing', user: 'tiktok', returnAll: true },
			[{ data: [{ username: 'a' }] }],
		);
		await run(following.ctx);
		expect(following.requests[0].url).toBe('/v1/users/tiktok/following');
		expect(following.requests[0].qs).toEqual({ count: 50 });
	});

	it('searches videos with the query on every page', async () => {
		const { ctx, requests } = context(
			{ resource: 'search', operation: 'searchVideos', query: '  street   food ', limit: 4 },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: 's1' },
				{ data: [{ id: '3' }, { id: '4' }], next_cursor: 's2' },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests[0].url).toBe('/v1/search/videos');
		expect(requests[0].qs).toEqual({ query: 'street food', count: 4 });
		expect(requests[1].qs).toEqual({ query: 'street food', count: 2, cursor: 's1' });
		expect(out).toHaveLength(4);
	});

	it('searches accounts with the query on every page', async () => {
		const { ctx, requests } = context(
			{ resource: 'search', operation: 'searchUsers', query: '  Cooking   tips ', limit: 3 },
			[
				{ data: [{ username: 'a' }, { username: 'b' }], next_cursor: 'u1' },
				{ data: [{ username: 'c' }] },
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(2);
		expect(requests[0].url).toBe('/v1/search/users');
		expect(requests[0].qs).toEqual({ query: 'Cooking tips', count: 3 });
		expect(requests[1].qs).toEqual({ query: 'Cooking tips', count: 1, cursor: 'u1' });
		expect(out.map((item) => (item.json as Body).username)).toEqual(['a', 'b', 'c']);
	});

	it('pages the reposts and the playlists of an account, then the videos of a playlist', async () => {
		const reposts = context(
			{ resource: 'user', operation: 'getUserReposts', user: '@tiktok', limit: 3 },
			[
				{ data: [{ id: '1' }, { id: '2' }], next_cursor: '16' },
				{ data: [{ id: '3' }] },
			],
		);
		await run(reposts.ctx);
		expect(reposts.requests[0].url).toBe('/v1/users/tiktok/reposts');
		expect(reposts.requests[1].qs).toEqual({ count: 1, cursor: '16' });

		const lists = context(
			{ resource: 'user', operation: 'getUserPlaylists', user: 'tiktok', returnAll: true },
			[{ data: [{ id: '7681171537575824159', name: 'Songs' }] }],
		);
		const out = await run(lists.ctx);
		expect(lists.requests[0].url).toBe('/v1/users/tiktok/playlists');
		expect(lists.requests[0].qs).toEqual({ count: 50 });

		const videos = context(
			{
				resource: 'playlist',
				operation: 'getPlaylistVideos',
				playlistId: (out[0].json as Body).id,
				limit: 30,
			},
			[{ data: [{ id: '1' }] }],
		);
		await run(videos.ctx);
		expect(videos.requests[0].url).toBe('/v1/playlists/7681171537575824159/videos');
		expect(videos.requests[0].qs).toEqual({ count: 30 });
	});

	it('reads a sound and pages its videos', async () => {
		const one = context({ resource: 'music', operation: 'getMusic', musicId: ' 6696419263248336898 ' }, [
			{ data: { id: '6696419263248336898', videos: 73900 } },
		]);
		const out = await run(one.ctx);
		expect(one.requests[0].url).toBe('/v1/music/6696419263248336898');
		expect(one.requests[0].qs).toEqual({});
		expect((out[0].json as Body).videos).toBe(73900);

		const videos = context(
			{ resource: 'music', operation: 'getMusicVideos', musicId: '6696419263248336898', limit: 40 },
			[
				{ data: Array.from({ length: 30 }, (_, n) => ({ id: String(n) })), next_cursor: '30' },
				{ data: Array.from({ length: 10 }, (_, n) => ({ id: String(30 + n) })), next_cursor: '60' },
			],
		);
		const list = await run(videos.ctx);
		expect(videos.requests[1].qs).toEqual({ count: 10, cursor: '30' });
		expect(list).toHaveLength(40);
	});

	it('reads related and trending videos once, with Limit as count and no cursor', async () => {
		const related = context(
			{ resource: 'video', operation: 'getRelatedVideos', videoId: '7708543740230536461', limit: 40 },
			[{ data: [{ id: '1' }, { id: '2' }], next_cursor: 'never' }],
		);
		await run(related.ctx);
		expect(related.requests).toHaveLength(1);
		expect(related.requests[0].url).toBe('/v1/videos/7708543740230536461/related');
		expect(related.requests[0].qs).toEqual({ count: 16 });

		const trending = context({ resource: 'video', operation: 'getTrendingVideos', limit: 20 }, [
			{ data: [{ id: '1' }] },
		]);
		await run(trending.ctx);
		expect(trending.requests).toHaveLength(1);
		expect(trending.requests[0].url).toBe('/v1/trending/videos');
		expect(trending.requests[0].qs).toEqual({ count: 20 });

		// Without a Limit: the most the list has.
		const all = context({ resource: 'video', operation: 'getTrendingVideos' }, [{ data: [] }]);
		await run(all.ctx);
		expect(all.requests[0].qs).toEqual({ count: 50 });
	});

	it('searches hashtags once, with the query, Limit as count and no cursor', async () => {
		const tags = context(
			{ resource: 'search', operation: 'searchHashtags', query: '  street   food ', limit: 40 },
			[{ data: [{ name: 'food' }, { name: 'recipe' }], next_cursor: 'never' }],
		);
		const out = await run(tags.ctx);
		expect(tags.requests).toHaveLength(1);
		expect(tags.requests[0].url).toBe('/v1/search/hashtags');
		expect(tags.requests[0].qs).toEqual({ query: 'street food', count: 30 });
		expect(out.map((item) => item.json.name)).toEqual(['food', 'recipe']);

		const few = context(
			{ resource: 'search', operation: 'searchHashtags', query: 'recipe', limit: 5, options: { fresh: true } },
			[{ data: [] }],
		);
		await run(few.ctx);
		expect(few.requests[0].qs).toEqual({ query: 'recipe', count: 5, fresh: true });
	});

	it('searches sounds and live rooms with the query on every page', async () => {
		const music = context(
			{ resource: 'search', operation: 'searchMusic', query: '  lofi   beats ', limit: 3 },
			[{ data: [{ id: '1' }, { id: '2' }], next_cursor: '12-abc' }, { data: [{ id: '3' }] }],
		);
		const out = await run(music.ctx);
		expect(music.requests[0].url).toBe('/v1/search/music');
		expect(music.requests[0].qs).toEqual({ query: 'lofi beats', count: 3 });
		expect(music.requests[1].qs).toEqual({ query: 'lofi beats', count: 1, cursor: '12-abc' });
		expect(out).toHaveLength(3);

		const live = context({ resource: 'search', operation: 'searchLive', query: 'cooking', limit: 12 }, [
			{ data: [{ room_id: '7' }] },
		]);
		await run(live.ctx);
		expect(live.requests[0].url).toBe('/v1/search/live');
		expect(live.requests[0].qs).toEqual({ query: 'cooking', count: 12 });
	});

	it('reads the live state of an account and the transcript of a video as one item', async () => {
		const live = context({ resource: 'user', operation: 'getUserLive', user: '@tiktok' }, [
			{ data: { live: false }, credits_charged: 1 },
		]);
		const out = await run(live.ctx);
		expect(live.requests[0].url).toBe('/v1/users/tiktok/live');
		expect(live.requests[0].qs).toEqual({});
		expect(out[0].json).toEqual({ live: false });

		const plain = context(
			{ resource: 'video', operation: 'getVideoTranscript', videoId: '7708543740230536461' },
			[{ data: { text: 'hello world' } }],
		);
		const t = await run(plain.ctx);
		expect(plain.requests[0].url).toBe('/v1/videos/7708543740230536461/transcript');
		expect(plain.requests[0].qs).toEqual({});
		expect(t).toHaveLength(1);

		const lang = context(
			{ resource: 'video', operation: 'getVideoTranscript', videoId: '7708543740230536461', lang: ' eng-US ' },
			[{ data: { text: 'hello world' } }],
		);
		await run(lang.ctx);
		expect(lang.requests[0].qs).toEqual({ lang: 'eng-US' });
	});

	it('reads the replies to a comment on the route of its video', async () => {
		const { ctx, requests } = context(
			{
				resource: 'video',
				operation: 'getCommentReplies',
				videoId: '7106594312292453675',
				commentId: ' 7444093498376454914 ',
				limit: 5,
			},
			[{ data: [{ id: '1', reply_to_id: '7444093498376454914' }] }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/videos/7106594312292453675/comments/7444093498376454914/replies');
		expect(requests[0].qs).toEqual({ count: 5 });
		expect(out).toHaveLength(1);
	});
});

describe('batches', () => {
	it('folds a comma separated list of usernames into one request', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUsers', usernames: '@tiktok, nba ,espn' },
			[{ data: [{ username: 'tiktok' }] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/batch');
		expect(requests[0].qs).toEqual({ usernames: 'tiktok,nba,espn' });
	});

	it('gets the newest videos of many accounts, one item per account', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUsersVideos', users: '@tiktok, nba', perUser: 3 },
			[
				{
					data: [
						{ user: 'tiktok', videos: [{ id: '1' }, { id: '2' }, { id: '3' }], next_cursor: 'c1' },
						{ user: 'nba', videos: [] },
					],
				},
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/users/videos/batch');
		expect(requests[0].qs).toEqual({ users: 'tiktok,nba', count: 3 });
		expect(out.map((o) => (o.json as Body).user)).toEqual(['tiktok', 'nba']);
	});

	it('sends a batch of video ids as ids', async () => {
		const { ctx, requests } = context(
			{ resource: 'video', operation: 'getVideos', videoIds: '7106594312292453675, 7106594312292453676 ,' },
			[{ data: [{ id: '7106594312292453675' }, { id: '7106594312292453676' }] }],
		);
		const out = await run(ctx);
		expect(requests[0].url).toBe('/v1/videos/batch');
		expect(requests[0].qs).toEqual({ ids: '7106594312292453675,7106594312292453676' });
		expect(out).toHaveLength(2);
	});

	it('gets the comments of many videos, one item per video', async () => {
		const { ctx, requests } = context(
			{
				resource: 'video',
				operation: 'getVideosComments',
				videoIds: '7106594312292453675, 7106594312292453676 ,',
				perVideo: 5,
			},
			[
				{
					data: [
						{ video_id: '7106594312292453675', comments: [{ id: '1' }, { id: '2' }], next_cursor: '2' },
						{ video_id: '7106594312292453676', comments: [] },
					],
				},
			],
		);
		const out = await run(ctx);
		expect(requests).toHaveLength(1);
		expect(requests[0].url).toBe('/v1/videos/comments/batch');
		expect(requests[0].qs).toEqual({ ids: '7106594312292453675,7106594312292453676', count: 5 });
		expect(out.map((o) => (o.json as Body).video_id)).toEqual([
			'7106594312292453675',
			'7106594312292453676',
		]);
	});

	it('asks for 20 comments of each video when Comments per Video is not set', async () => {
		const { ctx, requests } = context(
			{ resource: 'video', operation: 'getVideosComments', videoIds: '20' },
			[{ data: [{ video_id: '20', comments: [] }] }],
		);
		await run(ctx);
		expect(requests[0].qs).toEqual({ ids: '20', count: 20 });
	});

	it('reports the inputs a batch skipped, with the metadata option on', async () => {
		const { ctx } = context(
			{ resource: 'video', operation: 'getVideos', videoIds: '20,999', options: { includeMetadata: true } },
			[{ data: [{ id: '20' }], errors: [{ input: '999', code: 'not_found', reason: 'removed' }] }],
		);
		const out = await run(ctx);
		expect((out[1].json as Body)._errors).toEqual([{ input: '999', code: 'not_found', reason: 'removed' }]);
	});
});

describe('path safety', () => {
	it('refuses a path value that is empty or only dots, which encoding does not change', async () => {
		for (const bad of ['..', '.', ' ', '']) expect(() => segment(bad)).toThrow(/only dots/);
		expect(segment(' a/b ')).toBe('a%2Fb');
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserVideos', user: '..', limit: 1 },
			[{ data: [] }],
		);
		await expect(run(ctx)).rejects.toThrow();
		expect(requests).toHaveLength(0);
	});

	it('url-encodes a user so a path cannot be escaped', async () => {
		const { ctx, requests } = context(
			{ resource: 'user', operation: 'getUserVideos', user: '../../me', limit: 1 },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/users/..%2F..%2Fme/videos');
	});

	it('url-encodes a comment id too', async () => {
		const { ctx, requests } = context(
			{ resource: 'video', operation: 'getCommentReplies', videoId: '1', commentId: '2/../../me', limit: 1 },
			[{ data: [] }],
		);
		await run(ctx);
		expect(requests[0].url).toBe('/v1/videos/1/comments/2%2F..%2F..%2Fme/replies');
	});
});

describe('failures', () => {
	it('carries on with an error item when the node is set to continue', async () => {
		const { ctx } = context(
			{ resource: 'user', operation: 'getUser', user: 'tiktok' },
			[new Error('balance is zero') as never],
			{ continueOnFail: true },
		);
		const out = await run(ctx);
		expect(out[0].json).toMatchObject({ error: 'balance is zero' });
	});

	it('throws otherwise', async () => {
		const { ctx } = context({ resource: 'user', operation: 'getUser', user: 'tiktok' }, [
			new Error('balance is zero') as never,
		]);
		await expect(run(ctx)).rejects.toThrow();
	});

	it('keeps one output item per input item', async () => {
		const { ctx } = context({ resource: 'user', operation: 'getUser', user: 'tiktok' }, [{ data: { username: 'tiktok' } }], {
			items: 3,
		});
		const out = await run(ctx);
		expect(out).toHaveLength(3);
		expect(out.map((item) => item.pairedItem)).toEqual([{ item: 0 }, { item: 1 }, { item: 2 }]);
	});
});

describe('the node description', () => {
	const description = new Tikdataapi().description;

	it('names every resource of the operation table', () => {
		const resource = description.properties.find((p) => p.name === 'resource');
		const values = (resource?.options ?? []).map((o) => (o as { value: string }).value);
		expect(values.sort()).toEqual(Object.keys(OPERATIONS).sort());
	});

	it('shows the paging fields for every paged operation and for nothing else', () => {
		const returnAll = description.properties.find((p) => p.name === 'returnAll');
		const shown = (returnAll?.displayOptions?.show?.operation ?? []) as string[];
		expect(shown.sort()).toEqual([
			'getCommentReplies',
			'getComments',
			'getHashtagVideos',
			'getMusicVideos',
			'getPlaylistVideos',
			'getUserFollowers',
			'getUserFollowing',
			'getUserPlaylists',
			'getUserReposts',
			'getUserVideos',
			'searchLive',
			'searchMusic',
			'searchUsers',
			'searchVideos',
		]);
	});

	it('shows a Limit with no Return All for the lists that have no cursor', () => {
		const limits = description.properties.filter((p) => p.name === 'limit');
		const capped = limits.find((p) => p.displayOptions?.show?.returnAll === undefined);
		expect(((capped?.displayOptions?.show?.operation ?? []) as string[]).sort()).toEqual([
			'getRelatedVideos',
			'getTrendingVideos',
		]);
	});

	it('gives hashtag search a Limit of its own, 1 to 30 with 10 by default, and a Query', () => {
		const limits = description.properties.filter((p) => p.name === 'limit');
		const tags = limits.find((p) =>
			((p.displayOptions?.show?.operation ?? []) as string[]).includes('searchHashtags'),
		);
		expect(tags?.default).toBe(10);
		expect(tags?.typeOptions).toEqual({ minValue: 1, maxValue: 30 });
		expect(tags?.displayOptions?.show?.operation).toEqual(['searchHashtags']);
		const query = description.properties.find((p) => p.name === 'query');
		expect(query?.displayOptions?.show?.operation).toContain('searchHashtags');
	});
});
