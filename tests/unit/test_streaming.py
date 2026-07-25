"""流式输出测试。"""

from __future__ import annotations

import asyncio
import pytest

from ias.core.progress import ProgressEmitter, ProgressSignal, ProgressType


class TestStreamingOutput:
    """流式输出测试。"""

    @pytest.mark.asyncio
    async def test_progress_emitter_basic(self):
        """测试基础进度发射。"""
        signals = []

        def collect_signal(signal: ProgressSignal):
            signals.append(signal)

        emitter = ProgressEmitter(callback=collect_signal)

        # 发射各种信号
        emitter.stage_start("测试阶段", "开始测试")
        emitter.llm_call("test_prompt", "调用 LLM")
        emitter.llm_thinking("思考中...")
        emitter.llm_token("token1")
        emitter.llm_token("token2")
        emitter.llm_complete(100)
        emitter.file_write("test.py")
        emitter.info("信息")
        emitter.error("错误")
        emitter.stage_complete("测试阶段", "完成")

        # 验证
        assert len(signals) == 10
        assert signals[0].type == ProgressType.STAGE_START
        assert signals[1].type == ProgressType.LLM_CALL
        assert signals[2].type == ProgressType.LLM_THINKING
        assert signals[3].type == ProgressType.LLM_TOKEN
        assert signals[5].type == ProgressType.LLM_COMPLETE
        assert signals[6].type == ProgressType.FILE_WRITE
        assert signals[7].type == ProgressType.INFO
        assert signals[8].type == ProgressType.ERROR
        assert signals[9].type == ProgressType.STAGE_COMPLETE

    @pytest.mark.asyncio
    async def test_progress_emitter_no_callback(self):
        """测试无回调的发射器。"""
        emitter = ProgressEmitter()  # 无回调

        # 应该不抛出异常
        emitter.stage_start("测试")
        emitter.llm_complete(50)
        emitter.error("错误")

    @pytest.mark.asyncio
    async def test_progress_signal_defaults(self):
        """测试 ProgressSignal 默认值。"""
        signal = ProgressSignal(
            type=ProgressType.INFO,
            message="test"
        )

        assert signal.type == ProgressType.INFO
        assert signal.message == "test"
        assert signal.timestamp is not None
        assert signal.data is None

    @pytest.mark.asyncio
    async def test_progress_signal_with_data(self):
        """测试带数据的 ProgressSignal。"""
        signal = ProgressSignal(
            type=ProgressType.LLM_COMPLETE,
            message="完成",
            data={"char_count": 100}
        )

        assert signal.data["char_count"] == 100
