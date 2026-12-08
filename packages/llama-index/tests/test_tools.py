import inspect

import httpx
import pytest
import respx
from llama_index.core.tools.tool_spec.base import BaseToolSpec

from llama_index.tools.tikdataapi import TikdataapiAuthError, TikdataapiError, TikdataapiToolSpec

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


def spec(**kwargs):
    return TikdataapiToolSpec("tt_live_test", **kwargs)


def test_it_is_a_tool_spec():
    assert isinstance(spec(), BaseToolSpec)


def test_every_named_function_exists():
    s = spec()
    for name in s.spec_functions:
        assert callable(getattr(s, name)), name


def test_the_tools_are_the_mcp_tools_with_the_same_names():
    tools = spec().to_tool_list()
    assert len(tools) == 28
    assert {t.metadata.name for t in tools} == MCP_TOOLS == set(TikdataapiToolSpec.spec_functions)


def test_every_tool_describes_what_it_costs():
    for tool in spec().to_tool_list():
        text = (tool.metadata.description or "").lower()
        assert "credit" in text or "free" in text, tool.metadata.name


@respx.mock
def test_get_user_strips_the_at_sign():
    route = respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(200, json={"data": {"username": "tiktok"}, "credits_charged": 1})
    )
    assert spec().get_user("@tiktok")["credits_charged"] == 1
    assert route.called


@respx.mock
def test_get_user_takes_a_sec_uid_on_the_same_route():
    sec_uid = "MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM"
    route = respx.get(f"{BASE}/v1/users/{sec_uid}").mock(
        return_value=httpx.Response(200, json={"data": {"sec_uid": sec_uid}})
    )
    spec().get_user(sec_uid)
    assert route.called


@respx.mock
def test_a_model_argument_cannot_leave_its_path_segment():
    route = respx.route(method="GET", host="api.tikdataapi.com").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    s = spec()
    s.get_user("../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/..%2Fme")
    s.get_user_videos("x/../../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/videos")
    s.get_user_following("x/../../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/users/x%2F..%2F..%2Fme/following")
    s.get_hashtag_videos("#a/../../me")
    assert route.calls.last.request.url.raw_path.startswith(b"/v1/hashtags/a%2F..%2F..%2Fme/videos")
    before = route.call_count
    # Encoding does not change a dot, so a segment of only dots is refused, as data.
    for bad in ("..", ".", " "):
        assert s.get_user(bad)["error"]["code"] == "bad_request"
        assert s.get_user_videos(bad)["error"]["code"] == "bad_request"
        assert s.get_hashtag(bad)["error"]["code"] == "bad_request"
        assert s.get_user_followers(bad)["error"]["code"] == "bad_request"
        assert s.get_user_following(bad)["error"]["code"] == "bad_request"
        assert s.get_video(bad)["error"]["code"] == "bad_request"
    # Video and comment ids are digits only; anything else never becomes a request.
    assert s.get_video("20/../../me")["error"]["code"] == "bad_request"
    assert s.get_videos([VIDEO, "2/../me"])["error"]["code"] == "bad_request"
    assert s.get_comments("1/../2")["error"]["code"] == "bad_request"
    assert s.get_comment_replies(VIDEO, "1/../2")["error"]["code"] == "bad_request"
    assert route.call_count == before


@respx.mock
def test_users_batch_sends_one_comma_separated_list_of_usernames():
    route = respx.get(f"{BASE}/v1/users/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users(["@tiktok", " nba", "espn"])
    assert route.calls.last.request.url.params["usernames"] == "tiktok,nba,espn"
    s = spec()
    assert s.get_users([])["error"]["code"] == "bad_request"
    assert s.get_users([f"u{i}" for i in range(101)])["error"]["code"] == "bad_request"
    assert route.call_count == 1


@respx.mock
def test_users_videos_batch_sends_users_and_count():
    route = respx.get(f"{BASE}/v1/users/videos/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_users_videos(users=["@tiktok", " nba"], count=3)
    params = route.calls.last.request.url.params
    assert params["users"] == "tiktok,nba"
    assert params["count"] == "3"
    s = spec()
    assert s.get_users_videos(users=[])["error"]["code"] == "bad_request"
    assert s.get_users_videos(users=["tiktok"], count=17)["error"]["code"] == "bad_request"
    assert s.get_users_videos(users=[f"u{i}" for i in range(21)])["error"]["code"] == "bad_request"
    assert route.call_count == 1
    # max_results caps the videos for each account, also when count is left out.
    spec(max_results=2).get_users_videos(users=["tiktok"], count=10)
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=2).get_users_videos(users=["tiktok"])
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=50).get_users_videos(users=["tiktok"])
    assert route.calls.last.request.url.params["count"] == "3"


@respx.mock
def test_user_videos_path_count_and_cursor():
    route = respx.get(f"{BASE}/v1/users/tiktok/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_user_videos("@tiktok", count=10, cursor="c1")
    params = route.calls.last.request.url.params
    assert params["count"] == "10" and params["cursor"] == "c1"
    assert spec().get_user_videos("tiktok", count=51)["error"]["code"] == "bad_request"
    assert route.call_count == 1


@respx.mock
def test_follower_and_following_lists_page_like_the_videos_of_an_account():
    followers = respx.get(f"{BASE}/v1/users/tiktok/followers").mock(
        return_value=httpx.Response(200, json={"data": [{"username": "a"}], "credits_charged": 1})
    )
    following = respx.get(f"{BASE}/v1/users/tiktok/following").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    out = spec().get_user_followers("@tiktok", count=10, cursor="c1")
    params = followers.calls.last.request.url.params
    assert params["count"] == "10" and params["cursor"] == "c1"
    assert out["data"][0]["username"] == "a"
    spec().get_user_following("tiktok")
    params = following.calls.last.request.url.params
    assert "count" not in params and "cursor" not in params
    assert spec().get_user_followers("tiktok", count=51)["error"]["code"] == "bad_request"
    assert spec().get_user_following("tiktok", count=0)["error"]["code"] == "bad_request"
    spec(max_results=5).get_user_following("tiktok", count=50)
    assert following.calls.last.request.url.params["count"] == "5"
    assert followers.call_count == 1


@respx.mock
def test_search_sends_the_query_with_its_spaces_made_one():
    route = respx.get(f"{BASE}/v1/search/videos").mock(
        return_value=httpx.Response(200, json={"data": [], "credits_charged": 0})
    )
    spec().search_videos("  street   food ", count=12, cursor="s1")
    params = route.calls.last.request.url.params
    assert params["query"] == "street food"
    assert params["count"] == "12" and params["cursor"] == "s1"
    spec(max_results=5).search_videos("cats")
    assert route.calls.last.request.url.params["count"] == "5"
    s = spec()
    assert s.search_videos("   ")["error"]["code"] == "bad_request"
    assert s.search_videos("cats", count=51)["error"]["code"] == "bad_request"
    assert route.call_count == 2


@respx.mock
def test_account_search_sends_the_query_like_the_video_search():
    route = respx.get(f"{BASE}/v1/search/users").mock(
        return_value=httpx.Response(200, json={"data": [{"username": "a"}], "credits_charged": 1})
    )
    out = spec().search_users("  Cooking   tips ", count=10, cursor="s1")
    params = route.calls.last.request.url.params
    assert params["query"] == "Cooking tips"
    assert params["count"] == "10" and params["cursor"] == "s1"
    assert "Default 10" in TikdataapiToolSpec.search_users.__doc__
    assert out["data"][0]["username"] == "a"
    spec(max_results=5).search_users("cats")
    assert route.calls.last.request.url.params["count"] == "5"
    s = spec()
    assert s.search_users("   ")["error"]["code"] == "bad_request"
    assert s.search_users("cats", count=0)["error"]["code"] == "bad_request"
    assert route.call_count == 2


MUSIC = "6696419263248336898"
MIX = "7681171537575824159"


@respx.mock
def test_music_and_its_videos_take_an_id_of_up_to_25_digits():
    one = respx.get(f"{BASE}/v1/music/{MUSIC}").mock(
        return_value=httpx.Response(200, json={"data": {"id": MUSIC, "videos": 73900}, "credits_charged": 1})
    )
    videos = respx.get(f"{BASE}/v1/music/{MUSIC}/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    assert spec().get_music(f" {MUSIC} ")["data"]["videos"] == 73900
    spec().get_music_videos(MUSIC, count=30, cursor="30")
    params = videos.calls.last.request.url.params
    assert params["count"] == "30" and params["cursor"] == "30"
    assert spec().get_music("halo")["error"]["code"] == "bad_request"
    assert spec().get_music("1" * 26)["error"]["code"] == "bad_request"
    assert spec().get_music_videos(MUSIC, count=51)["error"]["code"] == "bad_request"
    assert one.call_count == 1 and videos.call_count == 1


@respx.mock
def test_reposts_and_playlists_of_an_account_then_the_videos_of_a_playlist():
    reposts = respx.get(f"{BASE}/v1/users/tiktok/reposts").mock(return_value=httpx.Response(200, json={"data": []}))
    lists = respx.get(f"{BASE}/v1/users/tiktok/playlists").mock(
        return_value=httpx.Response(200, json={"data": [{"id": MIX, "name": "Songs"}]})
    )
    videos = respx.get(f"{BASE}/v1/playlists/{MIX}/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_user_reposts("@tiktok", count=16, cursor="16")
    assert reposts.calls.last.request.url.params["cursor"] == "16"
    out = spec(max_results=5).get_user_playlists("tiktok")
    assert lists.calls.last.request.url.params["count"] == "5"
    spec().get_playlist_videos(out["data"][0]["id"])
    assert videos.called
    assert spec().get_playlist_videos("../x")["error"]["code"] == "bad_request"


@respx.mock
def test_related_and_trending_have_no_cursor():
    related = respx.get(f"{BASE}/v1/videos/{VIDEO}/related").mock(return_value=httpx.Response(200, json={"data": []}))
    trending = respx.get(f"{BASE}/v1/trending/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_related_videos(VIDEO, count=5)
    assert dict(related.calls.last.request.url.params) == {"count": "5"}
    spec().get_trending_videos(count=50)
    assert dict(trending.calls.last.request.url.params) == {"count": "50"}
    assert spec().get_related_videos(VIDEO, count=17)["error"]["code"] == "bad_request"
    assert spec().get_trending_videos(count=51)["error"]["code"] == "bad_request"
    assert related.call_count == 1 and trending.call_count == 1


@respx.mock
def test_sound_and_live_search_send_the_query_like_the_video_search():
    music = respx.get(f"{BASE}/v1/search/music").mock(return_value=httpx.Response(200, json={"data": []}))
    live = respx.get(f"{BASE}/v1/search/live").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().search_music("  lofi   beats ", count=12, cursor="12-abc")
    params = music.calls.last.request.url.params
    assert params["query"] == "lofi beats" and params["count"] == "12" and params["cursor"] == "12-abc"
    spec(max_results=5).search_live("cooking")
    assert dict(live.calls.last.request.url.params) == {"query": "cooking", "count": "5"}
    assert spec().search_music("  ")["error"]["code"] == "bad_request"
    assert spec().search_live("cooking", count=51)["error"]["code"] == "bad_request"
    assert music.call_count == 1 and live.call_count == 1


@respx.mock
def test_hashtag_search_sends_query_and_count_and_has_no_cursor():
    route = respx.get(f"{BASE}/v1/search/hashtags").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().search_hashtags("  street   food ", count=30)
    assert dict(route.calls.last.request.url.params) == {"query": "street food", "count": "30"}
    spec().search_hashtags("recipe")
    assert dict(route.calls.last.request.url.params) == {"query": "recipe"}
    spec(max_results=5).search_hashtags("recipe", count=20)
    assert dict(route.calls.last.request.url.params) == {"query": "recipe", "count": "5"}
    assert "cursor" not in inspect.signature(TikdataapiToolSpec.search_hashtags).parameters
    assert spec().search_hashtags("recipe", count=31)["error"]["code"] == "bad_request"
    assert spec().search_hashtags("recipe", count=0)["error"]["code"] == "bad_request"
    assert spec().search_hashtags("  ")["error"]["code"] == "bad_request"
    assert route.call_count == 3


@respx.mock
def test_live_state_of_an_account_and_the_transcript_of_a_video():
    live = respx.get(f"{BASE}/v1/users/tiktok/live").mock(
        return_value=httpx.Response(200, json={"data": {"live": False}, "credits_charged": 1})
    )
    assert spec().get_user_live("@tiktok")["data"]["live"] is False
    assert dict(live.calls.last.request.url.params) == {}
    transcript = respx.get(f"{BASE}/v1/videos/{VIDEO}/transcript").mock(
        return_value=httpx.Response(200, json={"data": {"text": "hello world"}})
    )
    spec().get_video_transcript(VIDEO)
    assert dict(transcript.calls.last.request.url.params) == {}
    spec().get_video_transcript(VIDEO, lang="eng-US")
    assert dict(transcript.calls.last.request.url.params) == {"lang": "eng-US"}
    assert spec().get_video_transcript(VIDEO, lang="en_US")["error"]["code"] == "bad_request"
    assert spec().get_video_transcript("abc")["error"]["code"] == "bad_request"
    assert spec().get_user_live("..")["error"]["code"] == "bad_request"
    assert transcript.call_count == 2 and live.call_count == 1


@respx.mock
def test_none_valued_arguments_are_not_sent():
    route = respx.get(f"{BASE}/v1/videos/{VIDEO}/comments").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_comments(VIDEO)
    params = route.calls.last.request.url.params
    assert "cursor" not in params and "count" not in params


@respx.mock
def test_max_results_caps_a_bigger_request():
    route = respx.get(f"{BASE}/v1/hashtags/fyp/videos").mock(return_value=httpx.Response(200, json={"data": []}))
    spec(max_results=25).get_hashtag_videos("#fyp", count=50)
    assert route.calls.last.request.url.params["count"] == "25"


@respx.mock
def test_video_and_videos_batch():
    one = respx.get(f"{BASE}/v1/videos/{VIDEO}").mock(return_value=httpx.Response(200, json={"data": {"id": VIDEO}}))
    many = respx.get(f"{BASE}/v1/videos/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    assert spec().get_video(f" {VIDEO} ")["data"]["id"] == VIDEO
    assert one.called
    spec().get_videos([VIDEO, "7106594312292453676"])
    assert many.calls.last.request.url.params["ids"] == f"{VIDEO},7106594312292453676"


@respx.mock
def test_videos_comments_batch_sends_ids_and_count():
    route = respx.get(f"{BASE}/v1/videos/comments/batch").mock(return_value=httpx.Response(200, json={"data": []}))
    spec().get_videos_comments(ids=[VIDEO, " 7106594312292453676 "], count=5)
    params = route.calls.last.request.url.params
    assert params["ids"] == f"{VIDEO},7106594312292453676"
    assert params["count"] == "5"
    s = spec()
    assert s.get_videos_comments(ids=[])["error"]["code"] == "bad_request"
    assert s.get_videos_comments(ids=[VIDEO], count=51)["error"]["code"] == "bad_request"
    assert s.get_videos_comments(ids=[VIDEO], count=0)["error"]["code"] == "bad_request"
    assert s.get_videos_comments(ids=[str(i) for i in range(21)])["error"]["code"] == "bad_request"
    assert s.get_videos_comments(ids=[VIDEO, "abc"])["error"]["code"] == "bad_request"
    assert route.call_count == 1
    # max_results caps the comments for each video, also when count is left out.
    spec(max_results=2).get_videos_comments(ids=[VIDEO], count=10)
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=2).get_videos_comments(ids=[VIDEO])
    assert route.calls.last.request.url.params["count"] == "2"
    spec(max_results=50).get_videos_comments(ids=[VIDEO])
    assert route.calls.last.request.url.params["count"] == "20"


@respx.mock
def test_replies_read_the_route_of_the_comment_under_its_video():
    route = respx.get(f"{BASE}/v1/videos/{VIDEO}/comments/{COMMENT}/replies").mock(
        return_value=httpx.Response(200, json={"data": [{"reply_to_id": COMMENT}]})
    )
    out = spec().get_comment_replies(VIDEO, COMMENT, count=5)
    assert route.calls.last.request.url.params["count"] == "5"
    assert out["data"][0]["reply_to_id"] == COMMENT


@respx.mock
def test_hashtag_loses_its_hash_sign():
    route = respx.get(f"{BASE}/v1/hashtags/fyp").mock(return_value=httpx.Response(200, json={"data": {"name": "fyp"}}))
    assert spec().get_hashtag(" #fyp")["data"]["name"] == "fyp"
    assert route.called


@respx.mock
def test_no_credits_comes_back_as_data_so_the_model_can_stop():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(402, json={"error": {"code": "no_credits", "message": "balance is zero"}})
    )
    assert spec().get_user("tiktok")["error"]["code"] == "no_credits"


@respx.mock
def test_not_found_comes_back_as_data_with_its_reason():
    respx.get(f"{BASE}/v1/videos/{VIDEO}").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found", "reason": "removed"}})
    )
    assert spec().get_video(VIDEO)["error"]["reason"] == "removed"


@respx.mock
def test_a_bad_key_raises_because_no_model_can_repair_it():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(401, json={"error": {"code": "invalid_key", "message": "unknown key"}})
    )
    with pytest.raises(TikdataapiAuthError):
        spec().get_user("tiktok")


@respx.mock
def test_a_rate_limit_raises_so_the_framework_can_retry():
    respx.get(f"{BASE}/v1/users/tiktok").mock(
        return_value=httpx.Response(429, json={"error": {"code": "rate_limited"}})
    )
    with pytest.raises(TikdataapiError):
        spec().get_user("tiktok")


@respx.mock
def test_balance_reads_me():
    route = respx.get(f"{BASE}/v1/me").mock(return_value=httpx.Response(200, json={"balance": 4679.87}))
    assert spec().get_balance()["balance"] == 4679.87
    assert route.called
