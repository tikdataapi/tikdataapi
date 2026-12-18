from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.get_videos_comments_body import GetVideosCommentsBody
from ...models.video_comments_batch import VideoCommentsBatch
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: GetVideosCommentsBody,
    fresh: bool | Unset = False,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v1/videos/comments/batch",
        "params": params,
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | VideoCommentsBatch | None:
    if response.status_code == 200:
        response_200 = VideoCommentsBatch.from_dict(response.json())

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
) -> Response[Error | VideoCommentsBatch]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: GetVideosCommentsBody,
    fresh: bool | Unset = False,
) -> Response[Error | VideoCommentsBatch]:
    """Comments of many videos, batch

     The comments of up to 20 videos in one call, by video id: `count` comments for each video (1 to 50,
    default 20), in the order of TikTok, as on `/v1/videos/{id}/comments`. 0.25 credit per comment
    returned.
    A video with no comments, or with comments turned off, is an entry with an empty `comments` list and
    costs nothing. A video that could not be read is in `errors` and costs nothing. Duplicates are
    folded.
    Results in input order. The `next_cursor` of an entry continues that list on
    `/v1/videos/{id}/comments`.
    An entry can have fewer than `count` comments and a `next_cursor`: TikTok gives 20 comments a page,
    and a call starts no new read after 8 seconds. The `next_cursor` then continues with no gap.
    Also `GET /v1/videos/comments/batch?ids=1,2&count=20`.
    When the balance covers only part of the list, the tail comes back as `no_credits` and is not
    fetched.
    The limit counts `count` comments for each video, at 2x with `fresh=true`: a later page can have a
    cached copy, and that page costs 2x.

    Args:
        fresh (bool | Unset):  Default: False.
        body (GetVideosCommentsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | VideoCommentsBatch]
    """

    kwargs = _get_kwargs(
        body=body,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: GetVideosCommentsBody,
    fresh: bool | Unset = False,
) -> Error | VideoCommentsBatch | None:
    """Comments of many videos, batch

     The comments of up to 20 videos in one call, by video id: `count` comments for each video (1 to 50,
    default 20), in the order of TikTok, as on `/v1/videos/{id}/comments`. 0.25 credit per comment
    returned.
    A video with no comments, or with comments turned off, is an entry with an empty `comments` list and
    costs nothing. A video that could not be read is in `errors` and costs nothing. Duplicates are
    folded.
    Results in input order. The `next_cursor` of an entry continues that list on
    `/v1/videos/{id}/comments`.
    An entry can have fewer than `count` comments and a `next_cursor`: TikTok gives 20 comments a page,
    and a call starts no new read after 8 seconds. The `next_cursor` then continues with no gap.
    Also `GET /v1/videos/comments/batch?ids=1,2&count=20`.
    When the balance covers only part of the list, the tail comes back as `no_credits` and is not
    fetched.
    The limit counts `count` comments for each video, at 2x with `fresh=true`: a later page can have a
    cached copy, and that page costs 2x.

    Args:
        fresh (bool | Unset):  Default: False.
        body (GetVideosCommentsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | VideoCommentsBatch
    """

    return sync_detailed(
        client=client,
        body=body,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: GetVideosCommentsBody,
    fresh: bool | Unset = False,
) -> Response[Error | VideoCommentsBatch]:
    """Comments of many videos, batch

     The comments of up to 20 videos in one call, by video id: `count` comments for each video (1 to 50,
    default 20), in the order of TikTok, as on `/v1/videos/{id}/comments`. 0.25 credit per comment
    returned.
    A video with no comments, or with comments turned off, is an entry with an empty `comments` list and
    costs nothing. A video that could not be read is in `errors` and costs nothing. Duplicates are
    folded.
    Results in input order. The `next_cursor` of an entry continues that list on
    `/v1/videos/{id}/comments`.
    An entry can have fewer than `count` comments and a `next_cursor`: TikTok gives 20 comments a page,
    and a call starts no new read after 8 seconds. The `next_cursor` then continues with no gap.
    Also `GET /v1/videos/comments/batch?ids=1,2&count=20`.
    When the balance covers only part of the list, the tail comes back as `no_credits` and is not
    fetched.
    The limit counts `count` comments for each video, at 2x with `fresh=true`: a later page can have a
    cached copy, and that page costs 2x.

    Args:
        fresh (bool | Unset):  Default: False.
        body (GetVideosCommentsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | VideoCommentsBatch]
    """

    kwargs = _get_kwargs(
        body=body,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: GetVideosCommentsBody,
    fresh: bool | Unset = False,
) -> Error | VideoCommentsBatch | None:
    """Comments of many videos, batch

     The comments of up to 20 videos in one call, by video id: `count` comments for each video (1 to 50,
    default 20), in the order of TikTok, as on `/v1/videos/{id}/comments`. 0.25 credit per comment
    returned.
    A video with no comments, or with comments turned off, is an entry with an empty `comments` list and
    costs nothing. A video that could not be read is in `errors` and costs nothing. Duplicates are
    folded.
    Results in input order. The `next_cursor` of an entry continues that list on
    `/v1/videos/{id}/comments`.
    An entry can have fewer than `count` comments and a `next_cursor`: TikTok gives 20 comments a page,
    and a call starts no new read after 8 seconds. The `next_cursor` then continues with no gap.
    Also `GET /v1/videos/comments/batch?ids=1,2&count=20`.
    When the balance covers only part of the list, the tail comes back as `no_credits` and is not
    fetched.
    The limit counts `count` comments for each video, at 2x with `fresh=true`: a later page can have a
    cached copy, and that page costs 2x.

    Args:
        fresh (bool | Unset):  Default: False.
        body (GetVideosCommentsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | VideoCommentsBatch
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            fresh=fresh,
        )
    ).parsed
