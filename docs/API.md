# Industrial AI Agent Studio (IAS) - API 文档

本文档描述 IAS 的核心 API 接口和扩展点。

## 📋 目录

1. [Provider API](#provider-api)
2. [Agent API](#agent-api)
3. [Generator API](#generator-api)
4. [Knowledge API](#knowledge-api)
5. [Tool API](#tool-api)
6. [配置 API](#配置-api)

---

## Provider API

Provider API 用于集成不同的 LLM 后端（StepFun、OpenAI、DeepSeek、Ollama 等）。

### 基类：`LLMProvider`

所有 Provider 必须实现此抽象基类。

```python
from ias.providers.base import LLMProvider
from ias.providers.messages import ChatMessage, LLMResponse

class CustomProvider(LLMProvider):
    name = "custom"
    default_model = "custom-model"

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        response_format: Literal["text", "json"] = "text",
        **kwargs: Any,
    ) -> LLMResponse:
        """实现对话接口。

        Args:
            messages: 消息列表（system + user）
            model: 模型名称（可选）
            temperature: 温度参数（0-1）
            response_format: 响应格式（text 或 json）
            **kwargs: 其他参数

        Returns:
            LLMResponse 对象
        """
        pass

    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """实现流式对话。

        Yields:
            每个 token 的字符串
        """
        pass
```

### 数据模型

#### ChatMessage

```python
from ias.providers.messages import ChatMessage, Role

message = ChatMessage(
    role=Role.SYSTEM,  # SYSTEM 或 USER
    content="You are an industrial software engineer."
)
```

#### LLMResponse

```python
response = LLMResponse(
    content="Generated code...",  # 响应文本
    model="step-3.5-flash-2603",  # 使用的模型
    usage={  # Token 使用统计
        "prompt_tokens": 1000,
        "completion_tokens": 2000,
        "total_tokens": 3000,
    },
    raw={}  # 原始响应数据（可选）
)
```

### 已实现 Provider

| Provider | 类名 | 说明 |
|---------|------|------|
| StepFun | `StepFunProvider` | 阶跃星辰 API |
| DeepSeek | `DeepSeekProvider` | DeepSeek API |
| Qwen | `QwenProvider` | 阿里云通义千问 |
| OpenAI | `OpenAIProvider` | OpenAI API |
| Ollama | `OllamaProvider` | 本地 Ollama |
| Mock | `MockProvider` | 离线测试 |

### 使用示例

```python
from ias.providers.registry import ProviderRegistry
from ias.providers.stepfun import StepFunProvider

# 创建 Provider
provider = StepFunProvider(
    api_key="your_api_key",
    base_url="https://api.stepfun.com/step_plan"
)

# 调用
messages = [
    ChatMessage(role=Role.SYSTEM, content="You are an engineer."),
    ChatMessage(role=Role.USER, content="Write a calculator."),
]
response = await provider.chat(messages)

print(response.content)
```

---

## Agent API

Agent API 用于构建自定义 Agent。

### 基类：`Agent`

```python
from ias.agents.base import Agent, AgentResult
from ias.agents.context import AgentDeps
from ias.planner.task import Task

class MyAgent(Agent):
    name = "my_agent"
    role = "My Custom Agent"

    def __init__(self, ctx: AgentDeps) -> None:
        super().__init__(ctx)

    async def run(self, task: Task) -> AgentResult:
        """执行任务。

        Args:
            task: 任务对象，包含 id, title, params

        Returns:
            AgentResult: 执行结果
        """
        # 1. 获取参数
        requirement = task.params.get("requirement", "")

        # 2. 调用 LLM
        response = await self.invoke_llm(
            prompt_id="my_prompt",
            requirement=requirement
        )

        # 3. 使用工具
        result = await self.use_tool("file_writer", {
            "path": "output.txt",
            "content": response.content
        })

        # 4. 返回结果
        return AgentResult(
            ok=True,
            data={"generated": True},
            artifacts=["output.txt"]
        )
```

### AgentResult

```python
@dataclass
class AgentResult:
    ok: bool              # 是否成功
    data: Any = None      # 结果数据
    error: str | None = None  # 错误信息
    artifacts: list[str] = field(default_factory=list)  # 生成的文件
```

### 辅助方法

#### `invoke_llm()` - 调用 LLM

```python
# 使用 prompt 模板
response = await self.invoke_llm(
    prompt_id="code_generation",  # prompt 模板 ID
    requirement="开发一个计算器",    # 模板变量
    language="Python"
)
```

#### `use_tool()` - 调用工具

```python
result = await self.use_tool("file_writer", {
    "path": "main.py",
    "content": code
})

if result.ok:
    print("文件写入成功")
else:
    print(f"失败: {result.error}")
```

### 内置 Agent

| Agent | 类名 | 职责 |
|-------|------|------|
| MasterAgent | `MasterAgent` | 编排 Architect → Generator 管线 |
| ArchitectAgent | `ArchitectAgent` | 需求分析、变量提取 |
| GeneratorAgent | `GeneratorAgent` | 代码生成、项目落盘 |

---

## Generator API

Generator API 用于生成完整项目。

### ProjectGenerator

```python
from ias.generator.generator import ProjectGenerator
from ias.knowledge.project_center.manifest import TemplateManifest

# 初始化
generator = ProjectGenerator(
    templates=template_center,
    protocols=protocol_center
)

# 生成项目
result = generator.generate(
    variables={
        "project_name": "my_calculator",
        "app_title": "My Calculator",
        "author": "IAS",
    },
    workspace="workspace/my_calculator",
    template_name="pyside6_basic"
)

if result.ok:
    print(f"生成 {len(result.artifacts)} 个文件")
    for file_path in result.artifacts:
        print(f"  - {file_path}")
```

### 模板变量

模板变量在 `manifest.yaml` 中定义：

```yaml
variables:
  - name: project_name
    description: "项目名称"
    default: "my_app"
    required: true
  - name: app_title
    description: "窗口标题"
    default: "My App"
    required: true
```

---

## Knowledge API

Knowledge API 用于访问知识库（模板、协议、Prompt）。

### TemplateCenter（项目模板中心）

```python
from ias.knowledge.project_center.center import ProjectTemplateCenter

template_center = ProjectTemplateCenter(
    templates_dir="src/ias/knowledge/project_center/templates"
)

# 列出所有模板
templates = template_center.list_templates()
# ['pyside6_basic', 'modbus_app', 'scada_project']

# 加载模板
manifest = template_center.load("pyside6_basic")

# 渲染模板
files = template_center.render("pyside6_basic", {
    "project_name": "my_app",
    "app_title": "My App"
})
# {'main.py': '...', 'README.md': '...', ...}
```

### ProtocolCenter（工业协议库）

```python
from ias.knowledge.protocol_center.center import ProtocolCenter

protocol_center = ProtocolCenter(
    protocols_dir="src/ias/knowledge/protocol_center/specs"
)

# 列出协议
protocols = protocol_center.list_protocols()
# ['modbus_tcp', 'modbus_rtu', 'mqtt', 'iec61850']

# 获取协议规范
spec = protocol_center.get_spec("modbus_tcp")

# 生成协议解析器代码
code = protocol_center.generate_parser("modbus_tcp", language="Python")
```

### PromptManager（Prompt 管理）

```python
from ias.prompts.manager import PromptManager

prompt_mgr = PromptManager(
    prompts_dir="src/ias/prompts/templates"
)

# 渲染 prompt
prompt = prompt_mgr.render("architect_code", {
    "requirement": "开发一个计算器",
    "existing_code": "",  # 可选：现有代码
    "modification_request": ""  # 可选：修改要求
})
```

---

## Tool API

Tool API 用于扩展系统工具集。

### 工具基类

```python
from ias.tools.base import BaseTool, ToolResult, ToolParameter

class MyTool(BaseTool):
    name = "my_tool"
    description = "我的自定义工具"

    parameters = [
        ToolParameter(
            name="input_path",
            type=str,
            description="输入文件路径",
            required=True
        ),
        ToolParameter(
            name="output_path",
            type=str,
            description="输出文件路径",
            required=True
        ),
    ]

    async def execute(self, params: dict[str, Any]) -> ToolResult:
        input_path = params["input_path"]
        output_path = params["output_path"]

        try:
            # 执行逻辑
            with open(input_path, 'r') as f:
                data = f.read()

            with open(output_path, 'w') as f:
                f.write(data.upper())

            return ToolResult(ok=True, output=output_path)
        except Exception as e:
            return ToolResult(ok=False, error=str(e))
```

### 内置工具

| 工具 | 名称 | 说明 |
|------|------|------|
| FileWriterTool | `file_writer` | 写入文件 |
| FileReaderTool | `file_reader` | 读取文件 |
| ShellTool | `shell` | 执行 Shell 命令 |
| PythonREPLTool | `python_repl` | 执行 Python 代码 |

---

## 配置 API

### Provider 配置（config/provider.yaml）

```yaml
default: stepfun
fallback_chain:
  - stepfun
  - qwen
  - openai
  - ollama
  - mock

providers:
  stepfun:
    api_key_env: STEPFUN_API_KEY
    base_url: https://api.stepfun.com/step_plan
    model: step-3.5-flash-2603
    timeout: 180
    max_retries: 3

  openai:
    api_key_env: OPENAI_API_KEY
    base_url: https://api.openai.com/v1
    model: gpt-4
    timeout: 120

  deepseek:
    api_key_env: DEEPSEEK_API_KEY
    base_url: https://api.deepseek.com/v1
    model: deepseek-chat
    timeout: 180

  ollama:
    base_url: http://localhost:11434
    model: llama2
    timeout: 300
```

### Agent 配置（config/agent.yaml）

```yaml
agents:
  master:
    max_iterations: 10
    timeout: 300

  architect:
    temperature: 0.2
    max_tokens: 4000

  generator:
    temperature: 0.1
    max_tokens: 8000
```

### 全局配置（config/config.yaml）

```yaml
app:
  name: "Industrial AI Agent Studio"
  version: "1.0.0"
  offline: false

paths:
  data_dir: "data"
  log_dir: "logs"
  workspace_dir: "workspace"

logging:
  level: "INFO"
  console: true
  file:
    enabled: true
    when: "midnight"
    backup_count: 14
```

---

## CLI 接口

### 命令

```bash
# 启动 GUI
python -m ias gui

# 运行 CLI 模式
python -m ias --requirement "开发一个计算器"

# 使用特定 Provider
python -m ias --provider openai --requirement "..."

# 设置日志级别
python -m ias --log-level DEBUG gui
```

### 环境变量

```bash
# StepFun API
export STEPFUN_API_KEY="your_key"

# OpenAI API
export OPENAI_API_KEY="your_key"

# DeepSeek API
export DEEPSEEK_API_KEY="your_key"

# Python 编码
export PYTHONIOENCODING=utf-8
```

---

## 扩展开发

### 添加自定义 Provider

1. 继承 `LLMProvider`
2. 实现 `chat()` 和 `stream()` 方法
3. 在 `config/provider.yaml` 中注册

### 添加自定义 Agent

1. 继承 `Agent`
2. 实现 `run(task)` 方法
3. 在 `config/agent.yaml` 中注册

### 添加自定义工具

1. 继承 `BaseTool`
2. 定义 `parameters` 和 `execute()` 方法
3. 在 `src/ias/tools/` 中注册

---

## 常见问题

### Q: 如何修改 LLM 超时时间？

在 `config/provider.yaml` 中设置：

```yaml
providers:
  stepfun:
    timeout: 300  # 秒
```

### Q: 如何添加新的项目模板？

在 `src/ias/knowledge/project_center/templates/` 下创建新目录：

```
templates/my_template/
├── manifest.yaml
└── files/
    ├── main.py.j2
    └── ...
```

### Q: 如何调试 Agent？

启用 DEBUG 日志：

```yaml
logging:
  level: "DEBUG"
```

### Q: 如何自定义 Prompt？

编辑 `src/ias/prompts/templates/` 下的 YAML 文件。

---

## 参考资源

- [快速开始指南](HOW_TO_RUN.md)
- [对话式界面指南](CHAT_GUIDE.md)
- [迭代修改功能](ITERATION_QUICKREF.md)
- [项目规划文档](../docs/plan.md)

---

**版本**: 1.0.0  
**最后更新**: 2026-07-03  
**维护者**: IAS Team
