/**
 * One table for every read the node can do.
 *
 * Kept free of n8n imports so it can be unit tested on its own, and so the node
 * file stays a thin loop over this table.
 *
 * The operation values are the names of the tools of the hosted MCP server, in
 * camel case: `getUserVideos` is the MCP tool `get_user_videos`. The LangChain
 * toolkit and the LlamaIndex tool spec use the same names.
 */

export type Resource = 'user' | 'video' | 'hashtag' | 'music' | 'playlist' | 'search' | 'account';

export interface OperationSpec {
	/** Value stored in the `operation` parameter: the MCP tool name in camel case. */
	name: string;
	/** Label in the node's operation dropdown. */
	displayName: string;
	/** What the dropdown says under the label. */
	description: string;
	/** Sentence for the node creator panel, such as "Get a profile". */
	action: string;
	/** REST path. Every value in it is already url-encoded. */
	path: (p: Params) => string;
	/** Fixed query parameters built from the node's own fields. */
	query?: (p: Params) => Record<string, string | number | boolean | undefined>;
	/** Reads a page at a time and answers `next_cursor`. */
	paged?: boolean;
	/**
	 * A list with no cursor (related and trending videos, hashtag search): one
	 * read of at most this many items. The Limit field sets `count`; there is no
	 * next page.
	 */
	maxCount?: number;
	/** Where the entities sit in the response body. */
	collection: 'data' | 'single';
	/** Shown in the field hints, so the cost is visible while building a flow. */
	credits: string;
}

export interface Params {
	/** A username (with or without @) or a sec_uid. */
	user?: string;
	/** Usernames, comma separated, for the profile batch. */
	usernames?: string;
	/** Usernames or sec_uids, comma separated, for the video lists batch. */
	users?: string;
	/** Videos for each account in the video lists batch. */
	perUser?: number;
	videoId?: string;
	/** Video ids, comma separated. */
	videoIds?: string;
	/** Comments for each video in the comments batch. */
	perVideo?: number;
	commentId?: string;
	hashtag?: string;
	/** The numeric id of a sound. */
	musicId?: string;
	/** The numeric id of a playlist. */
	playlistId?: string;
	/** The words of a video, account, sound, live or hashtag search. */
	query?: string;
	/** The language of a transcript: eng-US, or its first part, eng. Empty for the default. */
	lang?: string;
	count?: number;
	cursor?: string;
	fresh?: boolean;
}

/** Usernames arrive from users in every shape. Take the @ off and trim. */
export function cleanUser(value: string): string {
	return String(value ?? '').trim().replace(/^@/, '');
}

/** "#FYP " -> "FYP". The API ignores case, so the case stays as it is. */
export function cleanHashtag(value: string): string {
	return String(value ?? '').trim().replace(/^#/, '');
}

/** " street   food " -> "street food". The API does the same; the case stays as it is. */
export function cleanQuery(value: string): string {
	return String(value ?? '').trim().replace(/\s+/g, ' ');
}

/** "a, @b ,c" -> "a,b,c". Empty entries are dropped. */
export function cleanList(value: string, users: boolean): string {
	return String(value ?? '')
		.split(',')
		.map((entry) => (users ? cleanUser(entry) : entry.trim()))
		.filter((entry) => entry.length > 0)
		.join(',');
}

/**
 * One URL path segment from a node field. A slash is sent percent-encoded.
 * encodeURIComponent leaves a dot as it is, so a value that is empty or only
 * dots ("..") is refused: it would point at another path.
 */
export function segment(value: string): string {
	const clean = String(value ?? '').trim();
	if (clean.replace(/\./g, '') === '') {
		throw new Error(
			'A user, video ID, comment ID, hashtag, music ID or playlist ID must not be empty or only dots',
		);
	}
	return encodeURIComponent(clean);
}

const paths = {
	user: (p: Params) => segment(cleanUser(p.user ?? '')),
	video: (p: Params) => segment(String(p.videoId ?? '')),
	hashtag: (p: Params) => segment(cleanHashtag(p.hashtag ?? '')),
	music: (p: Params) => segment(String(p.musicId ?? '')),
	playlist: (p: Params) => segment(String(p.playlistId ?? '')),
};

export const OPERATIONS: Record<Resource, OperationSpec[]> = {
	user: [
		{
			name: 'getUser',
			displayName: 'Get',
			description: 'Get the public profile of one account, by username or sec_uid',
			action: 'Get a profile',
			path: (p) => `/v1/users/${paths.user(p)}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getUsers',
			displayName: 'Get Many',
			description: 'Get up to 100 profiles in one request, by username',
			action: 'Get many profiles',
			path: () => '/v1/users/batch',
			query: (p) => ({ usernames: cleanList(p.usernames ?? '', true) }),
			collection: 'data',
			credits: '1 credit per profile found. Usernames that do not exist cost nothing.',
		},
		{
			name: 'getUserVideos',
			displayName: 'Get Videos',
			description: 'Get the videos of an account: pinned videos first, then newest first',
			action: 'Get the videos of an account',
			path: (p) => `/v1/users/${paths.user(p)}/videos`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video. A private account gives an empty list, free.',
		},
		{
			name: 'getUsersVideos',
			displayName: 'Get Videos of Many',
			description:
				'Get the newest videos of up to 20 accounts in one request, by username or sec_uid, one item per account',
			action: 'Get the videos of many accounts',
			path: () => '/v1/users/videos/batch',
			query: (p) => ({ users: cleanList(p.users ?? '', true), count: p.perUser }),
			collection: 'data',
			credits: '0.25 credit per video. An account with no public videos costs nothing.',
		},
		{
			name: 'getUserFollowers',
			displayName: 'Get Followers',
			description:
				'Get the accounts that follow an account, newest first. Their counts may be rounded; Get gives the exact ones',
			action: 'Get the followers of an account',
			path: (p) => `/v1/users/${paths.user(p)}/followers`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per profile. An empty list is free.',
		},
		{
			name: 'getUserFollowing',
			displayName: 'Get Following',
			description:
				'Get the accounts that an account follows, newest first. Their counts may be rounded; Get gives the exact ones',
			action: 'Get the accounts an account follows',
			path: (p) => `/v1/users/${paths.user(p)}/following`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per profile. An empty list is free.',
		},
		{
			name: 'getUserReposts',
			displayName: 'Get Reposts',
			description: 'Get the videos that an account reposted, in the order of TikTok',
			action: 'Get the reposts of an account',
			path: (p) => `/v1/users/${paths.user(p)}/reposts`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video. A private account gives an empty list, free.',
		},
		{
			name: 'getUserPlaylists',
			displayName: 'Get Playlists',
			description:
				'Get the playlists that an account made: id, name, number of videos, cover and author. Playlist > Get Videos reads the videos of one',
			action: 'Get the playlists of an account',
			path: (p) => `/v1/users/${paths.user(p)}/playlists`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per playlist. An account with no playlist gives an empty list, free.',
		},
		{
			name: 'getUserLive',
			displayName: 'Get Live State',
			description:
				'Get whether an account is live now: room id, title, viewers now, start time and cover when it is, live false when it is not. No stream addresses',
			action: 'Get the live state of an account',
			path: (p) => `/v1/users/${paths.user(p)}/live`,
			collection: 'single',
			credits: '1 credit, live or not.',
		},
	],
	video: [
		{
			name: 'getVideo',
			displayName: 'Get',
			description: 'Get one video by id, with its author, sound and counts',
			action: 'Get a video',
			path: (p) => `/v1/videos/${paths.video(p)}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getVideos',
			displayName: 'Get Many',
			description: 'Get up to 100 videos by id in one request',
			action: 'Get many videos',
			path: () => '/v1/videos/batch',
			query: (p) => ({ ids: cleanList(p.videoIds ?? '', false) }),
			collection: 'data',
			credits: '1 credit per video found. Deleted, private and removed videos cost nothing.',
		},
		{
			name: 'getRelatedVideos',
			displayName: 'Get Related',
			description:
				'Get the videos that TikTok shows next to a video ("You may like"). One page of up to 16, with no next page',
			action: 'Get the related videos of a video',
			path: (p) => `/v1/videos/${paths.video(p)}/related`,
			maxCount: 16,
			collection: 'data',
			credits: '0.25 credit per video.',
		},
		{
			name: 'getTrendingVideos',
			displayName: 'Get Trending',
			description:
				'Get the videos of the explore feed that TikTok shows a logged-out visitor. Up to 50, no repeats, with no next page',
			action: 'Get trending videos',
			path: () => '/v1/trending/videos',
			maxCount: 50,
			collection: 'data',
			credits: '0.25 credit per video.',
		},
		{
			name: 'getVideoTranscript',
			displayName: 'Get Transcript',
			description:
				'Get the transcript of a video from its subtitles (most made by the speech recognition of TikTok): timed segments, the whole text, the language and the languages the video has',
			action: 'Get the transcript of a video',
			path: (p) => `/v1/videos/${paths.video(p)}/transcript`,
			query: (p) => ({ lang: String(p.lang ?? '').trim() || undefined }),
			collection: 'single',
			credits: '1 credit. A video with no subtitles is a not_found, free.',
		},
		{
			name: 'getComments',
			displayName: 'Get Comments',
			description: 'Get the comments of a video: pinned first, then the most relevant',
			action: 'Get the comments of a video',
			path: (p) => `/v1/videos/${paths.video(p)}/comments`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per comment. A video with comments turned off gives an empty list, free.',
		},
		{
			name: 'getVideosComments',
			displayName: 'Get Comments of Many',
			description:
				'Get the comments of up to 20 videos in one request, by video id, one item per video: pinned first, then the most relevant',
			action: 'Get the comments of many videos',
			path: () => '/v1/videos/comments/batch',
			query: (p) => ({ ids: cleanList(p.videoIds ?? '', false), count: p.perVideo }),
			collection: 'data',
			credits:
				'0.25 credit per comment. A video with no comments, or with comments turned off, costs nothing.',
		},
		{
			name: 'getCommentReplies',
			displayName: 'Get Comment Replies',
			description: 'Get the replies to one comment of a video, oldest first',
			action: 'Get the replies to a comment',
			path: (p) =>
				`/v1/videos/${paths.video(p)}/comments/${segment(String(p.commentId ?? ''))}/replies`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per reply.',
		},
	],
	hashtag: [
		{
			name: 'getHashtag',
			displayName: 'Get',
			description: 'Get one hashtag with its counts of videos and views',
			action: 'Get a hashtag',
			path: (p) => `/v1/hashtags/${paths.hashtag(p)}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getHashtagVideos',
			displayName: 'Get Videos',
			description: 'Get the videos of a hashtag, in the order of the hashtag page (popular, not newest)',
			action: 'Get the videos of a hashtag',
			path: (p) => `/v1/hashtags/${paths.hashtag(p)}/videos`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video.',
		},
	],
	music: [
		{
			name: 'getMusic',
			displayName: 'Get',
			description:
				'Get one sound by id: title, author, album, duration, and the number of videos that use it (rounded by TikTok)',
			action: 'Get a sound',
			path: (p) => `/v1/music/${paths.music(p)}`,
			collection: 'single',
			credits: '1 credit.',
		},
		{
			name: 'getMusicVideos',
			displayName: 'Get Videos',
			description: 'Get the videos that use a sound, in the order of the sound page (popular, not newest)',
			action: 'Get the videos of a sound',
			path: (p) => `/v1/music/${paths.music(p)}/videos`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video.',
		},
	],
	playlist: [
		{
			name: 'getPlaylistVideos',
			displayName: 'Get Videos',
			description: 'Get the videos of a playlist, in its order',
			action: 'Get the videos of a playlist',
			path: (p) => `/v1/playlists/${paths.playlist(p)}/videos`,
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video. An empty playlist is free.',
		},
	],
	search: [
		{
			name: 'searchVideos',
			displayName: 'Search Videos',
			description:
				'Get the videos that the general ("Top") search of TikTok finds for a query, in the order of TikTok. Videos only',
			action: 'Search videos',
			path: () => '/v1/search/videos',
			query: (p) => ({ query: cleanQuery(p.query ?? '') }),
			paged: true,
			collection: 'data',
			credits: '0.25 credit per video. A query with no result gives an empty list, free.',
		},
		{
			name: 'searchUsers',
			displayName: 'Search Accounts',
			description:
				'Get the accounts that the account search of TikTok ("Users" tab) finds for a query, in the order of TikTok. Short profiles; their follower counts are rounded',
			action: 'Search accounts',
			path: () => '/v1/search/users',
			query: (p) => ({ query: cleanQuery(p.query ?? '') }),
			paged: true,
			collection: 'data',
			credits: '0.25 credit per profile. A query with no result gives an empty list, free.',
		},
		{
			name: 'searchMusic',
			displayName: 'Search Sounds',
			description:
				'Get the sounds that the sound search of TikTok ("Sounds" tab) finds for a query, in the order of TikTok. Short sounds; Music > Get gives the full sound',
			action: 'Search sounds',
			path: () => '/v1/search/music',
			query: (p) => ({ query: cleanQuery(p.query ?? '') }),
			paged: true,
			collection: 'data',
			credits: '0.25 credit per sound. A query with no result gives an empty list, free.',
		},
		{
			name: 'searchLive',
			displayName: 'Search Live Rooms',
			description:
				'Get the live rooms that the live search of TikTok ("LIVE" tab) finds for a query, in the order of TikTok. No stream addresses',
			action: 'Search live rooms',
			path: () => '/v1/search/live',
			query: (p) => ({ query: cleanQuery(p.query ?? '') }),
			paged: true,
			collection: 'data',
			credits: '0.25 credit per room. A query with no result gives an empty list, free.',
		},
		{
			name: 'searchHashtags',
			displayName: 'Search Hashtags',
			description:
				'Get the hashtags for a query, most used first. TikTok gives a logged-out visitor no hashtag search, so this ranks the hashtags of about 24 videos of the general search: result_videos and result_plays count those videos only; Hashtag > Get gives the totals. Up to 30, with no next page',
			action: 'Search hashtags',
			path: () => '/v1/search/hashtags',
			query: (p) => ({ query: cleanQuery(p.query ?? '') }),
			maxCount: 30,
			collection: 'data',
			credits: '0.25 credit per hashtag. A query with no result gives an empty list, free.',
		},
	],
	account: [
		{
			name: 'getBalance',
			displayName: 'Get Balance',
			description: 'Get the credits left on the key and its rate limit',
			action: 'Get the balance',
			path: () => '/v1/me',
			collection: 'single',
			credits: 'Free.',
		},
	],
};

export function findOperation(resource: string, operation: string): OperationSpec {
	const found = OPERATIONS[resource as Resource]?.find((spec) => spec.name === operation);
	if (!found) throw new Error(`Unknown operation "${operation}" for resource "${resource}"`);
	return found;
}

/** The API serves at most 50 per page, whatever the caller asks for. */
export const MAX_PAGE = 50;

/** A page size that neither over-fetches nor wastes a round trip. */
export function pageSize(remaining: number): number {
	return Math.max(1, Math.min(MAX_PAGE, remaining));
}
