from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.live_room_response import LiveRoomResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    user: str,
    *,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/users/{user}/live".format(
            user=quote(str(user), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | LiveRoomResponse | None:
    if response.status_code == 200:
        response_200 = LiveRoomResponse.from_dict(response.json())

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
) -> Response[Error | LiveRoomResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Response[Error | LiveRoomResponse]:
    """Live state of an account

     Whether an account is live now, with its room when it is. 1 credit, live or not: the answer is a
    `LiveRoom` with `live: false` and no room fields when the account is not live. `user` is a username
    or a sec_uid; a sec_uid is changed to the username through the profile, free. No stream addresses.
    The answer is cached for 1 minute.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        user (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | LiveRoomResponse]
    """

    kwargs = _get_kwargs(
        user=user,
        fresh=fresh,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Error | LiveRoomResponse | None:
    """Live state of an account

     Whether an account is live now, with its room when it is. 1 credit, live or not: the answer is a
    `LiveRoom` with `live: false` and no room fields when the account is not live. `user` is a username
    or a sec_uid; a sec_uid is changed to the username through the profile, free. No stream addresses.
    The answer is cached for 1 minute.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        user (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | LiveRoomResponse
    """

    return sync_detailed(
        user=user,
        client=client,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Response[Error | LiveRoomResponse]:
    """Live state of an account

     Whether an account is live now, with its room when it is. 1 credit, live or not: the answer is a
    `LiveRoom` with `live: false` and no room fields when the account is not live. `user` is a username
    or a sec_uid; a sec_uid is changed to the username through the profile, free. No stream addresses.
    The answer is cached for 1 minute.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        user (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | LiveRoomResponse]
    """

    kwargs = _get_kwargs(
        user=user,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    user: str,
    *,
    client: AuthenticatedClient | Client,
    fresh: bool | Unset = False,
) -> Error | LiveRoomResponse | None:
    """Live state of an account

     Whether an account is live now, with its room when it is. 1 credit, live or not: the answer is a
    `LiveRoom` with `live: false` and no room fields when the account is not live. `user` is a username
    or a sec_uid; a sec_uid is changed to the username through the profile, free. No stream addresses.
    The answer is cached for 1 minute.
    New on 2026-12-03; its limits at TikTok are not measured yet.

    Args:
        user (str):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | LiveRoomResponse
    """

    return (
        await asyncio_detailed(
            user=user,
            client=client,
            fresh=fresh,
        )
    ).parsed
