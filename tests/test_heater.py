#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
"""Python client library for the InterGas InComfort system (via Lan2RF gateway)."""

from collections.abc import Awaitable, Callable

from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer
import pytest
from common import GATEWAYS_WITH_HEATER, SERIAL_NO_0, heater_with_status

from incomfortclient import Gateway

# Test data...
HEATER_SANS_ROOMS = (
    {
        "serial_year": 0,
        "serial_month": 0,
        "serial_line": 0,
        "serial_sn1": 0,
        "serial_sn2": 0,
        "serial_sn3": 0,
        "displ_code": 126,
        "IO": 0,
        "ch_temp_lsb": 168,
        "ch_temp_msb": 24,
        "tap_temp_lsb": 184,
        "tap_temp_msb": 19,
        "ch_pressure_lsb": 174,
        "ch_pressure_msb": 0,
        "nodenr": 250,
        "rf_message_rssi": 27,
        "rfstatus_cntr": 0,
        "room_set_ovr_1_msb": 0,
        "room_set_ovr_1_lsb": 0,
        "room_temp_1_lsb": 255,
        "room_temp_1_msb": 127,
        "room_temp_set_1_lsb": 255,
        "room_temp_set_1_msb": 127,
        "room_set_ovr_2_msb": 3,
        "room_set_ovr_2_lsb": 132,
        "room_temp_2_lsb": 255,
        "room_temp_2_msb": 127,
        "room_temp_set_2_lsb": 255,
        "room_temp_set_2_msb": 127,
    },
    {
        "serial_no": SERIAL_NO_0,
        "display_code": 126,
        "display_text": "standby",
        "fault_code": None,
        "is_burning": False,
        "is_failed": False,
        "is_pumping": False,
        "is_tapping": False,
        "heater_temp": 63.12,
        "tap_temp": 50.48,
        "pressure": 1.74,
        "nodenr": 250,
        "rf_message_rssi": 27,
        "rfstatus_cntr": 0,
    },
)

HEATER_WITH_ROOMS = (
    {
        "serial_year": 0,
        "serial_month": 0,
        "serial_line": 0,
        "serial_sn1": 0,
        "serial_sn2": 0,
        "serial_sn3": 0,
        "displ_code": 126,
        "IO": 0,
        "ch_temp_lsb": 168,
        "ch_temp_msb": 24,
        "tap_temp_lsb": 184,
        "tap_temp_msb": 19,
        "ch_pressure_lsb": 174,
        "ch_pressure_msb": 0,
        "nodenr": 250,
        "rf_message_rssi": 27,
        "rfstatus_cntr": 0,
        "room_set_ovr_1_msb": 0,
        "room_set_ovr_1_lsb": 0,
        "room_temp_1_lsb": 108,
        "room_temp_1_msb": 7,
        "room_temp_set_1_lsb": 8,
        "room_temp_set_1_msb": 7,
        "room_set_ovr_2_msb": 3,
        "room_set_ovr_2_lsb": 132,
        "room_temp_2_lsb": 255,
        "room_temp_2_msb": 127,
        "room_temp_set_2_lsb": 255,
        "room_temp_set_2_msb": 127,
    },
    {
        "serial_no": SERIAL_NO_0,
        "display_code": 126,
        "display_text": "standby",
        "fault_code": None,
        "is_burning": False,
        "is_failed": False,
        "is_pumping": False,
        "is_tapping": False,
        "heater_temp": 63.12,
        "tap_temp": 50.48,
        "pressure": 1.74,
        "nodenr": 250,
        "rf_message_rssi": 27,
        "rfstatus_cntr": 0,
    },
    {"room_temp": 19.0, "setpoint": 18.0, "override": 0.0},
)


HEATER_WITH_ROOMS_ALT = (
    {
        "nodenr": 56,
        "ch_temp_lsb": 132,
        "ch_temp_msb": 8,
        "tap_temp_lsb": 221,
        "tap_temp_msb": 9,
        "ch_pressure_lsb": 176,
        "ch_pressure_msb": 0,
        "room_temp_1_lsb": 158,
        "room_temp_1_msb": 7,
        "room_temp_set_1_lsb": 158,
        "room_temp_set_1_msb": 7,
        "room_temp_2_lsb": 255,
        "room_temp_2_msb": 127,
        "room_temp_set_2_lsb": 255,
        "room_temp_set_2_msb": 127,
        "displ_code": 126,
        "IO": 0,
        "serial_year": 0,
        "serial_month": 0,
        "serial_line": 0,
        "serial_sn1": 0,
        "serial_sn2": 0,
        "serial_sn3": 0,
        "room_set_ovr_1_msb": 7,
        "room_set_ovr_1_lsb": 158,
        "room_set_ovr_2_msb": 0,
        "room_set_ovr_2_lsb": 0,
        "rf_message_rssi": 29,
        "rfstatus_cntr": 0,
    },
    {
        "serial_no": SERIAL_NO_0,
        "display_code": 126,
        "display_text": "standby",
        "fault_code": None,
        "is_burning": False,
        "is_failed": False,
        "is_pumping": False,
        "is_tapping": False,
        "heater_temp": 21.8,
        "tap_temp": 25.25,
        "pressure": 1.76,
        "nodenr": 56,
        "rf_message_rssi": 29,
        "rfstatus_cntr": 0,
    },
    {"room_temp": 19.5, "setpoint": 19.5, "override": 19.5},
)


@pytest.mark.parametrize(
    ("data_heater", "heater_list"), [(HEATER_SANS_ROOMS[0], GATEWAYS_WITH_HEATER[0])]
)
async def test_heater_sans_rooms(gateway: str) -> None:
    """Test heater without rooms."""
    heater = await heater_with_status(gateway)
    assert heater.status == HEATER_SANS_ROOMS[1]
    assert len(heater.rooms) == 0


@pytest.mark.parametrize(
    ("data_heater", "heater_list"), [(HEATER_WITH_ROOMS[0], GATEWAYS_WITH_HEATER[0])]
)
async def test_heater_with_rooms(gateway: str) -> None:
    """Test heater with rooms."""
    heater = await heater_with_status(gateway)
    assert heater.status == HEATER_WITH_ROOMS[1]
    assert len(heater.rooms) == 1 and heater.rooms[0].status == HEATER_WITH_ROOMS[2]


@pytest.mark.parametrize(
    ("data_heater", "heater_list"),
    [(HEATER_WITH_ROOMS_ALT[0], GATEWAYS_WITH_HEATER[0])],
)
async def test_heater_with_rooms_alt(gateway: str) -> None:
    """Test heater with rooms."""
    heater = await heater_with_status(gateway)
    assert heater.status == HEATER_WITH_ROOMS_ALT[1]
    assert len(heater.rooms) == 1 and heater.rooms[0].status == HEATER_WITH_ROOMS_ALT[2]


@pytest.mark.parametrize(
    ("setpoint", "expected"),
    [(16.4, "114"), (16.9, "119"), (17.4, "124"), (20.5, "155"), (5.0, "0")],
)
async def test_set_override(
    aiohttp_server: Callable[[web.Application], Awaitable[TestServer]],
    setpoint: float,
    expected: str,
) -> None:
    """Test the override setpoint is sent in whole tenths of a degree."""
    requests: list[dict[str, str]] = []
    routes = web.RouteTableDef()

    @routes.get("/heaterlist.json")
    async def heater_list_hook(_request: web.Request) -> web.Response:
        return web.json_response(GATEWAYS_WITH_HEATER[0])

    @routes.get("/data.json")
    async def data_heater_hook(request: web.Request) -> web.Response:
        requests.append(dict(request.query))
        return web.json_response(HEATER_WITH_ROOMS[0])

    app = web.Application()
    app.add_routes(routes)
    server = await aiohttp_server(app)

    async with ClientSession() as session:
        gwy = Gateway(f"{server.host}:{server.port}", session=session)
        heaters = await gwy.heaters()
        await heaters[0].update()
        await heaters[0].rooms[0].set_override(setpoint)

    assert requests[-1] == {"heater": "0", "thermostat": "0", "setpoint": expected}
