# Copyright (c) 2026, WSO2 LLC. (https://www.wso2.com/) All Rights Reserved.

# WSO2 LLC. licenses this file to you under the Apache License,
# Version 2.0 (the "License"); you may not use this file except
# in compliance with the License.
# You may obtain a copy of the License at

# http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied. See the License for the
# specific language governing permissions and limitations
# under the License.

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fhirpy.base.exceptions import OperationOutcome
from mcp.server.fastmcp import FastMCP

from fhir_mcp_server import server

BACKEND_OUTCOME = {
    "resourceType": "OperationOutcome",
    "issue": [
        {
            "severity": "error",
            "code": "processing",
            "diagnostics": "Resource type in payload does not match the request type",
        }
    ],
}

TOOL_ARGUMENTS = [
    ("search", {"type": "Patient", "searchParam": {"family": "Smith"}}),
    ("read", {"type": "Patient", "id": "123"}),
    ("create", {"type": "Patient", "payload": {"resourceType": "Observation"}}),
    ("update", {"type": "Patient", "id": "123", "payload": {"gender": "male"}}),
    ("delete", {"type": "Patient", "id": "123"}),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("tool, arguments", TOOL_ARGUMENTS)
async def test_backend_operation_outcome_is_returned_as_a_dictionary(tool, arguments):
    mcp = FastMCP("test")
    server.register_mcp_tools(mcp)

    error = OperationOutcome(resource=BACKEND_OUTCOME)
    client = MagicMock()
    client.resource.return_value.execute = AsyncMock(side_effect=error)
    client.resources.return_value.search.return_value.fetch_raw = AsyncMock(
        side_effect=error
    )

    with patch.object(
        server, "get_async_fhir_client", AsyncMock(return_value=client)
    ):
        _, structured = await mcp.call_tool(tool, arguments)

    assert structured == {"result": BACKEND_OUTCOME}
