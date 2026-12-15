# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

import pytest

from responses_api_agents.hermes_agent import runtime


@pytest.fixture
def toolset_source(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "source_checkout", lambda: tmp_path)
    runtime.builtin_toolsets.cache_clear()
    yield tmp_path
    runtime.builtin_toolsets.cache_clear()


@pytest.mark.parametrize("moved", [False, True])
def test_toolsets_are_read_without_importing_hermes(toolset_source, moved):
    table = toolset_source / "toolsets.py"
    if moved:
        table.write_text("from tools.toolsets import TOOLSETS")
        table = toolset_source / "tools/toolsets.py"
        table.parent.mkdir()
    table.write_text('raise AssertionError("executed upstream code")\nTOOLSETS = {"terminal": [], "web": []}')
    assert runtime.builtin_toolsets() == {"terminal", "web"}


def test_unreadable_moved_table_does_not_use_stale_names(toolset_source):
    (toolset_source / "toolsets.py").write_text('TOOLSETS = {"wrong": []}')
    (toolset_source / "tools").mkdir()
    (toolset_source / "tools/toolsets.py").write_text("TOOLSETS = make_table()")
    with pytest.raises(RuntimeError, match="tools/toolsets.py"):
        runtime.builtin_toolsets()
