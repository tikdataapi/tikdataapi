// Vercel AI SDK tools over the tikdataapi REST API. npm install ai zod tikdataapi
import { tool } from 'ai';
import { z } from 'zod';
import { tikdataapi } from 'tikdataapi';

const api = tikdataapi({ apiKey: process.env.TIKDATAAPI_KEY! });
const bare = (u: string) => u.replace(/^@/, '');

export const tiktokTools = {
  searchTikTokVideos: tool({
    description: 'Search public TikTok videos, in the order of TikTok search. 1 credit per video.',
    inputSchema: z.object({ query: z.string(), count: z.number().int().min(1).max(30).default(12) }),
    execute: async ({ query, count }) => (await api.searchVideos({ query: { query, count } })).data,
  }),
  tiktokProfile: tool({
    description: 'Public profile of one TikTok account by username. 1 credit.',
    inputSchema: z.object({ username: z.string() }),
    execute: async ({ username }) => (await api.getUser({ path: { user: bare(username) } })).data,
  }),
  tiktokUserVideos: tool({
    description: 'Latest videos of one TikTok account, newest first. 1 credit per video.',
    inputSchema: z.object({ username: z.string(), count: z.number().int().min(1).max(30).default(10) }),
    execute: async ({ username, count }) =>
      (await api.getUserVideos({ path: { user: bare(username) }, query: { count } })).data,
  }),
};
