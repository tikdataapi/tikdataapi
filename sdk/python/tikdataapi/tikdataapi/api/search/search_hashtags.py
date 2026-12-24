from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.hashtag_summary_page import HashtagSummaryPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    query: str,
    count: int | Unset = 10,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["query"] = query

    params["count"] = count

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/search/hashtags",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | HashtagSummaryPage | None:
    if response.status_code == 200:
        response_200 = HashtagSummaryPage.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = Error.from_dict(response.json())

        return response_402

    if response.status_code == 403:
        response_403 = Error.from_dict(response.json())

        return response_403

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 500:
        response_500 = Error.from_dict(response.json())

        return response_500

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | HashtagSummaryPage]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    fresh: bool | Unset = False,
) -> Response[Error | HashtagSummaryPage]:
    """Search hashtags

     The hashtags for a query, most used first. TikTok gives a logged-out visitor no hashtag search of
    its
    own, so this reads about 24 videos of the general search (two TikTok pages, as `/v1/search/videos`)
    and ranks the hashtags of those videos: by the number of those videos that use the hashtag, then by
    the sum of their plays. The counts are of those videos only, not the totals of TikTok; for those,
    read `/v1/hashtags/{name}`. There is no next page.
    0.25 credit per hashtag. A query with no result gives an empty list, free. The answer is cached for
    5 minutes, apart from the cache of `/v1/search/videos`.
    New on 2026-12-03.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | HashtagSummaryPage]
    """

    kwargs = _get_kwargs(
        query=query,
        count=count,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    fresh: bool | Unset = False,
) -> Error | HashtagSummaryPage | None:
    """Search hashtags

     The hashtags for a query, most used first. TikTok gives a logged-out visitor no hashtag search of
    its
    own, so this reads about 24 videos of the general search (two TikTok pages, as `/v1/search/videos`)
    and ranks the hashtags of those videos: by the number of those videos that use the hashtag, then by
    the sum of their plays. The counts are of those videos only, not the totals of TikTok; for those,
    read `/v1/hashtags/{name}`. There is no next page.
    0.25 credit per hashtag. A query with no result gives an empty list, free. The answer is cached for
    5 minutes, apart from the cache of `/v1/search/videos`.
    New on 2026-12-03.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | HashtagSummaryPage
    """

    return sync_detailed(
        client=client,
        query=query,
        count=count,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    fresh: bool | Unset = False,
) -> Response[Error | HashtagSummaryPage]:
    """Search hashtags

     The hashtags for a query, most used first. TikTok gives a logged-out visitor no hashtag search of
    its
    own, so this reads about 24 videos of the general search (two TikTok pages, as `/v1/search/videos`)
    and ranks the hashtags of those videos: by the number of those videos that use the hashtag, then by
    the sum of their plays. The counts are of those videos only, not the totals of TikTok; for those,
    read `/v1/hashtags/{name}`. There is no next page.
    0.25 credit per hashtag. A query with no result gives an empty list, free. The answer is cached for
    5 minutes, apart from the cache of `/v1/search/videos`.
    New on 2026-12-03.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | HashtagSummaryPage]
    """

    kwargs = _get_kwargs(
        query=query,
        count=count,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    fresh: bool | Unset = False,
) -> Error | HashtagSummaryPage | None:
    """Search hashtags

     The hashtags for a query, most used first. TikTok gives a logged-out visitor no hashtag search of
    its
    own, so this reads about 24 videos of the general search (two TikTok pages, as `/v1/search/videos`)
    and ranks the hashtags of those videos: by the number of those videos that use the hashtag, then by
    the sum of their plays. The counts are of those videos only, not the totals of TikTok; for those,
    read `/v1/hashtags/{name}`. There is no next page.
    0.25 credit per hashtag. A query with no result gives an empty list, free. The answer is cached for
    5 minutes, apart from the cache of `/v1/search/videos`.
    New on 2026-12-03.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | HashtagSummaryPage
    """

    return (
        await asyncio_detailed(
            client=client,
            query=query,
            count=count,
            fresh=fresh,
        )
    ).parsed
