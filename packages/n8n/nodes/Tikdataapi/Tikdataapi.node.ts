import type {
	IDataObject,
	IExecuteFunctions,
	IHttpRequestOptions,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
} from 'n8n-workflow';
import { NodeApiError, NodeOperationError } from 'n8n-workflow';

import { MAX_PAGE, OPERATIONS, findOperation, pageSize, type Params, type Resource } from './operations';

const BASE_URL = 'https://api.tikdataapi.com';

const RESOURCES: Array<{ name: string; value: Resource }> = [
	{ name: 'User', value: 'user' },
	{ name: 'Video', value: 'video' },
	{ name: 'Hashtag', value: 'hashtag' },
	{ name: 'Music', value: 'music' },
	{ name: 'Playlist', value: 'playlist' },
	{ name: 'Search', value: 'search' },
	{ name: 'Account', value: 'account' },
];

/** Operations that page with a cursor, for displayOptions. */
const paged = Object.values(OPERATIONS)
	.flat()
	.filter((spec) => spec.paged)
	.map((spec) => spec.name);

/** Hashtag search: a list with no cursor that has a Limit of its own (1 to 30, default 10). */
const hashtagSearch = 'searchHashtags';

/** Lists with no cursor: one read, its size set by Limit. */
const capped = Object.values(OPERATIONS)
	.flat()
	.filter((spec) => spec.maxCount !== undefined && spec.name !== hashtagSearch)
	.map((spec) => spec.name);

const videoIdOperations = [
	'getVideo',
	'getComments',
	'getCommentReplies',
	'getRelatedVideos',
	'getVideoTranscript',
];

export class Tikdataapi implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'tikdataapi',
		name: 'tikdataapi',
		icon: { light: 'file:tikdataapi.svg', dark: 'file:tikdataapi.dark.svg' },
		group: ['input'],
		version: 1,
		subtitle: '={{$parameter["operation"] + ": " + $parameter["resource"]}}',
		description:
			'Read public TikTok data: profiles, followers and following, reposts, playlists, live state, videos, transcripts, related and trending videos, comments, replies, hashtags, sounds, video, account, sound, live and hashtag search',
		defaults: { name: 'tikdataapi' },
		inputs: ['main'] as unknown as INodeTypeDescription['inputs'],
		outputs: ['main'] as unknown as INodeTypeDescription['outputs'],
		usableAsTool: true,
		credentials: [{ name: 'tikdataapiApi', required: true }],
		properties: [
			{
				displayName: 'Resource',
				name: 'resource',
				type: 'options',
				noDataExpression: true,
				default: 'user',
				options: RESOURCES,
			},
			...RESOURCES.map(({ value: resource }) => ({
				displayName: 'Operation',
				name: 'operation',
				type: 'options' as const,
				noDataExpression: true,
				displayOptions: { show: { resource: [resource] } },
				default: OPERATIONS[resource][0].name,
				options: OPERATIONS[resource].map((spec) => ({
					name: spec.displayName,
					value: spec.name,
					description: `${spec.description}. ${spec.credits}`,
					action: spec.action,
				})),
			})),
			{
				displayName: 'User',
				name: 'user',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'tiktok',
				description:
					'Username (with or without the leading @) or sec_uid. The sec_uid stays the same when the username changes.',
				displayOptions: {
					show: {
						resource: ['user'],
						operation: [
							'getUser',
							'getUserVideos',
							'getUserFollowers',
							'getUserFollowing',
							'getUserReposts',
							'getUserPlaylists',
							'getUserLive',
						],
					},
				},
			},
			{
				displayName: 'Usernames',
				name: 'usernames',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'tiktok,nba,espn',
				description: 'Usernames, comma separated. At most 100 in one request.',
				displayOptions: { show: { resource: ['user'], operation: ['getUsers'] } },
			},
			{
				displayName: 'Users',
				name: 'users',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'tiktok,nba',
				description: 'Usernames or sec_uids, comma separated. At most 20 in one request.',
				displayOptions: { show: { resource: ['user'], operation: ['getUsersVideos'] } },
			},
			{
				displayName: 'Videos per Account',
				name: 'perUser',
				type: 'number',
				typeOptions: { minValue: 1, maxValue: 16 },
				default: 3,
				description: 'How many of the newest videos to get for each account, 1 to 16. Pinned videos come first.',
				displayOptions: { show: { resource: ['user'], operation: ['getUsersVideos'] } },
			},
			{
				displayName: 'Video ID',
				name: 'videoId',
				type: 'string',
				required: true,
				default: '',
				placeholder: '7106594312292453675',
				description: 'The number at the end of the address of the video',
				displayOptions: { show: { resource: ['video'], operation: videoIdOperations } },
			},
			{
				displayName: 'Video IDs',
				name: 'videoIds',
				type: 'string',
				required: true,
				default: '',
				placeholder: '7106594312292453675,7106594312292453676',
				description: 'Video IDs, comma separated. At most 100 in one request.',
				displayOptions: { show: { resource: ['video'], operation: ['getVideos'] } },
			},
			{
				displayName: 'Video IDs',
				name: 'videoIds',
				type: 'string',
				required: true,
				default: '',
				placeholder: '7106594312292453675,7106594312292453676',
				description: 'Video IDs, comma separated. At most 20 in one request.',
				displayOptions: { show: { resource: ['video'], operation: ['getVideosComments'] } },
			},
			{
				displayName: 'Comments per Video',
				name: 'perVideo',
				type: 'number',
				typeOptions: { minValue: 1, maxValue: 50 },
				default: 20,
				description:
					'How many comments to get for each video, 1 to 50. Pinned comments come first. To read more of one video, give its next_cursor to Get Comments.',
				displayOptions: { show: { resource: ['video'], operation: ['getVideosComments'] } },
			},
			{
				displayName: 'Comment ID',
				name: 'commentId',
				type: 'string',
				required: true,
				default: '',
				placeholder: '7444093498376454914',
				description: 'The ID of the comment, from the output of Get Comments',
				displayOptions: { show: { resource: ['video'], operation: ['getCommentReplies'] } },
			},
			{
				displayName: 'Language',
				name: 'lang',
				type: 'string',
				default: '',
				placeholder: 'eng-US',
				description:
					'The language of the transcript, as TikTok names it (eng-US) or its first part (eng). Leave empty for the first speech-recognition transcript.',
				displayOptions: { show: { resource: ['video'], operation: ['getVideoTranscript'] } },
			},
			{
				displayName: 'Hashtag',
				name: 'hashtag',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'fyp',
				description: 'The hashtag, with or without the leading #, in any case',
				displayOptions: { show: { resource: ['hashtag'] } },
			},
			{
				displayName: 'Music ID',
				name: 'musicId',
				type: 'string',
				required: true,
				default: '',
				placeholder: '6696419263248336898',
				description:
					'The number at the end of the address of the sound (tiktok.com/music/name-ID), or music.id of a video',
				displayOptions: { show: { resource: ['music'] } },
			},
			{
				displayName: 'Playlist ID',
				name: 'playlistId',
				type: 'string',
				required: true,
				default: '',
				placeholder: '7681171537575824159',
				description: 'The ID of the playlist, from the output of User > Get Playlists',
				displayOptions: { show: { resource: ['playlist'] } },
			},
			{
				displayName: 'Query',
				name: 'query',
				type: 'string',
				required: true,
				default: '',
				placeholder: 'street food',
				description:
					'The words to search for, as typed in the search box of TikTok: 1 to 100 characters after runs of spaces are made one',
				displayOptions: {
					show: {
						resource: ['search'],
						operation: ['searchVideos', 'searchUsers', 'searchMusic', 'searchLive', hashtagSearch],
					},
				},
			},
			{
				displayName: 'Return All',
				name: 'returnAll',
				type: 'boolean',
				default: false,
				description:
					'Whether to follow the cursor until the data runs out. Every page costs credits, so set a Limit while you are building the flow.',
				displayOptions: { show: { operation: paged } },
			},
			{
				displayName: 'Limit',
				name: 'limit',
				type: 'number',
				typeOptions: { minValue: 1 },
				default: 20,
				description: 'Max number of results to return',
				displayOptions: { show: { operation: paged, returnAll: [false] } },
			},
			{
				displayName: 'Limit',
				name: 'limit',
				type: 'number',
				typeOptions: { minValue: 1, maxValue: 50 },
				default: 16,
				description:
					'Max number of results to return: up to 16 related videos, up to 50 trending videos. There is no next page.',
				displayOptions: { show: { operation: capped } },
			},
			{
				displayName: 'Limit',
				name: 'limit',
				type: 'number',
				typeOptions: { minValue: 1, maxValue: 30 },
				default: 10,
				description: 'Max number of hashtags to return, 1 to 30. There is no next page.',
				displayOptions: { show: { resource: ['search'], operation: [hashtagSearch] } },
			},
			{
				displayName: 'Options',
				name: 'options',
				type: 'collection',
				placeholder: 'Add option',
				default: {},
				displayOptions: {
					show: { resource: ['user', 'video', 'hashtag', 'music', 'playlist', 'search'] },
				},
				options: [
					{
						displayName: 'Skip Cache',
						name: 'fresh',
						type: 'boolean',
						default: false,
						description:
							'Whether to bypass the cache and read TikTok again. Costs double for an item with a cached copy. Leave it off unless the data must be seconds old.',
					},
					{
						displayName: 'Include Response Metadata',
						name: 'includeMetadata',
						type: 'boolean',
						default: false,
						description:
							'Whether to add _meta to every item with credits_charged, balance_remaining, cache and next_cursor',
					},
					{
						displayName: 'Max Pages',
						name: 'maxPages',
						type: 'number',
						typeOptions: { minValue: 1 },
						default: 50,
						description:
							'Safety stop for Return All. The node stops after this many pages even if the cursor continues.',
					},
				],
			},
		],
	};

	async execute(this: IExecuteFunctions): Promise<INodeExecutionData[][]> {
		const items = this.getInputData();
		const out: INodeExecutionData[] = [];

		for (let i = 0; i < items.length; i++) {
			try {
				const resource = this.getNodeParameter('resource', i) as string;
				const operation = this.getNodeParameter('operation', i) as string;
				const spec = findOperation(resource, operation);
				const options = this.getNodeParameter('options', i, {}) as IDataObject;

				const params: Params = {
					user: this.getNodeParameter('user', i, '') as string,
					usernames: this.getNodeParameter('usernames', i, '') as string,
					users: this.getNodeParameter('users', i, '') as string,
					perUser:
						operation === 'getUsersVideos'
							? (this.getNodeParameter('perUser', i, 3) as number)
							: undefined,
					videoId: this.getNodeParameter('videoId', i, '') as string,
					videoIds: this.getNodeParameter('videoIds', i, '') as string,
					perVideo:
						operation === 'getVideosComments'
							? (this.getNodeParameter('perVideo', i, 20) as number)
							: undefined,
					commentId: this.getNodeParameter('commentId', i, '') as string,
					hashtag: this.getNodeParameter('hashtag', i, '') as string,
					musicId: this.getNodeParameter('musicId', i, '') as string,
					playlistId: this.getNodeParameter('playlistId', i, '') as string,
					query: this.getNodeParameter('query', i, '') as string,
					lang: this.getNodeParameter('lang', i, '') as string,
					fresh: options.fresh === true ? true : undefined,
				};

				const base: IDataObject = {};
				for (const [key, value] of Object.entries(spec.query?.(params) ?? {})) {
					if (value !== undefined && value !== '') base[key] = value;
				}
				if (params.fresh) base.fresh = true;

				const returnAll = spec.paged
					? (this.getNodeParameter('returnAll', i, false) as boolean)
					: false;
				const limit = spec.paged
					? (this.getNodeParameter('limit', i, 20) as number)
					: spec.maxCount !== undefined
						? (this.getNodeParameter('limit', i, spec.maxCount) as number)
						: 0;
				const maxPages = Math.max(1, (options.maxPages as number) ?? 50);
				const includeMetadata = options.includeMetadata === true;

				let cursor: string | undefined;
				let collected = 0;
				let pages = 0;

				do {
					const qs: IDataObject = { ...base };
					if (spec.paged) {
						if (!returnAll) qs.count = pageSize(limit - collected);
						else qs.count = MAX_PAGE;
					} else if (spec.maxCount !== undefined) {
						qs.count = Math.max(1, Math.min(spec.maxCount, limit));
					}
					if (cursor) qs.cursor = cursor;

					const request: IHttpRequestOptions = {
						method: 'GET',
						baseURL: BASE_URL,
						url: spec.path(params),
						qs,
						headers: { accept: 'application/json' },
						json: true,
					};
					const body = (await this.helpers.httpRequestWithAuthentication.call(
						this,
						'tikdataapiApi',
						request,
					)) as IDataObject;

					const meta = includeMetadata
						? {
								_meta: {
									credits_charged: body.credits_charged,
									balance_remaining: body.balance_remaining,
									cache: body.cache,
									next_cursor: body.next_cursor,
									request_id: body.request_id,
								},
							}
						: {};

					if (spec.collection === 'single') {
						const single = (body.data as IDataObject) ?? body;
						out.push({ json: { ...single, ...meta }, pairedItem: { item: i } });
						break;
					}

					const rows = Array.isArray(body.data) ? (body.data as IDataObject[]) : [];
					for (const row of rows) {
						out.push({ json: { ...row, ...meta }, pairedItem: { item: i } });
					}
					collected += rows.length;
					pages += 1;

					// Errors for a batch request name the inputs that were skipped.
					if (Array.isArray(body.errors) && body.errors.length > 0 && includeMetadata) {
						out.push({ json: { _errors: body.errors }, pairedItem: { item: i } });
					}

					cursor = typeof body.next_cursor === 'string' ? body.next_cursor : undefined;
					if (rows.length === 0) break;
				} while (
					spec.paged &&
					cursor &&
					pages < maxPages &&
					(returnAll || collected < limit)
				);
			} catch (error) {
				if (this.continueOnFail()) {
					out.push({
						json: { error: (error as Error).message },
						pairedItem: { item: i },
					});
					continue;
				}
				if (error instanceof NodeOperationError || error instanceof NodeApiError) throw error;
				throw new NodeApiError(this.getNode(), error as never, { itemIndex: i });
			}
		}

		return [out];
	}
}
