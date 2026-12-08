import json

import httpx
import pytest
import respx

from langchain_tikdataapi import (
    ALL_TOOLS,
    GetBalance,
    GetCommentReplies,
    GetComments,
    GetHashtag,
    GetHashtagVideos,
    GetMusic,
    GetMusicVideos,
    GetPlaylistVideos,
    GetRelatedVideos,
    GetTrendingVideos,
    GetUser,
    GetUserFollowers,
    GetUserFollowing,
    GetUserLive,
    GetUserPlaylists,
    GetUserReposts,
    GetUsers,
    GetUsersVideos,
    GetUserVideos,
    GetVideo,
    GetVideos,
    GetVideosComments,
    GetVideoTranscript,
    SearchHashtags,
    SearchLive,
    SearchMusic,
    SearchUsers,
    SearchVideos,
    TikdataapiAuthError,
    TikdataapiClient,
    TikdataapiError,
    TikdataapiToolkit,
)

BASE = "https://api.tikdataapi.com"
VIDEO = "7106594312292453675"
COMMENT = "7444093498376454914"

#: The tools of the hosted MCP server (docs/03-architecture.md section 6).
MCP_TOOLS = {
    "get_user",
    "get_users",
    "get_user_videos",
    "get_users_videos",
    "get_user_followers",
    "get_user_following",
    "get_video",
    "get_videos",
    "get_videos_comments",
    "get_comments",
    "get_comment_replies",
    "get_hashtag",
    "get_hashtag_videos",
    "search_videos",
    "search_users",
    "get_music",
    "get_music_videos",
    "get_user_reposts",
    "get_user_playlists",
    "get_playlist_videos",
    "get_related_videos",
    "get_trending_videos",
    "search_music",
    "search_live",
    "get_user_live",
    "get_video_transcript",
    "search_hashtags",
    "get_balance",
}


def client(**kwargs):
    return TikdataapiClient("tt_live_test", **kwargs)


def test_the_tools_are_the_mcp_tools_with_a_prefix():
    names = {tool(client=client()).name for tool in ALL_TOOLS}
    assert {n.removeprefix("tiktok_") for n in names} == MCP_TOOLS
    assert all(n.startswith("tiktok_") for n in names)


@respx.mock
def test_get_user_strips_the_at_sign():
    route = respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(200, json={"data": {"username": "tiktok"}, "credits_charged": 1})
    )
    out = GetUser(client=client()).invoke({"user": "@tiktok"})
    assert route.called
    assert json.loads(out)["credits_charged"] == 1


@respx.mock
def test_get_user_takes_a_sec_uid_on_the_same_route():
    sec_uid = "MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM"
    route = respx.get(f"{BASE}/v1/users/{sec_uid}").mock(
        return_value=httpx.Response(200, json={"data": {"sec_uid": sec_uid}, "credits_charged": 1})
    )
    GetUser(client=client()).invoke({"user": f" {sec_uid} "})
    assert route.called


@respx.mock
def test_a_model_argument_cannot_leave_its_path_segment():
    route = respx.route(method="GET", host="api.tikdataapi.com").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    GetUser(client=client()).invoke({"user": "../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/..%2Fme")
    GetUserVideos(client=client()).invoke({"user": "x/../../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/videos")
    GetUserFollowers(client=client()).invoke({"user": "x/../../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/followers")
    GetHashtag(client=client()).invoke({"name": "#a/../../me"})
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/hashtags/a%2F..%2F..%2Fme")
    # Encoding does not change a dot, so a segment of only dots is refused.
    before = route.call_count
    for bad in ("..", ".", " "):
        with pytest.raises(ValueError, match="only dots"):
            GetUserVideos(client=client()).invoke({"user": bad})
        with pytest.raises(ValueError, match="only dots"):
            GetHashtagVideos(client=client()).invoke({"name": bad})
        with pytest.raises(ValueError, match="only dots"):
            GetUserFollowing(client=client()).invoke({"user": bad})
    # Video and comment ids take digits only, also when a tool is called without its schema.
    with pytest.raises(Exception):
        GetVideo(client=client()).invoke({"id": "20/../../me"})
    with pytest.raises(ValueError, match="numeric id"):
        GetVideo(client=client())._call(id="20/../../me")
    with pytest.raises(ValueError, match="numeric id"):
        GetComments(client=client())._call(video_id="..")
    with pytest.raises(ValueError, match="numeric id"):
        GetCommentReplies(client=client())._call(video_id=VIDEO, comment_id="1/../2")
    assert route.call_count == before


@respx.mock
def test_users_batch_sends_one_comma_separated_list_of_usernames():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUsers(client=client()).invoke({"usernames": ["@tiktok", " nba", "espn"]})
    params = route.calls.last.request.url.params
    assert params["usernames"] == "tiktok,nba,espn"
    assert "fresh" not in params
    with pytest.raises(Exception):
        GetUsers(client=client()).invoke({"usernames": []})
    with pytest.raises(Exception):
        GetUsers(client=client()).invoke({"usernames": [f"u{i}" for i in range(101)]})
    with pytest.raises(ValueError, match="at least one"):
        GetUsers(client=client())._call(usernames=["@", " "])
    assert route.call_count == 1


@respx.mock
def test_user_videos_path_count_and_cursor():
    route = respx.get(f"{BASE}/v1/users/tiktok/videos").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetUserVideos(client=client()).invoke({"user": "tiktok", "count": 10, "cursor": "c1"})
    params = route.calls.last.request.url.params
    assert params["count"] == "10" and params["cursor"] == "c1"
    with pytest.raises(Exception):
        GetUserVideos(client=client()).invoke({"user": "tiktok", "count": 51})


@respx.mock
def test_none_valued_arguments_are_not_sent():
    route = respx.get(f"{BASE}/v1/users/tiktok/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserVideos(client=client()).invoke({"user": "tiktok"})
    params = route.calls.last.request.url.params
    assert "cursor" not in params and "fresh" not in params and "count" not in params


@respx.mock
def test_max_results_caps_a_bigger_request():
    route = respx.get(f"{BASE}/v1/videos/{VIDEO}/comments").mock(return_value=httpx.Response(200, json={"data": []}))
    GetComments(client=client(max_results=25)).invoke({"video_id": VIDEO, "count": 50})
    assert route.calls.last.request.url.params["count"] == "25"


@respx.mock
def test_max_results_applies_when_the_model_names_no_count():
    route = respx.get(f"{BASE}/v1/hashtags/fyp/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    GetHashtagVideos(client=client(max_results=5)).invoke({"name": "#fyp"})
    assert route.calls.last.request.url.params["count"] == "5"


@respx.mock
def test_max_results_never_raises_a_smaller_request():
    route = respx.get(f"{BASE}/v1/users/tiktok/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserVideos(client=client(max_results=25)).invoke({"user": "tiktok", "count": 5})
    assert route.calls.last.request.url.params["count"] == "5"


@respx.mock
def test_users_videos_batch_sends_users_and_count():
    route = respx.get(f"{BASE}/v1/users/videos/batch").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetUsersVideos(client=client()).invoke({"users": ["@tiktok", " nba"], "count": 3})
    params = route.calls.last.request.url.params
    assert params["users"] == "tiktok,nba"
    assert params["count"] == "3"
    with pytest.raises(Exception):
        GetUsersVideos(client=client()).invoke({"users": ["tiktok"], "count": 17})
    with pytest.raises(Exception):
        GetUsersVideos(client=client()).invoke({"users": [f"u{i}" for i in range(21)]})
    with pytest.raises(ValueError, match="at most 20"):
        GetUsersVideos(client=client())._call(users=[f"u{i}" for i in range(21)])
    with pytest.raises(ValueError, match="1 to 16"):
        GetUsersVideos(client=client())._call(users=["tiktok"], count=0)
    assert route.call_count == 1
    # max_results caps the videos for each account, also when count is left out.
    GetUsersVideos(client=client(max_results=2)).invoke({"users": ["tiktok"], "count": 10})
    assert route.calls.last.request.url.params["count"] == "2"
    GetUsersVideos(client=client(max_results=2)).invoke({"users": ["tiktok"]})
    assert route.calls.last.request.url.params["count"] == "2"
    GetUsersVideos(client=client(max_results=50)).invoke({"users": ["tiktok"]})
    assert route.calls.last.request.url.params["count"] == "3"


@respx.mock
def test_follower_and_following_lists_page_like_the_videos_of_an_account():
    followers = respx.get(f"{BASE}/v1/users/tiktok/followers").mock(
        return_value=httpx.Response(200, json={"data": [{"username": "a"}], "credits_charged": 1})
    )
    following = respx.get(f"{BASE}/v1/users/tiktok/following").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    out = json.loads(GetUserFollowers(client=client()).invoke({"user": "@tiktok", "count": 10, "cursor": "c1"}))
    params = followers.calls.last.request.url.params
    assert params["count"] == "10" and params["cursor"] == "c1"
    assert out["data"][0]["username"] == "a"
    GetUserFollowing(client=client()).invoke({"user": "tiktok"})
    params = following.calls.last.request.url.params
    assert "count" not in params and "cursor" not in params and "fresh" not in params
    with pytest.raises(Exception):
        GetUserFollowers(client=client()).invoke({"user": "tiktok", "count": 51})
    GetUserFollowing(client=client(max_results=5)).invoke({"user": "tiktok", "count": 50})
    assert following.calls.last.request.url.params["count"] == "5"
    assert followers.call_count == 1


@respx.mock
def test_search_sends_the_query_with_its_spaces_made_one():
    route = respx.get(f"{BASE}/v1/search/videos").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    SearchVideos(client=client()).invoke({"query": "  street   food ", "count": 12, "cursor": "s1"})
    params = route.calls.last.request.url.params
    assert params["query"] == "street food"
    assert params["count"] == "12" and params["cursor"] == "s1"
    SearchVideos(client=client(max_results=5)).invoke({"query": "cats"})
    assert route.calls.last.request.url.params["count"] == "5"
    with pytest.raises(Exception):
        SearchVideos(client=client()).invoke({"query": ""})
    with pytest.raises(Exception):
        SearchVideos(client=client()).invoke({"query": "cats", "count": 51})
    with pytest.raises(ValueError, match="empty"):
        SearchVideos(client=client())._call(query="   ")
    assert route.call_count == 2


@respx.mock
def test_account_search_sends_the_query_like_the_video_search():
    route = respx.get(f"{BASE}/v1/search/users").mock(
        return_value=httpx.Response(200, json={"data": [{"username": "a"}], "credits_charged": 1})
    )
    out = json.loads(
        SearchUsers(client=client()).invoke({"query": "  Cooking   tips ", "count": 10, "cursor": "s1"})
    )
    params = route.calls.last.request.url.params
    assert params["query"] == "Cooking tips"
    assert params["count"] == "10" and params["cursor"] == "s1"
    # The default of the API is 10 for accounts (one TikTok page), 12 for videos.
    assert "Default 10." in SearchUsers.model_fields["args_schema"].default.model_fields["count"].description
    assert "Default 12." in SearchVideos.model_fields["args_schema"].default.model_fields["count"].description
    assert out["data"][0]["username"] == "a"
    SearchUsers(client=client(max_results=5)).invoke({"query": "cats"})
    assert route.calls.last.request.url.params["count"] == "5"
    with pytest.raises(Exception):
        SearchUsers(client=client()).invoke({"query": ""})
    with pytest.raises(Exception):
        SearchUsers(client=client()).invoke({"query": "cats", "count": 51})
    with pytest.raises(ValueError, match="empty"):
        SearchUsers(client=client())._call(query="   ")
    assert route.call_count == 2


MUSIC = "6696419263248336898"
MIX = "7681171537575824159"


@respx.mock
def test_music_and_its_videos_take_an_id_of_up_to_25_digits():
    one = respx.get(f"{BASE}/v1/music/{MUSIC}").mock(
        return_value=httpx.Response(200, json={"data": {"id": MUSIC, "videos": 73900}, "credits_charged": 1})
    )
    videos = respx.get(f"{BASE}/v1/music/{MUSIC}/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    out = json.loads(GetMusic(client=client()).invoke({"music_id": MUSIC, "fresh": True}))
    assert out["data"]["videos"] == 73900
    assert one.calls.last.request.url.params["fresh"] == "true"
    GetMusicVideos(client=client()).invoke({"music_id": MUSIC, "count": 30, "cursor": "30"})
    params = videos.calls.last.request.url.params
    assert params["count"] == "30" and params["cursor"] == "30"
    assert "Default 30." in GetMusicVideos.model_fields["args_schema"].default.model_fields["count"].description
    with pytest.raises(Exception):
        GetMusic(client=client()).invoke({"music_id": "halo"})
    with pytest.raises(ValueError, match="1 to 25 digits"):
        GetMusic(client=client())._call(music_id="1" * 26)
    assert one.call_count == 1


@respx.mock
def test_reposts_and_playlists_of_an_account_then_the_videos_of_a_playlist():
    reposts = respx.get(f"{BASE}/v1/users/tiktok/reposts").mock(return_value=httpx.Response(200, json={"data": []}))
    lists = respx.get(f"{BASE}/v1/users/tiktok/playlists").mock(
        return_value=httpx.Response(200, json={"data": [{"id": MIX, "name": "Songs"}]})
    )
    videos = respx.get(f"{BASE}/v1/playlists/{MIX}/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    GetUserReposts(client=client()).invoke({"user": "@tiktok", "count": 16, "cursor": "16"})
    assert reposts.calls.last.request.url.params["cursor"] == "16"
    out = json.loads(GetUserPlaylists(client=client(max_results=5)).invoke({"user": "tiktok"}))
    assert lists.calls.last.request.url.params["count"] == "5"
    assert "Default 20." in GetUserPlaylists.model_fields["args_schema"].default.model_fields["count"].description
    GetPlaylistVideos(client=client()).invoke({"playlist_id": out["data"][0]["id"]})
    assert videos.called
    with pytest.raises(Exception):
        GetPlaylistVideos(client=client()).invoke({"playlist_id": "../x"})


@respx.mock
def test_related_and_trending_have_no_cursor():
    related = respx.get(f"{BASE}/v1/videos/{VIDEO}/related").mock(return_value=httpx.Response(200, json={"data": []}))
    trending = respx.get(f"{BASE}/v1/trending/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    GetRelatedVideos(client=client()).invoke({"video_id": VIDEO, "count": 5})
    assert dict(related.calls.last.request.url.params) == {"count": "5"}
    GetTrendingVideos(client=client()).invoke({"count": 50})
    assert dict(trending.calls.last.request.url.params) == {"count": "50"}
    for tool in (GetRelatedVideos, GetTrendingVideos):
        assert "cursor" not in tool.model_fields["args_schema"].default.model_fields
    with pytest.raises(Exception):
        GetRelatedVideos(client=client()).invoke({"video_id": VIDEO, "count": 17})
    with pytest.raises(Exception):
        GetTrendingVideos(client=client()).invoke({"count": 51})
    assert related.call_count == 1 and trending.call_count == 1


@respx.mock
def test_sound_and_live_search_send_the_query_like_the_video_search():
    music = respx.get(f"{BASE}/v1/search/music").mock(return_value=httpx.Response(200, json={"data": []}))
    live = respx.get(f"{BASE}/v1/search/live").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchMusic(client=client()).invoke({"query": "  lofi   beats ", "count": 12, "cursor": "12-abc"})
    params = music.calls.last.request.url.params
    assert params["query"] == "lofi beats" and params["count"] == "12" and params["cursor"] == "12-abc"
    SearchLive(client=client(max_results=5)).invoke({"query": "cooking"})
    assert dict(live.calls.last.request.url.params) == {"query": "cooking", "count": "5"}
    for tool in (SearchMusic, SearchLive):
        assert "Default 12." in tool.model_fields["args_schema"].default.model_fields["count"].description
    with pytest.raises(Exception):
        SearchMusic(client=client()).invoke({"query": ""})
    assert music.call_count == 1 and live.call_count == 1


@respx.mock
def test_hashtag_search_sends_query_count_and_fresh_and_has_no_cursor():
    route = respx.get(f"{BASE}/v1/search/hashtags").mock(return_value=httpx.Response(200, json={"data": []}))
    SearchHashtags(client=client()).invoke({"query": "  street   food ", "count": 30, "fresh": True})
    assert dict(route.calls.last.request.url.params) == {"query": "street food", "count": "30", "fresh": "true"}
    SearchHashtags(client=client()).invoke({"query": "recipe"})
    assert dict(route.calls.last.request.url.params) == {"query": "recipe"}
    SearchHashtags(client=client(max_results=5)).invoke({"query": "recipe", "count": 20})
    assert dict(route.calls.last.request.url.params) == {"query": "recipe", "count": "5"}
    fields = SearchHashtags.model_fields["args_schema"].default.model_fields
    assert set(fields) == {"query", "count", "fresh"}
    assert "Default 10." in fields["count"].description
    with pytest.raises(Exception):
        SearchHashtags(client=client()).invoke({"query": "recipe", "count": 31})
    with pytest.raises(Exception):
        SearchHashtags(client=client()).invoke({"query": ""})
    with pytest.raises(ValueError, match="query"):
        SearchHashtags(client=client())._call(query="   ")
    assert route.call_count == 3


@respx.mock
def test_live_state_of_an_account_and_the_transcript_of_a_video():
    live = respx.get(f"{BASE}/v1/users/tiktok/live").mock(
        return_value=httpx.Response(200, json={"data": {"live": False}, "credits_charged": 1})
    )
    out = json.loads(GetUserLive(client=client()).invoke({"user": "@tiktok"}))
    assert out["data"]["live"] is False
    assert dict(live.calls.last.request.url.params) == {}
    transcript = respx.get(f"{BASE}/v1/videos/{VIDEO}/transcript").mock(
        return_value=httpx.Response(200, json={"data": {"text": "hello world"}})
    )
    GetVideoTranscript(client=client()).invoke({"video_id": VIDEO})
    assert dict(transcript.calls.last.request.url.params) == {}
    GetVideoTranscript(client=client()).invoke({"video_id": VIDEO, "lang": "eng-US", "fresh": True})
    assert dict(transcript.calls.last.request.url.params) == {"lang": "eng-US", "fresh": "true"}
    with pytest.raises(Exception):
        GetVideoTranscript(client=client()).invoke({"video_id": VIDEO, "lang": "en_US"})
    with pytest.raises(ValueError, match="lang"):
        GetVideoTranscript(client=client())._call(video_id=VIDEO, lang="e")
    assert transcript.call_count == 2


@respx.mock
def test_video_and_videos_batch():
    one = respx.get(f"{BASE}/v1/videos/{VIDEO}").mock(return_value=httpx.Response(200, json={"data": {"id": VIDEO}}))
    many = respx.get(f"{BASE}/v1/videos/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    GetVideo(client=client()).invoke({"id": VIDEO, "fresh": True})
    assert one.calls.last.request.url.params["fresh"] == "true"
    GetVideos(client=client()).invoke({"ids": [VIDEO, " 7106594312292453676 "]})
    assert many.calls.last.request.url.params["ids"] == f"{VIDEO},7106594312292453676"
    with pytest.raises(ValueError, match="numeric id"):
        GetVideos(client=client())._call(ids=[VIDEO, "abc"])
    assert many.call_count == 1


@respx.mock
def test_videos_comments_batch_sends_ids_and_count():
    route = respx.get(f"{BASE}/v1/videos/comments/batch").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    GetVideosComments(client=client()).invoke({"ids": [VIDEO, " 7106594312292453676 "], "count": 5})
    params = route.calls.last.request.url.params
    assert params["ids"] == f"{VIDEO},7106594312292453676"
    assert params["count"] == "5"
    with pytest.raises(Exception):
        GetVideosComments(client=client()).invoke({"ids": [VIDEO], "count": 51})
    with pytest.raises(Exception):
        GetVideosComments(client=client()).invoke({"ids": [str(i) for i in range(21)]})
    with pytest.raises(ValueError, match="at most 20"):
        GetVideosComments(client=client())._call(ids=[str(i) for i in range(21)])
    with pytest.raises(ValueError, match="1 to 50"):
        GetVideosComments(client=client())._call(ids=[VIDEO], count=0)
    with pytest.raises(ValueError, match="numeric id"):
        GetVideosComments(client=client())._call(ids=[VIDEO, "abc"])
    assert route.call_count == 1
    # max_results caps the comments for each video, also when count is left out.
    GetVideosComments(client=client(max_results=2)).invoke({"ids": [VIDEO], "count": 10})
    assert route.calls.last.request.url.params["count"] == "2"
    GetVideosComments(client=client(max_results=2)).invoke({"ids": [VIDEO]})
    assert route.calls.last.request.url.params["count"] == "2"
    GetVideosComments(client=client(max_results=50)).invoke({"ids": [VIDEO]})
    assert route.calls.last.request.url.params["count"] == "20"


@respx.mock
def test_replies_read_the_route_of_the_comment_under_its_video():
    route = respx.get(f"{BASE}/v1/videos/{VIDEO}/comments/{COMMENT}/replies").mock(
        return_value=httpx.Response(200, json={"data": [{"reply_to_id": COMMENT}]})
    )
    out = json.loads(GetCommentReplies(client=client()).invoke({"video_id": VIDEO, "comment_id": COMMENT, "count": 5}))
    assert route.calls.last.request.url.params["count"] == "5"
    assert out["data"][0]["reply_to_id"] == COMMENT


@respx.mock
def test_hashtag_loses_its_hash_sign():
    route = respx.get(f"{BASE}/v1/hashtags/FYP").mock(return_value=httpx.Response(200, json={"data": {"name": "fyp"}}))
    GetHashtag(client=client()).invoke({"name": " #FYP"})
    assert route.called


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    out = json.loads(GetUser(client=client()).invoke({"user": "tiktok"}))
    assert out["error"]["code"] == "no_credits"


@respx.mock
def test_not_found_comes_back_as_data_with_its_reason():
    respx.get(f"{BASE}/v1/videos/{VIDEO}").mock(
        return_value=httpx.Response(
            404, json={"error": {"code": "not_found", "message": "removed", "reason": "removed"}}
        )
    )
    out = json.loads(GetVideo(client=client()).invoke({"id": VIDEO}))
    assert out["error"]["reason"] == "removed"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(TikdataapiAuthError) as caught:
        GetUser(client=client()).invoke({"user": "tiktok"})
    assert caught.value.code == "invalid_key"


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(429, json={"error": {"code": "rate_limited", "message": "slow down"}})
    )
    with pytest.raises(TikdataapiError) as caught:
        GetUser(client=client()).invoke({"user": "tiktok"})
    assert caught.value.status == 429


@respx.mock
def test_an_upstream_fault_raises():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(503, json={"error": {"code": "busy"}})
    )
    with pytest.raises(TikdataapiError):
        GetUser(client=client()).invoke({"user": "tiktok"})


def test_a_missing_key_is_reported_before_any_request(monkeypatch):
    monkeypatch.delenv("TIKDATAAPI_KEY", raising=False)
    with pytest.raises(TikdataapiAuthError):
        TikdataapiClient(None, base_url=BASE)


@respx.mock
def test_balance_takes_no_arguments_and_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 4679.87}))
    out = json.loads(GetBalance(client=client()).invoke({}))
    assert route.called and out["balance"] == 4679.87


@respx.mock
async def test_the_async_path_calls_the_same_url():
    route = respx.get(f"{BASE}/v1/users/tiktok").mock(return_value=httpx.Response(200, json={"data": {}}))
    await GetUser(client=client()).ainvoke({"user": "tiktok"})
    assert route.called


def test_the_toolkit_offers_every_tool_once():
    tools = TikdataapiToolkit.from_api_key("tt_live_test").get_tools()
    names = [t.name for t in tools]
    assert len(names) == 28
    assert len(set(names)) == 28
    assert "tiktok_get_user_videos" in names


def test_include_narrows_the_surface():
    tools = TikdataapiToolkit.from_api_key("tt_live_test", include=["tiktok_get_user"]).get_tools()
    assert [t.name for t in tools] == ["tiktok_get_user"]


def test_exclude_drops_a_tool():
    tools = TikdataapiToolkit.from_api_key("tt_live_test", exclude=["tiktok_get_comments"]).get_tools()
    assert "tiktok_get_comments" not in [t.name for t in tools]


def test_the_toolkit_shares_one_capped_client():
    tools = TikdataapiToolkit.from_api_key("tt_live_test", max_results=10).get_tools()
    assert {t.client for t in tools}.__len__() == 1
    assert tools[0].client.max_results == 10


def test_every_tool_describes_what_it_costs():
    for tool in TikdataapiToolkit.from_api_key("tt_live_test").get_tools():
        assert "credit" in tool.description.lower() or "free" in tool.description.lower()
