// tikdataapi: typed client for https://api.tikdataapi.com.
// Everything under ./generated comes from openapi.yaml; regenerate with `pnpm generate`.
import { createClient, createConfig, type Client } from './generated/client/index.js';
import * as ops from './generated/sdk.gen.js';

export * from './generated/types.gen.js';
export * from './generated/sdk.gen.js';
export { client } from './generated/client.gen.js';

export interface TikdataapiOptions {
  /** Your key from https://tikdataapi.com/dashboard, `tt_live_...`. */
  apiKey: string;
  /** Override for tests or a private deployment. */
  baseUrl?: string;
  /** Custom fetch, for example an instrumented one. */
  fetch?: typeof globalThis.fetch;
}

/**
 * Build a client bound to one API key. The returned object carries every
 * operation from the API reference as a method, already pointed at this client:
 *
 *   const api = tikdataapi({ apiKey: process.env.TIKDATAAPI_KEY! });
 *   const { data } = await api.getUser({ path: { user: 'tiktok' } });
 *   console.log(data?.data.followers, data?.credits_charged);
 */
export function tikdataapi(o: TikdataapiOptions) {
  const client: Client = createClient(createConfig({
    baseUrl: o.baseUrl ?? 'https://api.tikdataapi.com',
    headers: { 'x-api-key': o.apiKey },
    ...(o.fetch ? { fetch: o.fetch } : {}),
  }));
  const bind = <F extends (opts: any) => any>(f: F) =>
    ((opts?: Parameters<F>[0]) => f({ ...(opts ?? {}), client })) as unknown as
      (opts?: Omit<NonNullable<Parameters<F>[0]>, 'client'>) => ReturnType<F>;
  return {
    client,
    getMe: bind(ops.getMe),
    listPacks: bind(ops.listPacks),
    createCheckout: bind(ops.createCheckout),
    getUser: bind(ops.getUser),
    getUsers: bind(ops.getUsers),
    getUserVideos: bind(ops.getUserVideos),
    getUsersVideos: bind(ops.getUsersVideos),
    getUserFollowers: bind(ops.getUserFollowers),
    getUserFollowing: bind(ops.getUserFollowing),
    getUserReposts: bind(ops.getUserReposts),
    getUserPlaylists: bind(ops.getUserPlaylists),
    getUserLive: bind(ops.getUserLive),
    getVideo: bind(ops.getVideo),
    getVideos: bind(ops.getVideos),
    getRelatedVideos: bind(ops.getRelatedVideos),
    getTrendingVideos: bind(ops.getTrendingVideos),
    getVideoTranscript: bind(ops.getVideoTranscript),
    getComments: bind(ops.getComments),
    getVideosComments: bind(ops.getVideosComments),
    getCommentReplies: bind(ops.getCommentReplies),
    getHashtag: bind(ops.getHashtag),
    getHashtagVideos: bind(ops.getHashtagVideos),
    getMusic: bind(ops.getMusic),
    getMusicVideos: bind(ops.getMusicVideos),
    getPlaylistVideos: bind(ops.getPlaylistVideos),
    searchVideos: bind(ops.searchVideos),
    searchUsers: bind(ops.searchUsers),
    searchMusic: bind(ops.searchMusic),
    searchLive: bind(ops.searchLive),
    searchHashtags: bind(ops.searchHashtags),
  };
}

export type Tikdataapi = ReturnType<typeof tikdataapi>;
