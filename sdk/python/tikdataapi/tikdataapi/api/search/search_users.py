from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.user_summary_page import UserSummaryPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    query: str,
    count: int | Unset = 10,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["query"] = query

    params["count"] = count

    params["cursor"] = cursor

    params["fresh"] = fresh

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v1/search/users",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | UserSummaryPage | None:
    if response.status_code == 200:
        response_200 = UserSummaryPage.from_dict(response.json())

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
) -> Response[Error | UserSummaryPage]:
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
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | UserSummaryPage]:
    """Search accounts

     The accounts that the account search of TikTok (the "Users" tab of search) finds for a query, in the
    order of TikTok. 0.25 credit per account. A query with no result gives an empty list, free.
    Each entry is a short profile (`UserSummary`), what the account search of TikTok sends:
    `followers` is rounded, and there is no following count, video count or private flag. For the
    full, exact profile, read `/v1/users/{user}`, or `/v1/users/batch` for up to 100 accounts in one
    call.
    One TikTok page has about 10 accounts, so the default `count` is 10. Two reads of one search can
    give a slightly different list.
    New on 2026-12-02. Not known yet: how many pages of one search TikTok gives.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | UserSummaryPage]
    """

    kwargs = _get_kwargs(
        query=query,
        count=count,
        cursor=cursor,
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
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | UserSummaryPage | None:
    """Search accounts

     The accounts that the account search of TikTok (the "Users" tab of search) finds for a query, in the
    order of TikTok. 0.25 credit per account. A query with no result gives an empty list, free.
    Each entry is a short profile (`UserSummary`), what the account search of TikTok sends:
    `followers` is rounded, and there is no following count, video count or private flag. For the
    full, exact profile, read `/v1/users/{user}`, or `/v1/users/batch` for up to 100 accounts in one
    call.
    One TikTok page has about 10 accounts, so the default `count` is 10. Two reads of one search can
    give a slightly different list.
    New on 2026-12-02. Not known yet: how many pages of one search TikTok gives.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | UserSummaryPage
    """

    return sync_detailed(
        client=client,
        query=query,
        count=count,
        cursor=cursor,
        fresh=fresh,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Response[Error | UserSummaryPage]:
    """Search accounts

     The accounts that the account search of TikTok (the "Users" tab of search) finds for a query, in the
    order of TikTok. 0.25 credit per account. A query with no result gives an empty list, free.
    Each entry is a short profile (`UserSummary`), what the account search of TikTok sends:
    `followers` is rounded, and there is no following count, video count or private flag. For the
    full, exact profile, read `/v1/users/{user}`, or `/v1/users/batch` for up to 100 accounts in one
    call.
    One TikTok page has about 10 accounts, so the default `count` is 10. Two reads of one search can
    give a slightly different list.
    New on 2026-12-02. Not known yet: how many pages of one search TikTok gives.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | UserSummaryPage]
    """

    kwargs = _get_kwargs(
        query=query,
        count=count,
        cursor=cursor,
        fresh=fresh,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    query: str,
    count: int | Unset = 10,
    cursor: str | Unset = UNSET,
    fresh: bool | Unset = False,
) -> Error | UserSummaryPage | None:
    """Search accounts

     The accounts that the account search of TikTok (the "Users" tab of search) finds for a query, in the
    order of TikTok. 0.25 credit per account. A query with no result gives an empty list, free.
    Each entry is a short profile (`UserSummary`), what the account search of TikTok sends:
    `followers` is rounded, and there is no following count, video count or private flag. For the
    full, exact profile, read `/v1/users/{user}`, or `/v1/users/batch` for up to 100 accounts in one
    call.
    One TikTok page has about 10 accounts, so the default `count` is 10. Two reads of one search can
    give a slightly different list.
    New on 2026-12-02. Not known yet: how many pages of one search TikTok gives.

    Args:
        query (str):
        count (int | Unset):  Default: 10.
        cursor (str | Unset):
        fresh (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | UserSummaryPage
    """

    return (
        await asyncio_detailed(
            client=client,
            query=query,
            count=count,
            cursor=cursor,
            fresh=fresh,
        )
    ).parsed
