from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.transcript_response import TranscriptResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    id: str,
    *,
    lang: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["lang"] = lang

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/videos/{id}/transcript".format(
            id=quote(str(id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | TranscriptResponse | None:
    if response.status_code == 200:
        response_200 = TranscriptResponse.from_dict(response.json())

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

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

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
) -> Response[Error | TranscriptResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    lang: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TranscriptResponse]:
    """Transcript of a video

     The transcript of a video, from its subtitles on TikTok (most are made by the speech recognition of
    TikTok): timed segments and the whole text. 1 credit. A video with no subtitles gives
    `404 not_found` with reason `unavailable`, free.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        id (str):
        lang (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TranscriptResponse]
    """

    kwargs = _get_kwargs(
        id=id,
        lang=lang,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    lang: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TranscriptResponse | None:
    """Transcript of a video

     The transcript of a video, from its subtitles on TikTok (most are made by the speech recognition of
    TikTok): timed segments and the whole text. 1 credit. A video with no subtitles gives
    `404 not_found` with reason `unavailable`, free.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        id (str):
        lang (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TranscriptResponse
    """

    return sync_detailed(
        id=id,
        client=client,
        lang=lang,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    lang: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | TranscriptResponse]:
    """Transcript of a video

     The transcript of a video, from its subtitles on TikTok (most are made by the speech recognition of
    TikTok): timed segments and the whole text. 1 credit. A video with no subtitles gives
    `404 not_found` with reason `unavailable`, free.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        id (str):
        lang (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TranscriptResponse]
    """

    kwargs = _get_kwargs(
        id=id,
        lang=lang,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    id: str,
    *,
    client: AuthenticatedClient | Client,
    lang: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | TranscriptResponse | None:
    """Transcript of a video

     The transcript of a video, from its subtitles on TikTok (most are made by the speech recognition of
    TikTok): timed segments and the whole text. 1 credit. A video with no subtitles gives
    `404 not_found` with reason `unavailable`, free.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        id (str):
        lang (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TranscriptResponse
    """

    return (
        await asyncio_detailed(
            id=id,
            client=client,
            lang=lang,
            fresh=fresh,
        )
    ).parsed
